"""Kozuch lifting floor and recovery room. Local dimensions from kfpc_core."""
import bpy,bmesh,sys,math,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='edfcbe3bf60fe8709b4d8f1c4dcc1633a3daac32d8e1357f1f00ddf20df69f84'
frame=Matrix.Translation((5.572502,0,0))@Matrix.Rotation(.046834,4,'Z')
furn=bpy.data.objects['KFPC_Int_WeightRoom']
col=furn.users_collection[0]
mats=[bpy.data.materials['KFPC_'+m] for m in ('Steel_MatteBlack','Chrome','Leather_Black','Floor_WarmOak',
    'Purdue_OldGold','SAF_BrushedStainless','LED_White','Floor_HydroSlate','LED_WarmGold')]
black,chrome,pad,oak,gold,steel,white,slate,warm=range(9)
bm=bmesh.new()
bm.from_mesh(furn.data)
t=frame.inverted()@furn.matrix_world
remove=[v for v in bm.verts if 36.3<(t@v.co).x<77.7 and -5.21<(t@v.co).y<-4.54 and .28<(t@v.co).z<1.26]
assert len(remove)>=840 and all(e.other_vert(v) in remove for v in remove for e in v.link_edges),len(remove)
bmesh.ops.delete(bm,geom=remove,context='VERTS')
bm.to_mesh(furn.data)
bm.clear()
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
    data=bpy.data.meshes.new('Kozuch '+name)
    bm.to_mesh(data)
    bm.clear()
    for m in mats:
        data.materials.append(m)
    return data


def place(data,tag,x,y,z,angle=0,role='fitness_equipment'):
    o=bpy.data.objects.new('Kozuch • '+tag,data)
    col.objects.link(o)
    o.parent=furn.parent
    o.matrix_world=frame@Matrix.Translation((x,y,z))@Matrix.Rotation(angle,4,'Z')
    o['campus_role']=role
    return o

# Paired chrome grips with black round heads on two open steel rails.
for x in (-2.39,0,2.39):
    box(x,0,.046,.10,.80,.092)
    rod((x,-.25,.092),(x,.223,.88),.045)
for y,z in [(-.188,.326),(.194,.768)]:
    for dy in (-.121,.121):
        box(0,y+dy,z,5.12,.094,.034)
    for i in range(16):
        x=(i-7.5)*.312
        r=.081+i*.0033
        h=z+.017+r
        rod((x,y-.088,h),(x,y+.088,h),.014,chrome)
        for sign in (-1,1):
            rod((x,y+sign*.088,h),(x,y+sign*.158,h),r,pad,20)
            rod((x,y+sign*.158,h),(x,y+sign*.161,h),r*.45,gold)
rack=prototype('Dumbbell bank')
for i in range(5):place(rack,'Dumbbell bank '+str(i+1),39+i*9,-4.875,.27)

# Paired rows of warm platforms and wheeled plate stands in the Sorinex photos.
box(0,0,.014,1.50,1.45,.028,oak)
for s in (-1,1):
    box(.994*s,0,.014,.488,1.45,.028,pad)
    box(.735*s,0,.029,.02,1.45,.002,gold)
for x,y,w,d in [(-.206,0,.125,.69),(.023,.293,.393,.104),(.023,.015,.393,.104),(.213,.153,.105,.317)]:
    box(x,y,.029,w,d,.002)
deck=prototype('Platform')
for s in (-1,1):
    for y in (-.296,.296):
        rod((s*.205,y,.061),(s*.258,y,.061),.061,pad)
        box(.217*s,y,.112,.046,.058,.098,steel)
    box(.217*s,0,.19,.056,.73,.062)
    for j in range(6):
        y=(j-2.5)*.106
        rod((.217*s,y,.208),(.217*s,y,.315),.012,steel)
for j in range(5):
    y=(j-2)*.106
    rod((0,y-.039,.435),(0,y+.039,.435),.214,pad,24)
    for s in (-1,1):
        rod((0,y+s*.039,.435),(0,y+s*.042,.435),.054,chrome)
for y in (-.325,.325):box(0,y,.19,.385,.045,.062)
cart=prototype('Plate trolley')
for i in range(8):
    x=37.5+5.6*i
    for sign in (-1,1):
        y=5.8+sign*1.82
        place(deck,f'Platform {i+1} {sign}',x,y,.27,math.pi if sign==1 else 0,'floor')
        place(cart,f'Plate trolley {i+1} {sign}',x+1.88,y,.27)
# Central overhead display cluster and white exposed ceiling members.
for x in (48.6,65.4):
    rod((x,5.8,5.32),(x,5.8,8.45),.075)
    box(x,5.8,5.05,.76,.62,.71)
    for sign in (-1,1):
        box(x+sign*.448,5.8,5.05,.136,1.67,.98)
        box(x+sign*.52,5.8,5.05,.008,1.57,.878,pad)
        box(x+sign*.526,5.8,4.74,.004,1.49,.031,gold)
for i in range(10):
    x=35.04+i*5
    box(x,10.48,8.318,.092,21.1,.264,steel)
    box(x,10.48,8.164,.203,21.1,.044,steel)
place(prototype('High bay'), 'Displays and ceiling steel',0,0,0,role='fixtures')
# Close the 40 mm joint between the two original rubber floor panels.
mats.append(bpy.data.materials["KFPC_Floor_GymRubber"])
box(78.5,7.92,.265,.04,27.2,.01,9)
place(prototype("Floor seam"),"East wing floor joint",0,0,0,role="floor")
# Tile lines, inspection covers, recessed pool edge grating and cove returns.
for sign in (-1,1):
    x=-46.2+sign*1.68
    box(x,9.785,.594,.18,11.90,.008,black)
    for j in range(147):
        box(x,3.88+.081*j,.602,.18,.044,.008,steel)
    for y in (5.3,8.4,11.5,14.6):
        box(-46.2+sign*.987,y,.594,.36,.36,.008,steel)
        box(-46.2+sign*.987,y,.599,.308,.308,.002,slate)
    x=-46.2+sign*4.803
    for z in (1.716,3.047):
        box(x,15.808,z,5.326,.059,.023,warm)
for j in range(24):
    box(-46.2,4.02+.5*j,.591,3.18,.009,.002,black)
box(-46.2,15.68,4.29,3.60,.112,.078,warm)
box(-46.2,3.808,.436,3.60,.016,.308,slate)
box(-46.2,1.19,.35,3.6,.42,.16,slate)
place(prototype('Pool deck'), 'Recovery room drainage and cove',0,0,0,role='fixtures')
# Daylight at the north glass and soft light reflected from the white soffit.
for x in (40,56,72):
    data=bpy.data.lights.new('Dauch reflected daylight','AREA')
    data.shape='RECTANGLE'
    data.size,data.size_y=13,10
    data.energy=2100
    data.color=(.96,.97,1)
    place(data,'Daylight '+str(x),x,6.1,7.98,role='light')
# Upright extensions above each lifting station, facing the central aisle.
for sign in (-1,1):
    box(.64*sign,0,.048,.095,.094,.096)
    rod((.64*sign,0,.09),(.64*sign,.52,.48),.039,black)
    for k in range(3):
        box(.64*sign,.29+.065*k,.315+.049*k,.11,.032,.033,chrome)
rod((-.64,.52,.48),(.64,.52,.48),.032)
box(0,.03,.024,.81,.037,.116,black)
for k in range(-3,4):
    box(k*.092,.051,.024,.049,.006,.061,gold)
bar=prototype('Raised pull-up beam')
for i in range(8):
    for sign in (-1,1):
        place(bar,f'High beam {i+1} {sign}',37.5+5.6*i,5.8+sign*3.08,2.77,math.pi if sign==1 else 0)
bm.free()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
