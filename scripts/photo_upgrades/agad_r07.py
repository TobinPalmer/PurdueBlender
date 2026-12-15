"""AGAD 121 advising and dean's conference suite, from the gallery checkpoint."""
import hashlib
import math
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Vector

base = Path(bpy.data.filepath)
out = Path(sys.argv[-1]).resolve()
assert out != base
assert hashlib.sha256(base.read_bytes()).hexdigest() == 'ba8f146740df613d42f7e4e3814e635031e5ebd4746c24d990deb16fd191b9e3'
root = bpy.data.objects['AssetRoot']
col = bpy.data.objects['Advising lounge seats'].users_collection[0]
palette = [bpy.data.materials[name] for name in (
    'AGAD Interior Charcoal blue upholstery','AGAD Interior Aged gold textile',
    'AGAD Interior Bronzed ironwork','Oak','AGAD Interior Acoustic ceiling T-bars',
    'AGAD Interior Chalk ceiling tiles','Brushed brass','Ivory linen','Lounge navy','Walnut')]


def box(x,y,z,w,d,h,idx):
    for v in bmesh.ops.create_cube(bm,size=1)['verts']:
        v.co=(x+w*v.co.x,y+d*v.co.y,z+h*v.co.z)
        for face in v.link_faces:
            face.material_index=idx


def finish(name,radius=0):
    mesh=bpy.data.meshes.new(name)
    for m in palette:
        mesh.materials.append(m)
    if radius:
        bmesh.ops.bevel(bm,geom=list(bm.edges),offset=radius,segments=3,profile=.55,affect='EDGES')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return mesh


def put(mesh,name,at=(0,0,0)):
    ob=bpy.data.objects.new('AGAD '+name,mesh)
    col.objects.link(ob)
    ob.parent=root
    ob.location=at
    return ob


# The old batches split upholstery from legs. Read actual pan centers before
# rebuilding the handed rows in the same locations.
for room,batches,legs,width in (
    ('121',('Advising lounge seats','Advising lounge seats.002'),'Advising lounge seats.001',.57),
    ('dean',('Dean conference chair',),'Dean conference chair.001',.50)):
    serial=0
    for color,batch in enumerate(batches):
        src=bpy.data.objects[batch]
        bm=bmesh.new()
        box(0,0,-.043,width,.46,.086,color)
        box(0,.196,.211,width-.042,.071,.438,color)
        for side in (-1,1):
            x=side*(width/2-.07)
            for y in (-.15,.15):
                box(x,y,-.277,.034,.034,.42,2)
            box(x,0,-.095,.037,.35,.031,2)
            box(x,.217,.025,.029,.03,.242,2)
            box(x,.18,-.081,.031,.109,.035,2)
            if room=='dean':
                box(side*.239,.02,.07,.023,.031,.226,2)
                box(side*.239,0,.19,.04,.333,.036,9)
        mesh=finish(room+' guest seat '+str(color),.009)
        vs=src.data.vertices
        for start in range(0,len(vs),16):
            pan,back=[sum((src.matrix_world@v.co for v in vs[k:k+8]),Vector())/8 for k in (start,start+8)]
            assert abs(pan.z-2.958)<.001 and abs(abs(back.y-pan.y)-.19)<.001
            serial+=1
            obj=put(mesh,f'{room} guest chair {serial:02}',(pan.x,pan.y,2.997))
            obj.rotation_euler.z=math.pi if back.y<pan.y else 0
            obj['campus_id']=f'agricultural_administration_building/{room}/chair-{serial:02}'
            obj['campus_action'],obj['campus_role']='sit','seat'
        bpy.data.objects.remove(src,do_unlink=True)
    assert serial==(16 if room=='121' else 6)
    bpy.data.objects.remove(bpy.data.objects[legs],do_unlink=True)

# Close gaps in the ceiling liners above both suites. Keep the light housings.
bm=bmesh.new()
for x0,x1,y0,y1 in ((-33.3,-20.1,8.1,15.48),(16.49,27.91,7.91,14.65)):
    box((x0+x1)/2,(y0+y1)/2,6.736,x1-x0,y1-y0,.007,5)
    for i in range(1,math.ceil((x1-x0)/1.22)):
        box(x0+i*1.22,(y0+y1)/2,6.728,.018,y1-y0,.01,4)
    for i in range(1,math.ceil((y1-y0)/.61)):
        box((x0+x1)/2,y0+i*.61,6.727,x1-x0,.018,.01,4)
put(finish('Suite ceiling grids'),'Suite ceiling grids')

# Room and office verified by OAP. Lettering and plaque design inferred.
bm=bmesh.new()
box(0,0,0,1.845,.077,.398,2)
box(0,-.042,0,1.796,.012,.361,8)
box(0,-.052,-.033,1.625,.006,.008,6)
sign=put(finish('121 transom marker'),'121 transom marker',(-26.77,7.444,4.92))
sign['campus_id']='agricultural_administration_building/121/sign'
sign['campus_action'],sign['campus_role']='inspect','information'
for body,z,size,index in [('121   |   HAGEMAN CENTER',.072,.112,7),('Student Achievement and Leadership',-.096,.077,7)]:
    data=bpy.data.curves.new(body,'FONT')
    data.body=body
    data.size=size
    data.align_x=data.align_y='CENTER'
    data.materials.append(palette[index])
    temp=bpy.data.objects.new(body,data)
    col.objects.link(temp)
    bpy.context.view_layer.update()
    mesh=bpy.data.meshes.new_from_object(temp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(temp,do_unlink=True)
    bpy.data.curves.remove(data)
    label=put(mesh,body,(-26.77,7.393,4.92+z))
    label.rotation_euler.x=math.pi/2

bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
