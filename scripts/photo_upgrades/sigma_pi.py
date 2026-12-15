"""Recessed Russell Street portal under the Sigma Pi catslide."""
import hashlib
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0,str(Path('audit/massing_house_301836568_0fbca0e/second_pass/scripts').resolve()))
from sp_core import MeshBuilder, uv_to_world, THETA_RAD

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == (
    'cb2271b291a67c6253931817d3f24ee82582ac17c4d3fa24529da358bf97e129'
)
trim=bpy.data.objects['SP_Exterior_Trim']
col,root=trim.users_collection[0],trim.parent
local=(Matrix.Translation(uv_to_world(0,0)) @ Matrix.Rotation(THETA_RAD,4,'Z')).inverted()
bm=bmesh.new()
bm.from_mesh(trim.data)
# Replace only the five solid blocks representing the original main entry.
remove=[]
for f in bm.faces:
    u,v,z=local@f.calc_center_median()
    if -9.90<u<-9.53 and -6.60<v<-4.80 and 1.225<z<3.56:
        remove.extend(f.verts)
remove=set(remove)
assert len(remove)==40,len(remove)
bmesh.ops.delete(bm,geom=list(remove),context='VERTS')
bm.to_mesh(trim.data)
bm.free()
trim.data.update()
mats={m.name[3:]:m for m in bpy.data.materials if m.name.startswith('SP_')}
portal=MeshBuilder('Sigma Pi • Russell brick arch and reveals',mats)
box=portal.add_box_uv
brick='Brick_Clinker'
wood='Walnut_Dark'
metal='Stainless_Satin'
# Segmental opening, dark brick ring and two deep cheek returns.
c=-5.70
for a,b in ((-7.04,-6.76),(-4.64,-4.39)):
    box(-10.185,-9.688,a,b,1.19,3.13,brick)
    box(-10.185,-9.95,a,b,3.13,3.64,brick)
def arch(v):
    return 3.13+.352*(1-(v/1.06)**2)
for i in range(23):
    a=-1.06+2.12*i/23
    b=-1.06+2.12*(i+1)/23
    portal.add_prism_vz([(c+a,arch(a)),(c+b,arch(b)),(c+b,3.64),(c+a,3.64)],
                        -10.185,-9.95,brick)
    a+=.002
    b-=.002
    portal.add_prism_vz([(c+a,arch(a)),(c+b,arch(b)),
                         (c+b*1.068,arch(b)+.142),(c+a*1.068,arch(a)+.142)],
                        -10.207,-10.186,brick)
# Bring wall down to the segmental arch without covering the badge.
box(-10.185,-9.95,-7.04,-4.67,3.64,3.83,brick)
box(-10.185,-9.95,-7.04,-5.14,3.83,3.94,brick)
box(-9.947,-9.688,-6.76,-4.64,3.35,3.599,brick)
for a,b in ((-6.45,-6.285),(-5.115,-4.95)):
    box(-9.70,-9.44,a,b,1.22,3.35,'Timber_Espresso')
box(-9.70,-9.44,-6.285,-5.115,3.30,3.35,'Timber_Espresso')
box(-9.72,-9.42,-6.45,-4.95,1.18,1.218,'Limestone_Cap')
box(-9.72,-9.701,-6.31,-6.282,1.23,3.30,'Paint_White')
box(-9.72,-9.701,-5.118,-5.09,1.23,3.30,'Paint_White')
# Dark mailbox with a stainless slot on the north return.
box(-9.875,-9.69,-4.93,-4.66,2.17,2.51,'Iron_Black')
box(-9.889,-9.875,-4.908,-4.682,2.4,2.427,metal)
box(-9.889,-9.875,-4.86,-4.73,2.27,2.30,'Paint_White')
# Secondary entry bargeboards, ties and short raking braces.
for sign in (-1,1):
    a=5.9+.86*sign
    portal.add_prism_vz([(a,3.36),(5.9,4.48),(5.9,4.64),(a,3.52)],
                        -10.895,-10.837,'Timber_Espresso')
    y=5.9+.70*sign
    portal.add_prism_vz([(y,2.95),(y,3.10),(y-.32*sign,3.44),(y-.45*sign,3.44)],
                        -10.71,-10.62,'Timber_Espresso')
box(-10.74,-10.57,5.16,6.64,3.42,3.51,'Timber_Espresso')
portal.build_object(col,root)

leaf=MeshBuilder('Sigma Pi • Russell foyer door',mats)
box=leaf.add_box_uv
for a,b in ((-6.267,-6.14),(-5.26,-5.133)):
    box(-9.673,-9.61,a,b,1.23,3.29,wood)
box(-9.673,-9.61,-6.14,-5.26,1.23,2.71,wood)
box(-9.673,-9.61,-6.14,-5.26,3.17,3.29,wood)
box(-9.65,-9.64,-6.14,-5.26,2.71,3.17,'Glass_Arch')
for y in (-5.85,-5.55):
    box(-9.67,-9.613,y-.013,y+.013,2.71,3.17,wood)
box(-9.672,-9.612,-6.14,-5.26,2.926,2.954,wood)
for a,b in ((-9.689,-9.673),(-9.61,-9.594)):
    for mid in (-5.92,-5.48):
        box(a,b,mid-.18,mid+.18,1.40,2.59,'Timber_Espresso')
for x in (-9.706,-9.577):
    box(x-.014,x+.014,-5.226,-5.19,2.07,2.37,metal)
    for z in (2.09,2.335):
        box(min(x,-9.64),max(x,-9.64),-5.22,-5.2,z,z+.02,metal)
door=leaf.build_object(col,root)
pivot=Vector(uv_to_world(-9.61,-6.267,1.23))
door.data.transform(Matrix.Translation(-pivot))
door.location=pivot
door['campus_id']='sigmapi/russell/foyer'
door['campus_action'],door['campus_role']='swing','door'
door['campus_axis'],door['campus_open_deg']='Z',-90.
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
