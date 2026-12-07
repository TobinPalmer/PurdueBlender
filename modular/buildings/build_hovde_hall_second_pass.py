"""Hovde Hall second pass builder (Rossen batch, 2026-12-07).

Input: the first-pass asset (cache/hovde_hall/assets/r00_05de95256e9a.blend, SHA-256 05de95256e9a...). Never run it
on a second-pass save: that would relocate the first-pass furniture twice, so a guard refuses.

  python audit/second_pass_rossen_next30/tools/run_blender.py --building hovde_hall -- <r00.blend>
         --python <abs>/modular/buildings/build_hovde_hall_second_pass_rNN.py

Steps:
  1. build_hovde_hall_sp_place: delete the first-pass shell, placeholder rooms and site props; move the first-pass
     furniture (boardroom set, President's set, seal, chandeliers, portraits) into the modelled rooms.
  2. build_hovde_hall_sp_ext_a / _ext_b: HOVD2_* facades, stone trim, windows, portico, pediments, stair, roofs.
  3. build_hovde_hall_sp_int: HOVD2_* floors, walls, doors, stairs, lobby, President's office, Trustees' Room,
     workstations.
  4. validate (no libraries / external images, root at identity, every mesh has a material), save
     modular/buildings/hovde_hall.blend compressed, write audit/hovde_hall/second_pass/<REV>/build_summary.json.
Building frame (u, v, z): see build_hovde_hall_sp_lib and research/second_pass/buildings/hovde_hall/interior_layout.md.
"""
import json
import os
import sys
import time

import bpy
from mathutils import Matrix, Vector

REV = "r02"
WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = os.path.join(WC, "modular", "buildings")
if not os.path.isfile(os.path.join(HERE, "second_pass", "build_hovde_hall_sp_lib.py")):
    HERE = os.path.join(WC, "modular", "buildings")
SP = os.path.join(HERE, "second_pass")
if SP not in sys.path:
    sys.path.insert(0, SP)
for _k in [k for k in sys.modules if k.startswith("build_hovde_hall_sp_")]:
    del sys.modules[_k]

from build_hovde_hall_sp_lib import make_materials, build, to_uv  # noqa: E402
from build_hovde_hall_sp_place import place_first_pass  # noqa: E402
from build_hovde_hall_sp_ext_a import build_facades  # noqa: E402
from build_hovde_hall_sp_ext_b import build_exterior_b  # noqa: E402
from build_hovde_hall_sp_int import build_interior  # noqa: E402

ASSET = os.path.join(HERE, "hovde_hall.blend")
OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "audit", "hovde_hall", "second_pass", REV)
# test builds: blender r00.blend --python <builder> -- --out-asset <cache .blend> --out-dir <cache dir>
_ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for _i, _a in enumerate(_ARGS[:-1]):
    if _a == "--out-asset":
        ASSET = os.path.abspath(_ARGS[_i + 1])
    elif _a == "--out-dir":
        OUT = os.path.abspath(_ARGS[_i + 1])
COLL, ROOT, SCENE = "Asset_hovde_hall", "AssetRoot_hovde_hall", "Building_hovde_hall"


def bounds(obs):
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in obs:
        if o.type == "MESH":
            pts += [o.matrix_world @ Vector(c) for c in o.evaluated_get(dg).bound_box]
    if not pts:
        return None
    uv = [to_uv(p.x, p.y) for p in pts]
    return {"xyz": [[round(min(p[i] for p in pts), 3), round(max(p[i] for p in pts), 3)] for i in range(3)],
            "u": [round(min(a for a, _ in uv), 3), round(max(a for a, _ in uv), 3)],
            "v": [round(min(b for _, b in uv), 3), round(max(b for _, b in uv), 3)]}


def main():
    t0 = time.time()
    coll = bpy.data.collections[COLL]
    root = bpy.data.objects[ROOT]
    if any(o.name.startswith("HOVD2_") for o in bpy.data.objects):
        raise RuntimeError("input already contains HOVD2_* objects: run this builder on the first-pass asset (r00)")
    if not any(o.name.startswith("HOVD_Wall_") for o in coll.all_objects):
        raise RuntimeError("input lacks the first-pass HOVD_Wall_* shell: not the r00 asset")
    log = {"revision": REV, "input": bpy.data.filepath, "blender": bpy.app.version_string,
           "context_scene": bpy.context.scene.name, "scene_present": SCENE in bpy.data.scenes,
           "objects_before": len(coll.all_objects), "timing_s": {}}
    t = time.time()
    log["place"] = place_first_pass(coll)
    log["timing_s"]["place_first_pass"] = round(time.time() - t, 1)
    M = make_materials()
    new = []
    for fn in (build_facades, build_exterior_b, build_interior):
        t = time.time()
        new += [o for o in (fn(M, coll, root, build) or []) if o]
        log["timing_s"][fn.__name__] = round(time.time() - t, 1)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.context.view_layer.update()

    allo = list(coll.all_objects)
    meshes = [o for o in allo if o.type == "MESH"]
    log["libraries"] = [l.filepath for l in bpy.data.libraries]
    log["bad_images"] = [i.name for i in bpy.data.images if i.source in ("FILE", "SEQUENCE", "MOVIE") or i.packed_file]
    log["root_is_identity"] = root.matrix_world == Matrix.Identity(4)
    log["objects_without_material"] = sorted(o.name for o in meshes if not any(o.data.materials))
    log["unparented"] = sorted(o.name for o in allo if o is not root and o.parent is None)
    log["object_count"] = len(allo)
    log["mesh_objects"] = len(meshes)
    log["unique_meshes"] = len(set(o.data.name for o in meshes))
    log["polygons"] = sum(len(o.data.polygons) for o in meshes)
    log["vertices"] = sum(len(o.data.vertices) for o in meshes)
    log["new_objects"] = sorted(set(o.name.rsplit("_", 1)[0] if o.name[-3:].isdigit() else o.name for o in new))
    log["materials"] = len(bpy.data.materials)
    log["lights"] = [(o.name, o.data.type, round(o.data.energy, 1)) for o in allo if o.type == "LIGHT"]
    log["bounds_all"] = bounds(allo)
    log["bounds_hovd2"] = bounds([o for o in allo if o.name.startswith("HOVD2_")])
    log["bounds_first_pass_kept"] = bounds([o for o in allo if o.name.startswith("HOVD_")])
    zmin = log["bounds_all"]["xyz"][2][0]
    log["z_ok"] = zmin >= -0.001
    problems = [k for k in ("libraries", "bad_images", "objects_without_material") if log[k]]
    if not log["root_is_identity"]:
        problems.append("root_is_identity")
    if problems:
        raise RuntimeError("validation failed: %s" % {k: log.get(k) for k in problems})
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=ASSET, compress=True)
    log["saved"] = ASSET
    log["size_mb"] = round(os.path.getsize(ASSET) / 1e6, 2)
    log["timing_s"]["total"] = round(time.time() - t0, 1)
    with open(os.path.join(OUT, "build_summary.json"), "w", encoding="utf-8") as f:
        json.dump(log, f, indent=1)
    short = {k: log[k] for k in ("object_count", "mesh_objects", "unique_meshes", "polygons", "materials", "z_ok",
                                 "size_mb", "unparented", "timing_s")}
    short["deleted"], short["kept"] = log["place"].get("deleted"), log["place"].get("kept")
    short["bounds_all"] = log["bounds_all"]
    print("HOVDE_BUILD_SUMMARY " + json.dumps(short))


main()
