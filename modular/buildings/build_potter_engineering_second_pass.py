"""Potter Engineering (potter_engineering) second-pass builder, Rossen batch, 2026-12-07.

Run (headless, through the throttled wrapper, from the working copy):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building potter_engineering -- \
      <base.blend> --python modular/buildings/build_potter_engineering_second_pass.py -- <out.blend> <report.json>

Base asset: the first pass, SHA-256 db9c22c8cd12012120e3a020dd0d901db4248feed1156f0235ddf4a2ce92dc3f
(recoverable from git history; exact copy in cache/potter_engineering/assets/base_db9c22c8cd12.blend).

Kept from the base: scene Building_potter_engineering, collection Asset_potter_engineering, the AssetRoot empty
(identity) and the 33-object first-pass room-205 lab vignette (re-parented to the root, world transform kept,
raised 3 mm onto the second-pass level-2 slab). Every other first-pass object is REPLACED (not simplified) by the
second-pass geometry built by modular/buildings/second_pass/build_potter_engineering_*.py
(lib, ext_a, ext_b, int_a, int_b, int_c). Evidence labels per object: custom property rossen_sp_evidence.

r02: brief 1.5 below-grade ruling (2026-12-07): no geometry below grade (z 0). The basement and mezzanine M060 are
documented in research/second_pass/buildings/potter_engineering/interior_layout.md, not modelled; lib.clip_below_grade()
is a safety net whose counts are written to the build report (below_grade).

r03: east F1 bays per research answer 7 (room 102 storefronts, blank bays), tower doors/slots on the straight east
walls, west brick triplets, NE/SE canopies abutting the towers, penthouse strip/arm walls, roof equipment, plaza trees
and curb, room 102 open to lobby 1H01, room 141 per the SMART-lab sheet, wall base, finish colours.
"""
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import bpy
from mathutils import Matrix

REVISION = "r04"
BUILDING = "potter_engineering"
SCENE, COLL, ROOT = "Building_potter_engineering", "Asset_potter_engineering", "AssetRoot_potter_engineering"
KEEP_PREFIXES = ("POTR_Historic2016_Lab205_", "POTR_R205_")
VIGNETTE_DZ = 0.003

try:
    _HERE = Path(__file__).resolve().parent
except NameError:  # pragma: no cover
    _HERE = Path(os.getcwd()) / "modular" / "buildings"
sys.path.insert(0, str(_HERE / "second_pass"))

import build_potter_engineering_lib as lib  # noqa: E402
from build_potter_engineering_ext_a import build_facades, build_towers  # noqa: E402
from build_potter_engineering_ext_b import build_ext_b  # noqa: E402
from build_potter_engineering_int_a import build_int_a  # noqa: E402
from build_potter_engineering_int_b import build_int_b  # noqa: E402
from build_potter_engineering_int_c import build_int_c  # noqa: E402


def all_objs(c):
    seen, out = set(), []

    def walk(cc):
        for o in cc.objects:
            if o is not None and o.name not in seen:
                seen.add(o.name)
                out.append(o)
        for ch in cc.children:
            walk(ch)
    walk(c)
    return out


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(argv) < 2:
        raise SystemExit("usage: ... -- <out.blend> <report.json>")
    out_path, report_path = os.path.abspath(argv[0]), os.path.abspath(argv[1])
    t0 = time.time()
    base_path = bpy.data.filepath
    scene = bpy.data.scenes[SCENE]
    coll = bpy.data.collections[COLL]
    root = bpy.data.objects[ROOT]
    if root.matrix_world != Matrix.Identity(4):
        raise SystemExit("AssetRoot is not at identity")

    # 1. remove first-pass objects that the second pass replaces; keep the root and the room-205 vignette
    keep = [o for o in coll.all_objects if o.name.startswith(KEEP_PREFIXES)]
    keep_names = {o.name for o in keep}
    removed = [o.name for o in coll.all_objects if o is not root and o.name not in keep_names]
    for name in removed:
        ob = bpy.data.objects.get(name)
        if ob is not None:
            bpy.data.objects.remove(ob, do_unlink=True)

    def prune(c):
        for ch in list(c.children):
            prune(ch)
            if not ch.all_objects:
                c.children.unlink(ch)
                if ch.users == 0:
                    bpy.data.collections.remove(ch)
    prune(coll)

    # 2. vignette: parent to root, keep world transform, +3 mm onto Z2
    mws = {o.name: o.matrix_world.copy() for o in keep}
    for o in keep:
        o.parent = root
        o.matrix_parent_inverse = Matrix.Identity(4)
        o.matrix_basis = Matrix.Translation((0.0, 0.0, VIGNETTE_DZ)) @ mws[o.name]
        o["rossen_sp_evidence"] = "Est (first-pass room-205 vignette kept)"

    # 3. purge orphans and libraries
    for _ in range(3):
        bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    libs_removed = [l.filepath for l in bpy.data.libraries]
    for l in list(bpy.data.libraries):
        bpy.data.libraries.remove(l)

    # 4. build the second pass
    lib.make_materials()
    build_facades()
    towers = build_towers()
    build_ext_b()
    build_int_a(towers)
    build_int_b()
    build_int_c()
    made = lib.finalize(coll, root)

    # 5. checks
    bpy.context.view_layer.update()
    fallback = lib.MATS["POTR_SP_Concrete"]
    no_mat = []
    for o in all_objs(coll):
        o.hide_render = False
        o.hide_viewport = False
        if o.type == "MESH" and not any(o.data.materials):
            o.data.materials.append(fallback)
            no_mat.append(o.name)
    root["rossen_second_pass_revision"] = REVISION
    root["rossen_second_pass_base_sha256"] = "db9c22c8cd12012120e3a020dd0d901db4248feed1156f0235ddf4a2ce92dc3f"
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    for img in list(bpy.data.images):
        if img.source == "FILE" and not img.packed_file:
            bpy.data.images.remove(img)

    # 6. save
    bpy.context.window_manager  # noqa: B018 (ensure context)
    bpy.ops.wm.save_as_mainfile(filepath=out_path, compress=True)

    # 7. report
    deps = bpy.context.evaluated_depsgraph_get()
    mins, maxs = [1e9] * 3, [-1e9] * 3
    verts = faces = 0
    per_obj = {}
    for o in all_objs(coll):
        if o.type != "MESH":
            continue
        me = o.data
        verts += len(me.vertices)
        faces += len(me.polygons)
        per_obj[o.name] = {"verts": len(me.vertices), "faces": len(me.polygons),
                           "evidence": o.get("rossen_sp_evidence", "")}
        for c in o.bound_box:
            p = o.matrix_world @ __import__("mathutils").Vector(c)
            for i in range(3):
                mins[i], maxs[i] = min(mins[i], p[i]), max(maxs[i], p[i])
    data = Path(out_path).read_bytes()
    rep = {
        "building_id": BUILDING, "revision": REVISION, "base_asset": base_path,
        "out": out_path, "asset_sha256": hashlib.sha256(data).hexdigest(), "file_size_bytes": len(data),
        "scene": scene.name, "collection": coll.name, "root": root.name,
        "kept_vignette_objects": sorted(keep_names), "kept_vignette_count": len(keep_names),
        "removed_first_pass_objects_count": len(removed),
        "removed_first_pass_objects_sample": sorted(removed)[:60],
        "libraries_removed": libs_removed, "objects_given_fallback_material": no_mat,
        "second_pass_objects": len(made), "object_count": len(all_objs(coll)),
        "mesh_vertices": verts, "mesh_faces": faces,
        "coplanar_resolver": dict(lib.RESOLVE_STATS),
        "below_grade": dict(lib.GRADE_STATS),
        "world_bounds": [[round(mins[i], 3), round(maxs[i], 3)] for i in range(3)],
        "materials": sorted(m.name for m in bpy.data.materials),
        "objects": per_obj, "build_seconds": round(time.time() - t0, 1),
    }
    del deps
    Path(report_path).parent.mkdir(parents=True, exist_ok=True)
    Path(report_path).write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print("POTR_BUILD_OK", rep["asset_sha256"], rep["object_count"], rep["mesh_vertices"], rep["world_bounds"],
          rep["file_size_bytes"])


main()
