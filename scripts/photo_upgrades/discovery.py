"""Purdue conference room. Apply to 36db506e in Blender with -- output.blend."""
import bpy, bmesh, math, sys, hashlib
from pathlib import Path
from mathutils import Matrix,Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='36db506e96d4df3b55378d3f676a9c8b806cf4de2c62201d2397278df54702e0'
frame=Matrix.Rotation(math.radians(-1.3916923482822878),4,'Z')
anchor=bpy.data.objects['DRUG_Int_F1_Commons_Conf']
shell=bpy.data.objects['DRUG_Int_Structure_Slabs']
mats=[bpy.data.materials['DRUG_'+s] for s in ('Glass_Clear','Alum_Silver','Bronze_Dark','Screen_Dark',
                                             'Drywall_Warm','Chrome','Accent_Charcoal')]
for name,rgb in [('Satin etch',(.69,.733,.77)),('Graphite AV',(.026,.032,.04))]:
    m=bpy.data.materials.new('DRUG '+name)
    m.diffuse_color=(*rgb,1)
    shader=m.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value=m.diffuse_color
    shader.inputs['Roughness'].default_value=.58
    if name=='Satin etch':
        shader.inputs['Transmission Weight'].default_value=.24
    mats.append(m)


def edit(o):
    bm=bmesh.new()
    bm.from_mesh(o.data)
    to_uv=frame.inverted()@o.matrix_world
    inv=to_uv.inverted()
    seen=set()
    parts=0
    if o==anchor:
        o.data.materials.append(mats[8])
    for v in list(bm.verts):
        if not v.is_valid or v in seen:
            continue
        x,y,z=to_uv@v.co
        if not (-10.34<x<-3.21 and -17.72<y<-10.33 and .16<z<3.15):
            continue
        part={v}
        todo=[v]
        while todo:
            for e in todo.pop().link_edges:
                for w in e.verts:
                    if w not in part:
                        part.add(w)
                        todo.append(w)
        seen.update(part)
        coords=[to_uv@w.co for w in part]
        center=sum(coords,Vector())/len(part)
        u,vv,h=center
        if o==shell:
            if abs(u+10.30)<.002 and abs(h-1.685)<.002:
                bmesh.ops.delete(bm,geom=list(part),context='VERTS')
                parts+=1
            continue
        if abs(u+3.305)<.002 and abs(vv+14)<.002:
            src,dst=(-3.305,-14,0),(-6.71,-17.595,0)
        elif -4.34<u<-3.68 and -12.85<vv<-11.84 and h<1.62:
            src,dst=(-4.02,-12.35,0),(-4.91,-17.04,0)
            for w in part:
                for f in w.link_faces:
                    if o.data.materials[f.material_index].name in ('DRUG_Accent_Charcoal','DRUG_Wood_Walnut'):
                        f.material_index=len(o.data.materials)-1
        else:
            continue
        for w in part:
            w.co=inv@(Vector(dst)+Matrix.Rotation(-math.pi/2,3,'Z')@(to_uv@w.co-Vector(src)))
        parts+=1
    assert parts==(6 if o==shell else 8),parts
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


edit(shell)
edit(anchor)
def box(x,y,z,w,d,h,mat):
    m=Matrix.Translation((x,y,z)) @ Matrix.Diagonal((w,d,h,1))
    for v in bmesh.ops.create_cube(bm,size=1,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


def rod(a,b,r,mat):
    axis=Vector(b)-Vector(a)
    m=Matrix.Translation((Vector(a)+Vector(b))/2) @ axis.to_track_quat('Z','Y').to_matrix().to_4x4()
    for v in bmesh.ops.create_cone(bm,segments=32 if r>.3 else 10,cap_ends=True,radius1=r,radius2=r,
                                   depth=axis.length,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


def put(name,x,y,z,data=None):
    if data is None:
        data=bpy.data.meshes.new(name)
        for mat in mats:
            data.materials.append(mat)
        bm.to_mesh(data)
        bm.free()
        data.update()
    obj=bpy.data.objects.new(name,data)
    anchor.users_collection[0].objects.link(obj)
    obj.parent=anchor.parent
    obj.matrix_world=frame @ Matrix.Translation((x,y,z))
    return obj


# BSA N25 and the interior P14 photo show clear upper and lower lights.
# Replace the solid metal rear faces with glass and a split satin band.
for i in range(6):
    bm=bmesh.new()
    box(0,.595,1.455,.022,1.19,2.91,0)
    for j in range(6):
        box(0,.595,.926+j*.187,.025,1.188,.151,7)
    for y in (.007,1.183):
        box(0,y,1.455,.032,.014,2.91,1)
    for z in (.018,2.892):
        box(0,.595,z,.034,1.174,.036,1)
    if i==5:
        for x in (-.071,.071):
            rod((x,.934,.76),(x,.934,1.34),.013,5)
            for z in (.82,1.28):
                rod((x,.934,z),(0,.934,z),.009,5)
    panel=put(f'DRUG commons glazing {i+1}',-10.30,-17.68+i*1.22,.23)
    if i==5:
        panel['campus_id']='drug/commons/conference/door'
        panel['campus_role'],panel['campus_action']='door','swing'
        panel['campus_axis'],panel['campus_open_deg']='Z',90.
bm=bmesh.new()
# Light surround and display speakers on the wall facing the chair rows.
box(-6.74,-17.705,1.729,4.874,.044,2.948,4)
for x in (-7.906,-5.514):
    box(x,-17.642,2.4,.205,.084,.148,1)
    box(x,-17.594,2.4,.168,.014,.113,6)
for h in (.474,.594,.714,.834):
    box(-4.91,-16.732,h,.674,.025,.09,8)
    for j in range(14):
        box(-5.17+j*.04,-16.715,h,.026,.011,.016,1)
for x in (-5.365,-4.455):
    box(x,-16.72,.75,.031,.032,.914,1)
box(-4.81,-16.852,1.263,.354,.135,.021,8)
for k in range(4):
    for j in range(12):
        box(-4.963+j*.028,-16.898+k*.029,1.278,.023,.023,.008,6)
put('DRUG presentation wall and AV rack',0,0,0)

# Ribbed olive backs, wood tone and rectangular cable ports from P14.
for name,rgb in [('Olive weave',(.129,.102,.033)),('Cherry edge',(.217,.071,.036))]:
    m=bpy.data.materials.new('DRUG conference '+name)
    m.diffuse_color=(*rgb,1)
    shader=m.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value=m.diffuse_color
    shader.inputs['Roughness'].default_value=.68
    mats.append(m)
    anchor.data.materials.append(m)
local=frame.inverted()@anchor.matrix_world
for face in anchor.data.polygons:
    x,y,z=local@face.center
    if not (-9.2<x<-4.52 and -16.23<y<-11.63):
        continue
    material=anchor.data.materials[face.material_index].name
    if material=='DRUG_Chair_OliveGold':
        face.material_index=len(anchor.data.materials)-2
    if material=='DRUG_Wood_Cherry':
        face.material_index=len(anchor.data.materials)-1
bm=bmesh.new()
for y in (-15.85,-14.25,-12.65):
    for j in range(5):
        x=-8.7+.9*j
        for k in range(12):
            box(x,y+.861,.74+k*.031,.366,.003,.005,8)
    for x in (-8.25,-6.45):
        box(x,y-.215,.942,.218,.109,.004,1)
        box(x,y-.215,.945,.18,.076,.002,8)
        box(x,y-.203,.947,.17,.046,.002,1)
put('DRUG seminar upholstery and cable ports',0,0,0)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
