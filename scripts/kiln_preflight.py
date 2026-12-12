#!/usr/bin/env python3
"""Cross-platform preflight detector for Neo blender-kiln.

Checks:
- Operating system and Python runtime
- Blender executable discovery across Windows, macOS, and Linux + version >= 4.4 check
- Blender MCP socket status (default 127.0.0.1:9876)
- Kiln Studio local server / port availability (default 127.0.0.1:4840)
- Optional CLI dependencies (gltf-transform, gltfpack, PrusaSlicer, node, npx, uvx)

Usage:
    python scripts/kiln_preflight.py
    python scripts/kiln_preflight.py --json
    python scripts/kiln_preflight.py --mcp-port 9876 --studio-port 4840 --json
    python scripts/kiln_preflight.py --strict
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import socket
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

MIN_BLENDER_VERSION = (4, 4)
DEFAULT_MCP_PORT = 9876
DEFAULT_STUDIO_PORT = 4840


def _version_sort_key(path: Path) -> tuple[int, ...]:
    nums = [int(n) for n in re.findall(r"\d+", str(path))]
    return tuple(nums) if nums else (0,)


def _dedupe_paths(paths: list[Path]) -> list[Path]:
    seen: set[str] = set()
    unique: list[Path] = []
    for p in paths:
        key = os.path.normcase(str(p))
        if key not in seen:
            seen.add(key)
            unique.append(p)
    return unique


def discover_blender_candidates() -> list[Path]:
    """Return existing candidate Blender executables in priority order."""
    candidates: list[Path] = []

    env_blender = os.environ.get("BLENDER")
    if env_blender:
        p = Path(env_blender).expanduser()
        if p.is_file():
            candidates.append(p)

    for cmd in ("blender", "blender.exe"):
        found = shutil.which(cmd)
        if found:
            candidates.append(Path(found))

    system = platform.system().lower()
    if system == "windows" or os.name == "nt":
        win_found: list[Path] = []
        roots = [
            os.environ.get("ProgramFiles", r"C:\Program Files"),
            os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
            os.environ.get("LOCALAPPDATA", ""),
            os.environ.get("USERPROFILE", ""),
        ]
        for root in roots:
            if not root:
                continue
            base = Path(root)
            for pattern in (
                "Blender Foundation/Blender*/blender.exe",
                "Programs/Blender Foundation/Blender*/blender.exe",
                "Steam/steamapps/common/Blender/blender.exe",
                "scoop/apps/blender/current/blender.exe",
            ):
                try:
                    win_found.extend(p for p in base.glob(pattern) if p.is_file())
                except OSError:
                    continue
        win_found.sort(key=_version_sort_key, reverse=True)
        candidates.extend(win_found)
    elif system == "darwin":
        mac_paths = [
            Path("/Applications/Blender.app/Contents/MacOS/Blender"),
            Path.home() / "Applications/Blender.app/Contents/MacOS/Blender",
            Path("/opt/homebrew/bin/blender"),
            Path("/usr/local/bin/blender"),
        ]
        candidates.extend(p for p in mac_paths if p.is_file())
    else:
        linux_paths = [
            Path("/usr/bin/blender"),
            Path("/usr/local/bin/blender"),
            Path("/snap/bin/blender"),
            Path.home() / ".local/bin/blender",
        ]
        candidates.extend(p for p in linux_paths if p.is_file())

    return _dedupe_paths(candidates)


def query_blender_version(executable: str) -> dict[str, Any]:
    """Run `blender --version` and parse semantic version tuple."""
    result: dict[str, Any] = {
        "raw": None,
        "version": None,
        "version_tuple": None,
        "meets_minimum": False,
        "minimum_required": f"{MIN_BLENDER_VERSION[0]}.{MIN_BLENDER_VERSION[1]}",
        "error": None,
    }
    try:
        proc = subprocess.run(
            [executable, "--version"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        output = (proc.stdout or proc.stderr or "").strip()
        first_line = output.splitlines()[0] if output else ""
        result["raw"] = first_line
        match = re.search(r"Blender\s+(\d+)\.(\d+)(?:\.(\d+))?", output)
        if match:
            major = int(match.group(1))
            minor = int(match.group(2))
            patch = int(match.group(3) or 0)
            result["version"] = f"{major}.{minor}.{patch}"
            result["version_tuple"] = [major, minor, patch]
            result["meets_minimum"] = (major, minor) >= MIN_BLENDER_VERSION
        else:
            result["error"] = f"Could not parse Blender version from output: {first_line!r}"
    except (OSError, subprocess.SubprocessError) as exc:
        result["error"] = str(exc)
    return result


def tcp_listening(host: str, port: int, timeout: float = 0.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def port_bindable(host: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        try:
            sock.bind((host, port))
            return True
        except OSError:
            return False


def check_kiln_studio(port: int) -> dict[str, Any]:
    """Check whether Kiln Studio is running on port, or whether the port is free."""
    host = "127.0.0.1"
    listening = tcp_listening(host, port)
    studio_hello = None
    is_kiln_studio = False

    if listening:
        try:
            with urllib.request.urlopen(f"http://{host}:{port}/api/hello", timeout=0.8) as resp:
                payload = json.loads(resp.read().decode("utf-8", errors="replace"))
                if isinstance(payload, dict) and payload.get("app") == "kiln-studio":
                    is_kiln_studio = True
                    studio_hello = payload
        except (OSError, ValueError, urllib.error.URLError):
            pass

    available = (not listening) and port_bindable(host, port)
    return {
        "host": host,
        "port": port,
        "url": f"http://{host}:{port}",
        "listening": listening,
        "is_kiln_studio": is_kiln_studio,
        "port_available": available,
        "studio_info": studio_hello,
    }


def detect_optional_tools() -> dict[str, str | None]:
    def find_any(*names: str) -> str | None:
        for name in names:
            p = shutil.which(name)
            if p:
                return p
        return None

    prusa = find_any("prusa-slicer", "prusaslicer", "prusa-slicer-console", "prusa-slicer-console.exe")
    if not prusa and (platform.system().lower() == "windows" or os.name == "nt"):
        for root in (os.environ.get("ProgramFiles", r"C:\Program Files"),):
            cand = Path(root) / "Prusa3D" / "PrusaSlicer" / "prusa-slicer-console.exe"
            if cand.is_file():
                prusa = str(cand)
                break
    elif not prusa and platform.system().lower() == "darwin":
        cand = Path("/Applications/Original Prusa Drivers/PrusaSlicer.app/Contents/MacOS/PrusaSlicer")
        alt = Path("/Applications/PrusaSlicer.app/Contents/MacOS/PrusaSlicer")
        for c in (alt, cand):
            if c.is_file():
                prusa = str(c)
                break

    return {
        "gltf_transform": find_any("gltf-transform", "gltf-transform.cmd"),
        "gltfpack": find_any("gltfpack", "gltfpack.cmd"),
        "prusaslicer": prusa,
        "node": find_any("node", "node.exe"),
        "npx": find_any("npx", "npx.cmd"),
        "uvx": find_any("uvx", "uvx.exe"),
    }


def run_preflight(mcp_port: int = DEFAULT_MCP_PORT, studio_port: int = DEFAULT_STUDIO_PORT) -> dict[str, Any]:
    candidates = discover_blender_candidates()
    blender_exe = str(candidates[0]) if candidates else None
    blender_info: dict[str, Any] = {
        "found": blender_exe is not None,
        "executable": blender_exe,
        "candidates": [str(c) for c in candidates],
        "version": None,
        "version_tuple": None,
        "meets_minimum": False,
        "minimum_required": f"{MIN_BLENDER_VERSION[0]}.{MIN_BLENDER_VERSION[1]}",
        "raw": None,
        "error": None,
    }
    if blender_exe:
        blender_info.update(query_blender_version(blender_exe))

    mcp_listening = tcp_listening("127.0.0.1", mcp_port)
    studio_status = check_kiln_studio(studio_port)
    optional_tools = detect_optional_tools()

    if mcp_listening:
        recommended_mode = "live-mcp"
    elif blender_info["found"]:
        recommended_mode = "headless-cli"
    else:
        recommended_mode = "missing-blender"

    return {
        "plugin": "neo-blender-kiln",
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
        },
        "python": {
            "executable": sys.executable,
            "version": platform.python_version(),
            "version_info": list(sys.version_info[:3]),
            "meets_minimum": sys.version_info >= (3, 10),
        },
        "blender": blender_info,
        "blender_mcp": {
            "host": "127.0.0.1",
            "port": mcp_port,
            "listening": mcp_listening,
        },
        "kiln_studio": studio_status,
        "optional_tools": optional_tools,
        "recommended_mode": recommended_mode,
        "plugin_paths": {
            "root": str(Path(__file__).resolve().parent.parent),
            "tools": str(Path(__file__).resolve().parent.parent / "tools"),
            "studio": str(Path(__file__).resolve().parent.parent / "studio"),
            "skill": str(Path(__file__).resolve().parent.parent / "skills" / "blender-kiln" / "SKILL.md"),
        },
    }


def format_human(report: dict[str, Any]) -> str:
    p = report["platform"]
    py = report["python"]
    bl = report["blender"]
    mcp = report["blender_mcp"]
    st = report["kiln_studio"]
    opt = report["optional_tools"]

    lines = [
        "Neo blender-kiln Preflight",
        f"  OS:            {p['system']} {p['release']} ({p['machine']})",
        f"  Python:        {py['version']} ({py['executable']})",
    ]
    if bl["found"]:
        status = "OK" if bl["meets_minimum"] else f"WARN (< {bl['minimum_required']})"
        lines.append(f"  Blender:       {bl['version'] or 'unknown'} [{status}] -> {bl['executable']}")
    else:
        lines.append("  Blender:       NOT FOUND (install Blender 4.4+ or set $BLENDER)")

    lines.append(
        f"  Blender MCP:   127.0.0.1:{mcp['port']} -> "
        + ("LISTENING (live MCP ready)" if mcp["listening"] else "not listening (use headless CLI or open Blender MCP)")
    )
    if st["is_kiln_studio"]:
        lines.append(f"  Kiln Studio:   RUNNING at {st['url']}")
    elif st["listening"]:
        lines.append(f"  Kiln Studio:   port {st['port']} occupied by another service")
    else:
        lines.append(f"  Kiln Studio:   not running (port {st['port']} available)")

    present_opt = [k for k, v in opt.items() if v]
    missing_opt = [k for k, v in opt.items() if not v]
    lines.append(f"  Optional CLI:  present={', '.join(present_opt) or 'none'} | missing={', '.join(missing_opt) or 'none'}")
    lines.append(f"  Recommended:   {report['recommended_mode']}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Preflight environment check for Neo blender-kiln.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    parser.add_argument("--mcp-port", type=int, default=DEFAULT_MCP_PORT, help="Blender MCP TCP port (default: 9876).")
    parser.add_argument("--studio-port", type=int, default=DEFAULT_STUDIO_PORT, help="Kiln Studio HTTP port (default: 4840).")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if Blender executable is not found or < 4.4.")
    args = parser.parse_args()

    report = run_preflight(mcp_port=args.mcp_port, studio_port=args.studio_port)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(format_human(report))

    if args.strict and not (report["blender"]["found"] and report["blender"]["meets_minimum"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
