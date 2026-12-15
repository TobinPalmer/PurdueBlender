"""BCHM west stair landings and L3 teaching room storage."""
import hashlib
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0,str(Path('audit/biochemistry_building/second_pass/scripts').resolve()))
from bchm_common import ANG_RAD, B_FRM, MeshBuilder

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == (
    'aba0dbf8dccab56f8bceceeaaaa6e0b3a4aff4d6ac1aa18b3568f5b1f2d5dc9d'
)
structure = bpy.data.objects['BCHM_Interior_Structure']
col,root = structure.users_collection[0],structure.parent
mats = {m.name[5:]:m for m in bpy.data.materials if m.name.startswith('BCHM_')}
frame = Matrix.Rotation(ANG_RAD,3,'Z')
# The two upper floors are cut back to x=3.98. Reserve an unbroken
# 1.4 m return landing by shortening the runs at the west end only.
for ob in (structure, bpy.data.objects['BCHM_Interior_Furniture']):
    count = 0
    for v in ob.data.vertices:
        p = frame.transposed() @ v.co
        if not 4.5 < p.x < 8.1 or not 1.649 < p.z < 10.8:
            continue
        if ob == structure:
            if not 13.04 < p.y < 17.41:
                continue
        elif not 15.12 < p.y < 15.33:
            continue
        p.x = 8.1 + (p.x-8.1)*2.7/3.5
        v.co = frame @ p
        count += 1
    assert count > 90, count
    ob.data.update()

# Stop the raised oak rim at the guard posts. The original 20 mm lip
# crossed the full return route where the new landings meet the corridors.
ends = 0
for v in structure.data.vertices:
    p = frame.transposed() @ v.co
    if (abs(p.x-3.98)<.001 and min(abs(p.y-y) for y in (12.66,12.80,17.60,17.74))<.001
            and min(abs(p.z-h) for h in (5.41,5.67,9.51,9.77))<.001):
        p.x=5.4
        v.co=frame @ p
        ends+=1
assert ends==16, ends
structure.data.update()
s = MeshBuilder('BCHM • West return landings and well guards',mats)
for z in (5.65,9.75):
    s.box(3.98,5.38,12.80,17.60,z-.16,z,'Terrazzo')
    s.box(5.38,5.40,12.8,17.60,z-.16,z,'Oak_Wood')
    for y in (12.74,17.66):
        s.box(5.42,9.67,y-.035,y+.035,z+.96,z+1.02,'Oak_Wood')
        s.box(5.42,9.67,y-.018,y+.018,z+.11,z+.145,'Dark_Bronze')
        for i in range(24):
            s.cyl_z(*B_FRM.xy(5.46+i*.18,y),z+.02,z+.96,.013,.013,8,'Dark_Bronze')
    s.box(9.64,9.71,12.79,17.62,z+.96,z+1.02,'Oak_Wood')
    for i in range(27):
        s.cyl_z(*B_FRM.xy(9.675,12.84+i*.18),z+.02,z+.96,.013,.013,8,'Dark_Bronze')
    if z==9.75:
        s.box(5.31,5.38,12.82,15.22,z+.96,z+1.02,'Oak_Wood')
        for i in range(14):
            s.cyl_z(*B_FRM.xy(5.345,12.85+i*.18),z,z+.96,.013,.013,8,'Dark_Bronze')
for z0,z1 in ((1.65,5.65),(5.65,9.75)):
    mid=(z0+z1)/2
    for a,b,y,z in ((5.4,8.1,13.09,z0),(8.1,5.4,17.36,mid)):
        s.cyl_axis(B_FRM.pt(a,y,z+1.15),B_FRM.pt(b,y,z+1.15+mid-z0),.03,'Oak_Wood')
        for i in range(10):
            x=a+(b-a)*(i+.5)/10
            s.cyl_z(*B_FRM.xy(x,y),z+(mid-z0)*(i+1)/10+.03,
                    z+1.15+(mid-z0)*(i+.5)/10,.015,.015,8,'Dark_Bronze')
        s.cyl_axis(B_FRM.pt(8.1,y,mid+1.15),B_FRM.pt(9.47,y,mid+.95),.028,'Oak_Wood')
        for i in range(5):
            s.cyl_z(*B_FRM.xy(8.2+i*.25,y),mid,mid+1.15-(.1+i*.25)*.20/1.37,
                    .015,.015,8,'Dark_Bronze')
s.to_object(col,root)['campus_role']='stairs'

# Purdue departmental classroom photo: light oak glazed uppers and a dark worktop.
c = MeshBuilder('BCHM • Teaching room north casework',mats)
c.box(12.89,13.48,28.7,32.30,9.75,10.61,'Oak_Wood')
c.box(12.88,13.53,28.68,32.32,10.61,10.65,'Lab_Epoxy')
c.box(12.89,12.92,28.70,32.30,11.09,12.22,'Oak_Wood')
for i in range(7):
    y=28.7+.60*i
    c.box(12.92,13.25,y-.012,y+.012,11.09,12.22,'Oak_Wood')
for i in range(6):
    y=29+.6*i
    c.box(13.48,13.5,y-.29,y+.29,9.85,10.59,'Oak_Wood')
    c.box(13.5,13.525,y-.11,y+.11,10.47,10.492,'Stainless')
    for z in (11.09,11.46,11.83,12.19):
        c.box(12.92,13.25,y-.288,y+.288,z,z+.03,'Oak_Wood')
    for j in range(3):
        for k in range(3):
            x0,y0=B_FRM.xy(13.10,y+.165*(k-1))
            z=11.12+.37*j
            h=.14+.035*((i+j+k)%3)
            c.cyl_z(x0,y0,z,z+h,.055,.055,12,'Porcelain' if j else 'Glass_Clear')
            c.cyl_z(x0,y0,z+h,z+h+.018,.053,.053,12,'Charcoal')
    d = MeshBuilder(f'BCHM • North glazed cabinet {i+1:02}',mats)
    for edge in (y-.26,y+.26):
        d.box(13.262,13.292,edge-.029,edge+.029,11.095,12.215,'Oak_Wood')
    for z in (11.095,12.155):
        d.box(13.262,13.292,y-.231,y+.231,z,z+.06,'Oak_Wood')
    d.box(13.276,13.281,y-.231,y+.231,11.155,12.155,'Glass_Clear')
    d.box(13.292,13.325,y-.268,y-.248,11.22,11.38,'Stainless')
    door=d.to_object(col,root)
    pivot=Vector(B_FRM.pt(13.292,y+.289,11.095))
    door.data.transform(Matrix.Translation(-pivot))
    door.location=pivot
    door['campus_id']=f'bchm/teaching/north/{i+1}'
    door['campus_role'],door['campus_action']='door','swing'
    door['campus_axis'],door['campus_open_deg']='Z',90.0
c.to_object(col,root)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
