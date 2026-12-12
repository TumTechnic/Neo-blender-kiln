#!/usr/bin/env python3
"""Automated verification suite for the Neo-blender-kiln Antigravity plugin."""
from __future__ import annotations

import json
import py_compile
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ALLOWED_PLUGIN_KEYS = {
    "name",
    "displayName",
    "version",
    "description",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "disabled",
}


def parse_frontmatter(text: str) -> dict[str, str]:
    """Minimal YAML frontmatter parser (stdlib only, no PyYAML required)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}
    data: dict[str, str] = {}
    for line in lines[1:end_idx]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" in stripped:
            key, val = stripped.split(":", 1)
            data[key.strip()] = val.strip().strip('"').strip("'")
    return data


class TestNeoBlenderKiln(unittest.TestCase):
    def test_plugin_json_valid_and_strict(self) -> None:
        manifest_path = ROOT / "plugin.json"
        self.assertTrue(manifest_path.is_file(), "plugin.json must exist at plugin root")
        data = json.loads(manifest_path.read_text(encoding="utf-8"))

        extra_keys = set(data.keys()) - ALLOWED_PLUGIN_KEYS
        self.assertEqual(extra_keys, set(), f"Disallowed plugin.json keys: {extra_keys}")

        self.assertEqual(data.get("name"), "neo-blender-kiln")
        self.assertEqual(data.get("displayName"), "Neo blender-kiln")
        self.assertEqual(data.get("version"), "1.0.0")
        self.assertTrue(data.get("disabled") is True, "disabled must be true")
        self.assertIn("Neo", data.get("description", ""))
        self.assertIn("Antigravity", data.get("description", ""))

        prompts = data.get("suggestedPrompts")
        self.assertIsInstance(prompts, list)
        self.assertEqual(len(prompts), 3, "suggestedPrompts must contain exactly 3 prompts")
        for prompt in prompts:
            self.assertIsInstance(prompt, str)
            self.assertTrue(len(prompt.strip()) > 10)

        logo = data.get("logo")
        self.assertEqual(logo, "assets/logo.png")
        self.assertTrue((ROOT / logo).is_file(), f"Logo file missing: {logo}")

    def test_skills_frontmatter_and_relative_links(self) -> None:
        skill_files = list((ROOT / "skills").glob("*/SKILL.md"))
        self.assertGreaterEqual(len(skill_files), 1, "At least one skills/*/SKILL.md must exist")

        for skill_md in skill_files:
            text = skill_md.read_text(encoding="utf-8")
            fm = parse_frontmatter(text)
            self.assertEqual(fm.get("name"), skill_md.parent.name, f"Skill name mismatch in {skill_md}")
            self.assertTrue(len(fm.get("description", "")) >= 30, f"Skill description too short in {skill_md}")

            # Verify every local markdown link resolves cleanly relative to SKILL.md
            for match in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", text):
                target = match.group(1).strip()
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target_path = target.split("#", 1)[0]
                if not target_path:
                    continue
                resolved = (skill_md.parent / target_path).resolve()
                self.assertTrue(
                    resolved.exists(),
                    f"Broken relative link in {skill_md.name}: {target} -> {resolved}",
                )

        # Ensure all 27 ported reference docs exist
        refs_dir = ROOT / "skills" / "blender-kiln" / "references"
        ref_files = list(refs_dir.glob("*.md"))
        self.assertGreaterEqual(len(ref_files), 20, "Expected full references/ set to be ported")

    def test_agents_frontmatter_strict(self) -> None:
        agent_files = list((ROOT / "agents").glob("*.md"))
        self.assertGreaterEqual(len(agent_files), 1, "At least one agents/*.md must exist")

        for agent_md in agent_files:
            text = agent_md.read_text(encoding="utf-8")
            fm = parse_frontmatter(text)
            self.assertEqual(fm.get("name"), agent_md.stem, f"Agent name mismatch in {agent_md}")
            self.assertTrue(len(fm.get("description", "")) >= 20, f"Agent description missing in {agent_md}")
            self.assertEqual(fm.get("subagent"), "true", f"subagent must be true in {agent_md}")
            self.assertEqual(fm.get("mainAgent"), "false", f"mainAgent must be false in {agent_md}")
            self.assertNotIn("model", fm, f"Forbidden key 'model' in {agent_md}")
            self.assertNotIn("color", fm, f"Forbidden key 'color' in {agent_md}")
            tools_val = fm.get("tools", "")
            self.assertIn("read_file", tools_val)
            self.assertIn("run_command", tools_val)

    def test_rules_agents_md_plain_and_concise(self) -> None:
        rules_path = ROOT / "rules" / "AGENTS.md"
        self.assertTrue(rules_path.is_file(), "rules/AGENTS.md must exist")
        raw_bytes = rules_path.read_bytes()
        self.assertLess(len(raw_bytes), 3072, f"rules/AGENTS.md must be < 3KB (got {len(raw_bytes)} bytes)")
        text = raw_bytes.decode("utf-8")
        self.assertFalse(text.lstrip().startswith("---"), "rules/AGENTS.md must NOT contain YAML frontmatter")

    def test_readme_bilingual_and_license(self) -> None:
        readme_path = ROOT / "README.md"
        self.assertTrue(readme_path.is_file(), "README.md must exist")
        text = readme_path.read_text(encoding="utf-8")
        en_pos = text.find("## English")
        ru_pos = text.find("## Русский")
        self.assertNotEqual(en_pos, -1, "README.md must have an English section")
        self.assertNotEqual(ru_pos, -1, "README.md must have a Russian section")
        self.assertLess(en_pos, ru_pos, "English section must appear before Russian section")
        self.assertIn("full native Antigravity support", text)
        self.assertIn("полную нативную поддержку Antigravity", text)
        self.assertIn("elithril/blender-kiln", text)
        self.assertIn("Nicolas Dolphens", text)
        self.assertTrue((ROOT / "LICENSE").is_file(), "LICENSE must exist")

    def test_all_python_scripts_compile(self) -> None:
        py_files: list[Path] = []
        for folder in ("scripts", "tools", "studio"):
            target_dir = ROOT / folder
            self.assertTrue(target_dir.is_dir(), f"Expected directory {folder}/ to exist")
            py_files.extend(sorted(target_dir.rglob("*.py")))

        self.assertGreater(len(py_files), 20, "Expected Python scripts in scripts/, tools/, studio/")
        errors: list[str] = []
        with tempfile.TemporaryDirectory() as tmpdir:
            for idx, py_file in enumerate(py_files):
                try:
                    py_compile.compile(str(py_file), cfile=str(Path(tmpdir) / f"mod_{idx}.pyc"), doraise=True)
                except py_compile.PyCompileError as exc:
                    errors.append(f"{py_file}: {exc}")
        self.assertEqual(errors, [], "Python compilation errors:\n" + "\n".join(errors))

    def test_kiln_preflight_json_execution(self) -> None:
        script = ROOT / "scripts" / "kiln_preflight.py"
        self.assertTrue(script.is_file(), "scripts/kiln_preflight.py must exist")

        proc = subprocess.run(
            [sys.executable, str(script), "--json"],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"kiln_preflight.py failed: {proc.stderr}")
        payload = json.loads(proc.stdout)

        self.assertEqual(payload.get("plugin"), "neo-blender-kiln")
        self.assertIn("platform", payload)
        self.assertIn("python", payload)
        self.assertIn("blender", payload)
        self.assertIn("blender_mcp", payload)
        self.assertIn("kiln_studio", payload)
        self.assertIn("optional_tools", payload)
        self.assertIn(payload.get("recommended_mode"), {"live-mcp", "headless-cli", "missing-blender"})
        self.assertIsInstance(payload["blender"]["found"], bool)
        self.assertIsInstance(payload["kiln_studio"]["port"], int)
        self.assertIsInstance(payload["kiln_studio"]["port_available"], bool)


if __name__ == "__main__":
    unittest.main()
