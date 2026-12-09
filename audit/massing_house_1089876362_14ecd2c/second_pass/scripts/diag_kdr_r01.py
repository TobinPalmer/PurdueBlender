import bpy, json, os
from collections import Counter
from mathutils import Vector

BID = "massing_house_1089876362_14ecd2c"
ROOT_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
BLEND = os.path.join(ROOT_DIR, "modular", "buildings", f"{BID}.blend")
with open(os.path.join(ROOT_DIR, "audit", BID, "second_pass", "sources", "kdr_fid801_frame.json")) as f:
    G = json.load(f)
CX, CY, UX, UY, VX, VY = G["cx"], G["cy"], G["ux"], G["uy"], G["vx"], G["vy"]

def w2uv(x, y):
    dx, dy = x - CX, y - CY
    return dx * UX + dy * UY, dx * VX + dy * VY

bpy.ops.wm.open_mainfile(filepath=BLEND)
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    mw = o.matrix_world
    pts = [mw @ v.co for v in o.data.vertices]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    uvs = [w2uv(p.x, p.y) for p in pts]
    us = [p[0] for p in uvs]; vs = [p[1] for p in uvs]
    print(f"{o.name:24s} W:X=[{min(xs):8.3f},{max(xs):8.3f}] Y=[{min(ys):8.3f},{max(ys):8.3f}] Z=[{min(zs):6.3f},{max(zs):6.3f}] | UV:u=[{min(us):6.2f},{max(us):6.2f}] v=[{min(vs):6.2f},{max(vs):6.2f}]")

# Also check which vertices exceed u<-7.5 or u>+7.5
for o in bpy.data.objects:
    if o.type != "MESH": continue
    mw = o.matrix_world
    bad = []
    for v in o.data.vertices:
        p = mw @ v.co
        u, vv = w2uv(p.x, p.y)
        if u < -9.5 or u > 7.8 or vv < -14.8 or vv > 14.2:
            bad.append((round(u,2), round(vv,2), round(p.z,2)))
    if bad:
        print(f"  OUTLIER VERTS in {o.name} ({len(bad)}): {bad[:8]}")
