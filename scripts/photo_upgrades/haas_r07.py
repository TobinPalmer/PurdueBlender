"""Haas east entrance planting and upper computing lab. Run on the reviewed input."""
import bpy,bmesh,math,sys,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='d97035ef11f5e7ac7a24f2caab11a54a1de52bf8c5c0bc09f221159f80904cb2'
frame=Matrix.Identity(4)
furn=bpy.data.objects['Fitout 2 Monitor Bronze frames']
col=furn.users_collection[0]
mats=[]
for name,color in [('Graphite',(.023,.025,.028)),('Keycaps',(.105,.11,.119)),('Aggregate',(.56,.48,.36)),('Edge',(.72,.65,.51)),('Foliage',(.07,.16,.03)),('Bloom',(.65,.042,.024)),('Cream',(.91,.85,.71)),('Gold',(.89,.47,.05))]:
    m=bpy.data.materials.new('Haas • '+name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(*color,1)
    m.roughness=.69
    mats.append(m)
black=0
bm=bmesh.new()
def box(x,y,z,w,d,h,slot=black,angle=0,bevel=0):
    mat=Matrix.Translation((x,y,z))@Matrix.Rotation(angle,4,'Y')@Matrix.Diagonal((w,d,h,1))
    verts=bmesh.ops.create_cube(bm,size=1,matrix=mat)['verts']
    for v in verts:
        for f in v.link_faces:
            f.material_index=slot
    if bevel:
        bmesh.ops.bevel(bm,geom=list({e for v in verts for e in v.link_edges}),offset=bevel,
                        segments=2,affect='EDGES',material=slot)


def rod(a,b,r,slot=black,n=12):
    a,b=Vector(a),Vector(b)
    mat=Matrix.Translation((a+b)/2)@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4()
    for v in bmesh.ops.create_cone(bm,segments=n,cap_ends=True,radius1=r,radius2=r,
                                   depth=(b-a).length,matrix=mat)['verts']:
        for f in v.link_faces:
            f.material_index=slot


def prototype(name):
    data=bpy.data.meshes.new('Haas '+name)
    bm.to_mesh(data)
    bm.clear()
    for m in mats:
        data.materials.append(m)
    return data


def place(data,tag,x,y,z,angle=0,role='fixture'):
    o=bpy.data.objects.new('Haas • '+tag,data)
    col.objects.link(o)
    o.parent=furn.parent
    o.matrix_world=frame@Matrix.Translation((x,y,z))@Matrix.Rotation(angle,4,'Z')
    o['campus_role']=role
    return o

def disk(z,a,b,h,slot,n=32):
    vs=bmesh.ops.create_cone(bm,segments=n,cap_ends=True,radius1=a,radius2=b,
                              depth=h,matrix=Matrix.Translation((0,0,z)))['verts']
    for v in vs:
        for f in v.link_faces:
            f.material_index=slot

# Three low, tapering pots beneath each flanking arch in the Events photograph.
disk(.047,.39,.41,.094,2)
disk(.302,.41,.53,.416,2)
disk(.526,.535,.535,.032,3)
disk(.543,.485,.485,.012,0)
for i in range(37):
    a=i*2.39996
    r=.08*math.sqrt(i)
    x,y=r*math.cos(a),r*math.sin(a)
    z=.81-.3*r+.033*math.cos(7*a)
    rod((x*.76,y*.76,.54),(x,y,z),.015,4,6)
    for dx,dy,dz,sz,slot in [(0,0,-.069,.087,4),(0,0,0,.055,(5,5,6,7)[i%4])]:
        vs=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=sz,
             matrix=Matrix.Translation((x+dx,y+dy,z+dz)))['verts']
        for v in vs:
            for f in v.link_faces:
                f.material_index=slot
pot=prototype('Aggregate planter')
for side in (-1,1):
    for j in range(3):
        place(pot,f'East planter {side:+d}.{j+1}',14.34,.565+side*(5.08+2.63*j),0,j*.78)

# Reuse each existing paired desk's keyboard centres and monitor positions.
for i in range(15):
    for j in range(5):
        if j==0 and 4<=i<=9:
            continue
        box((i-7)*.026,(j-2)*.026,.034,.023,.022,.008,1)
box(-.013,-.052,.034,.153,.022,.008,1)
box(.314,0,.0005,.165,.174,.007,1)
box(.314,0,.022,.065,.115,.036,0,bevel=.015)
box(.314,.026,.041,.009,.021,.006,1)
box(0,.208,.002,.255,.139,.016,0,bevel=.004)
box(0,.255,.301,.266,.045,.184,0,bevel=.009)
for i in range(11):
    box((i-5)*.019,.278,.32,.009,.003,.086,1)
box(.257,.184,.182,.03,.004,.006,7)
kit=prototype('Lab workstation accessories')
for row in range(3):
    for i,x in enumerate((-7.08,-6.06,-4.43,-3.41,-1.78,-.76)):
        place(kit,f'Upper lab peripherals R{row+1} S{i+1}',x,18.205+row*1.65,8.43)
bm.free()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
