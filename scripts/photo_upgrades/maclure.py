"""Maclure PC '20 kitchen, based on tour frames 12 through 14. Pass -- output.blend."""
from pathlib import Path
import bpy,bmesh,sys,math,hashlib
from mathutils import Matrix,Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='2c1a3ff561099cd09b151c8d85f5ea7d991a6a86bfdbf9435a9ea06e05bcb917'
anchor=bpy.data.objects['MC_Interior_Furnishings']
floor=.76
mats=[bpy.data.materials['MC_'+n] for n in ('Stainless','Iron_Black','Screen_Black','Cabinet_White',
      'Cabinet_Gray','Porcelain','Oak_Victorian','FireRed','Flower_Yellow','Fabric_Teal','Brass','Charcoal_Matte')]
bm=bmesh.new()
bm.from_mesh(anchor.data)
for v in bm.verts:
    x,y,z=anchor.matrix_world@v.co
    v.tag=(3.78<x<5.06 and 6.59<y<7.96 and .77<z<2.92)
assert sum(v.tag for v in bm.verts)==16
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.tag],context='VERTS')
bm.to_mesh(anchor.data)
bm.free()
bm=bmesh.new()

def put(label,origin,angle=0):
    global bm
    frame=Matrix.Translation(Vector(origin)+Vector((0,0,floor)))
    bm.transform(Matrix.Translation((0,0,floor-frame.translation.z))@Matrix.Translation((-origin[0],-origin[1],0)))
    mesh=bpy.data.meshes.new('Maclure '+label)
    for mat in mats:
        mesh.materials.append(mat)
    bm.to_mesh(mesh)
    bm.free()
    bm=bmesh.new()
    o=bpy.data.objects.new(mesh.name,mesh)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=frame
    mod=o.modifiers.new('Rolled edges','BEVEL')
    mod.width=.003
    mod.segments=2
    if angle:
        o['campus_id']='maclure/kitchen/'+label
        o['campus_role'],o['campus_action']='door','swing'
        o['campus_open_deg'],o['campus_axis']=angle,'Z'

def paint(verts,mat):
    for v in verts:
        for f in v.link_faces:f.material_index=mat

def box(x,y,z,w,d,h,m):
    mat=Matrix.Translation((x,y,z))@Matrix.Diagonal((w,d,h,1))
    paint(bmesh.ops.create_cube(bm,size=1,matrix=mat)['verts'],m)

def rod(a,b,r,m,r2=None):
    v=Vector(b)-Vector(a)
    frame=Matrix.Translation((Vector(a)+Vector(b))/2)@v.to_track_quat('Z','Y').to_matrix().to_4x4()
    paint(bmesh.ops.create_cone(bm,segments=16,cap_ends=True,radius1=r,radius2=r2 or r,depth=v.length,matrix=frame)['verts'],m)

# Stainless two-door unit next to the rear entry. Interior shelf spacing inferred.
box(5.01,7.275,1.085,.08,1.35,2.13,0)
for y in (6.635,7.915):
    box(4.445,y,1.085,1.05,.07,2.13,0)
for z in (.09,2.08):
    box(4.445,7.275,z,1.05,1.21,.14,0)
for z in (.49,.845,1.20,1.555,1.91):
    box(4.492,7.275,z,.95,1.21,.025,3)
    box(4.005,7.275,z,.024,1.21,.036,0)
box(3.875,7.275,1.989,.09,1.346,.312,0)
box(3.875,7.275,.095,.09,1.346,.146,11)
for k in range(27):
    box(3.825,6.687+.045*k,2.025,.012,.016,.139,11)
box(3.822,6.762,1.879,.018,.168,.069,2)
box(3.809,6.71,1.879,.01,.014,.013,7)
put('refrigerator cabinet',(4.45,7.275,.02))
for side,name in ((-1,'south'),(1,'north')):
    y=7.275+.338*side
    box(3.87,y,1,.089,.664,1.65,0)
    box(3.917,y,1,.004,.656,1.632,11)
    for z in (.85,1.57):
        rod((3.826,y-.265*side,z),(3.748,y-.265*side,z),.017,1)
    rod((3.748,y-.265*side,.822),(3.748,y-.265*side,1.598),.02,1)
    put('refrigerator-'+name,(3.825,y+side*.332,.175),-90*side)

# Recessed cabinet panels, bar pulls, and pull-out drawer fronts.
def panel(x,y,z,w,h,material,face):
    box(x,y,z,.016,w,h,material)
    for side in (-1,1):
        box(x+face*.013,y+side*(w/2-.024),z,.01,.048,h,material)
        box(x+face*.013,y,z+side*(h/2-.024),.01,w-.096,.048,material)
    for dz in (-.068,.068):
        rod((x,y+w/2-.074,z+dz),(x+.052*face,y+w/2-.074,z+dz),.007,0)
    rod((x+.052*face,y+w/2-.074,z-.086),(x+.052*face,y+w/2-.074,z+.086),.009,0)
for i in range(3):
    y=3.89+i*.46
    panel(4.541,y,1.92,.45,.827,3,-1)
    panel(3.841,y,.366,.45,.586,4,-1)
    box(3.841,y,.764,.017,.448,.174,4)
    rod((3.801,y-.084,.764),(3.801,y+.084,.764),.009,0)
    for offset in (-.073,.073):
        rod((3.801,y+offset,.764),(3.833,y+offset,.764),.007,0)
for y in (5.625,6.055):
    panel(-4.569,y,.352,.415,.572,4,1)
box(-4.569,5.84,.759,.018,.847,.195,4)
put('coffee and sink cabinetry',(3.85,4.35,.02))

# Two black coffee machines, cups and a fruit bowl on the short return.
for y in (3.89,4.29):
    box(4.292,y,.949,.408,.329,.058,1)
    box(4.425,y,1.152,.142,.329,.348,11)
    box(4.274,y,1.351,.444,.336,.108,1)
    box(4.045,y,1.35,.016,.175,.058,2)
    for i in range(3):
        rod((4.035,y-.051+.051*i,1.35),(4.022,y-.051+.051*i,1.35),.01,0)
    rod((4.16,y,1.297),(4.16,y,1.252),.037,0)
    rod((4.165,y,.978),(4.165,y,1.096),.039,5,.052)
    rod((4.165,y,1.096),(4.165,y,1.097),.044,11)
    for i in range(5):
        box(4.127,y-.095+.0475*i,.979,.065,.009,.002,0)
rod((4.255,4.765,.92),(4.255,4.765,1.015),.086,5,.178)
for i in range(7):
    a=i*math.pi/3
    r=.104 if i<6 else 0
    pos=(4.255+r*math.cos(a),4.765+r*math.sin(a),1.042 if i<6 else 1.113)
    paint(bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.054,matrix=Matrix.Translation(pos))['verts'],7+i%2)
put('coffee station',(4.3,4.32,.92))

# Counter sequence in the tour, from the microwave past the sink.
box(-4.673,7.396,1.086,.012,.377,.222,2)
box(-4.66,7.15,1.163,.019,.093,.035,4)
for i in range(3):
    for j in range(4):
        box(-4.659,7.115+i*.036,1.03+j*.028,.018,.019,.012,0)
rod((-4.915,5.223,.92),(-4.915,5.223,.941),.094,0)
rod((-4.915,5.223,.941),(-4.915,5.223,1.196),.073,5)
rod((-4.915,5.223,1.196),(-4.915,5.223,1.217),.011,0)
box(-4.94,4.915,.995,.256,.207,.15,1)
rod((-4.94,4.915,1.07),(-4.94,4.915,1.317),.064,0,.102)
rod((-4.94,4.915,1.317),(-4.94,4.915,1.345),.105,1)
rod((-4.806,4.915,.997),(-4.785,4.915,.997),.031,0)
rod((-4.94,4.535,.92),(-4.94,4.535,1.204),.15,9)
rod((-4.94,4.535,1.204),(-4.94,4.535,1.24),.155,1)
box(-4.788,4.535,1.096,.025,.077,.144,11)
box(-4.769,4.535,1.096,.026,.024,.145,0)
box(-4.934,4.063,1.033,.257,.421,.226,0)
for offset in (-.055,.055):
    box(-4.934+offset,4.063,1.147,.047,.31,.006,1)
    rod((-4.805,4.063+offset,1.03),(-4.775,4.063+offset,1.03),.026,1)
box(-4.548,6.63,.769,.02,.601,.104,11)
rod((-4.533,6.63,.77),(-4.52,6.63,.77),.036,0)
put('sink appliances',(-4.96,5.16,.92))

# The original red cylinder was suspended in the aisle. Move to the pier
# between the coffee return and the east window, with a wall bracket.
moved=0
for v in anchor.data.vertices:
    x,y,z=anchor.matrix_world@v.co
    if 3.80<x<3.96 and 5.37<y<5.53 and 1.809<z<2.311:
        v.co+=anchor.matrix_world.to_3x3().inverted()@Vector((1.275,0,0))
        moved+=1
assert moved==24,moved
box(5.25,5.45,1.31,.063,.13,.46,0)
box(5.206,5.45,1.04,.152,.128,.02,1)
rod((5.155,5.45,1.55),(5.155,5.45,1.602),.075,7,.023)
rod((5.155,5.45,1.602),(5.155,5.45,1.65),.019,10)
box(5.155,5.49,1.653,.034,.139,.016,1)
rod((5.155,5.38,1.61),(5.155,5.335,1.53),.013,1)
rod((5.155,5.335,1.53),(5.155,5.335,1.2),.013,1)
box(5.079,5.45,1.283,.005,.072,.15,3)
for x,y in ((4.81,5.4),(4.81,6.165)):
    box(x,y,.386,.405,.419,.732,11)
    box(x,y,.776,.425,.443,.048,1)
    box(x-.212,y,.669,.022,.227,.074,0)
    box(x-.229,y,.669,.017,.14,.049,1)
put('east return and bins',(4.81,5.4,.02))
for x in (-3.6,-2.1):
    for side in (-1,1):
        box(x+side*.38,8.15,1.608,.008,.008,1.384,4)
        box(x+side*.38,8.36,2.351,.03,.385,.036,3)
    for i in range(30):
        box(x,8.15,.926+.046*i,1.04,.041,.013,3)
    box(x,8.15,.901,1.052,.044,.029,3)
put('north Venetian blinds',(-2.85,8.15,2.35))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
