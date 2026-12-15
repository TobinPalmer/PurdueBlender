"""Lambert: fit the 200 m oval inside the existing arches and elevated stands."""
import hashlib
import math
import runpy
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix,Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==(
    'bf9d8bb7281e115a3d56e8e2987e5cb120d7171a316cf11e49d343add7bc5e74'
)
lib=runpy.run_path('modular/buildings/build_lambert_fieldhouse_second_pass.py')
W=lib['W']
R=Matrix.Rotation(-lib['THETA'],3,'Z')
objects=bpy.data.objects
struct=objects['LAMB_Fieldhouse_Trusses_Track']
furn=objects['LAMB_Furniture_Gym_Signage']
col=struct.users_collection[0]
mats={m.name[5:]:m for m in bpy.data.materials if m.name.startswith('LAMB_')}
c=20.34
# Reference path 200 mm outside the inner line, using the actual chord
# lengths of the mesh. Lane width and radii are fitted, not survey data.
segments=96
inner=17.8
width=.90
outer=inner+6*width
half=(200-4*segments*(inner+.20)*math.sin(math.pi/(2*segments)))/4
for ob in (struct,furn):
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    discard=set()
    raised=set()
    for face in bm.faces:
        x,y,z=R@face.calc_center_median()
        mat=ob.data.materials[face.material_index].name[5:]
        if ob==struct and mat in ('Track_Rekortan','Paint_White','Infield_Charcoal','Sign_MotionP') and z<.125:
            if mat in ('Infield_Charcoal','Sign_MotionP') or max(v.co.z for v in face.verts)<.124:
                discard.update(face.verts)
        if ob==struct and mat=="Concrete_Gray" and z>.091 and 4.99<=abs(x)<=33.51 and 18.48<abs(y-c)<24.30 and z<3.65 and max(v.co.z for v in face.verts)<3.70:
            raised.update(face.verts)
        if ob==furn and 4.90<abs(x)<33.60 and 18.32<abs(y-c)<24.30 and .085<z<3.70 and mat in ('Wood_Oak','Metal_DarkBronze'):
            raised.update(face.verts)
    # Connected subsets only. Do not move adjacent shell or roof geometry.
    assert all(set(f.verts)<=raised for v in raised for f in v.link_faces)
    assert all(set(f.verts)<=discard for v in discard for f in v.link_faces)
    if ob==struct:
        assert len(raised)==256
        bmesh.ops.delete(bm,geom=list(discard),context='VERTS')
    for v in raised:
        loc=R@v.co
        # Keep the rear edge inside the arch haunches.
        if loc.y<c:
            loc.y=1.85+(loc.y-1.85)*.90
        else:
            loc.y=38.85+(loc.y-38.85)*.90
        loc.z+=3.05
        v.co=Vector(W(*loc))
    if ob==furn:
        # Recover the central sprint straight by moving the western landing
        # mat, uprights and crossbar to the northern side of the infield.
        for v in bm.verts:
            x,y,z=R@v.co
            if -24.51<x<-17.58 and abs(y-c)<3 and .10<z<2.55:
                v.co+=Vector(W(0,9.,0))
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()

# Street views 06 and 15 show pale door surrounds and narrow tall lites.
glazing=objects['LAMB_Glazing_Doors_Lanterns']
mesh=glazing.data
mesh.materials.append(mats['Frame_White'])
changed=0
for poly in mesh.polygons:
    x,y,z=R@poly.center
    if mesh.materials[poly.material_index].name!='LAMB_Metal_DarkBronze':
        continue
    if .35<z<2.75 and (abs(x+49.52)<.12 or abs(x-49.08)<.12) and 12.1<y<28.5:
        poly.material_index=len(mesh.materials)-1
        changed+=1
assert changed>500,changed
mesh.update()

b=lib['MeshBuilder']('Lambert • Six lane oval and sprint straight',mats)
ring=lib['add_oval_ring']
ring(b,0,c,half,inner,outer,.081,.102,'Track_Rekortan',segs_turn=segments)
for i in range(7):
    r=inner+width*i
    ring(b,0,c,half,r-.024,r+.024,.103,.104,'Paint_White',segs_turn=segments)
points=[]
for direction in (1,-1):
    for k in range(segments+1):
        a=math.pi*(k/segments-.5)
        points.append((direction*(half+(inner-.003)*math.cos(a)),c+direction*(inner-.003)*math.sin(a)))
b.prism_poly(points,.081,.101,'Track_Rekortan',mat_top='Track_Rekortan',mat_bot=None)
for k in range(9):
    y=c+(k-4)*1.02
    b.box(-30,30,y-.022,y+.022,.1015,.103,'Paint_White',face_mats={'bottom':None})
for x in (-30,30):
    b.box(x-.025,x+.025,c-4.1,c+4.1,.1031,.104,'Paint_White',face_mats={'bottom':None})
b.box(6.,6.06,c-outer,c-inner,.1042,.105,'Paint_White',face_mats={'bottom':None})
# Restore the two approach strips, the takeoff line and the existing packed mark.
for x0,x1,y0,y1 in [(-22,12,-7.8,-6.4),(-16,14,6.4,7.6)]:
    for y in (y0,y1):
        b.box(x0,x1,c+y-.022,c+y+.022,.102,.103,'Paint_White',face_mats={'bottom':None})
b.box(12.05,12.35,c-7.75,c-6.45,.102,.104,'Paint_White',face_mats={'bottom':None})
b.quad((-3,c+8,.103),(3,c+8,.103),(3,c+14,.103),(-3,c+14,.103),'Sign_MotionP',uv=True)
track=b.finalize(col)
track.parent=struct.parent
track['campus_role']='track'
track['lane_count']=6
track['lane_width_m']=width
track['reference_offset_m']=.2
track['straight_half_m']=half
track['turn_radius_m']=inner

b=lib['MeshBuilder']('Lambert • Spectator galleries and access stairs',mats)
for side,y in ((-1,1.85),(1,38.85)):
    edge=y+side*5.18
    for sx in (-1,1):
        x0,x1=sorted((sx*5,sx*33.5))
        a,bv=sorted((y,edge))
        b.box(x0,x1,a,bv,2.88,3.14,'Concrete_Gray')
        for x in (6.8,15.,23.2,31.4):
            b.box(sx*x-.16,sx*x+.16,a,bv,2.62,2.88,'Steel_Truss')
            q=y+side*5.035
            b.box(sx*x-.14,sx*x+.14,q-.14,q+.14,.08,2.62,'Steel_Truss')
        # Stair runs in the unused end pocket beyond the bend.
        for i in range(18):
            x=sx*(40.3-i*.30)
            x_lo,x_hi=sorted((x,x-.30*sx))
            v_lo,v_hi=sorted((y+side*1.85,y+side*3.2))
            b.box(x_lo,x_hi,v_lo,v_hi,.08,.08+(i+1)*3.06/18,'Concrete_Gray')
        x_lo,x_hi=sorted((sx*33.50,sx*34.90))
        va,vb=sorted((y,y+side*3.20))
        b.box(x_lo,x_hi,va,vb,2.88,3.14,'Concrete_Gray')
        for line in (v_lo+.04,v_hi-.04):
            heights=(4.14,1.08) if sx>0 else (1.08,4.14)
            xa,xb=sorted((sx*34.9,sx*40.3))
            b.ramp_u(xa,xb,line-.023,line+.023,heights[0],heights[0]+.046,
                     heights[1],heights[1]+.046,'Metal_DarkBronze')
            for k in range(0,18,3):
                z=.08+(18-k)*.17
                b.cylinder(sx*(35.05+k*.3),line,z,z+.935,.02,'Metal_DarkBronze',10)
        # Guard the turn at the landing, leaving the stair and first row open.
        for start,end in [((x_lo,y),(x_hi,y)),((x_lo,y+side*3.2),(x_hi,y+side*3.2)),
                          ((sx*34.9,y),(sx*34.9,y+side*1.85))]:
            for z in (3.66,4.14):
                b.box(min(start[0],end[0])-.02,max(start[0],end[0])+.02,
                      min(start[1],end[1])-.02,max(start[1],end[1])+.02,
                      z,z+.04,'Metal_DarkBronze')
        for x,q in [(x_lo,y),(x_hi,y),(x_lo,y+side*3.2),(x_hi,y+side*3.2),
                    (sx*34.9,y+side*1.85)]:
            b.cylinder(x,q,3.14,4.14,.02,'Metal_DarkBronze',10)
        # Pale gallery fascia and dark horizontal railing as seen in the arena photo.
        q=y-side*.034
        b.box(x0,x1,q-.034,q+.034,2.68,3.51,'Frame_White')
        for z in (3.62,3.83):
            b.box(x0,x1,y-side*.10-.018,y-side*.10+.018,z,z+.035,'Metal_DarkBronze')
b.finalize(col).parent=struct.parent
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
