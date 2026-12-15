"""Nelson Hall pilot plant access and overhead services. Input f5c25fc5, -- output.blend."""
import bpy, bmesh, math, sys, hashlib
from pathlib import Path
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='f5c25fc51b741ff9f2091054783f96ac10f03994e07d3f34a69b684bb0b097b1'
frame=Matrix.Translation((-151.997340,-647.596842,0)) @ Matrix.Rotation(math.radians(-1.3405),4,'Z')
anchor=bpy.data.objects['NLSN_PilotPlant_Skidmore_Equipment']
mats=[bpy.data.materials['NLSN_'+name] for name in (
    'Brushed_Steel','Safety_Yellow','Black_Iron','Stainless_Steel','Range_RedKnob','Pipe_ColdBlue','Luminaire_Diffuser')]
ivory=bpy.data.materials.new('NLSN Utility jacket')
ivory.diffuse_color=(.68,.57,.39,1)
ivory.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=ivory.diffuse_color
mats.append(ivory)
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


def finish(name):
    data=bpy.data.meshes.new(name)
    for mat in mats:
        data.materials.append(mat)
    bm.to_mesh(data)
    bm.free()
    data.update()
    obj=bpy.data.objects.new(name,data)
    obj.parent=anchor.parent
    anchor.users_collection[0].objects.link(obj)
    obj.matrix_world=frame
    return obj


# Turn east at the existing platform, outside the four table footprints.
bm=bmesh.new()
box(-18.90,-24.9,3.075,1.4,1.4,.15,0)
for x in (-19.54,-18.26):
    for y in (-25.54,-24.26):
        box(x,y,1.625,.095,.095,2.75,0)
for i in range(16):
    y=-19.72-(i+.5)*.28
    z=.25+(i+1)*2.9/16
    box(-18.9,y,z-.027,1.30,.28,.054,0)
    box(-18.9,y+.123,z+.002,1.30,.032,.004,1)
for x in (-19.53,-18.27):
    rod((x,-19.72,.28),(x,-24.2,3.09),.08,0)
    for i in (0,4,8,12,15):
        y=-19.72-(i+.5)*.28
        z=.25+(i+1)*2.9/16
        rod((x,y,z),(x,y,z+1.04),.023,1)
    for h in (.51,1.04):
        rod((x,-19.86,.43125+h),(x,-24.06,3.15+h),.024,1)
        rod((x,-24.06,3.15+h),(x,-24.26,3.15+h),.024,1)
for x,y in [(-19.53,-24.26),(-19.53,-25.54),(-18.27,-25.54),(-18.27,-24.26)]:
    rod((x,y,3.15),(x,y,4.19),.023,1)
for h in (3.66,4.19):
    rod((-19.53,-24.26,h),(-19.53,-25.54,h),.024,1)
    rod((-19.53,-25.54,h),(-18.20,-25.54,h),.024,1)
stairs=finish('NLSN 1120 west catwalk stair and landing')
stairs['riser_count']=16
stairs['riser_m']=2.9/16
stairs['tread_m']=.28

# Parallel insulated runs and cable trays below the existing bridge.
bm=bmesh.new()
for y in (-16.42,-23.225):
    for j in range(5):
        rod((-21.35,y-.48+.24*j,5.84),(22.6,y-.48+.24*j,5.84),(.096,.065,.055,.08,.091)[j],7 if j!=2 else 3)
    for x in (-21,-17,-13,-9,-6,-2,2,6,10,14,18,22):
        box(x,y,5.697,.065,1.39,.084,0)
        for side in (-1,1):
            rod((x,y+side*.65,5.73),(x,y+side*.65,9.35),.019,0)
        for j in (0,4):
            rod((x-.036,y-.48+.24*j,5.84),(x+.036,y-.48+.24*j,5.84),.106,0)
for y in (-18.,-21.5):
    for s in (-1,1):
        box(.4,y+s*.155,5.34,43.5,.036,.087,2)
    for x in range(-21,23):
        box(x,y,5.32,.032,.3,.032,0)
        if x%4==0 and x!=-4:
            rod((x,y,5.33),(x,y,9.35),.014,0)
    for x in (-16.4,-10.4,3.3,7.45,14.6):
        box(x,y,5.17,.32,.23,.23,0)
        for j in range(24):
            def loop(k):
                a=k*math.pi/12
                return (x+.261*math.cos(a),y,4.81+.261*math.sin(a))
            rod(loop(j),loop(j+1),.023,2)
        rod((x+.261,y,4.81),(x+.261,y,2.39),.018,2)
        rod((x+.261,y,2.39),(x+.261,y,2.26),.039,4)
        rod((x+.261,y,2.26),(x+.261,y,2.21),.047,2)
finish('NLSN 1120 overhead racks and pendant outlets')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
