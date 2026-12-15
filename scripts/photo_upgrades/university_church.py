"""UC 114 fixed seating from the registrar chart and existing cushion centers."""
import hashlib
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == '5f3e581710655c24377d687a6fc815c519ced2896abd44ed746354544d64865a'
root = next(o for o in bpy.data.objects if o.name.startswith('AssetRoot'))
asset = bpy.data.collections['Asset_massing_university_church_84b2a1b']
floor = bpy.data.collections['UC F1 | 114, chancel, narthex']
for obj in list(asset.all_objects):
    if obj != root and not obj.parent:
        world = obj.matrix_world.copy()
        obj.parent = root
        obj.matrix_world = world

original = {obj.name.split(' | ')[-1]: obj for obj in floor.all_objects
            if obj.name.startswith('UC114 | 273 fixed lecture chairs')}
fabric, frame, oak = [original[k] for k in ('seat','base','tablet')]


def chair(hand):
    """Dimensions relative to the original cushion surface, facing local +Y."""
    bm = bmesh.new()

    def box(x,y,z,w,d,h,material,r=.004):
        verts = bmesh.ops.create_cube(bm, size=1)['verts']
        for v in verts:
            v.co = Vector((x+w*v.co.x, y+d*v.co.y, z+h*v.co.z))
        for v in verts:
            for face in v.link_faces:
                face.material_index = material
        if r:
            bm.normal_update()
            edges = {e for v in verts for e in v.link_edges}
            bmesh.ops.bevel(bm,geom=list(edges)+list(verts),offset=r,segments=2,profile=.5,affect='EDGES',material=material)

    box(0,-.005,-.044,.478,.444,.088,0,.032)
    box(0,-.235,.194,.486,.073,.49,0,.03)
    box(0,-.276,.20,.445,.019,.419,2,.009)
    box(0,-.288,.32,.12,.008,.044,1,.003)
    for side in (-1,1):
        box(.162*side,-.095,-.487,.109,.198,.026,1)
        box(.162*side,-.095,-.28,.056,.065,.394,1)
        box(.19*side,-.15,-.095,.064,.225,.044,1)
        box(.19*side,-.235,-.055,.051,.05,.126,1)
        box(.256*side,-.096,.038,.044,.058,.217,1)
        box(.233*side,-.095,-.067,.087,.056,.05,1)
        box(.256*side,-.006,.158,.047,.393,.039,1,.011)
        box(.256*side,-.011,.18,.043,.361,.015,2,.006)
    box(.14*hand,.224,.209,.29,.268,.03,2,.014)
    box(.252*hand,.15,.191,.034,.068,.008,1,.002)
    box(.189*hand,.26,.184,.156,.021,.02,1)
    box(.256*hand,.21,.166,.023,.13,.019,1)
    mesh = bpy.data.meshes.new('UC114 | '+('left' if hand < 0 else 'right')+' writing tablet')
    for source in (fabric,frame,oak):
        mesh.materials.append(source.data.materials[0])
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return mesh


prototypes = {hand:chair(hand) for hand in (-1,1)}
assert len(fabric.data.vertices)==273*16 and len(oak.data.vertices)==273*8
# The input mesh stores B through S before the shortened accessible front row.
rows = 'BCDEFGHIJKLMNOPQRSA'
for i in range(273):
    row = rows[i//15]
    number = i%15+1
    name = f'{row}{number}'
    center = sum((fabric.matrix_world@v.co for v in fabric.data.vertices[i*16:i*16+8]),Vector())/8
    center.z = 1.84
    hand = -1 if number in (5,15) else 1
    tablet = sum((oak.matrix_world@v.co for v in oak.data.vertices[i*8:i*8+8]),Vector())/8
    assert (tablet-center-Vector((hand*.14,.229,.209))).length < .0001
    obj = bpy.data.objects.new('UC 114 | Seat '+name,prototypes[hand])
    floor.objects.link(obj)
    obj.parent = root
    obj.location = center+Vector((0,.005,0))
    obj['campus_id'] = 'uc/114/'+name
    obj['campus_role'],obj['campus_action'] = 'seat','sit'
    obj['tablet_side'] = 'left' if hand<0 else 'right'
for obj in (fabric,frame,oak):
    bpy.data.objects.remove(obj,do_unlink=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
