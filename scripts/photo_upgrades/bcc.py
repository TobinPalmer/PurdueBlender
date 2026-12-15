"""Bring Room 204 up to the BCC's published inventory. Key the rehearsal upright."""
from collections import Counter
import hashlib
import runpy
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix,Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == (
    '4551848346f067ab7eb3ead29593b1bc470125020690f38eea9d2009539e93f6'
)
lib=runpy.run_path('modular/buildings/build_black_cultural_center_second_pass.py')
lib['MATS'].update({m.name:m for m in bpy.data.materials})
B,p=lib['UVBuilder'],lib['to_local']
inv=Matrix.Rotation(-lib['THETA'],3,'Z')
interior=bpy.data.objects['BCC_Interior']
root=interior.parent
col=interior.users_collection[0]
black,white,metal,oak='BCC_Iron_Black','BCC_Porcelain','BCC_Chrome','BCC_Wood_Oak'
rows=(2.4,5.6,8.8,11.4)
# Strip precisely the workstation equipment and swivel chairs. Keep the
# original oak benches, room lighting and IT display material.
for ob in (interior,bpy.data.objects['BCC_Graphics']):
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    if ob == interior:
        # The two choir rows had their backs to the music stands.
        for y,z in ((12.10,.50),(10.92,.32)):
            for x in (-13.9,-12.7,-11.5,-10.3,-9.3):
                pivot=p(x,y,z)
                moved=[]
                for v in bm.verts:
                    if not z+.006 < v.co.z < z+.87:
                        continue
                    a,b,h=inv@(v.co-pivot)
                    if abs(a)<.21 and abs(b)<.23:
                        moved.append(v)
                assert len(moved)==168,len(moved)
                for v in moved:
                    v.co.x=2*pivot.x-v.co.x
                    v.co.y=2*pivot.y-v.co.y
    discard=set()
    counts=Counter()
    for f in bm.faces:
        u,v,z=inv@f.calc_center_median()
        mat=ob.data.materials[f.material_index].name
        if (-7.201<u<-6.979 and 8.919<v<10.281 and .923<z<.953 and mat==white):
            discard.update(f.verts)
            counts['keybed']+=1
        if not -14.32<u<-8.58 or not 4.451<z<5.68:
            continue
        row=min(rows,key=lambda y:abs(v-y))
        if not -.23<v-row<1.06:
            continue
        if abs(u+11.37)<.032 and z<5.17 and abs(v-row)<.37:
            continue
        if min(abs(u-x) for x in (-14,-12.3,-10.6,-8.9))>.285:
            continue
        if mat in (black,'BCC_IT_Screen','BCC_Fabric_Charcoal'):
            counts[mat]+=1
            discard.update(f.verts)
    print(ob.name,counts,len(discard))
    if ob==interior:
        assert counts['keybed']==6
        # Shift each centre leg out of the new middle student's knee space.
        for v in bm.verts:
            x,y,z=inv@v.co
            if abs(x+11.37)<.031 and min(abs(y-r) for r in rows)<.361 and 4.457<z<5.167:
                v.co+=p(.62,0,0)
    else:
        assert counts['BCC_IT_Screen']==16
    assert all(set(f.verts)<=discard for v in discard for f in v.link_faces)
    bmesh.ops.delete(bm,geom=list(discard),context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()

def place(label,data,x,y,z):
    ob=bpy.data.objects.new('BCC • '+label,data)
    ob.parent=root
    col.objects.link(ob)
    ob.location=p(x,y,z)
    return ob

def mesh(builder):
    ob=builder.to_object(col,root)
    data=ob.data
    bpy.data.objects.remove(ob,do_unlink=True)
    return data

chair=B('BCC • Room 204 swivel chair')
lib['add_swivel_chair'](chair,0,0,-.008,180)
seat=mesh(chair)
pc=B('BCC • Room 204 desktop')
box=pc.add_box
box(-.10,.10,-.24,-.065,0,.018,black)
box(-.026,.026,-.203,-.17,.018,.235,black)
lib['add_framed_graphic'](pc,-.28,.28,-.17,-.135,.115,.455,'N','BCC_IT_Screen',black,pad=.018)
box(-.20,.20,.062,.215,0,.014,black)
for i in range(5):
    for j in range(15):
        x=-.185+j*.025
        y=.076+i*.027
        box(x,x+.021,y,y+.022,.014,.017,'BCC_Bronze_Dark')
box(.246,.309,.084,.187,0,.028,black)
box(.375,.531,-.32,.021,0,.322,black)
box(.383,.523,.021,.028,.175,.314,'BCC_Bronze_Dark')
box(.398,.508,.028,.03,.274,.282,metal)
for i in range(7):
    z=.027+.017*i
    box(.389,.517,.021,.026,z,z+.006,'BCC_Bronze_Dark')
box(.482,.498,.028,.031,.19,.205,'BCC_Light_Cool')
desktop=mesh(pc)
for i,y in enumerate(rows):
    for j in range(5):
        x=-14.12+j*1.36
        tag=f'{i+1}{chr(65+j)}'
        ob=place('204 seat '+tag,seat,x,y+.76,4.45)
        ob['campus_id']=f'bcc/204/seat/{tag}'
        ob['campus_role'],ob['campus_action']='seat','sit'
        pc=place('204 computer '+tag,desktop,x,y,5.215)
        pc['campus_role']='computer'
        pc['station']=tag

# Two library terminals on the distinct reading tables, clear of the brass lamps.
for i,y in enumerate((-11.,-7.2)):
    ob=place(f'Library computer {i+1}',desktop,-7.06,y+.25,5.22)
    ob['campus_role']='computer'

# Peripheral table against the east wall beyond the teaching board.
b=B('BCC • 204 laser printer and flatbed scanner')
box=b.add_box
box(-6.99,-6.26,10.12,12.28,5.17,5.215,oak)
for x in (-6.91,-6.37):
    for y in (10.20,12.15):
        box(x,x+.05,y,y+.05,4.45,5.17,black)
box(-6.90,-6.39,10.24,10.85,5.215,5.59,white)
box(-6.91,-6.90,10.29,10.80,5.23,5.32,'BCC_Bronze_Dark')
box(-6.925,-6.91,10.45,10.64,5.275,5.296,metal)
box(-6.87,-6.45,10.33,10.76,5.59,5.60,black)
box(-6.85,-6.51,10.43,10.66,5.6,5.61,white)
box(-6.95,-6.89,10.28,10.42,5.47,5.56,black)
box(-6.953,-6.95,10.30,10.40,5.49,5.54,'BCC_Light_Cool')
box(-6.89,-6.38,11.31,12.08,5.215,5.29,black)
box(-6.88,-6.39,11.32,12.07,5.29,5.33,white)
box(-6.90,-6.88,11.39,12.00,5.295,5.323,metal)
b.to_object(col,root)

# Full A0 to C8 compass. Low keys are on the player's left facing east.
pitch=1.36/52
keys={}
for dark in (False,True):
    key=B('BCC • Upright '+('accidental' if dark else 'natural'))
    w=.0066 if dark else pitch/2-.00055
    key.add_box(-.137 if dark else -.22,0,-w,w,0,.024 if dark else .028,black if dark else white)
    keys[dark]=mesh(key)
n=0
for midi in range(21,109):
    dark=midi%12 in (1,3,6,8,10)
    y=10.28-pitch*(n if dark else n+.5)
    ob=place(f'Rehearsal key {midi:03}',keys[dark],-6.98,y,.953 if dark else .924)
    ob['campus_id']=f'bcc/rehearsal/upright/{midi}'
    ob['campus_role'],ob['campus_action']='piano_key','play_note'
    ob['campus_midi_note']=midi
    n+=int(not dark)
assert n==52
cab=B('BCC • Upright case, score ledge and pedals')
box=cab.add_box
wood='BCC_Wood_Walnut'
box(-6.989,-6.252,8.77,10.43,1.4,1.435,wood)
box(-6.979,-6.95,8.845,10.355,1.002,1.373,'BCC_Wood_Oak')
box(-7.06,-6.979,9.13,10.07,1.03,1.058,wood)
box(-7.062,-7.06,9.18,10.02,1.033,1.05,'BCC_Brass')
for v in (8.816,10.30):
    box(-7.215,-6.95,v,v+.084,.92,1.00,wood)
    box(-7.177,-7.092,v,v+.084,.14,.82,wood)
    box(-7.18,-7.089,v-.003,v+.087,.18,.213,'BCC_Brass')
for v in (9.50,9.60,9.70):
    cab.add_rounded_box(-7.108,-6.95,v-.028,v+.028,.194,.233,'BCC_Brass',bevel_w=.008)
for v in (9.31,9.605):
    box(-6.992,-6.98,v,v+.287,1.058,1.328,white)
    for i in range(4):
        for j in range(5):
            z=1.095+i*.061+j*.005
            box(-6.994,-6.992,v+.023,v+.264,z,z+.0016,black)
cab.to_object(col,root)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
