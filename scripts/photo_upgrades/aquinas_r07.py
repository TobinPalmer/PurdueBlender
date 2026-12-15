"""West nave windows and choir console. Input is the reviewed sanctuary screen."""
import hashlib
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector

base=Path(bpy.data.filepath)
out=Path(sys.argv[-1]).resolve()
assert base!=out
assert hashlib.sha256(base.read_bytes()).hexdigest()=='bf63b2662b8b2874622a445a7ce1cb77cee0071dd29cd7f13200b23a9d233459'
col=bpy.data.collections['Asset_st_thomas_aquinas_5535390']
root=bpy.data.objects['AssetRoot_st_thomas_aquinas_5535390']
centers=(3,10.5,18)
for name,n in [('ST_Ext_DarkBronze_Metal',120),('ST_Ext_Stained_Glass',24)]:
    obj=bpy.data.objects[name]
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    def in_window(p):
        return abs(p.x+17.09)<.09 and any(abs(p.y-c)<1.2 for c in centers) and 4.6<p.z<8.4
    old={v for v in bm.verts if in_window(obj.matrix_world@v.co)}
    assert len(old)==n and all(e.other_vert(v) in old for v in old for e in v.link_edges)
    bmesh.ops.delete(bm,geom=list(old),context='VERTS')
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()

palette=[bpy.data.materials['ST_'+key] for key in ('Dark_Bronze_Metal','Interior_Plaster','Church_Oak','Piano_Black','White_Marble','Liturgical_Brass_Gold')]
# Pale daylight in the procession photograph does not establish the glass
# composition. Reuse the campus glass with a low-saturation translucent finish.
for i,tint in enumerate(((.78,.83,.82,1),(.74,.79,.81,1),(.85,.82,.73,1))):
    m=bpy.data.materials['ST_Clear_Glass'].copy()
    m.name='ST West daylight '+str(i)
    nt=m.node_tree
    nt.nodes.clear()
    outnode=nt.nodes.new('ShaderNodeOutputMaterial')
    trans=nt.nodes.new('ShaderNodeBsdfTranslucent')
    trans.inputs[0].default_value=tint
    surface=nt.nodes.new('ShaderNodeBsdfPrincipled')
    surface.inputs['Base Color'].default_value=tint
    surface.inputs['Roughness'].default_value=.24
    mix=nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=.32
    nt.links.new(trans.outputs[0],mix.inputs[1])
    nt.links.new(surface.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],outnode.inputs[0])
    palette.append(m)


def box(x,y,z,w,d,h,index):
    for v in bmesh.ops.create_cube(bm,size=1)['verts']:
        v.co=(x+w*v.co.x,y+d*v.co.y,z+h*v.co.z)
        for face in v.link_faces:
            face.material_index=index


def install(name,pivot):
    mesh=bpy.data.meshes.new(name)
    for m in palette:
        mesh.materials.append(m)
    for v in bm.verts:
        v.co-=Vector(pivot)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    ob=bpy.data.objects.new(name,mesh)
    col.objects.link(ob)
    ob.parent=root
    ob.location=root.matrix_world.inverted()@Vector(pivot)
    return ob


bm=bmesh.new()
for j,y in enumerate(centers):
    for k in range(4):
        box(-17.09,y+(k-1.5)*.756,6.5,.134,.082,3.7,0)
    for k in range(5):
        box(-17.09,y,4.69+.905*k,.132,2.35,.08,0)
    for row in range(4):
        for column in range(3):
            x,yc,zc=-17.09,y+(column-1)*.756,5.1425+row*.905
            pane=bm.faces.new([bm.verts.new((x,yc+dy,zc+dz)) for dy,dz in
                               ((-.351,-.42),(.351,-.42),(.351,.42),(-.351,.42))])
            pane.material_index=6+(column+row+j)%3
    for side in (-1,1):
        box(-16.977,y+side*1.148,6.5,.196,.054,3.7,1)
    box(-16.937,y,4.631,.29,2.46,.08,1)
# Pale interior liner above the open side aisle. Leave the organ and pier
# locations intact and retain the original masonry on the street side.
edge=-5.48
for y in centers:
    box(-16.864,(edge+y-1.175)/2,6.5,.036,y-1.175-edge,4.68,1)
    edge=y+1.175
    for z in (4.405,8.595):
        box(-16.864,y,z,.036,2.35,.49,1)
box(-16.864,(edge+28.92)/2,6.5,.036,28.92-edge,4.68,1)
install('ST West nave pale glazing and plaster reveals',(-17.09,10.5,6.5))

# Preserve the three original organ cases and add the missing bench supports,
# foot rail and manuals over the existing key bed. Dimensions are inferred.
bm=bmesh.new()
for y in (17.57,18.63):
    box(-13,y,.485,.321,.068,.29,2)
box(-13,18.1,.43,.063,1.062,.065,2)
for row in range(3):
    x=-13.249-.056*row
    z=1.093+.062*row
    if row:
        box(x-.025,18.1,z-.031,.067,1.18,.041,2)
    for k in range(36):
        y=18.1+(k-17.5)*.031
        box(x,y,z,.115,.029,.023,4)
        if k%7 not in (2,6) and k<35:
            box(x-.027,y+.0155,z+.022,.073,.015,.022,3)
for side in (-1,1):
    box(-13.302,18.1+side*.598,1.163,.237,.044,.166,2)
box(-13.39,18.1,1.396,.073,.812,.332,2)
box(-13.356,18.1,1.306,.057,.82,.025,5)
for k in range(22):
    box(-13.237,18.1+(k-10.5)*.042,.365,.381,.034,.05,2)
console=install('ST Choir manuals and bench supports',(-13.3,18.1,1.1))
console['campus_id']='st_thomas_aquinas_5535390/choir/console'
console['campus_action'],console['campus_role']='inspect','equipment'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
