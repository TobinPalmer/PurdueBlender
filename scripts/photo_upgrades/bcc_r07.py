from collections import Counter
import hashlib
import runpy
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix,Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == (
    'b2d49cdac654005953a50e51ad5efe2552ebeb8eed0a1fec11febb979c440365'
)
lib=runpy.run_path('modular/buildings/build_black_cultural_center_second_pass.py')
lib['MATS'].update({m.name:m for m in bpy.data.materials})
B,p=lib['UVBuilder'],lib['to_local']
inv=Matrix.Rotation(-lib['THETA'],3,'Z')
interior=bpy.data.objects['BCC_Interior']
root=interior.parent
col=interior.users_collection[0]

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

# Clear only the reversed audience chairs and the single high step.
bm=bmesh.new()
bm.from_mesh(interior.data)
local={v:inv@v.co for v in bm.verts}
old=set()
for y in (3.20,4.60,6.00,7.40):
    for x in (9.20,10.40,11.60,13.00,14.20):
        vertices={v for v,(u,w,h) in local.items() if abs(x-u)<.21 and abs(y-w)<.23 and .146<h<1.01}
        assert len(vertices)==168,len(vertices)
        old.update(vertices)
step={v for v,(u,w,h) in local.items() if 8.79<u<9.81 and 9.74<w<10.095 and .147<h<.381}
assert len(step)==8,len(step)
old.update(step)
assert all(e.other_vert(v) in old for v in old for e in v.link_edges)
# Set the platform base on the floor and close air gaps under the lectern.
for v,(u,w,h) in local.items():
    if 8.79<u<15.81 and 10.095<w<12.91 and abs(h-.148)<.0002:
        v.co.z=.14
    if 11.87<u<12.73 and 10.39<w<11.03 and .627<h<2.04:
        v.co.z-=.008 if h<1.708-.001 else .016 if h<1.768-.001 else .024
bmesh.ops.delete(bm,geom=list(old),context='VERTS')
bm.to_mesh(interior.data)
bm.free()

# Two four-footed chair banks with a continuous aisle and front cross route.
chair=B('BCC • Multipurpose hall event chair')
lib['add_contoured_chair'](chair,0,0,-.486,0)
seat=mesh(chair)
for row in range(5):
    for column,x in enumerate([9.65,10.8,13.65,14.8]):
        i=row*4+column
        key=f'{chr(65+row)}{column+1}'
        ob=place('Hall seat '+key,seat,x,7.65-row*1.08,.618)
        ob['campus_id']='bcc/hall/'+key
        ob['campus_role'],ob['campus_action']='seat','sit'
        # Alternative local positions along the south wall for dance rehearsal.
        ob['rehearsal_location']=list(p(9.35+.657*(i%10),.54+.69*(i//10),.618))
steps=B('BCC • Hall dais steps')
for j in range(2):
    y=9.38+j*.36
    h=.30+j*.16
    steps.add_box(8.8,10.04,y,y+.36,.14,h-.018,'BCC_Wood_Walnut')
    steps.add_box(8.8,10.04,y,y+.36,h-.018,h,'BCC_Wood_Oak')
steps.to_object(col,root)['campus_role']='stairs'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
