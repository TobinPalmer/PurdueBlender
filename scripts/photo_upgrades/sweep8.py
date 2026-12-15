"""Blender -b -P scripts/photo_upgrades/sweep8.py -- OUTPUT_DIR ID ...

Each measured wall frame is in the input library's coordinates. Build a
separate candidate. Do not flatten the scene, alter existing meshes or save
over the source. The origin is the centre of the rear mounting surface.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

specs = json.loads(Path(__file__).with_suffix('.json').read_bytes())
out, *ids = sys.argv[sys.argv.index('--')+1:]
if '--base' in ids:
    ids = ids[:ids.index('--base')]
out = Path(out).resolve()
out.mkdir(exist_ok=True, parents=True)
up = Vector((0, 0, 1))
ink, paper, wood, gold, accent, silver, pale, leaf = range(8)


def box(x, z, w, h, near, depth, slot, angle=0):
    transform = (Matrix.Translation((x, -near-depth/2, z))
                 @ Matrix.Rotation(angle, 4, 'Y') @ Matrix.Diagonal((w, depth, h, 1)))
    vs = bmesh.ops.create_cube(bm, size=1, matrix=transform)['verts']
    for v in vs:
        for face in v.link_faces:
            face.material_index = slot


def disc(x, z, radius, near, slot):
    mat = Matrix.Translation((x, -near-.003, z)) @ Matrix.Rotation(math.pi/2, 4, 'X')
    vs = bmesh.ops.create_cone(bm, segments=32, cap_ends=True, radius1=radius,
                               radius2=radius, depth=.006, matrix=mat)['verts']
    for v in vs:
        for face in v.link_faces:
            face.material_index = slot


def lettering(line, x, z, width, height, near, slot):
    font = bpy.data.curves.new('Typeset', 'FONT')
    font.body, font.align_x, font.align_y = line, 'CENTER', 'CENTER'
    font.resolution_u, font.extrude = 3, .003
    obj = bpy.data.objects.new('Typeset', font)
    bpy.context.scene.collection.objects.link(obj)
    graph = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(graph))
    scale = min(width/max(.001, obj.dimensions.x), height/max(.001, obj.dimensions.y))
    mesh.transform(Matrix.Translation((x, -near-.001, z)) @ Matrix.Rotation(math.pi/2, 4, 'X')
                   @ Matrix.Diagonal((scale, scale, scale, 1)))
    for poly in mesh.polygons:
        poly.material_index = slot
    bm.from_mesh(mesh)
    bpy.data.meshes.remove(mesh)
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.curves.remove(font)


def frame(x, z, w, h, fill, rail=wood):
    box(x, z, w, h, 0, .035, rail)
    box(x, z, w-.04, h-.04, .035, .01, fill)


def furnish(kind, title, sub):
    if kind == 'files':
        frame(0, 0, 1.19, .85, pale, silver)
        box(0, .287, 1.15, .2, .045, .009, accent)
        lettering(title, 0, .29, 1.05, .076, .055, paper)
        for j, label in enumerate(sub.split(' / ')):
            x = (j-1)*.368
            box(x, -.116, .3, .402, .046, .014, silver)
            for k in range(3):
                box(x+.006*k, -.093-.015*k, .25, .374, .06+k*.01, .01, paper)
            box(x+.012, .031, .25, .067, .09, .004, (accent, wood, ink)[j])
            for k in range(4):
                box(x-.019, -.04-.021*k, .17-.012*k, .006, .09, .004, silver)
            box(x, -.293, .31, .022, .045, .101, silver)
            for a in (-1, 1):
                box(x+a*.152, -.19, .012, .2, .045, .101, silver)
            box(x, -.22, .31, .126, .14, .01, accent)
            lettering(label, x, -.22, .26, .036, .151, paper)
    elif kind in ('board', 'rota', 'menu', 'directory'):
        fill = ink if kind in ('directory', 'menu') else paper
        frame(0, 0, 1.42, .94, fill, silver if fill == paper else wood)
        box(0, .338, 1.38, .18, .045, .012, accent)
        lettering(title, 0, .34, 1.21, .084, .058, paper)
        if kind == 'directory':
            for j, line in enumerate(sub.split(' / ')):
                z = .105-.28*j
                box(0, z-.116, 1.21, .008, .045, .008, gold)
                lettering(line, .055, z, .98, .075, .047, paper)
                disc(-.525, z, .046, .045, gold)
        elif kind == 'menu':
            lettering(sub, 0, .12, 1, .078, .047, paper)
            for j, line in enumerate(('Breakfast', 'Lunch', 'Dinner') if rank=='204'
                                     else ('Regular', 'Decaf', 'Cappuccino')):
                z = -.036-.132*j
                lettering(line, 0, z, .75, .054, .047, pale)
                for x in (-.45, .45):
                    box(x, z, .22, .006, .045, .007, gold)
        else:
            lettering(sub, 0, .174, 1.1, .054, .047, ink)
            for j, day in enumerate('MTWTFSS'):
                x = (j-3)*.18
                lettering(day, x, .065, .12, .042, .047, ink)
                box(x-.09, -.14, .005, .47, .045, .003, silver)
                if j%3 != 1:
                    box(x, -.103-.084*(j%3), .127, .085, .048, .004, (gold, accent)[j%2], .04*j)
                    disc(x, -.075-.084*(j%3), .012, .052, ink)
            box(0, -.416, 1.34, .021, .045, .075, silver)
            for j in range(3):
                box(-.46+.17*j, -.394, .141, .022, .07, .021, (ink, accent, gold)[j])
    elif kind in ('rack', 'cabinet', 'mail'):
        frame(0, 0, 1.24, .86, ink, wood)
        for z in (-.39, -.063, .264):
            box(0, z, 1.2, .025, .045, .183, wood)
        for x in (-.592, .592):
            box(x, -.06, .019, .69, .045, .183, wood)
        lettering(title, 0, .345, 1.1, .066, .047, paper)
        if kind == 'cabinet':
            for a in (-1, 1):
                box(a*.296, -.06, .583, .67, .229, .021, silver)
                box(a*.053, -.06, .025, .143, .25, .032, ink)
                for j in range(4):
                    box(a*.3, .17-.026*j, .28, .009, .25, .005, ink)
        elif kind == 'mail':
            for j in range(1, 5):
                box(-.585+j*.234, -.06, .015, .66, .045, .183, wood)
            for j in range(10):
                x, z = (j%5-2)*.234, -.321+.327*(j//5)
                box(x, z, .224, .106, .212, .016, wood)
                box(x, z, .112, .048, .228, .006, gold)
                lettering(str(j+1).zfill(2), x, z, .08, .028, .235, ink)
                if j%3:
                    box(x, z+.037, .18, .129, .156, .021, pale, .093)
        else:
            for j in range(14):
                x, z = (j%7-3)*.156, -.377+.327*(j//7)
                h = .168+.018*(j%3)
                box(x, z+h/2, .107, h, .077, .1, (accent, leaf, pale)[j%3])
                box(x, z+h+.024, .046, .049, .105, .045, silver)
                box(x, z+h+.056, .051, .018, .102, .051, ink)
                box(x, z+.086, .084, .077, .177, .004, paper)
                box(x, z+.1, .06, .012, .181, .002, accent)
    elif kind in ('art', 'exhibit', 'gable'):
        for j in range(3):
            x = (j-1)*.485
            frame(x, 0, .425, .68 if kind!='exhibit' else .78, paper)
            if kind == 'art':
                z = .086-.056*j
                disc(x, z, .146, .045, (accent, gold, leaf)[j])
                if rank == '212':
                    disc(x+.047, z+.026, .119, .052, paper)
                for k in range(5):
                    box(x, -.194+.029*k, .33, .022, .058, .004, (wood, accent, pale, gold, ink)[k], .08*(j-1))
            else:
                box(x, .035, .318, .34, .045, .006, pale)
                for a in (-1, 1):
                    box(x+a*.074, .097+.02*j, .19, .021, .051, .006, accent, a*.57)
                    box(x+a*.115, -.025, .013, .18, .051, .006, wood)
                for k in range(3):
                    box(x+(k-1)*.068, -.05, .039, .081, .052, .007, ink)
                box(x, -.122, .294, .013, .052, .009, wood)
                lettering((title, sub, 'West Lafayette')[j] if kind=='exhibit' else (sub,title,sub)[j],
                          x, -.217, .36, .039, .046, ink)
    elif kind == 'pennant':
        for j in (-1, 0, 1):
            x = j*.441
            box(x, 0, .38, .77, .012, .021, accent if j==0 else ink)
            for z in (-.338, .337):
                box(x, z, .38, .018, .033, .006, gold)
            for a in (-1, 1):
                box(x+a*.134, .407, .046, .077, 0, .033, wood)
            if j:
                for k in range(3):
                    for a in (-1, 1):
                        box(x+a*.066, .127-.13*k, .158, .035, .034, .006, gold, -a*.49)
            else:
                for n,line in enumerate(title.split()):
                    lettering(line, x, .16-n*.112, .337, .075, .034, paper)
                lettering(sub, x, -.229, .314, .047, .034, gold)
        box(0, .444, 1.39, .032, .033, .031, gold)
    else:
        frame(0, 0, 1.46, .89, ink)
        lettering(title, 0, .313, 1.24, .076, .046, gold)
        if kind == 'music':
            for j in range(5):
                box(0, -.15+.06*j, 1.22, .007, .045, .004, pale)
            for j, h in enumerate([0,2,4,3,1,2,0,-1]):
                x, z = -.49+.137*j, -.11+h*.03
                disc(x, z, .031, .049, gold)
                box(x+.027, z+.084, .008, .17, .05, .005, gold)
        elif kind == 'oars':
            for a in (-1, 1):
                box(0, -.054, 1.18, .024, .065+.032*a, .021, wood, a*.357)
                box(a*.514, -.245, .23, .114, .065+.032*a, .021, gold, a*.357)
                box(a*.515, -.245, .044, .117, .086+.032*a, .004, ink, a*.357)
        elif kind == 'wing':
            for j in range(32):
                f = (j+.5)/32
                h = .22*math.sqrt(f)*(1-f)
                box((f-.5)*1.17, .065+h*.45, .037, h+.006, .045, .034, pale)
                box((f-.5)*1.17, -.185, .037, h+.006, .045, .034, gold)
        elif kind == 'grass':
            for j in range(3):
                x = (j-1)*.415
                box(x, -.198, .359, .23, .045, .026, wood)
                for k in range(16):
                    h = .129+.035*j+.036*math.sin(k)
                    box(x+(k-7.5)*.021, -.088+h/2, .017, h, .056, .012, leaf, .13*math.cos(k))
                    box(x+(k-7.5)*.021, -.093-h*.4, .006, h*.8, .071, .004, gold, .12*math.sin(k))


for rank in ids or specs:
    item = specs[rank]
    path = Path(item['asset']).resolve()
    if '--base' in sys.argv:
        path = Path(sys.argv[sys.argv.index('--base')+1]).resolve()/path.name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256']
    bpy.ops.wm.open_mainfile(filepath=str(path), use_scripts=False, load_ui=False)
    col = bpy.data.collections['Asset_'+path.stem]
    normal = Vector(item['normal']).normalized()
    origin = Vector(item['anchor'])
    right = up.cross(normal).normalized()
    basis = Matrix((right, -normal, up)).transposed().to_4x4()
    bm = bmesh.new()
    furnish(item['kind'], item['title'], item['subtitle'])
    name = item['title']+' | '+item['kind']
    mesh = bpy.data.meshes.new(name)
    if rank == "224":
        bmesh.ops.scale(bm, vec=(.65, .86, .76), verts=bm.verts[:])
    bm.to_mesh(mesh)
    bm.free()
    for rgb in ('202830','f6f5ee','815338','d4ac5e',item['accent'],'aab5b6','e1d8c7','557756'):
        mat = bpy.data.materials.new('Fixture '+rgb)
        mat.diffuse_color = (*(pow(c/255, 2.2) for c in bytes.fromhex(rgb)), 1)
        mat.use_nodes = True
        node = mat.node_tree.nodes.get('Principled BSDF')
        node.inputs['Base Color'].default_value = mat.diffuse_color
        node.inputs['Roughness'].default_value = .53
        mesh.materials.append(mat)
    assert not mesh.validate(), name
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.matrix_world = Matrix.Translation(origin) @ basis
    obj['campus_role'] = 'directory' if item['kind']=='directory' else 'exhibit'
    obj['campus_action'] = 'directory' if item['kind']=='directory' else 'inspect'
    obj['campus_id'] = path.stem+'/wall/'+item['kind']
    obj['campus_label'] = item['title']
    # Existing openings only. Keep all trim outside the glazing and
    # make hardware independent of the inspectable interior mesh.
    def attach(label, center, outward):
        axis = Vector(outward).normalized()
        transform = Matrix((up.cross(axis), -axis, up)).transposed().to_4x4()
        data = bpy.data.meshes.new(label)
        bm.to_mesh(data)
        bm.clear()
        for mat in mesh.materials:
            data.materials.append(mat)
        assert not data.validate()
        detail = bpy.data.objects.new(label, data)
        col.objects.link(detail)
        detail.matrix_world = Matrix.Translation(center) @ transform
        detail['campus_role'] = 'fixture'

    bm = bmesh.new()
    if rank == '811':
        lower = bpy.data.objects['Boathouse | lower bays']
        for j, idx in enumerate((1114,1426,1738,2050,2362)):
            face = lower.data.polygons[idx]
            center = lower.matrix_world @ face.center
            assert abs(center.z-2.06)<.01 and center.y>19
            box(0, -1.866, 4.853, .086, -.008, .056, ink)
            box(0, -1.795, 4.853, .056, -.008, .048, silver)
            attach('North bay %02d | bottom seal and rail' % (j+1), center, (.00578, .99998, 0))
        for x, y in [(6.15, 19.858), (15.79, 19.802)]:
            box(0, .038, .49, .094, -.105, .217, ink)
            box(0, -.014, .424, .019, -.024, .126, gold)
            for a in (-1, 1):
                box(a*.234, -.026, .022, .064, -.104, .213, ink)
            attach('Bay lamp | hood and amber lens', (x, y, 5.395), (.00578, .99998, 0))
        box(0, 0, 3.42, .651, -.008, .049, wood)
        box(0, 0, 3.365, .595, .041, .012, gold)
        lettering('Crew Bay', 0, .012, 2.75, .269, .054, ink)
        attach('Crew bay | name board', (6.15, 19.584, 4.478), (.00578, .99998, 0))
    elif rank == '176':
        glazing = bpy.data.objects['Ext_Glass']
        for idx in range(2, 117, 6):
            face = glazing.data.polygons[idx]
            pts = [glazing.matrix_world @ glazing.data.vertices[j].co for j in face.vertices]
            center = glazing.matrix_world @ face.center
            width = (pts[1]-pts[0]).length
            height = max(p.z for p in pts)-min(p.z for p in pts)
            outward = Vector((-.897634, .440742, 0))
            if (center-Vector((868.1,-264.905,0))).dot(outward) < -.2:
                continue
            box(0, -height/2-.07, width+.204, .062, .042, .182, pale)
            box(0, -height/2-.104, width+.196, .017, .203, .02, wood)
            for side in (-1,1):
                box(side*(width/2-.096), -height/2-.161, .121, .12, .027, .129, pale)
            attach('Littleton | drip sill %03d' % idx, center, outward)
    elif rank == '170':
        for label, center, normal, width in [
            ('West pair', (-138.0335,-1037.6195,2.1), (-.99979,.02048,0), 1.62),
            ('North trio', (-134.347,-1035.898,2.1), (.02048,.99979,0), 2.219)]:
            box(0, -.752, width, .047, -.012, .212, silver)
            box(0, -.788, width, .041, .184, .016, silver)
            box(0, .749, width, .028, -.012, .149, silver)
            for side in (-1,1):
                box(side*(width/2-.01), -.708, .02, .045, -.012, .212, silver)
            attach(label+' | formed flashing and end dams', center, normal)
    bm.free()
    bpy.context.preferences.filepaths.save_version = 0
    dest = out/path.name
    assert dest != path
    bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True)
