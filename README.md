<p align="center">
  <img src="assets/logo.png" alt="Neo blender-kiln logo" width="180" />
</p>

<h1 align="center">Neo blender-kiln</h1>

<p align="center">
  <strong>Native Antigravity 3D Asset Forge for Blender — Live MCP + Headless CLI + Multimodal Visual Critique + Kiln Studio</strong>
</p>

---

## English

### What "Neo" Means
**Neo** means **full native Antigravity support** — not a bare copy of a Claude Code skill, but a rebuilt, first-class Antigravity plugin designed around Antigravity's native MCP tools, multimodal `read_file` visual inspection, dedicated critic subagents, built-in `browser` preview, and cross-platform Windows/macOS/Linux preflight tooling.

### Why Neo blender-kiln Works Better on Antigravity
- **Dual Execution Mode (Live MCP + Headless CLI):** Works seamlessly with **Antigravity's live `blender` MCP server** (`get_addon_status`, `get_scene_info`, `execute_blender_code`, `look`, `search_assets`, `import_asset`) for real-time interactive viewport editing AND automatically supports **headless Blender CLI** (`blender --background --factory-startup --python-exit-code 1 --python ...`) for unattended batch builds, multi-angle turntable renders, 3D-print checks, and GLB/FBX/USDZ/STL exports.
- **Native Multimodal Visual Inspection (`read_file`):** Inspects rendered color and clay turntable sheets (`tools/review_sheet.py`, `tools/review_renders.py`) directly with Antigravity's multimodal `read_file` tool to catch broken silhouettes, off-axis assembly, pinching, normal flips, and PBR flatness that numeric checks miss.
- **Dedicated Fresh Critic Subagent (`agents/kiln-3d-critic.md`):** Runs unbiased adversarial review rounds with only the brief, optional reference image, and rendered sheets (never the build log) until two consecutive fresh critics report zero blocking defects.
- **Built-in Kiln Studio Preview (`browser` Subagent):** Launches the local Python standard-library Kiln Studio viewer (`studio/studio.py`) on `127.0.0.1` and previews models, clay/normals/UV overlays, before/after comparisons, and pinned notes directly inside Antigravity's `browser` subagent.
- **Cross-Platform Preflight (`scripts/kiln_preflight.py`):** Auto-detects Blender on Windows (`Program Files\Blender Foundation\Blender *`, `%LOCALAPPDATA%`, Steam, Scoop), macOS (`/Applications/Blender.app`), and Linux (`PATH`, Snap), verifies Blender `4.4+`, Python version, Blender MCP socket (`9876`), Kiln Studio port (`4840`), and optional CLI tools (`gltf-transform`, `gltfpack`, `PrusaSlicer`) in human-readable or `--json` format.
- **Always-On 3D Guardrails (`rules/AGENTS.md`):** Enforces real-world metric scale (`1 BU = 1 m`, `-Y` front, `+Z` up, base-centered origin), clean quad topology, non-destructive `.blend` backups, and mandatory visual inspection after edits.

### Plugin Layout
```text
Neo-blender-kiln/
├── plugin.json                        # Native Antigravity plugin manifest (disabled: true by default)
├── README.md                          # English + Russian documentation
├── LICENSE                            # MIT License
├── NOTICE                             # Third-party attributions (image-to-3dlab, NVIDIA Kimodo, etc.)
├── assets/logo.png                    # Plugin icon
├── rules/AGENTS.md                    # Concise always-on 3D topology, scale & visual-check rules
├── agents/kiln-3d-critic.md           # Adversarial multimodal 3D visual critic subagent
├── skills/blender-kiln/
│   ├── SKILL.md                       # Antigravity-native 7-phase 3D production pipeline
│   └── references/                    # 27 detailed phase & technical reference playbooks
├── scripts/kiln_preflight.py          # Cross-platform Blender / Python / Studio / MCP preflight CLI
├── tools/                             # Blender build, UV, fidelity, print, rig, motion & export scripts
├── studio/                            # Kiln Studio local web viewer, live snapshots & checks
└── tests/test_blender_kiln.py         # Automated validation & compilation test suite
```

### Quickstart
1. Install or link `Neo-blender-kiln` in your Antigravity plugins directory (`~/.gemini/config/plugins/neo-blender-kiln`) and enable it in the Antigravity Customizations UI.
2. Run preflight to verify your local Blender and CLI environment:
   ```bash
   python scripts/kiln_preflight.py --json
   ```
3. Start creating or fixing 3D assets right in Antigravity:
   - *"Build a weathered iron medieval hanging lantern in Blender, inspect color and clay turntables, and export an optimized GLB"*
   - *"Inspect and clean up ./model.glb: fix scale, normals, UVs, and poly count, then preview it in Kiln Studio"*
   - *"Create a 90 mm watertight FDM-printable lighthouse STL with printability verification and visual checks"*

### Requirements
- **Blender 4.4+** (tested with 5.0–5.2; required for layered animation actions)
- **Python 3.10+** (standard library only for `scripts/`, `tools/`, and `studio/`)
- **Optional:** Antigravity's `blender` MCP server for live viewport mode; `@gltf-transform/cli` (`npm i -g @gltf-transform/cli`) for WebP + Draco optimization; `gltfpack` for LODs; `PrusaSlicer` for FDM printability verification.

### Running Tests
```bash
python -m unittest discover -s tests -v
```

### Upstream Attribution & License
Based on **[elithril/blender-kiln](https://github.com/elithril/blender-kiln)** by **Nicolas Dolphens**, licensed under the **MIT License** (see [LICENSE](LICENSE) and [NOTICE](NOTICE)).

---

## Русский

### Что означает «Neo»
**Neo** означает **полную нативную поддержку Antigravity** — это не просто копия скилла для Claude Code, а переработанный нативный плагин Antigravity, использующий встроенные MCP-инструменты Blender, мультимодальный визуальный осмотр через `read_file`, отдельного субагента-критика, встроенный субагент `browser` для превью Kiln Studio и кроссплатформенную диагностику окружения для Windows, macOS и Linux.

### Чем Neo blender-kiln лучше версии для Claude Code
- **Двойной режим работы (Live MCP + Headless CLI):** Поддерживает как **живой MCP-сервер `blender` в Antigravity** (`get_addon_status`, `get_scene_info`, `execute_blender_code`, `look`, `search_assets`, `import_asset`) для интерактивной работы во вьюпорте, так и **автономный headless Blender CLI** (`blender --background --factory-startup --python-exit-code 1 --python ...`) для пакетной генерации, круговых рендеров, проверки 3D-печати и экспорта в GLB/FBX/USDZ/STL.
- **Мультимодальная визуальная проверка (`read_file`):** Агент напрямую просматривает отрендеренные цветные и глиняные (clay) листы облёта (`tools/review_sheet.py`, `tools/review_renders.py`) через `read_file`, выявляя дефекты силуэта, смещение деталей, заломы сетки, вывернутые нормали и проблемы PBR-материалов.
- **Независимый субагент-критик (`agents/kiln-3d-critic.md`):** Проводит свежие раунды критики, видя только ТЗ, референс и рендеры (без логов сборки), пока два независимых ревьюера подряд не подтвердят отсутствие блокирующих дефектов.
- **Превью Kiln Studio во встроенном браузере (`browser`):** Запускает локальный сервер Kiln Studio (`studio/studio.py` на стандартной библиотеке Python, `127.0.0.1`) и открывает его через встроенный субагент `browser` Antigravity для просмотра моделей, режимов Clay/Normals/UV, сравнений «до/после» и заметок.
- **Кроссплатформенный preflight (`scripts/kiln_preflight.py`):** Автоматически находит Blender на Windows (`Program Files\Blender Foundation\Blender *`, `%LOCALAPPDATA%`, Steam, Scoop), macOS (`/Applications/Blender.app`) и Linux (`PATH`, Snap), проверяет версию `4.4+`, Python, сокет Blender MCP (`9876`), порт Kiln Studio (`4840`) и опциональные CLI-инструменты (`gltf-transform`, `gltfpack`, `PrusaSlicer`) с поддержкой `--json`.
- **Постоянные правила качества 3D (`rules/AGENTS.md`):** Закрепляют реальный метрический масштаб (`1 BU = 1 м`, перед `-Y`, верх `+Z`, центр координат по центру основания), чистую квад-топологию, безопасное сохранение `.blend` и обязательный визуальный контроль после правок.

### Быстрый старт
1. Разместите `Neo-blender-kiln` в каталоге плагинов Antigravity (`~/.gemini/config/plugins/neo-blender-kiln`) и включите плагин в интерфейсе Customizations.
2. Проверьте окружение командой:
   ```bash
   python scripts/kiln_preflight.py --json
   ```
3. Запускайте задачи прямо в чате Antigravity — от создания ассетов с нуля и по фото до очистки, текстурирования, риггинга, анимации, оптимизации и подготовки к 3D-печати.

### Проверка тестами
```bash
python -m unittest discover -s tests -v
```

### Благодарности и лицензия
Основано на оригинальном проекте **[elithril/blender-kiln](https://github.com/elithril/blender-kiln)** автора **Nicolas Dolphens**, распространяется по лицензии **MIT** (подробности в [LICENSE](LICENSE) и [NOTICE](NOTICE)).
