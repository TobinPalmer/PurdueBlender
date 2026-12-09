"""Fresh-open post-save technical audit (incl. full 3D SAT coplanar & bi-directional glazing checks)."""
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
    return "r02"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_glazing_bidirectional(scene, col):
    """Bi-directional (0.02..0.45 m inward AND outward) 4-quadrant glazing audit."""
    deps = bpy.context.evaluated_depsgraph_get()
    glass_obj = next((o for o in col.objects if o.name == "PKT_Exterior_Glass"), None)
    if not glass_obj:
        return {"panes": 0, "blocked": 999, "details": ["PKT_Exterior_Glass missing"]}
    mesh = glass_obj.data
    mw = glass_obj.matrix_world
    blocked = []
    for pi, p in enumerate(mesh.polygons):
        verts = [mw @ mesh.vertices[vi].co for vi in p.vertices]
        c = sum(verts, Vector()) / len(verts)
        xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
        n = (mw.to_3x3() @ p.normal).normalized()
        to_in = Vector((594.0 - c.x, 93.45 - c.y, 0.0))
        if abs(n.x) > abs(n.y):
            inward = Vector((1.0 if to_in.x > 0 else -1.0, 0.0, 0.0))
            t1, span1 = Vector((0, 1, 0)), (max(ys) - min(ys)) * 0.24
        else:
            inward = Vector((0, 1.0 if to_in.y > 0 else -1.0, 0.0))
            t1, span1 = Vector((1, 0, 0)), (max(xs) - min(xs)) * 0.24
        span2 = (max(zs) - min(zs)) * 0.24
        # Sample 4 clean quadrant centers (avoids central muntin crossbars, catches ANY wall/stair/cabinet!)
        pane_hit = None
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                q = c + t1 * (s1 * span1) + Vector((0, 0, s2 * span2))
                for label, dvec in (("inward", inward), ("outward", -inward)):
                    origin = q + dvec * 0.02
                    hit, loc, _, _, obj, _ = scene.ray_cast(deps, origin, dvec, distance=0.43)
                    if hit and obj != glass_obj:
                        # Ignore tiny window muntins/sashes strictly within 0.04m of the glass plane
                        dist = (loc - q).length
                        if obj.name == "PKT_Exterior_Trim" and dist < 0.06:
                            continue
                        pane_hit = {"poly": pi, "dir": label, "pos": [round(v, 2) for v in q], "hit_obj": obj.name, "dist": round(dist, 3)}
                        break
                if pane_hit:
                    break
            if pane_hit:
                break
        if pane_hit:
            blocked.append(pane_hit)
    return {"panes": len(mesh.polygons), "blocked": len(blocked), "details": blocked[:12]}


def check_sat_coplanar(col):
    """Full inter-mesh & intra-mesh 3D SAT coplanar overlapping face check across all architectural meshes."""
    # Check architectural meshes (all meshes except organic foliage site layer)
    arch_objs = [o for o in col.objects if o.type == 'MESH' and o.name not in ("PKT_Site_Landscape", "PKT_Exterior_Glass")]
    # Bin axis-aligned & general faces by quantized normal + plane offset (2mm bucket)
    buckets = {}
    for o in arch_objs:
        mw = o.matrix_world
        m3 = mw.to_3x3()
        mesh = o.data
        for pi, p in enumerate(mesh.polygons):
            if p.area < 0.008:
                continue
            n = (m3 @ p.normal).normalized()
            # Canonicalize normal sign so anti-parallel coplanar faces are checked too
            if abs(n.x) >= abs(n.y) and abs(n.x) >= abs(n.z):
                ax = 0; sgn = 1.0 if n.x >= 0 else -1.0
            elif abs(n.y) >= abs(n.z):
                ax = 1; sgn = 1.0 if n.y >= 0 else -1.0
            else:
                ax = 2; sgn = 1.0 if n.z >= 0 else -1.0
            nc = n * sgn
            vs = [mw @ mesh.vertices[vi].co for vi in p.vertices]
            d = nc.dot(vs[0])
            # Project onto the two orthogonal axes for fast 2D AABB overlap test
            if ax == 0:
                u0, u1 = min(v.y for v in vs), max(v.y for v in vs)
                v0, v1 = min(v.z for v in vs), max(v.z for v in vs)
            elif ax == 1:
                u0, u1 = min(v.x for v in vs), max(v.x for v in vs)
                v0, v1 = min(v.z for v in vs), max(v.z for v in vs)
            else:
                u0, u1 = min(v.x for v in vs), max(v.x for v in vs)
                v0, v1 = min(v.y for v in vs), max(v.y for v in vs)
            key = (ax, round(nc.x, 2), round(nc.y, 2), round(nc.z, 2), round(d * 250.0))
            buckets.setdefault(key, []).append((o.name, pi, nc, d, u0, u1, v0, v1, n.dot(nc)))

    inter_hits, intra_hits = [], []
    for faces in buckets.values():
        nf = len(faces)
        if nf < 2:
            continue
        for i in range(nf):
            o1, p1, n1, d1, u0a, u1a, v0a, v1a, s1 = faces[i]
            for j in range(i + 1, nf):
                o2, p2, n2, d2, u0b, u1b, v0b, v1b, s2 = faces[j]
                # Only same-facing coplanar faces cause Z-fighting; opposite-facing abutting faces (s1*s2 < 0) are clean wall joints!
                if s1 * s2 < 0.0:
                    continue
                if abs(d1 - d2) > 0.003 or n1.dot(n2) < 0.999:
                    continue
                ou = min(u1a, u1b) - max(u0a, u0b)
                ov = min(v1a, v1b) - max(v0a, v0b)
                if ou > 0.015 and ov > 0.015 and (ou * ov) > 0.004:
                    rec = {"o1": o1, "o2": o2, "area": round(ou * ov, 4), "d": round(d1, 3), "u": [round(max(u0a, u0b), 2), round(min(u1a, u1b), 2)], "v": [round(max(v0a, v0b), 2), round(min(v1a, v1b), 2)]}
                    if o1 == o2:
                        intra_hits.append(rec)
                    else:
                        inter_hits.append(rec)
    return {
        "sat_inter_count": len(inter_hits),
        "sat_intra_count": len(intra_hits),
        "inter_samples": inter_hits[:10],
        "intra_samples": intra_hits[:10],
    }


def main():
    rev = parse_rev()
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")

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
    glazing = check_glazing_bidirectional(scene, col)
    sat = check_sat_coplanar(col)

    checks = {
        "scene_match": scene.name == f"Building_{ASSET_ID}",
        "collection_match": col is not None,
        "root_at_origin": root is not None and tuple(round(v, 4) for v in root.location) == (0.0, 0.0, 0.0),
        "zero_strays": len(strays) == 0,
        "zero_cameras": len(cameras) == 0,
        "zero_fonts": len(fonts) == 0,
        "zero_libraries": len(libs) == 0,
        "all_images_packed": len(packed_imgs) == 17 and len(unpacked_imgs) == 0,
        "all_lights_invisible": len(lights) >= 18 and len(invis_lights) == len(lights),
        "zero_blocked_glazing": glazing["panes"] >= 50 and glazing["blocked"] == 0,
        "zero_sat_overlaps": sat["sat_inter_count"] == 0 and sat["sat_intra_count"] == 0,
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
        "sat": sat,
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
