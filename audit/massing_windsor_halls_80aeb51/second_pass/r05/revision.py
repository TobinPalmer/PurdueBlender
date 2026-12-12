import bmesh
import bpy
import hashlib
from pathlib import Path
import sys

baseline, output = (
    Path(path).resolve() for path in sys.argv[sys.argv.index("--") + 1 :]
)
if baseline == output:
    raise ValueError("Choose a separate output for r05.")
with baseline.open("rb") as file:
    if (
        hashlib.file_digest(file, "sha256").hexdigest()
        != "d62f137c5170d21b3edeb5441a416f079180104f54052661e5e2f8b5e00e4187"
    ):
        raise ValueError("The baseline must be the frozen r04 library.")
bpy.ops.wm.open_mainfile(filepath=str(baseline))

col = bpy.data.collections["Asset_massing_windsor_halls_80aeb51"]
root = bpy.data.objects["AssetRoot_massing_windsor_halls_80aeb51"]
# Remove old hall interior and furniture only; retain exterior and kitchen/lobby.
for name in [
    "Windsor_Interior_Walls_Floors",
    "Windsor_Interior_Furniture",
    "Windsor_Glazing",
]:
    o = bpy.data.objects[name]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    doomed = []
    for f in bm.faces:
        c = f.calc_center_median()
        if name == "Windsor_Glazing":
            ok = -15.8 < c.x < -6 and 22.1 < c.y < 35.4 and c.z < 3
        else:
            ok = (-15.55 < c.x < 12.2 and 22.03 < c.y < 35.47) or (
                name == "Windsor_Interior_Walls_Floors"
                and 12.2 <= c.x < 18.95
                and 22.03 < c.y < 35.47
                and c.z > 3.65
            )
        if ok:
            doomed.append(f)
    print("REMOVED", name, len(doomed))
    bmesh.ops.delete(bm, geom=doomed, context="FACES")
    bmesh.ops.delete(
        bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"
    )
    bm.to_mesh(o.data)
    bm.free()
# Use one compact mesh with material indices, parented to existing export root.
verts = []
faces = []
mids = []
mats = []


def mat(name, color, rough=0.65):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    mats.append(m)
    return len(mats) - 1


oak = mat("R05_Dining_Oak", (0.32, 0.16, 0.07))
dark = mat("R05_Dining_DarkGrid", (0.12, 0.055, 0.022))
tile = mat("R05_Dining_ClayTile", (0.57, 0.49, 0.37))
grout = mat("R05_Dining_Grout", (0.33, 0.29, 0.24))
white = mat("R05_Dining_Ceiling", (0.77, 0.75, 0.68))
metal = mat("R05_Dining_Metal", (0.32, 0.34, 0.32), 0.35)
glass = mat("R05_Dining_Glass", (0.53, 0.72, 0.7), 0.2)
stone = mat("R05_Dining_Stone", (0.47, 0.44, 0.38))
black = mat("R05_Dining_Firebox", (0.045, 0.035, 0.028))
glow = mat("R05_Dining_Downlight", (0.95, 0.8, 0.53))


def box(x0, x1, y0, y1, z0, z1, m):
    i = len(verts)
    verts.extend(
        [
            (x0, y0, z0),
            (x1, y0, z0),
            (x1, y1, z0),
            (x0, y1, z0),
            (x0, y0, z1),
            (x1, y0, z1),
            (x1, y1, z1),
            (x0, y1, z1),
        ]
    )
    faces.extend(
        [
            tuple(i + j for j in a)
            for a in [
                (0, 3, 2, 1),
                (4, 5, 6, 7),
                (0, 1, 5, 4),
                (1, 2, 6, 5),
                (2, 3, 7, 6),
                (3, 0, 4, 7),
            ]
        ]
    )
    mids.extend([m] * 6)


# floor continuous tile, with narrow grout joints. Datum retained.
box(-15.48, 12.15, 22.08, 35.42, 0.319, 0.335, tile)
for x in [-15.4 + i * 0.6 for i in range(47)]:
    box(x, x + 0.012, 22.09, 35.41, 0.336, 0.338, grout)
for y in [22.1 + i * 0.6 for i in range(23)]:
    box(-15.47, 12.14, y, y + 0.012, 0.336, 0.338, grout)
# Two ceiling treatments and a stepped oak/light soffit, illustrating a transition rather than a verified plan.
box(-15.45, 12.15, 22.08, 29.65, 3.42, 3.49, white)
for x in [-15.4 + i * 1.2 for i in range(24)]:
    box(x, x + 0.022, 22.1, 29.63, 3.405, 3.419, stone)
for y in [22.1 + i * 1.2 for i in range(7)]:
    box(-15.4, 12.1, y, y + 0.022, 3.405, 3.419, stone)
box(-15.45, 12.15, 29.68, 35.42, 3.20, 3.28, oak)
for x in [-15.4 + i * 1.2 for i in range(24)]:
    box(x, x + 0.065, 29.7, 35.4, 3.14, 3.205, dark)
for y in [29.7 + i * 1.14 for i in range(6)]:
    box(-15.4, 12.1, y, y + 0.065, 3.14, 3.205, dark)
box(-15.45, 12.15, 29.45, 29.72, 3.16, 3.46, white)
# downlight lenses
for x in [-13, -9, -5, -1, 3, 7, 11]:
    for y, z in [(23.3, 3.39), (27.0, 3.39), (30.5, 3.12), (34.0, 3.12)]:
        box(x - 0.10, x + 0.10, y - 0.10, y + 0.10, z, z + 0.015, glow)
# oak dividers between seating and circulation
for x0, x1 in [(-3.8, -0.4), (3, 6.4), (9, 11.7)]:
    box(x0, x1, 29.90, 30.02, 0.34, 1.24, oak)
    box(x0, x1, 29.86, 30.06, 1.24, 1.30, dark)
    for x in [x0 + 0.15, x1 - 0.2]:
        box(x, x + 0.05, 29.85, 30.07, 0.4, 1.22, dark)
# seating tables and simple chairs on window edge
for x in [-11, -7, -3, 1, 5, 9]:
    for y in [31.25, 33.7]:
        box(x - 0.62, x + 0.62, y - 0.38, y + 0.38, 1.08, 1.14, oak)
        for dx in [-0.51, 0.46]:
            for dy in [-0.29, 0.24]:
                box(x + dx, x + dx + 0.05, y + dy, y + dy + 0.05, 0.34, 1.08, dark)
        for cy in [y - 0.70, y + 0.70]:
            box(x - 0.24, x + 0.24, cy - 0.22, cy + 0.22, 0.77, 0.82, oak)
            for dx in [-0.20, 0.16]:
                for dy in [-0.18, 0.14]:
                    box(
                        x + dx, x + dx + 0.04, cy + dy, cy + dy + 0.04, 0.34, 0.77, dark
                    )
            back = cy - 0.21 if cy < y else cy + 0.17
            box(x - 0.24, x + 0.24, back, back + 0.04, 0.82, 1.25, oak)
# generic separate service counters with guarded tops, no asserted station names
for x in [-12.8, -8.0, -3.2]:
    box(x - 1.6, x + 1.6, 23.2, 24.45, 0.34, 1.22, oak)
    box(x - 1.66, x + 1.66, 23.14, 24.51, 1.22, 1.29, metal)
    for p in [x - 1.35, x + 1.31]:
        box(p, p + 0.04, 23.25, 23.29, 1.29, 1.86, metal)
    box(x - 1.34, x + 1.34, 23.25, 23.27, 1.36, 1.83, glass)
    box(x - 1.38, x + 1.38, 23.24, 23.29, 1.83, 1.87, metal)
# Photo d fireplace vignette; wall position is hypothetical.
box(7.0, 11.4, 35.20, 35.38, 0.34, 3.15, oak)
for x in [7.05, 7.85, 8.65, 9.45, 10.25, 11.25]:
    box(x, x + 0.055, 35.13, 35.2, 0.42, 3.1, dark)
box(8.05, 10.45, 35.02, 35.13, 0.34, 2.05, stone)
box(8.45, 10.05, 34.99, 35.02, 0.38, 1.55, black)
box(7.9, 10.6, 34.91, 35.16, 2.05, 2.18, oak)
me = bpy.data.meshes.new("R05_Dining_Photo_InformedMesh")
me.from_pydata(verts, [], faces)
me.update()
ob = bpy.data.objects.new("R05_Dining_Photo_Informed", me)
col.objects.link(ob)
ob.parent = root
for m in mats:
    me.materials.append(m)
for p, idx in zip(me.polygons, mids):
    p.material_index = idx
# Lower interior lights below new ceiling; preserve light types/visibility contract.
for name in ["L_Dining_Hall_C", "L_Dining_Hall_E", "L_Dining_Stations"]:
    l = bpy.data.objects[name]
    l.location.z = 3.02
    l.data.energy = 450
# Save the asset before rendering; cameras are temporary, never part of the exported asset.
bpy.ops.wm.save_as_mainfile(filepath=str(output))
