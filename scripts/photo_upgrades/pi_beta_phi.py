"""Indiana Delta second-floor blue bathroom and accessible vanity interiors."""
import hashlib
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==(
    'deb52e2d5522946084ba6fe46d4b809db6b234fbfc9ac50effc155a61a30cd03'
)
ob=bpy.data.objects['PBP_Interior_Furniture_Fixtures']
col=ob.users_collection[0]
frame=ob.matrix_world @ Matrix.Translation((0,0,4.05))
mats=bpy.data.materials
# The chapter identifies the floor and color. Location within the floor,
# glaze, panel profile and fittings are interpretations.
tile=mats['PBP_Subway_Tile'].copy()
tile.name='PBP_L2_Blue_Glaze'
brick=next(n for n in tile.node_tree.nodes if n.type=='TEX_BRICK')
brick.inputs['Color1'].default_value=(.075,.24,.41,1)
brick.inputs['Color2'].default_value=(.115,.32,.49,1)
brick.inputs['Mortar'].default_value=(.46,.54,.60,1)
paint=mats['PBP_Wainscot_White'].copy()
paint.name='PBP_L2_Blue_Enamel'
next(n for n in paint.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.054,.134,.22,1)
mesh=ob.data
mesh.materials.append(tile)
mesh.materials.append(paint)
bm=bmesh.new()
bm.from_mesh(mesh)
remove=set()
for f in bm.faces:
    x,y,z=f.calc_center_median()
    z-=4.05
    if not (5.12<x<8.76 and 7.22<y<13.30 and .005<z<2.3):
        continue
    mat=mesh.materials[f.material_index].name
    if mat=='PBP_Subway_Tile':
        f.material_index=len(mesh.materials)-2
    if 5.15<x<5.79 and 8.36<y<12.16:
        if mat=='PBP_Wainscot_White' and z>.725:
            f.material_index=len(mesh.materials)-1
        if .121<z<.722 and mat in ('PBP_Trim_White','PBP_Wainscot_White','PBP_Chrome'):
            remove.add(f)
assert len(remove)==78,len(remove)
bmesh.ops.delete(bm,geom=list(remove),context='FACES')
bm.to_mesh(mesh)
bm.clear()
mesh.update()


def part(name):
    data=bpy.data.meshes.new(name)
    bm.to_mesh(data)
    bm.clear()
    for material in (mats['PBP_Trim_White'],paint,mats['PBP_Chrome'],mats['PBP_Porcelain']):
        data.materials.append(material)
    return data


def box(x,y,z,w,d,h,mat):
    m=Matrix.Translation((x,y,z)) @ Matrix.Diagonal((w,d,h,1))
    for v in bmesh.ops.create_cube(bm,size=1,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


def rod(a,b,r,mat):
    axis=Vector(b)-Vector(a)
    m=Matrix.Translation((Vector(a)+Vector(b))/2) @ axis.to_track_quat('Z','Y').to_matrix().to_4x4()
    for v in bmesh.ops.create_cone(bm,segments=10,cap_ends=True,radius1=r,radius2=r,
                                   depth=axis.length,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat



def place(name,data,transform):
    o=bpy.data.objects.new(name,data)
    col.objects.link(o)
    o.parent=ob.parent
    o.matrix_world=frame @ transform
    return o


bay=3.78/3
box(5.44,10.26,.135,.56,3.78,.022,0)
box(5.174,10.26,.434,.024,3.78,.574,0)
for i in range(4):
    box(5.46,8.37+i*bay,.434,.54,.022,.574,0)
for i in range(3):
    y=8.37+(i+.5)*bay
    # Drain and trap below the existing recessed porcelain bowl.
    pipe=[(5.46,y,.741),(5.46,y,.395),(5.43,y,.35),(5.36,y,.35),
          (5.33,y,.395),(5.33,y,.47),(5.185,y,.47)]
    for a,b in zip(pipe,pipe[1:]):
        rod(a,b,.021,3)
    for dy in (-.115,.115):
        rod((5.185,y+dy,.535),(5.264,y+dy,.535),.014,2)
        rod((5.264,y+dy,.535),(5.264,y+dy,.84),.009,2)
        rod((5.26,y+dy,.535),(5.29,y+dy,.535),.022,2)
place('PBP L2 vanity carcass and traps',part('PBP plumbing'),Matrix.Identity(4))
for side,label in [(-1,'south'),(1,'north')]:
    width=.60
    box(-.013,-side*width/2,.278,.014,width,.556,1)
    for y in (.026,width-.026):
        box(-.005,-side*y,.278,.010,.052,.556,1)
    for z in (.026,.53):
        box(-.005,-side*width/2,z,.010,width-.104,.052,1)
    for z in (.36,.485):
        rod((0,-side*.565,z),(.035,-side*.565,z),.007,2)
    rod((.035,-side*.565,.35),(.035,-side*.565,.495),.009,2)
    data=part('PBP rail and stile '+label)
    for i in range(3):
        pivot=(5.765,8.37+(i+.5)*bay+side*.605,.154)
        o=place(f'PBP blue bath vanity {i+1} {label}',data,Matrix.Translation(pivot))
        o['campus_id']=f'pbp/l2/blue-bath/vanity/{i+1}/{label}'
        o['campus_action'],o['campus_role']='swing','door'
        o['campus_axis'],o['campus_open_deg']='Z',90.*side
bm.free()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
