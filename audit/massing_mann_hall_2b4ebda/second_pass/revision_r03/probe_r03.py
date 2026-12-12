import bpy, json, hashlib
from mathutils import Vector
from pathlib import Path

scene = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
rows = []
for ix in range(13):
    x = -761.35 + ix * 0.13
    for iy in range(101):
        y = -477.60 + iy * 0.001
        hit, p, n, idx, obj, matrix = scene.ray_cast(
            dg, Vector((x, y, 5.75)), Vector((0, 0, -1)), distance=1.4
        )
        rows.append(
            {
                "x": round(x, 4),
                "y": round(y, 4),
                "z": round(p.z, 5) if hit else None,
                "object": obj.name if hit else None,
            }
        )
lines = []
for x in [-761.3, -761.0, -760.7, -760.4, -760.1]:
    for z in [4.62, 5.15, 5.55, 6.05]:
        a = Vector((x, -477.3, z))
        hit, p, n, idx, obj, m = scene.ray_cast(dg, a, Vector((0, -1, 0)), distance=0.5)
        lines.append(
            {
                "x": x,
                "z": z,
                "collision": obj.name if hit else None,
                "distance": round((p - a).length, 4) if hit else None,
            }
        )
asset = Path(bpy.data.filepath)
out = {
    "asset_sha256": hashlib.sha256(asset.read_bytes()).hexdigest(),
    "samples": len(rows),
    "misses": sum(r["z"] is None for r in rows),
    "min_z": min(r["z"] for r in rows if r["z"] is not None),
    "max_z": max(r["z"] for r in rows if r["z"] is not None),
    "vertical": rows,
    "horizontal": lines,
    "test_is_model_geometry": True,
}
Path(__file__).with_name("probe_r03.json").write_text(json.dumps(out, indent=2))
print({k: v for k, v in out.items() if k not in ("vertical", "horizontal")}, lines)
