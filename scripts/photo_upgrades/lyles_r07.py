"""A.H. Ismail Center equipment, based on Purdue HHS inventory and photos."""
import hashlib
import math
import runpy
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix,Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==(
    'd561aa8e0c6499f9dff59767e8643abe79fea9e4def3853e4eb46614b7fa2eed'
)
lib=runpy.run_path('modular/buildings/build_lyles_porter_hall_second_pass.py')
frame=Matrix.Rotation(lib['THETA'],4,'Z')
furn=bpy.data.objects['LYLE_Furniture_Clinics_Signs']
col=furn.users_collection[0]
mats=[bpy.data.materials['LYLE_'+m] for m in ['Metal_DarkBronze','Steel_Stainless','Fabric_Charcoal',
      'Chrome','Screen_Clinical','Purdue_Gold','Trim_White','Carpet_Clinic','ServiceDoor_Red']]
black,steel,pad,chrome,lcd,gold,white,carpet,red=range(len(mats))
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
    data=bpy.data.meshes.new('Ismail '+name)
    bm.to_mesh(data)
    bm.clear()
    for m in mats:
        data.materials.append(m)
    return data


def place(data,no,x,y,z=.107):
    obj=bpy.data.objects.new(f'{data.name} {no:02}',data)
    col.objects.link(obj)
    obj.parent=furn.parent
    obj.matrix_world=frame @ Matrix.Translation((x,y,z))
    obj['campus_role']='fitness_equipment'
    obj['equipment_type']=data.name[7:]
    return obj


def console(x,z):
    box(x,0,z,.104,.49,.325,black,.29,.024)
    box(x-.052,0,z+.015,.012,.419,.225,lcd,.29)
    box(x-.102,0,z-.157,.144,.504,.049,black,0,.014)
    for k in range(-2,3):
        box(x-.11,k*.082,z-.13,.046,.055,.01,red if not k else steel)


# East row faces the window wall. These are visual proxies for the HHS
# inventory. Link repeated equipment and keep the aisle west of x=38.6.
for kind,locations in [('Synchro',[-27.55,-25.32]),('Vario',[-23.09,-20.86]),
                       ('crossover',[-18.63]),('NuStep',[-16.4,-14.17])]:
    seated=kind=='NuStep'
    for x in (-.73,.68):
        box(x,0,.061,.11,.744,.088,steel,bevel=.022)
        for s in (-1,1):
            box(x,.32*s,.012,.104,.106,.024,black,bevel=.009)
    box(-.02,0,.119,1.61,.172,.102,black,bevel=.019)
    height=1.13 if seated else 1.54
    rod((.69,0,.139),(.41,0,height),.061,steel)
    console(.405,height)
    if seated:
        box(-.59,0,.283,.146,.146,.31,steel)
        box(-.56,0,.481,.505,.568,.116,pad,bevel=.047)
        box(-.82,0,.766,.111,.516,.59,pad,-.17,.047)
        for s in (-1,1):
            rod((-.68,s*.27,.425),(-.68,s*.33,.675),.023,steel)
            rod((-.68,s*.33,.675),(-.303,s*.33,.675),.037,pad)
        box(.436,0,.34,.52,.41,.488,black,bevel=.08)
    else:
        hub=-.64 if kind=='Synchro' else .57
        rod((hub,-.148,.395),(hub,.148,.395),.302,black,32)
        rod((hub,-.157,.395),(hub,.157,.395),.246,steel,32)
        rod((hub,-.236,.395),(hub,.236,.395),.073,black)
        rod((.25,-.34,1.14),(.25,.34,1.14),.035,black)
        rod((.25,0,1.14),(.5,0,1.14),.04,steel)
    for s in (-1,1):
        y=s*(.31 if kind=='crossover' else .211)
        foot=(.135 if seated else -.135)+s*(.083 if seated else .142)
        level=.277+s*(.044 if kind=='Synchro' else .082)
        angle=-.91 if seated else -.09
        box(foot,y,level,.369,.169,.046,black,angle,.017)
        box(foot,y,level+.021,.31,.134,.009,pad,angle)
        if not seated:
            rod((hub,s*.21,.395),(hub-.105*s,s*.21,level-.047),.029,black)
            rod((hub-.105*s,s*.21,level-.047),(foot,y,level-.018),.028,steel)
        rod((foot,y,level-.018),(.31,s*.355,.88),.024,steel)
        if s==1:
            rod((.31,-.356,.88),(.31,.356,.88),.039,black)
        end=(.02+.105*s,s*.37,1.05) if seated else (.09+.095*s,s*.37,1.592)
        joint=Vector((.31,s*.355,.88)).lerp(Vector(end),.60)
        rod((.31,s*.355,.88),joint,.027,steel)
        rod(joint,end,.032,black)
        rod((.31,s*.35,.88),(.54,0,.88),.034,steel)
    data=prototype(kind)
    for i,y in enumerate(locations):
        place(data,i+1,39.87,y,.106)

# Ceiling-mounted television bank visible above the cardio decks.
box(0,0,0,.093,1.146,.688,black,bevel=.028)
box(-.049,0,0,.008,1.091,.627,lcd)
box(.08,0,.065,.073,.235,.206,steel)
rod((.092,0,.16),(.092,0,1.43),.024,steel)
box(.092,0,1.434,.185,.185,.026,black)
box(-.055,0,-.233,.004,1.07,.076,black)
box(-.058,.019,-.233,.002,.967,.011,steel)
box(-.059,-.292,-.233,.002,.34,.013,gold)
screen=prototype('cardio TV')
for i,y in enumerate([-26.25,-22.62,-18.64,-14.36]):
    obj=place(screen,i+1,37.72,y,2.923)
    obj['campus_role']='display'
bm.free()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
