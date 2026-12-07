"""Fast reopen & exact diff-material coplanar overlap self-audit for Brown Lab (r04)."""
import os
import json
import math
from collections import defaultdict, Counter
import bpy
from mathutils import Vector

ASSET_PATH = os.path.abspath("modular/buildings/brown_laboratory_of_chemistry.blend")
EXPECTED_COL = "Asset_brown_laboratory_of_chemistry"

bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
col = bpy.data.collections.get(EXPECTED_COL)
objs = list(col.all_objects) if col else []

faces = []
for o in objs:
    if o.type != "MESH":
        continue
    mw = o.matrix_world
    nm = mw.to_3x3().inverted_safe().transposed()
    mats = [m.name if m else "None" for m in o.data.materials]
    for p in o.data.polygons:
        if p.area < 0.08:
            continue
        verts = [mw @ o.data.vertices[vi].co for vi in p.vertices]
        c = mw @ p.center
        n = (nm @ p.normal).normalized()
        xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
        mname = mats[p.material_index] if p.material_index < len(mats) else "None"
        faces.append((o.name, p.index, mname, c, n, p.area, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))))

grid = defaultdict(list)
for i, f in enumerate(faces):
    bb = f[6]
    x0, x1 = int(math.floor(bb[0] / 3.0)), int(math.floor(bb[1] / 3.0))
    y0, y1 = int(math.floor(bb[2] / 3.0)), int(math.floor(bb[3] / 3.0))
    z0, z1 = int(math.floor(bb[4] / 3.0)), int(math.floor(bb[5] / 3.0))
    if (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1) > 150:
        continue
    for gx in range(x0, x1 + 1):
        for gy in range(y0, y1 + 1):
            for gz in range(z0, z1 + 1):
                grid[(gx, gy, gz)].append(i)

seen = set()
diff_pairs = Counter()
samples = []
diff_total = 0
for idxs in grid.values():
    if len(idxs) < 2 or len(idxs) > 80:
        continue
    for a in range(len(idxs)):
        i = idxs[a]; fi = faces[i]
        for b in range(a + 1, len(idxs)):
            j = idxs[b]
            if (i, j) in seen:
                continue
            seen.add((i, j))
            fj = faces[j]
            if fi[2] == fj[2]:
                continue
            if fi[4].dot(fj[4]) < 0.999:
                continue
            dplane = abs((fj[3] - fi[3]).dot(fi[4]))
            if dplane > 0.002:
                continue
            bi, bj = fi[6], fj[6]
            ox = min(bi[1], bj[1]) - max(bi[0], bj[0])
            oy = min(bi[3], bj[3]) - max(bi[2], bj[2])
            oz = min(bi[5], bj[5]) - max(bi[4], bj[4])
            ov = sorted([ox, oy, oz], reverse=True)
            if ov[0] > 0.05 and ov[1] > 0.05:
                diff_total += 1
                key = tuple(sorted([(fi[0], fi[2]), (fj[0], fj[2])]))
                diff_pairs[f"{key[0][0]}:{key[0][1]} vs {key[1][0]}:{key[1][1]}"] += 1
                if len(samples) < 20:
                    samples.append({
                        "a": f"{fi[0]}:{fi[2]}", "b": f"{fj[0]}:{fj[2]}",
                        "d": round(dplane, 5), "ov": [round(ov[0], 3), round(ov[1], 3)],
                        "ca": [round(v, 3) for v in fi[3]], "n": [round(v, 2) for v in fi[4]]
                    })

print("SELF_AUDIT_DIFF_MAT_TOTAL:", diff_total)
print("TOP_DIFF_PAIRS:", json.dumps(dict(diff_pairs.most_common(15)), indent=2))
print("SAMPLES:", json.dumps(samples[:12], indent=2))
