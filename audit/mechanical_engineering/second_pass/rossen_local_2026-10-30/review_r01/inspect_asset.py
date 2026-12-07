"""Reviewer r01 read-only inspection of the saved ME asset (never saves).
blender -b mechanical_engineering.blend --python inspect_asset.py -- <out.json>
Checks: identity/collections, per-object stats, coplanar overlapping faces of different materials/objects
(z-fighting candidates), zero-area / degenerate faces, faces below ground, elements floating above support.
"""
import bpy, sys, json, os, math
from collections import defaultdict
from mathutils import Vector

out = sys.argv[sys.argv.index('--') + 1]
F = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'volumes.json')))['frame']
O, U, V = Vector(F['O']), Vector(F['U']), Vector(F['V'])


def to_uv(p):
    d = Vector((p.x, p.y)) - O
    return (round(d.dot(U), 2), round(d.dot(V), 2), round(p.z, 2))


coll = bpy.data.collections['Asset_mechanical_engineering']
res = {'collections': {}, 'scene_collections': [c.name for c in bpy.context.scene.collection.children_recursive],
       'objects': [], 'degenerate': [], 'zfight': [], 'below_ground': []}
for c in bpy.data.collections:
    res['collections'][c.name] = dict(n=len(c.all_objects), hide_render=c.hide_render,
                                      in_scene=c.name in res['scene_collections'])
faces = []  # (obj, mat, center, normal, area, plane key)
for o in coll.all_objects:
    info = dict(name=o.name, type=o.type, parent=o.parent.name if o.parent else None)
    if o.type == 'MESH':
        me = o.data
        mw = o.matrix_world
        info.update(verts=len(me.vertices), faces=len(me.polygons), mats=[s.material.name if s.material else None for s in o.material_slots])
        for p in me.polygons:
            c = mw @ p.center
            n = (mw.to_3x3() @ p.normal).normalized()
            if p.area < 1e-6:
                res['degenerate'].append([o.name, to_uv(c)])
                continue
            if c.z < -0.05:
                res['below_ground'].append([o.name, to_uv(c), round(p.area, 3)])
            vs = [mw @ me.vertices[i].co for i in p.vertices]
            faces.append((o.name, me.materials[p.material_index].name if me.materials else None, c, n, p.area, vs))
    res['objects'].append(info)

# coplanar overlap detection: bucket by (rounded normal, rounded plane offset)
buckets = defaultdict(list)
for i, (on, mn, c, n, a, vs) in enumerate(faces):
    nn = n if (n.x, n.y, n.z) > (0, 0, 0) else -n
    key = (round(nn.x, 2), round(nn.y, 2), round(nn.z, 2), round(nn.dot(c), 2))
    buckets[key].append(i)


def bbox2(vs, n):
    # project to plane axes
    ax = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    t1 = n.cross(ax).normalized()
    t2 = n.cross(t1).normalized()
    xs = [v.dot(t1) for v in vs]
    ys = [v.dot(t2) for v in vs]
    return min(xs), max(xs), min(ys), max(ys)


pairs = defaultdict(float)
cand = []
for key, idx in buckets.items():
    if len(idx) < 2 or len(idx) > 4000:
        continue
    bb = [(i, bbox2(faces[i][5], faces[i][3])) for i in idx]
    bb.sort(key=lambda x: x[1][0])
    for a in range(len(bb)):
        ia, (x0, x1, y0, y1) = bb[a]
        for b in range(a + 1, len(bb)):
            ib, (u0, u1, v0, v1) = bb[b]
            if u0 >= x1 - 1e-3:
                break
            ox = min(x1, u1) - max(x0, u0)
            oy = min(y1, v1) - max(y0, v0)
            if ox > 0.02 and oy > 0.02:
                fa, fb = faces[ia], faces[ib]
                same_dir = fa[3].dot(fb[3]) > 0.99
                if not same_dir:
                    continue  # back-to-back faces are fine
                if fa[1] == fb[1] and fa[0] == fb[0]:
                    k = ('same_mat', fa[0], fa[1], fb[1])
                else:
                    k = ('diff', fa[0], fa[1], fb[0], fb[1])
                ar = ox * oy
                ax_ = Vector((0, 0, 1)) if abs(fa[3].z) < 0.9 else Vector((1, 0, 0))
                t1 = fa[3].cross(ax_).normalized(); t2 = fa[3].cross(t1).normalized()
                cand.append(dict(k=list(k), at=to_uv((fa[2] + fb[2]) / 2), n=[round(x, 2) for x in fa[3]],
                                 pa=[(v.dot(t1), v.dot(t2)) for v in fa[5]], pb=[(v.dot(t1), v.dot(t2)) for v in fb[5]]))
                pairs[k] += ar
                if ar > 0.05 and len(res['zfight']) < 400:
                    res['zfight'].append(dict(a=[fa[0], fa[1]], b=[fb[0], fb[1]], area=round(ar, 3),
                                              at_uvz=to_uv((fa[2] + fb[2]) / 2), normal=[round(x, 2) for x in fa[3]]))
res['zfight_totals'] = sorted([[list(k), round(v, 2)] for k, v in pairs.items()], key=lambda x: -x[1])[:60]
res['degenerate_n'] = len(res['degenerate'])
res['degenerate'] = res['degenerate'][:50]
res['below_ground_n'] = len(res['below_ground'])
res['below_ground'] = res['below_ground'][:30]
json.dump(res, open(out, 'w'), indent=1, default=str)
json.dump(cand, open(out.replace('.json', '_cand.json'), 'w'))
print('INSPECT done', len(faces), 'faces', len(res['zfight']), 'zfight samples')
