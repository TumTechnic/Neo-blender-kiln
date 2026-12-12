# Neo blender-kiln — Global 3D Production Rules

These rules apply whenever building, editing, cleaning, texturing, rigging, or exporting 3D assets with Blender.

## 1. Real-World Metric Scale & Coordinate Frame
- Always enforce **1 Blender unit = 1 meter** (`1 BU = 1 m`) for game, web, and AR assets (millimeters at export only when targeting 3D printing STL).
- Use Blender's standard orientation: **Front = `-Y`**, **Up = `+Z`**, and place the object **origin at the center of its base on `Z = 0`** so assets stand flush on the ground.
- Always **apply transforms** (Location/Rotation/Scale) before welding vertices, checking dimensions, rigging, or exporting. Never trust unapplied `bound_box`; measure world-space vertex extents (`matrix_world @ v.co`) or `get_scene_info(fields=["size", "ground"])`.

## 2. Clean Quad Topology & Non-Destructive Safety
- Prefer clean, manifold **quad-dominant topology** with sensible edge flow, chamfered/beveled silhouette edges, and zero stray n-gons or non-manifold/degenerate faces.
- Weld doubles only after applying transforms, preserving custom split normals so faceted/hard edges are not re-smoothed; skip welding on watertight print builds.
- Never silently destroy user geometry: always preserve a recovery `.blend` file inside the asset folder, never overwrite a user's open `.blend`, and propose decimation/simplification with before/after views before applying.
- Never set `export_apply=True` on glTF exports (apply Geometry Nodes intentionally before export so modifiers do not bloat arrays/mirrors), and always run a material export audit before exporting glTF/GLB.

## 3. Mandatory Multimodal Visual Inspection After Edits
- Numeric mesh stats never substitute for visual inspection. After every significant geometry, UV, shading, or rigging edit, capture framed views and inspect them directly:
  - **Live `blender` MCP mode:** call `look(mode="angles", target=[name])` (color + solid/clay) and inspect the output.
  - **Headless CLI mode:** render multi-angle color and clay review sheets (`tools/review_sheet.py` or `tools/review_renders.py`) and inspect every PNG with `read_file`.
- Before final export, run an independent visual critique using the `kiln-3d-critic` subagent with only the brief, optional reference image, and rendered sheets (never the build log) so author bias cannot hide defects.
- Check the back, underside, silhouette symmetry, and every part joint—nothing should float or clip unintentionally.
