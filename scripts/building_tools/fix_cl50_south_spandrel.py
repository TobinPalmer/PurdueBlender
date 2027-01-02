"""CL50 south face fix: pull the L2 floor slab back behind the curtain wall and give the spandrel fascia a warm bronze.
Run: blender -b modular/buildings/class_of_1950.blend -P scripts/building_tools/fix_cl50_south_spandrel.py"""
import bpy, numpy as np, mathutils

def world(o):
    return np.array([list(o.matrix_world @ v.co) for v in o.data.vertices]).reshape(-1, 3)

frames = bpy.data.objects['CL50_Exterior_Bronze_Frames']
pts_all = world(frames)
parent = list(range(len(pts_all)))
def find(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i
for e in frames.data.edges:
    parent[find(e.vertices[0])] = find(e.vertices[1])
islands = {}
for i in range(len(pts_all)):
    islands.setdefault(find(i), []).append(i)
fascia = {k for k, v in islands.items() if len(v) == 8 and abs(pts_all[v, 2].min() - 3.65) < .02 and abs(pts_all[v, 2].max() - 4.62) < .02}

# Fit the curved face of the fascia.
pts = np.array([pts_all[i] for k in fascia for i in islands[k]])[:, :2]
A = np.c_[2 * pts, np.ones(len(pts))]
c = np.linalg.lstsq(A, (pts ** 2).sum(1), rcond=None)[0]
centre = c[:2]
r = np.linalg.norm(pts - centre, axis=1)
r_in = r[r < np.sqrt(c[2] + centre @ centre)].mean()

slab = bpy.data.objects['CL50_L2_Plan_Slab']
p = world(slab)
d = np.linalg.norm(p[:, :2] - centre, axis=1)
move = np.where((d > r_in + .05) & (p[:, 1] < -9) & (p[:, 0] >= pts[:, 0].min() - .6) & (p[:, 0] <= pts[:, 0].max() + .6))[0]
inv = slab.matrix_world.inverted()
for k in move:
    xy = centre + (p[k, :2] - centre) * ((r_in + .05) / d[k])
    slab.data.vertices[int(k)].co = inv @ mathutils.Vector((xy[0], xy[1], p[k, 2]))
slab.data.update()

mat = bpy.data.materials.get('CL50_Spandrel_Bronze') or bpy.data.materials.new('CL50_Spandrel_Bronze')
colour = (0.23, 0.16, 0.095, 1.0)
mat.diffuse_color = colour
mat.use_nodes = True
bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
bsdf.inputs['Base Color'].default_value = colour
bsdf.inputs['Metallic'].default_value = 0.5
bsdf.inputs['Roughness'].default_value = 0.45
names = [m.name for m in frames.data.materials]
if mat.name not in names:
    frames.data.materials.append(mat)
    names.append(mat.name)
idx = names.index(mat.name)
n = 0
for poly in frames.data.polygons:
    if find(poly.vertices[0]) in fascia:
        poly.material_index = idx
        n += 1
print('slab verts moved', len(move), 'fascia boxes', len(fascia), 'faces recoloured', n)
bpy.ops.wm.save_mainfile(compress=True)
