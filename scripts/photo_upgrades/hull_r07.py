"""Hull Field instrument storage and exterior cladding."""
import bpy,bmesh,math,sys,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='3e6f7523acd4366811c0203ce30cee2ca7532945017da4854ffd4ea0b7422d80'
frame=Matrix.Translation((-.050806,-2.013703,0))@Matrix.Rotation(math.radians(-1.446215),4,'Z')
furn=bpy.data.objects['Hull_Interior_Band_Props']
col=furn.users_collection[0]
mats=[bpy.data.materials['HULL_'+m] for m in ('Metal_SteelDark','Metal_Chrome','Prop_RubberBlack','Metal_Galvanized','Metal_SilverCoping','Metal_CharcoalFlat','Purdue_OldGold','Metal_WhiteAlum')]
black,chrome,pad,steel,silver,rib,gold,white=range(8)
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
    data=bpy.data.meshes.new('Hull '+name)
    bm.to_mesh(data)
    bm.clear()
    for m in mats:
        data.materials.append(m)
    return data


def place(data,tag,x,y,z,angle=0,role='fixture'):
    o=bpy.data.objects.new('Hull • '+tag,data)
    col.objects.link(o)
    o.parent=furn.parent
    o.matrix_world=frame@Matrix.Translation((x,y,z))@Matrix.Rotation(angle,4,'Z')
    o['campus_role']=role
    return o

# The old cases had their catches facing the wall. Carry the closures,
# handles and protective extrusions on the room side of the two racks.
for side in (-1,1):
    box(.296,side*.208,.394,.012,.069,.114,chrome)
    box(.305,side*.208,.394,.009,.046,.077,black)
    box(.312,side*.208,.388,.012,.035,.023,silver)
    box(.294,side*.333,.264,.014,.018,.505,steel)
    for z in (.017,.503):
        box(.267,side*.315,z,.077,.071,.034,pad,bevel=.007)
    for z in ((.394,1.955) if side==1 else ()):
        box(.287 if z>1 else .297,0,z,.012,.654 if z<1 else .59,.014,silver)
    box(.295,side*.106,.243,.015,.04,.06,steel)
    rod((.302,side*.106,.243),(.345,side*.106,.243),.009,chrome)
    box(.275,side*.22,1.961,.018,.047,.065,steel)
rod((.345,-.106,.243),(.345,.106,.243),.016,pad)
box(.294,0,.117,.008,.144,.058,white)
for i in range(9):
    box(.299,-.051+i*.012,.117,.003,.003*(1+i%2),.042,black)
hardware=prototype('Case hardware')
for bank,(lo,hi) in enumerate(((.8,3.5),(3.8,6.6))):
    count=int((hi-lo-.20)/.85)
    for i in range(count):
        y=lo+.09+(i+.5)*(hi-lo-.18)/count
        place(hardware,f'Case fittings {bank+1}-{i+1}',-5.8284,y,.282)
    for z in (.24,1.12,1.96):
        box(-5.514,(lo+hi)/2,z-.026,.041,hi-lo-.07,.052,black)
        for y in (lo+.04,hi-.04):
            box(-5.451,y,z-.018,.069,.081,.112,steel)
            rod((-5.416,y,z),(-5.409,y,z),.014,chrome)
place(prototype('Rack cleats'),'Rack cleats and runners',0,0,0)

# Numbered storage boxes above the two uniform rails. Reinforce the hanging
# bars at both ends and add a lower rail for matching garment bags.
for hand,x in enumerate((3.85,5.4)):
    sign=1-2*hand
    for y in (-7.135,-3.405):
        box(x,y,1.76,.109,.013,.109,steel)
    for i in range(7):
        y=-6.88+.5*i
        box(x+sign*.185,y,2.108,.01,.134,.057,white)
        for k in range(i+1):
            box(x+sign*.192,y-.047+k*.015,2.108,.004,.008,.032,black)
        box(x+sign*.193,y,2.197,.025,.083,.018,steel)
    rod((x,-7.14,.918),(x,-3.40,.918),.017,chrome)
    for j in range(12):
        y=-6.96+j*.29
        box(x,y,.572,.369,.055,.674,pad,bevel=.024)
        box(x+sign*.185,y,.57,.006,.012,.58,black)
        box(x+sign*.185,y,.842,.008,.05,.047,gold)
        rod((x,y,.894),(x,y,.918),.009,steel)
place(prototype('Uniform storage'),'Uniform bags and shako labels',0,0,0)

# Raised seams stop at the silver belt and the gable louver. Their pitch
# is estimated from the south view. Preserve the existing medallion UVs.
for j in range(63):
    x=-6.46+j*.207
    top=7.35-(x+6.5624)*1.4/13.1248-.055
    box(x,-8.038,.082+(4.25-.082)/2,.023,.013,4.25-.082,rib)
    if 3.32<x<5.38:
        box(x,-8.038,5.015,.023,.013,.23,rib)
        lo=5.83
    else:lo=4.90
    box(x,-8.038,(lo+top)/2,.023,.013,top-lo,rib)
for i in range(1,16):
    x=-6.56+i*.82
    if abs(x+.55)>2.75:
        box(x,-8.059,4.575,.012,.007,.65,silver)
for z in (4.256,4.894):
    box(0,-8.06,z,13.13,.009,.012,silver)
for y in (-3.78,-.42):
    box(-6.435,y,1.55,.035,.039,2.88,steel)
    for i in range(5):
        box(-6.465,y,.47+i*.56,.03,.091,.062,steel)
for i in range(5):
    z=.137+(i+1)*.54
    for y in (-3.17,-2.10,-1.03):
        box(-6.4344,y,z,.034,.098,.066,black)
        rod((-6.456,y-.06,z),(-6.456,y+.06,z),.012,steel)
place(prototype('Folded steel'),'South seams and west sectional fittings',0,0,0)
bm.free()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
