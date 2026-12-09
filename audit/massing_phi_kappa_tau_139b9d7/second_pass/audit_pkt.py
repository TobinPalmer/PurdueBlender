"""Fresh-open post-save technical audit for Rank 213: Phi Kappa Tau (massing_phi_kappa_tau_139b9d7)."""
import hashlib
import json
import os
import sys
import bpy
from mathutils import Vector

REPO = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
ASSET_ID = "massing_phi_kappa_tau_139b9d7"
BLEND_PATH = os.path.join(REPO, "modular", "buildings", f"{ASSET_ID}.blend")
OUT_BASE = os.path.join(REPO, "audit", ASSET_ID, "second_pass")


def parse_rev():
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        for i, a in enumerate(args):
            if a == "--rev" and i + 1 < len(args):
                return args[i + 1]
    return "r01"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_glazing(scene, col):
    """Raycast slightly inside every exterior glass polygon along its normal to ensure 0 blocked glazing."""
    deps = bpy.context.evaluated_depsgraph_get()
    glass_obj = next((o for o in col.objects if o.name == "PKT_Exterior_Glass"), None)
    if not glass_obj:
        return {"panes": 0, "blocked": 999, "details": ["PKT_Exterior_Glass missing"]}
    mesh = glass_obj.data
    mw = glass_obj.matrix_world
    blocked = []
    # Building center approx (594.0, 93.45) to determine inward direction
    for pi, p in enumerate(mesh.polygons):
        c = mw @ p.center
        n = (mw.to_3x3() @ p.normal).normalized()
        to_in = Vector((594.0 - c.x, 93.45 - c.y, 0.0))
        if abs(n.x) > abs(n.y):
            inward = Vector((1.0 if to_in.x > 0 else -1.0, 0.0, 0.0))
        else:
            inward = Vector((0.0, 1.0 if to_in.y > 0 else -1.0, 0.0))
        origin = c + inward * 0.22
        hit, loc, norm, idx, obj, _ = scene.ray_cast(deps, origin, inward, distance=0.20)
        if hit and obj != glass_obj:
            blocked.append({"poly": pi, "pos": [round(v, 2) for v in c], "hit_obj": obj.name, "dist": round((loc - origin).length, 3)})
    return {"panes": len(mesh.polygons), "blocked": len(blocked), "details": blocked[:12]}


def main():
    rev = parse_rev()
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")

    # Bounds of architectural building (excluding site lawn/parking)
    xs, ys, zs = [], [], []
    shell_objs = [o for o in col.objects if o.type == 'MESH' and "Site" not in o.name]
    for o in shell_objs:
        for corner in o.bound_box:
            w = o.matrix_world @ Vector(corner)
            xs.append(w.x); ys.append(w.y); zs.append(w.z)

    lights = [o for o in bpy.data.objects if o.type == 'LIGHT']
    invis_lights = [o for o in lights if not o.visible_camera]
    real_imgs = [im for im in bpy.data.images if im.source != 'VIEWER']
    packed_imgs = [im for im in real_imgs if im.packed_file is not None]
    unpacked_imgs = [im.name for im in real_imgs if im.packed_file is None]
    cameras = [o.name for o in bpy.data.objects if o.type == 'CAMERA']
    fonts = [f.name for f in bpy.data.fonts]
    libs = [l.filepath for l in bpy.data.libraries]
    strays = [o.name for o in bpy.data.objects if col is None or o.name not in col.objects]
    glazing = check_glazing(scene, col)

    checks = {
        "scene_match": scene.name == f"Building_{ASSET_ID}",
        "collection_match": col is not None,
        "root_at_origin": root is not None and tuple(round(v, 4) for v in root.location) == (0.0, 0.0, 0.0),
        "zero_strays": len(strays) == 0,
        "zero_cameras": len(cameras) == 0,
        "zero_fonts": len(fonts) == 0,
        "zero_libraries": len(libs) == 0,
        "all_images_packed": len(packed_imgs) == 16 and len(unpacked_imgs) == 0,
        "all_lights_invisible": len(lights) >= 12 and len(invis_lights) == len(lights),
        "zero_blocked_glazing": glazing["panes"] >= 40 and glazing["blocked"] == 0,
        "bounds_match_fid820": (583.0 <= min(xs) <= 586.0 and 600.0 <= max(xs) <= 602.5 and 78.0 <= min(ys) <= 79.2 and 107.8 <= max(ys) <= 109.0 and 10.5 <= max(zs) <= 13.5),
    }
    report = {
        "asset_id": ASSET_ID,
        "rev": rev,
        "blend_sha256": sha256_file(BLEND_PATH),
        "blend_bytes": os.path.getsize(BLEND_PATH),
        "objects": len(bpy.data.objects),
        "lights": len(lights),
        "invisible_lights": len(invis_lights),
        "packed_images": len(packed_imgs),
        "unpacked_images": unpacked_imgs,
        "building_bounds": {
            "x": [round(min(xs), 3), round(max(xs), 3)],
            "y": [round(min(ys), 3), round(max(ys), 3)],
            "z": [round(min(zs), 3), round(max(zs), 3)],
        },
        "glazing": glazing,
        "checks": checks,
        "PASS_ALL": all(checks.values()),
    }
    out_dir = os.path.join(OUT_BASE, rev)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "fresh_open_check.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))
    if not report["PASS_ALL"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
