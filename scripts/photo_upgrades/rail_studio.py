"""Open reviewed RAIL r03, run with -- PATH_TO_R03_BUILDER OUTPUT."""
import hashlib
import math
import runpy
import sys
from pathlib import Path

import bpy
from mathutils import Matrix

src = Path(bpy.data.filepath)
assert hashlib.sha256(src.read_bytes()).hexdigest() == '251a77eeff4cdc24998bf82407be5add852a080e6f7bdf20cc519907b9c65ab6'
builder, out = sys.argv[sys.argv.index('--')+1:]
assert Path(out).resolve() != src.resolve()
r = runpy.run_path(builder)
Mesh, xyz, angle = r['Mesh'], r['xyz'], r['ANGLE']
for key, label in {'steel':'satin aluminum', 'screen':'frosted aqua screens',
                   'glass':'interior pod vision glazing'}.items():
    r['M'][key] = bpy.data.materials['RAIL3 | '+label]
for mat in bpy.data.materials:
    if mat.name.startswith('RAIL3 | '):
        r['M'][mat.name[8:]] = mat

# Reuse the original builder's extents and material slots for the three affected batches.
# Leave support rooms, glass, structure and the shell intact.
replace = {'work_cafe_and_kitchenette', 'first_floor_desks_and_pod_furniture',
           'graduate_studio_twenty_desks'}
finish = Mesh.finish


def refit(batch):
    if batch.name in replace:
        old = bpy.data.objects['RAIL3_'+batch.name]
        old.name += '_before'
        old.data.name += '_before'
        bpy.data.objects.remove(old, do_unlink=True)
        return finish(batch)


Mesh.finish = refit
seats = {}
counts = {}


def chair(batch, x, y, z, seat='seateal', high=False):
    # Model facing -Y. Rotate each instance toward its own table.
    task = seat == 'seateal'
    kind = 'stool' if high else ('task' if task else seat)
    h = .776 if high else .496
    if kind not in seats:
        m = Mesh(kind)
        m.box((-.215,-.208,-.052),(.215,.208,0),seat)
        m.box((-.21,.174,.065),(.21,.211,.354),'seatgray' if high else seat)
        for side in (-1,1):
            m.tube((side*.178,.175,-.038),(side*.178,.199,.143),.014,'steel')
        if task:
            m.tube((0,0,-.408),(0,0,-.039),.036,'black')
            for j in range(5):
                a = j*math.tau/5
                dx,dy = .255*math.cos(a),.255*math.sin(a)
                m.tube((0,0,-.38),(dx,dy,-.441),.018,'steel')
                m.tube((dx-.021,dy,-.466),(dx+.021,dy,-.466),.030,'black',12)
            for side in (-1,1):
                x0 = side*.234
                m.tube((side*.17,0,-.04),(x0,0,.165),.014,'black')
                m.box((x0-.023,-.134,.16),(x0+.023,.127,.187),'black')
        else:
            for dx in (-.16,.16):
                for dy in (-.16,.16):
                    m.tube((dx*1.16,dy*1.16,-h+.0005),(dx,dy,-.048),.014,'steel')
            if high:
                m.tube((-.18,-.18,-.556),(.18,-.18,-.556),.014,'steel')
        ob = finish(m)
        ob.data.transform(Matrix.Rotation(-angle,4,'Z') @ Matrix.Translation(-xyz((0,0,0))))
        seats[kind] = ob
    else:
        ob = seats[kind].copy()
        r['C'].objects.link(ob)
    counts[kind] = counts.get(kind,0)+1
    key = f'{kind}_{counts[kind]:02}'
    ob.name = 'RAIL_'+key
    ob.location = xyz((x,y,z+h))
    if high:
        turn = math.pi if y < 5 else 0
    elif x > 12.5 and y > 5 and z < 1:
        turn = math.atan2(13.85-x,y-6.45)
    elif z < 1:
        turn = math.pi if y < 6 else 0
    else:
        turn = math.pi if y > 6 else 0
    ob.rotation_euler.z = angle + turn
    ob['campus_id'] = 'american_railway_building/'+key
    ob['campus_role'], ob['campus_action'] = 'seat','sit'


r['workspace'].__globals__['chair'] = chair
r['workspace']()
r['graduate_studio']()
assert sum(counts.values()) == 37
# Structurepoint's two upstairs views show alternating opaque and translucent returns
# with metal caps and clamp-mounted articulated monitor arms.
b = Mesh('studio_returns_and_arms')
for i in range(6):
    x = 4.88 + i*1.49
    for j in range(2):
        y = 2.42 + j*1.75
        if i not in (0,3):
            b.box((x+.014,y+.04,2.84),(x+.055,y+1.04,4.02),'graypanel')
            b.box((x+.026,y+.055,4.02),(x+.043,y+1.025,4.34),'screen')
            b.box((x+.012,y+1.025,4.018),(x+.057,y+1.05,4.35),'steel')
        b.box((x+.82,y+.053,3.58),(x+.91,y+.144,3.611),'steel')
        b.tube((x+.865,y+.10,3.61),(x+.865,y+.10,3.92),.021,'steel')
        b.tube((x+.865,y+.10,3.91),(x+.69,y+.04,4.02),.022,'steel')
        b.tube((x+.69,y+.04,4.02),(x+.52,y+.037,3.88),.021,'steel')
        b.box((x+.46,y+.038,3.82),(x+.58,y+.07,3.94),'black')
    b.box((x+.004,4.095,4.19),(x+1.466,4.145,4.204),'steel')
# Short acoustic blades alternate with longer suspended panels in the office photos.
for row,y in enumerate((1.15,2.76,4.68,6.54)):
    for x in (2.15,5.65,9.15,12.65):
        x += .65*(row%2)
        z = 5.85 if row%2 else 6.07
        b.box((x-.73,y-.022,z),(x+.73,y+.022,z+.28),'baffle')
        for dx in (-.54,.54):
            b.tube((x+dx,y,z+.28),(x+dx,y,6.85),.005,'steel',6)
finish(b)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(out).resolve()),compress=True)
