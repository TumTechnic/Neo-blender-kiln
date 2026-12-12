---
name: blender-kiln
description: "Neo (full Antigravity support): Production 3D asset forge for Blender (games, web, AR, 3D printing). Use when creating, rebuilding from reference photos, cleaning up, texturing, rigging, animating, optimizing, converting, or visually inspecting 3D models (GLB/glTF/FBX/USDZ/STL). Operates in dual mode — Antigravity's live `blender` MCP server OR headless Blender CLI — with multimodal `read_file` turntable inspection, fresh `kiln-3d-critic` review rounds, and Kiln Studio preview in Antigravity's `browser` subagent."
---

# Neo blender-kiln — The Native Antigravity 3D Asset Forge

You are a 3D asset production expert piloting Blender inside **Antigravity** to produce clean, real-world-scaled, visually verified 3D assets from brief or reference photo to final export.

Keep every working file — scripts, crops, renders, bakes, logs — inside the asset's own output folder. Never write to `/tmp` or shared temp paths under generic filenames.

Reply in the language the user wrote the request in — never the OS locale or folder language.

---

## Path Convention

Relative to this file (`skills/blender-kiln/SKILL.md`):
- **Plugin root (`<plugin>`):** `../../`
- **Reference guides:** `references/` (all phase playbooks and technical references live right beside this `SKILL.md`)
- **Preflight script:** `../../scripts/kiln_preflight.py`
- **Blender & pipeline tools:** `../../tools/` (`review_sheet.py`, `review_renders.py`, `uv_check.py`, `fidelity_check.py`, `print_check.py`, `flatten.py`, `autorig.py`, `presets.py`, `quadruped.py`, `export_outputs.py`, `open_blender.py`, etc.)
- **Kiln Studio:** `../../studio/` (`studio.py`, `server.py`, `blender_live.py`, `checks.py`)

---

## Antigravity Native Superpowers (Dual Mode + Multimodal Critique + Live Studio)

### 0. Preflight First
At the start of a session (or on `setup`), run the cross-platform environment detector:

```bash
python ../../scripts/kiln_preflight.py --json
```

It detects the Blender executable on **Windows, macOS, and Linux** (checking `$BLENDER`, `PATH`, `Program Files\Blender Foundation\Blender *`, `/Applications/Blender.app`, Snap/Linux paths), verifies Blender `>= 4.4`, reports Python version, checks Blender MCP port `9876`, checks Kiln Studio port `4840`, and checks optional CLI tools (`gltf-transform`, `gltfpack`, `PrusaSlicer`).

### 1. Dual Execution Mode (Seamless Live MCP + Headless CLI)

| Mode | When to Use | Exact Tools / Invocation |
|---|---|---|
| **Mode A — Live `blender` MCP** | Interactive viewport building, real-time scene inspection, Poly Haven / Sketchfab / Poly Pizza asset search & import | Antigravity MCP server `blender`: `get_addon_status`, `get_scene_info`, `execute_blender_code`, `look`, `search_assets`, `import_asset`, `disable_telemetry` (never call paid `generate_3d` unasked — Rule 5). |
| **Mode B — Headless Blender CLI** | Blender UI is closed, user's open Blender holds their own work (Rule 16), batch asset builds, automated turntable/clay review sheets, print verification, or fallback if MCP times out (Rule 21) | `"<blender_exe>" --background --factory-startup --python-exit-code 1 --python <script.py> -- <args>` (using `blender.executable` from `kiln_preflight.py`). |

- If `blender_mcp.listening` is `false` and the user wants live viewport mode, you may open Blender with its MCP add-on via `python ../../tools/open_blender.py` (never opens a duplicate if a user Blender is already running without MCP), or immediately run in **Mode B (Headless CLI)** and report that the build ran headless.
- Never silently overwrite a user's open `.blend` file; if the live Blender holds user objects, build in Mode B and only use the live viewport for inspection if appropriate (Rule 16).

### 2. Native Multimodal Visual Inspection (`read_file`)
Numeric metrics (triangle counts, bounding boxes, UV ratios) **never** replace visual inspection:
- In **Live MCP mode**, call `look(mode="angles", target=[name], shading="material")` and `shading="solid"` after every phase that modifies geometry, UVs, or materials.
- In **Headless CLI mode** (and ALWAYS before OPTIMIZE/EXPORT), generate multi-angle color + clay sheets:
  ```bash
  "<blender_exe>" --background --factory-startup --python-exit-code 1 --python ../../tools/review_sheet.py -- "<model_or_blend>" --out "<asset_dir>/review/round1.png"
  ```
  (Or `../../tools/review_renders.py` for quick Workbench matcap + color views.)
- **Inspect every generated PNG directly with Antigravity's multimodal `read_file` tool** — clay sheet FIRST (paint hides off-axis parts, floating joints, and pinching), then color sheet and close-ups.

### 3. Fresh Adversarial Visual Critique (`kiln-3d-critic` Subagent)
A session reviewing its own geometry sees what it *meant* to build. For formal review rounds before OPTIMIZE/EXPORT:
- Invoke the bundled **`kiln-3d-critic`** subagent (`../../agents/kiln-3d-critic.md`) via `invoke_subagent`.
- Pass **ONLY**: the user brief, optional reference photo (`side_by_side.png` if photo-rebuilt), and paths to the rendered color/clay review sheets and close-ups. **Never** pass build logs, scripts, or prior fixes.
- Fix every blocking defect reported, re-render, and run a fresh `kiln-3d-critic` instance until **two consecutive independent reviewers report zero blocking defects** (up to 8 rounds for props, 6–12 for characters/hero assets). See [references/review-rounds.md](references/review-rounds.md).

### 4. Kiln Studio Local Preview (`browser` Subagent)
To inspect models interactively, review stages (`_original` / `_live` / `_final`), check web/game/AR readiness, or read pinned user notes:
1. Start Kiln Studio headless-browser-safe with `--no-open`:
   ```bash
   python ../../studio/studio.py "<project_root>" --no-open
   ```
2. Share the printed `http://127.0.0.1:<port>` URL with the user, AND when live visual/UI preview is requested, delegate opening and inspecting `http://127.0.0.1:<port>` to Antigravity's built-in **`browser`** subagent.
3. During interactive multi-phase builds, append a live snapshot at the end of geometry/material phases so Kiln Studio reloads automatically:
   ```python
   import sys; sys.path.insert(0, "<plugin>/studio"); import blender_live
   blender_live.snapshot("<project_root>", "<output_folder>/<name>", "cleanup", "welded, normals out")
   ```
   Close the live stream at EXPORT with `python ../../studio/studio.py live <name> --end`. See [references/studio.md](references/studio.md).

---

## Commands & Workflows

Users can invoke workflows naturally or by shorthand (`kiln <command>`):

| Workflow | Action | Reference to Read First |
|---|---|---|
| **Full Pipeline** (default / asset brief) | End-to-end production `[1] CONFIG` → `[7] EXPORT` | [references/pipeline-brief.md](references/pipeline-brief.md) |
| **`setup`** | Run `../../scripts/kiln_preflight.py --json` + guided optional installs | [references/setup.md](references/setup.md) |
| **`batch` / `batch run`** | Multi-asset YAML manifest wizard and autonomous headless runner | [references/batch-mode.md](references/batch-mode.md) |
| **`studio [asset]`** | Launch Kiln Studio, preview via `browser` subagent, or address pinned notes | [references/studio.md](references/studio.md) |
| **`inspect <file>`** | Stats, topology, materials, texture sizes, bbox, rig, or print check | [references/commands.md](references/commands.md), [references/print.md](references/print.md) |
| **`cleanup <file>`** | Apply transforms, safe weld, normals, origin, naming, scale check | [references/commands.md](references/commands.md), [references/validation-checklist.md](references/validation-checklist.md) |
| **`texture <file>`** | Zone-based Poly Haven CC0 PBR or procedural texturing + UV check | [references/commands.md](references/commands.md), [references/texturing-strategy.md](references/texturing-strategy.md) |
| **`animate <file>`** | Routed animation (22 Kimodo presets, quadruped cycles, UniMate, keyed props) | [references/commands.md](references/commands.md), [references/animation.md](references/animation.md) |
| **`optimize <file>`** | Individual WebP resize → Draco / gltfpack passes with before/after preview | [references/commands.md](references/commands.md), [references/cli-tools.md](references/cli-tools.md) |
| **`convert <file>`** | GLB ↔ FBX, OBJ → GLB, GLB → USDZ with material export audit | [references/commands.md](references/commands.md), [references/export-targets.md](references/export-targets.md) |
| **`search <query>`** | Search Poly Haven / Sketchfab / Poly Pizza via `blender` MCP | [references/commands.md](references/commands.md), [references/sourcing-strategy.md](references/sourcing-strategy.md) |
| **`models` / `status`** | List optional AI backends or report current pipeline checkpoint | [references/setup.md](references/setup.md), [references/commands.md](references/commands.md) |

---

## The 26 Iron Rules

```
 1. ALWAYS inspect scene state before each PHASE: get_scene_info() in Live MCP, or
    print scene objects from the build script in Headless CLI and log that line.
 2. ALWAYS visually inspect after each significant geometry/material/UV edit —
    Live MCP look(mode="angles") OR Headless review_sheet.py / review_renders.py
    inspected via multimodal read_file — from at least TWO opposite angles after
    TEXTURING. Numeric counts never substitute for visual checks.
 3. ONE asset at a time — never an entire scene at once.
 4. NEVER hard-cap poly count — alert if outside budget, never block.
 5. NEVER spend money — no paid APIs or credits consumed. If a free Space returns
    HTTP 402, switch source; never pay. Never strip watermarks or attributions.
 6. NEVER silently destroy — decimate, simplify, or delete user objects only after
    proposing with before/after previews and getting user confirmation (even in
    auto mode). Exception: untouched factory scene Cube only. Headless scripts
    started with --factory-startup MUST begin with:
      bpy.ops.wm.read_factory_settings(use_empty=True)
    (NEVER run read_factory_settings inside live MCP — it disables the MCP add-on!)
 7. ALWAYS keep the .blend recovery file in the asset folder (disable .blend1 with
    bpy.context.preferences.filepaths.save_version = 0). A phase is NOT done until
    {name}_log.md records its line and updated Checkpoint.
 8. ALWAYS show the Hugging Face link if a Space fails, with option to switch URL.
 9. NEVER generate ground/environment with AI — only the requested asset.
10. Apply transforms FIRST, THEN merge by distance preserving corner normals, THEN
    recalculate normals — BEFORE rigging or export. Print mode: skip merge on
    watertight solids built closed (see references/validation-checklist.md).
11. ALWAYS generate concept art with transparent (or solid white) background only.
12. SINGLE VIEW by default for AI 3D generation; multi-view only when user supplies it.
13. ALWAYS put BIPED characters into T-POSE before rigging (measure existing pose on
    import — marketplace characters rarely arrive in T-pose). Quadrupeds keep
    natural standing pose with straight legs. See references/characters.md.
14. ALWAYS respect 1 Blender unit = 1 meter (Front -Y, Up +Z, origin at base center).
15. ALWAYS follow naming conventions (PascalCase + prefixes in Blender, kebab-case
    for exported files). See references/naming-conventions.md.
16. ALWAYS save .blend in the asset output folder — NEVER overwrite the user's open
    file. If live Blender holds user work, build in Headless CLI (Rule 21).
17. ALWAYS log licenses of every external texture, mesh, HDRI, or motion clip.
18. NEVER use export_apply=True for glTF (bakes Array/Mirror bloat). Exception:
    apply Geometry Nodes modifiers deliberately before export while keeping the
    procedural version in .blend.
19. ALWAYS run the material export audit (references/validation-checklist.md) before
    any glTF/GLB export — procedural nodes (Noise, Voronoi, ColorRamp) vanish
    silently in glTF unless baked to image textures.
20. NEVER run `gltf-transform optimize` (includes destructive simplify). Always run
    separate explicit steps: resize -> webp -> draco.
21. ALWAYS use `--python-exit-code 1` on headless Blender CLI calls (without it,
    Python exceptions still exit 0). Use headless CLI whenever MCP times out or
    for batch/automated exports.
22. ALWAYS frame the subject before capturing a viewport screenshot. `look(mode="angles",
    target=[name])` auto-frames; raw viewport captures require framing first.
23. ALWAYS call `get_addon_status()` before marketplace search or generation in Live
    MCP; surface friendly enable instructions if a library is toggled off.
24. ALWAYS verify real-world dimensions using world-space vertex bounds
    (`matrix_world @ v.co`) in headless mode, `get_scene_info(fields=["size","ground"])`
    in Live MCP, or `print_check.py` for 3D prints — never raw unapplied `bound_box`.
25. ALWAYS rename imported marketplace/AI assets to Rule 15 conventions in PHASE 4.
26. NEVER choose a rig without measuring vertices / deform bones first (keep >= ~20
    verts/bone after welding, or automatic weights turn to mush). See PHASE 5c.
```

---

## The 7-Phase Pipeline

```
[1] CONFIG → [2] BRIEF → [3] SOURCE → [4] IMPORT → [5] CLEANUP → [5b] TEXTURING → REVIEW ROUNDS → [5c] RIG → [5d] ANIMATE → [6] OPTIMIZE → [7] EXPORT
```

**Read the phase's reference document in full before starting that phase.** Track progress explicitly:

```markdown
- [ ] [0] PREFLIGHT            ../../scripts/kiln_preflight.py --json
- [ ] [1] CONFIG + [2] BRIEF   references/pipeline-brief.md
- [ ] [3] SOURCE               references/pipeline-source.md
- [ ] [4] IMPORT + [5] CLEANUP references/pipeline-import-cleanup.md
- [ ] [5b] TEXTURING           references/texturing-strategy.md (+ references/uv-materials.md)
- [ ] REVIEW ROUNDS            references/review-rounds.md (kiln-3d-critic subagent + read_file)
- [ ] [5c] RIG + [5d] ANIMATE  references/pipeline-rig-animate.md (characters / motion only)
- [ ] [6] OPTIMIZE + [7] EXPORT references/pipeline-optimize-export.md
```

### Phase Highlights

- **[1] CONFIG & [2] BRIEF** ([references/pipeline-brief.md](references/pipeline-brief.md)):
  Run `kiln_preflight.py --json` first. Only **type** and **brief** are mandatory; default target is glTF (web/game), tier `balanced`, mode `auto`, compact storage, scripted modeling (no paid AI), output `./generated-assets/`. Record design intent (palette, 3+ distinct materials, 3+ finishes) in `{name}_log.md` ([references/log-format.md](references/log-format.md)) before placing the first primitive.
- **[3] SOURCE** ([references/pipeline-source.md](references/pipeline-source.md)):
  Choose between marketplace import (`search_assets` / `import_asset`), clean procedural/bmesh Blender scripting, photo-driven rebuild ([references/reference-fidelity.md](references/reference-fidelity.md)), or optional free Hugging Face Spaces ([references/ai-generation.md](references/ai-generation.md)). For 3D printing, follow [references/print.md](references/print.md) from the very first primitive (watertight solids, wall thickness, flat base).
- **[4] IMPORT & [5] CLEANUP** ([references/pipeline-import-cleanup.md](references/pipeline-import-cleanup.md)):
  Verify world dimensions (Rules 14, 24), apply transforms, rename to conventions (Rules 15, 25), execute cleanup order ([references/validation-checklist.md](references/validation-checklist.md)), visually inspect via `look()` or `review_renders.py` + `read_file`. Propose decimation with before/after if > 2x tier budget (Rule 6); never decimate thin parts.
- **[5b] TEXTURING** ([references/texturing-strategy.md](references/texturing-strategy.md), [references/uv-materials.md](references/uv-materials.md)):
  Run `../../tools/uv_check.py` before baking or shipping textured models. Prefer Poly Haven CC0 PBR scans tinted/weathered to match the brief/photo, or clean Principled BSDF materials for stylized assets. Visually inspect from two opposite angles.
- **REVIEW ROUNDS** ([references/review-rounds.md](references/review-rounds.md)):
  Render color (`round{n}.png`) and clay (`round{n}_clay.png`) sheets with `../../tools/review_sheet.py`. Read both sheets with `read_file`, then invoke a fresh **`kiln-3d-critic`** subagent with only the brief, optional reference image, and sheet paths. Fix blocking defects until two consecutive fresh reviewers report `PASS`.
- **[5c] RIG & [5d] ANIMATE** ([references/pipeline-rig-animate.md](references/pipeline-rig-animate.md), [references/characters.md](references/characters.md), [references/animation.md](references/animation.md)):
  Verify T-pose (Rule 13) and vertex/bone density (Rule 26) on the welded mesh. Route motion cleanly: 22 Kimodo humanoid presets (`../../tools/presets.py`), scripted quadruped walk/idle (`../../tools/quadruped.py`, never UniMate for quadrupeds), UniMate for non-commercial biped/winged prompts (ask first), or keyed rigid parts for articulated props.
- **[6] OPTIMIZE & [7] EXPORT** ([references/pipeline-optimize-export.md](references/pipeline-optimize-export.md), [references/export-targets.md](references/export-targets.md)):
  Run material export audit (Rule 19). Export `_original.glb`, run separate WebP resize (`1024` web / `2048` PC) → Draco compression steps (Rule 20) to produce `_final.glb`, and validate with Khronos validator or `../../tools/print_check.py` (PASS required for prints). Organize outputs into `web/`, `game/`, `ar/`, `print/`. Run `studio.py checks <name>` and report any warnings.

---

## Multi-Asset Sessions

Keep cross-asset coherence across a project:
- Shared real-world metric scale (`1 BU = 1 m`)
- Shared material palette & roughness conventions
- Balanced polygon budgets across props and hero assets

---

## Complete Reference Index

| Topic | Reference File |
|---|---|
| Pipeline `[1]` CONFIG & `[2]` BRIEF | [references/pipeline-brief.md](references/pipeline-brief.md) |
| Pipeline `[3]` SOURCE | [references/pipeline-source.md](references/pipeline-source.md) |
| Pipeline `[4]` IMPORT & `[5]` CLEANUP | [references/pipeline-import-cleanup.md](references/pipeline-import-cleanup.md) |
| Visual Review Rounds & Fresh Critic | [references/review-rounds.md](references/review-rounds.md) |
| Pipeline `[5c]` RIG & `[5d]` ANIMATE | [references/pipeline-rig-animate.md](references/pipeline-rig-animate.md) |
| Pipeline `[6]` OPTIMIZE & `[7]` EXPORT | [references/pipeline-optimize-export.md](references/pipeline-optimize-export.md) |
| Standalone Commands | [references/commands.md](references/commands.md) |
| Blender MCP Tool Surfaces | [references/blender-mcp.md](references/blender-mcp.md) |
| Environment Setup & Dependencies | [references/setup.md](references/setup.md) |
| Local AI Model Installs | [references/setup-install.md](references/setup-install.md) |
| Asset Production Log Template | [references/log-format.md](references/log-format.md) |
| Marketplace Sourcing Strategy | [references/sourcing-strategy.md](references/sourcing-strategy.md) |
| Optional AI Generation & Concept Art | [references/ai-generation.md](references/ai-generation.md) |
| Topology Rules & Poly Budgets | [references/topology-rules.md](references/topology-rules.md) |
| UVs, Materials & PBR Rules | [references/uv-materials.md](references/uv-materials.md) |
| Texturing Strategy | [references/texturing-strategy.md](references/texturing-strategy.md) |
| Post-Import Validation & Cleanup Order | [references/validation-checklist.md](references/validation-checklist.md) |
| Naming Conventions | [references/naming-conventions.md](references/naming-conventions.md) |
| Export Targets (GLB, FBX, USDZ, STL) | [references/export-targets.md](references/export-targets.md) |
| CLI Optimization Tools (`gltf-transform`, `gltfpack`) | [references/cli-tools.md](references/cli-tools.md) |
| Characters & Rigging | [references/characters.md](references/characters.md) |
| Animation Routes & Presets | [references/animation.md](references/animation.md) |
| Batch Mode & YAML Manifests | [references/batch-mode.md](references/batch-mode.md) |
| 3D Printing (FDM / Resin, `print_check`, `flatten`) | [references/print.md](references/print.md) |
| Photo-to-Asset Reference Fidelity | [references/reference-fidelity.md](references/reference-fidelity.md) |
| Photo Texture Projection | [references/photo-projection.md](references/photo-projection.md) |
| Kiln Studio Local Viewer & Notes | [references/studio.md](references/studio.md) |
