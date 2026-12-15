"""Peirce Hall third-floor break room. Run on the reviewed base with -- output.blend."""
import hashlib
import sys
from math import cos, sin, tau
from pathlib import Path

import bpy
from mathutils import Vector

base = Path(bpy.data.filepath)
assert hashlib.sha256(base.read_bytes()).hexdigest() == '4b42296ca725d76a20ca92e1eea9b8575009903acd1f5cd4eff51ee867005d52'
asset = bpy.data.collections['Asset_peirce_hall']
root = bpy.data.objects['AssetRoot_peirce_hall']
floor = next(c for c in bpy.data.collections if c.name.startswith('F3 | '))
for obj in list(asset.all_objects):
    if obj != root and not obj.parent:
        world = obj.matrix_world.copy()
        obj.parent = root
        obj.matrix_world = world

inks = []
for name, rgb in [
    ('Ink', (.009,.005,.009)), ('Curl', (.041,.027,.036)), ('Sheen', (.12,.09,.11)),
    ('Sienna', (.22,.063,.023)), ('Amber', (.48,.20,.052)), ('Pearl', (.96,.90,.86)),
    ('Wine', (.16,.004,.022)), ('Scarlet', (.68,.008,.026)), ('Vermilion', (.98,.07,.035)),
    ('Plum', (.105,.014,.117)), ('Orchid', (.42,.051,.32)), ('Rose', (.91,.23,.52)),
    ('Ochre', (.70,.25,.008)), ('Gold', (.99,.59,.014)), ('Lemon', (1,.83,.14)),
    ('Ivy', (.019,.086,.016)), ('Fern', (.09,.30,.033)), ('Lime', (.36,.56,.056)),
]:
    mat = bpy.data.materials.new('Peirce pigment ' + name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*rgb, 1)
    inks.append(mat)


def panel(side, cx, wall, sign, half):
    vertices, faces, indices = [], [], []
    palette = inks.copy()
    origin = Vector((cx, wall, 9.07))

    def polygon(points, ink):
        start = len(vertices)
        vertices.extend(points)
        faces.append(tuple(range(start, len(vertices))))
        indices.append(ink)

    # Retain the underlying portrait and petals, batching all paint on each wall.
    for obj in list(asset.all_objects):
        if not obj.name.startswith('Lounge painted detail'):
            continue
        pts = [obj.matrix_world @ v.co - origin for v in obj.data.vertices]
        if abs(pts[0].y) > .05:
            continue
        mat = obj.data.materials[0]
        if mat not in palette:
            palette.append(mat)
        for face in obj.data.polygons:
            polygon([pts[i] for i in face.vertices], palette.index(mat))
        bpy.data.objects.remove(obj, do_unlink=True)

    assert len(faces) == 64

    def paint(points, ink, depth):
        # Local u increases towards the viewer's right on either wall.
        polygon([(-sign * max(-half,min(half,u)), sign*depth, max(-1.16,min(1.16,v)))
                 for u,v in points], ink)

    def oval(x,z,w,h,ink,depth):
        paint([(x+w*cos(i*tau/36), z+h*sin(i*tau/36)) for i in range(36)], ink, depth)

    for direction in (-1,1):
        for i in range(8):
            x = half - .16 - .135*i if direction == -1 else half-.06-.095*i
            arc = [(direction*(x+.12*sin(j*.32+i*.64)), 1.16-j*.065) for j in range(34)]
            depth = .032 + .0006*i
            for width, ink, delta in [(.29,0,0),(.055,1,.005),(.009,2,.0053)]:
                paint(arc+[(u+direction*width,v) for u,v in reversed(arc)],ink,depth+delta)

        x = .846*direction
        for r,ink,d in [(.206,0,.033),(.172,3,.0333),(.119,0,.034)]:
            oval(x,.2,r,r,ink,d)
        for j in range(29):
            a = tau*j/29
            paint([(x+cos(t)*r,.2+sin(t)*r) for t,r in
                   [(a,.118),(a+.06,.157),(a+.085,.121)]],4,.0337)
        oval(x-.057,.276,.039,.04,5,.0343)
        oval(x+.072,.149,.016,.015,5,.0344)
        lid = [(x+direction*.64*t,.18+.266*(1-t*t)+.03*t) for t in [i/15 for i in range(-15,16)]]
        paint(lid+[(u,v+.055) for u,v in reversed(lid)],0,.035)
        for j,(u,v) in enumerate(lid[17::2]):
            paint([(u,v),(u+direction*.04,v),(u+direction*(.035+.018*j),v+.125)],0,.0354)

    def petal(x,z,a,length,width,ink,d):
        def point(t,w):
            return x+length*t*cos(a)-width*w*sin(a), z+length*t*sin(a)+width*w*cos(a)
        outline = [(0,0),(.35,-.68),(.79,-.93),(.94,-.58),(1,0),(.89,.72),(.64,1),(.3,.5)]
        paint([point(t,w) for t,w in outline],ink,d)
        paint([point(t,w) for t,w in [(0,0),(.79,-.93),(.94,-.58),(1,0),(.61,-.33)]],ink+1,d+.0001)
        paint([point(t,w) for t,w in [(.32,0),(.88,.47),(.58,.19)]],ink+2,d+.0002)

    for i in range(7):
        petal(half-.17,-1.16+i*.184,1.93+.42*(i%2),.79,.155,15,.038+i*.0004)
    for k,(x,z,r) in enumerate([(-1.66,-1.06,.91),(1.47,-.91,.65),(-.19,-1.02,1.07)]):
        for j in range(9):
            petal(x,z,.11+j*.362,r*(1+.12*sin(4*j)),r*.206,
                  9 if sign>0 else 12,.042+k*.004+j*.00035)
        for j in range(7):
            petal(x,z-.07,.15+j*.47,r*.65,r*.195,
                  9 if sign>0 else 6,.055+k*.003+j*.00035)
    for u in (-1.08,1.12):
        paint([(u,-1.16),(u+.012,-1.16),(u+.012,.97),(u,.97)],1,.065)
    for z in (.97,-.91):
        paint([(-half,z),(half,z),(half,z+.015),(-half,z+.015)],1,.0655)

    mesh = bpy.data.meshes.new('Lounge portrait ' + side)
    mesh.from_pydata(vertices, [], faces)
    for mat in palette:
        mesh.materials.append(mat)
    for face, ink in zip(mesh.polygons, indices):
        face.material_index = ink
    mesh.update()
    obj = bpy.data.objects.new('Peirce | Break lounge | Portrait ' + side, mesh)
    floor.objects.link(obj)
    obj.parent = root
    obj.location = origin
    obj['campus_id'] = 'peirce_hall/lounge/' + side
    obj['campus_role'] = 'artwork'
    obj['campus_action'] = 'inspect'


panel('north', 5.149, 5.71, -1, 2.57)
panel('south', 4.629, 1.288, 1, 3.089)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()), compress=True)
