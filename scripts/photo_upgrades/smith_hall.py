"""Smith 108 seating, indexed by the registrar's diagram S18."""
import hashlib
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == '2b27290e83364512a3ed0ed5d84cba7be3d98fafd9e31c34274aac6a89906661'
fabric,frame,oak=[bpy.data.objects[n] for n in ('Seat upholstery','Metal','Oak')]
floor=fabric.users_collection[0]
# Preserve the lecture risers and every unrelated box in the material batches.
for obj in (fabric,frame,oak):
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    vs=list(bm.verts)
    remove=set()
    for i in range(0,len(vs)-7,8):
        group=vs[i:i+8]
        pts=[obj.matrix_world@v.co for v in group]
        x,y,z=sum(pts,Vector())/8
        if -305<x<-290 and -430<y<-413 and .94<z<3:
            remove.update(group)
    assert len(remove)==205*16
    assert all(e.other_vert(v) in remove for v in remove for e in v.link_edges)
    bmesh.ops.delete(bm,geom=list(remove),context='VERTS')
    bm.to_mesh(obj.data)
    bm.free()

# Reuse the linked tablet-chair profile from the UC lecture hall.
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
    mesh = bpy.data.meshes.new('SMTH108 | '+('left' if hand < 0 else 'right')+' writing tablet')
    for source in (fabric,frame,oak):
        mesh.materials.append(source.data.materials[0])
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return mesh


prototypes = {hand:chair(hand) for hand in (-1,1)}
left=set("A6 B5 C4 D7 D13 F14 G2 G8 H5 H8 I5 K11 L14 M2 M13 N8 N13 O2 O9".split())
assert len(left)==19
for i,row in enumerate('ABCDEFGHIJKLMNO'):
    x=-303.57+i*.91*.787
    z=1.07+.055*i
    # O1–O4 align with N1–N4. O5–O9 align with N8–N12.
    columns=list(range(14)) if i<14 else [0,1,2,3,7,8,9,10,11]
    for n,j in enumerate(columns,1):
        y=-427.8+.88*j+(1 if j>=7 else 0)
        code=row+str(n)
        hand=-1 if code in left else 1
        ob=bpy.data.objects.new('Smith 108 • '+code,prototypes[hand])
        floor.objects.link(ob)
        ob.parent=fabric.parent
        ob.location=(x,y,z+.5)
        ob.rotation_euler.z=math.pi/2
        ob['campus_id']='smth/108/'+code
        ob['campus_role'],ob['campus_action']='seat','sit'
        ob['tablet_side']='left' if hand<0 else 'right'
        ob['row'],ob['seat_number']=row,n

# S21 shows a clipped gable, not the previous horizontal southern eave.
from mathutils import Matrix
roof=bpy.data.objects['Creamery dark roof']
assert len(roof.data.vertices)==12
# Retain the rear neck and original ridge elevation. Recut the front plane
# with two break points above the brick pilasters flanking the loft.
newroof=bpy.data.meshes.new('Smith • clipped creamery roof')
points=[(-279.5,-451.5,6),(-255.9,-451.5,6),(-255.9,-438.2,6),(-279.5,-438.2,6),
        (-271,-444.8,7.8),(-264,-444.8,7.8),(-272.8,-451.5,7.28),(-262.3,-451.5,7.28),
        (-272.8,-432.5,6),(-262.3,-432.5,6),(-267.55,-441.7,8.3),
        (-272.8,-438.2,6),(-262.3,-438.2,6)]
newroof.from_pydata(points,[],[(0,6,4),(6,7,5,4),(7,1,5),(1,2,5),(3,0,4),
                               (2,12,5),(12,10,5),(5,10,4),(4,10,11),(4,11,3),
                               (11,10,8),(10,9,8),(10,12,9),
                               (0,3,11,8,9,12,2,1),(0,1,7,6)])
newroof.materials.append(roof.data.materials[0])
newroof.transform(roof.matrix_world.inverted())
roof.data=newroof
bm=bmesh.new()
olive=frame.data.materials[0].copy()
olive.name='Smith • olive stair enamel'
shader=olive.node_tree.nodes.get('Principled BSDF')
shader.inputs['Base Color'].default_value=(.194,.213,.126,1)
olive.diffuse_color=(.194,.213,.126,1)
for name in ['Fire stair handrail','Fire stair handrail.001']:
    bpy.data.objects[name].data.materials[0]=olive
steel=bpy.data.objects['Metal']
steel.data.materials.append(olive)
for f in steel.data.polygons:
    p=steel.matrix_world@f.center
    if -277.3<p.x<-266 and -452.91<p.y<-451.54 and p.z<4.8:
        f.material_index=len(steel.data.materials)-1


def beam(a,b,w,d,mat=0):
    axis=Vector(b)-Vector(a)
    m=Matrix.Translation((Vector(a)+Vector(b))/2) @ axis.to_track_quat('Z','Y').to_matrix().to_4x4()
    m=m @ Matrix.Diagonal((w,d,axis.length,1))
    for v in bmesh.ops.create_cube(bm,size=1,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


for y in [-452.72,-451.59]:
    beam((-276.97,y,.074),(-268.64,y,3.56),.113,.219)
    beam((-276.9,y,.984),(-268.36,y,4.56),.039,.036)
    for k in range(49):
        x=-276.9+k*.172
        z=.17+k*.072
        beam((x,y,z),(x,y,z+.832),.018,.018)
for k in range(15):
    x=-268.44+.133*k
    beam((x,-452.759,3.63),(x,-452.759,4.636),.024,.024)
for x in [-268.42,-266.58]:
    beam((x,-452.61,.01),(x,-452.61,3.52),.101,.101)
for x in [-271.05,-264.02]:
    beam((x,-451.24,5.57),(x,-451.24,5.95),.515,.246,1)
    beam((x,-451.39,5.65),(x,-451.39,5.86),.366,.087,2)
for x,z,X,Z in [(-279.5,6,-272.8,7.28),(-272.8,7.28,-262.3,7.28),(-262.3,7.28,-255.9,6)]:
    beam((x,-451.568,z),(X,-451.568,Z),.151,.148,1)
    for j in range(1,round((X-x)/.47)):
        t=j*.47/(X-x)
        u=x+t*(X-x)
        h=z+t*(Z-z)-.092
        beam((u,-451.47,h),(u,-451.154,h),.077,.107,1)
# Carry the wall brick into the clipped end, behind the projecting rake.
newroof.materials.append(bpy.data.objects['Red brown brick'].data.materials[0])
newroof.polygons[-1].material_index=1
for x in [-268.65,-266.35]:
    beam((x,-451.28,6),(x,-451.28,7.23),.65,.56,3)
# S21 lower glazed leaf, transom framing, push bar and pull.
for x in [-268.296,-267.5,-266.704]:
    beam((x,-451.331,.015),(x,-451.331,2.813),.07,.071,1)
for z in [.075,1.015,2.313,2.776]:
    beam((-268.321,-451.339,z),(-266.679,-451.339,z),.105,.093,1)
for x in [-267.585,-267.415]:
    beam((x,-451.421,.974),(x,-451.421,1.442),.023,.022,0)
    for z in [1.002,1.405]:
        beam((x,-451.424,z),(x,-451.341,z),.022,.022,0)
for x in [-267.91,-267.09]:
    beam((x,-451.312,.106),(x,-451.312,.965),.719,.021,4)
detail=bpy.data.meshes.new('Smith • creamery steel and eaves')
for mat in [olive,bpy.data.objects['Bronze frames'].data.materials[0],bpy.data.materials['Opal glass'],newroof.materials[1],bpy.data.objects['Reflective blue grey glass'].data.materials[0]]:
    detail.materials.append(mat)
bm.to_mesh(detail)
bm.free()
ob=bpy.data.objects.new('Smith • creamery stair and eaves',detail)
floor.objects.link(ob)
ob.parent=fabric.parent
# S23 Student Success Studio. Clear only the old generic tables and chairs.
for name in ['Oak','Metal','Seat upholstery','L2 Chair leg Bronze frames']:
    ob=bpy.data.objects[name]
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    vs=list(bm.verts)
    remove=set()
    for i in range(0,len(vs)-7,8):
        group=vs[i:i+8]
        x,y,z=sum((ob.matrix_world@v.co for v in group),Vector())/8
        if -241.9<x<-234 and -418.9<y<-410.52 and .95<z<2.13:
            remove.update(group)
    assert all(e.other_vert(v) in remove for v in remove for e in v.link_edges)
    bmesh.ops.delete(bm,geom=list(remove),context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()

colors=[('Celadon',(.173,.33,.307)),('Paprika',(.53,.085,.047)),('Butter',(.84,.584,.165)),
        ('Sky',(.218,.5,.58)),('Ivory',(.83,.784,.672)),('Ink',(.021,.028,.036)),
        ('Tangerine',(.65,.202,.046)),('Maple',(.52,.339,.19))]
palette=[]
for name,rgb in colors:
    m=bpy.data.materials.new('Studio • '+name)
    m.diffuse_color=(*rgb,1)
    m.use_nodes=True
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*rgb,1)
    palette.append(m)


def shape(bm,pos,dims,mat,rounding=0,angle=0,oval=False):
    orient=Matrix.Translation(pos)@Matrix.Rotation(angle,4,'Y')
    if oval:
        verts=bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=6,radius=.5,
                   matrix=orient@Matrix.Diagonal((*dims,1)))['verts']
    else:
        verts=bmesh.ops.create_cube(bm,size=1,matrix=orient@Matrix.Diagonal((*dims,1)))['verts']
    for v in verts:
        for f in v.link_faces:
            f.material_index=mat
    if rounding:
        bm.normal_update()
        edges={e for v in verts for e in v.link_edges}
        bmesh.ops.bevel(bm,geom=list(edges)+list(verts),offset=rounding,segments=3,
                        profile=.5,affect='EDGES',material=mat)


def studio_mesh(bm,name):
    data=bpy.data.meshes.new('SMTH studio • '+name)
    for mat in palette:
        data.materials.append(mat)
    bm.to_mesh(data)
    bm.free()
    return data


def studio_obj(name,data,pos,yaw=0):
    ob=bpy.data.objects.new('SMTH studio • '+name,data)
    floor.objects.link(ob)
    ob.parent=fabric.parent
    ob.location=pos
    ob.rotation_euler.z=yaw
    return ob


for color,x in [(0,-235.48),(1,-241.14)]:
    bm=bmesh.new()
    shape(bm,(0,0,-.213),(.68,.68,.307),color,.063)
    shape(bm,(0,.016,-.073),(.644,.632,.146),color,.061)
    shape(bm,(0,-.327,.158),(.782,.172,.625),color,.079)
    for sign in [-1,1]:
        shape(bm,(.351*sign,.006,-.049),(.14,.693,.457),color,.064)
        for end in [-1,1]:
            shape(bm,(.252*sign,.245*end,-.39),(.055,.055,.115),5)
    chair_data=studio_mesh(bm,'lounge '+str(color))
    for j in range(2):
        key=f'{color+1}-{j+1}'
        y=-416.57+1.01*j
        ob=studio_obj('Lounge '+key,chair_data,(x,y,1.3975),math.pi/2 if color==0 else -math.pi/2)
        ob['campus_id']='smth/studio/lounge/'+key
        ob['campus_role'],ob['campus_action']='seat','sit'

bm=bmesh.new()
for z,r,h,mat in [(1.685,.796,.047,7),(1.326,.054,.68,5),(.986,.343,.072,5)]:
    vs=bmesh.ops.create_cone(bm,cap_ends=True,segments=48,radius1=r,radius2=r,depth=h,
                             matrix=Matrix.Translation((0,0,z)))['verts']
    for v in vs:
        for f in v.link_faces:
            f.material_index=mat
shape(bm,(0,0,1.71),(.008,1.59,.003),5)
studio_obj('Split seminar table',studio_mesh(bm,'round table'),(-238.85,-416,0))
bm=bmesh.new()
shape(bm,(0,0,-.026),(.426,.432,.052),6,.021)
shape(bm,(0,-.221,.197),(.424,.042,.312),6,.02)
for dx in [-.173,.173]:
    for dy in [-.17,.17]:
        shape(bm,(dx,dy,-.242),(.024,.024,.396),5)
    shape(bm,(dx,-.212,.072),(.023,.02,.226),5)
data=studio_mesh(bm,'orange task chair')
for i in range(4):
    a=math.pi*(.25+.5*i)
    ob=studio_obj(f'Table seat {i+1}',data,(-238.85+1.057*math.sin(a),-416-1.057*math.cos(a),1.39),a)
    ob['campus_id']=f'smth/studio/table/{i+1}'
    ob['campus_role'],ob['campus_action']='seat','sit'

# Freestanding sink base and an original raised insect pattern on the south wall.
bm=bmesh.new()
shape(bm,(0,0,1.402),(3.75,.575,.874),3,.015)
shape(bm,(0,0,1.858),(3.79,.632,.053),5)
for i in range(6):
    x=-1.553+.622*i
    shape(bm,(x,.299,1.404),(.604,.021,.806),3)
    for z in [1.55,1.74]:
        shape(bm,(x,.315,z),(.583,.015,.162),3)
        shape(bm,(x,.329,z),(.142,.023,.017),5)
shape(bm,(.97,.029,1.889),(.663,.406,.012),0)
shape(bm,(.97,-.206,2.016),(.035,.036,.284),5)
shape(bm,(.97,-.12,2.145),(.034,.201,.034),5)
shape(bm,(0,-.328,2.93),(3.77,.026,2.05),4)
for i in range(7):
    for j in range(3):
        x,z=-1.566+i*.51+.036*(j%2),2.271+.603*j+.052*math.sin(4*i+j)
        a=.71*math.sin(2*i+j)
        for d in [-1,1]:
            u=x+d*.103*math.cos(a)
            v=z-d*.103*math.sin(a)
            shape(bm,(u,-.303,v),(.152,.022,.276),[0,2,3,5,6][(i+2*j)%5],angle=a+d*.42,oval=True)
            shape(bm,(u,-.299,v-.106),(.105,.023,.139),[5,3,6][j],angle=a-d*.23,oval=True)
        shape(bm,(x,-.289,z),(.054,.021,.323),5,angle=a,oval=True)
        shape(bm,(x+.148*math.sin(a),-.287,z+.148*math.cos(a)),(.077,.025,.077),5,oval=True)
studio_obj('Entomology mural and blue casework',studio_mesh(bm,'insect wall'),(-236.236,-418.559,0))
light=bpy.data.lights.new('SMTH studio • overhead','AREA')
light.energy,light.shape,light.size=205,'DISK',3.45
studio_obj('Suspended bank',light,(-238.5,-415.38,4.05))
# Follow the surveyed reveals. The yellow finish stops at each window jamb.
bm=bmesh.new()
for y in [-417.5,-414.5,-411.5]:
    shape(bm,(0,y,2.923),(.031,1.333,3.934),2)
for y in [-416,-413]:
    shape(bm,(0,y,4.526),(.031,1.669,.728),2)
    shape(bm,(0,y,1.269),(.031,1.666,.619),2)
    for d in [-.824,.824]:
        shape(bm,(-.021,y+d,2.935),(.086,.045,2.426),4)
    for j in range(17):
        shape(bm,(-.053,y,3.083-.073*j),(.042,1.566,.017),7)
studio_obj('Window reveals and blinds',studio_mesh(bm,'yellow window wall'),(-233.942,0,0))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
