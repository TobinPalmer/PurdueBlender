import hashlib
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0,str(Path('audit/biochemistry_building/second_pass/scripts').resolve()))
from bchm_common import ANG_RAD, B_FRM, MeshBuilder

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == (
    'e561ddd10a2e9df7f4e00f3e889bf9b0950b5bd3175e586930f447e50ae46464'
)
structure = bpy.data.objects['BCHM_Interior_Structure']
col,root = structure.users_collection[0],structure.parent
mats = {m.name[5:]:m for m in bpy.data.materials if m.name.startswith('BCHM_')}
frame = Matrix.Rotation(ANG_RAD,3,'Z')
import bmesh

# Bridge the 50 mm gaps by extending the upper edge of each lower tier.
s=MeshBuilder('BCHM • Auditorium aisle and dais steps',mats)
for row in range(1,5):
    x=-28.5+2.1*row
    z=1.65+.26*row
    if row>1:
        moved=0
        for v in structure.data.vertices:
            p=frame.transposed()@v.co
            if abs(p.x-x+.05)<.001 and min(abs(p.y+21.2),abs(p.y+2))<.001 and p.z<z:
                p.x=x
                v.co=frame@p
                moved+=1
        assert moved==8,moved
    s.box(x-.36,x,-12.8,-10.4,z-.26,z-.15,'Carpet_Aud')
    s.box(x-.36,x-.30,-12.8,-10.4,z-.15,z-.13,'Oak_Wood')
    s.box(x-.30,x,-12.8,-10.4,z-.15,z-.13,'Carpet_Aud')
structure.data.update()
# Keep the stage approach just beside the lectern.
for j in range(2):
    x=-29.78-.36*j
    h=1.79+.14*j
    s.box(x-.36,x,-10.45,-8.85,1.65,h-.02,'Walnut_Wood')
    s.box(x-.36,x,-10.45,-8.85,h-.02,h,'Oak_Wood')
s.to_object(col,root)['campus_role']='stairs'

# Preserve the existing footprint. Replace the block seats with one linked
# mesh, a narrower writing tablet, an open side and rounded upholstery.
furn=bpy.data.objects['BCHM_Interior_Furniture']
bm=bmesh.new()
bm.from_mesh(furn.data)
coords={v:frame.transposed()@v.co for v in bm.verts}
remove=set()
centers=[]
for row in range(5):
    x=-28.5+2.1*row
    z=1.65+.26*row
    for c in range(10):
        y=-19.8+c*1.82
        if abs(y+11.6)<1.25:
            continue
        group={v for v,(a,b,h) in coords.items() if x+.17<a<x+1.05 and abs(b-y)<.35 and z-.001<h<z+.97}
        assert len(group) in (48,144),(row,c,len(group))
        assert all(e.other_vert(v) in group for v in group for e in v.link_edges)
        remove.update(group)
        centers.append((row,c,x+.725,y,z+.48))
assert len(centers)==40
bmesh.ops.delete(bm,geom=list(remove),context='VERTS')
bm.to_mesh(furn.data)
bm.clear()
data=bpy.data.meshes.new('BCHM • Auditorium tablet chair')
for mat in ('Navy_Accent','Charcoal','Oak_Wood','Dark_Bronze'):
    data.materials.append(mats[mat])

def box(pos,size,mat,r=0):
    vs=bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation(pos)@Matrix.Diagonal((*size,1)))['verts']
    for v in vs:
        for f in v.link_faces:
            f.material_index=mat
    if r:
        bm.normal_update()
        bmesh.ops.bevel(bm,geom=vs+list({e for v in vs for e in v.link_edges}),offset=r,segments=3,affect='EDGES',material=mat)

box((0,0,-.466),(.37,.43,.028),3,.01)
box((0,0,-.27),(.124,.256,.364),1)
box((0,0,-.08),(.43,.54,.042),1)
box((-.018,0,-.034),(.51,.57,.068),0,.03)
box((.242,0,.219),(.092,.571,.472),0,.042)
for d in (-1,1):
    box((.12,d*.295,.044),(.05,.04,.268),3)
    box((-.025,d*.295,.185),(.39,.067,.042),2,.014)
box((-.19,.295,.215),(.04,.043,.038),3)
box((-.353,.159,.246),(.383,.361,.024),2,.011)
bm.to_mesh(data)
bm.free()
for row,c,x,y,z in centers:
    key=f'{chr(65+row)}{c+1:02}'
    ob=bpy.data.objects.new('BCHM • Auditorium '+key,data)
    furn.users_collection[0].objects.link(ob)
    ob.parent=root
    ob.location=frame@Vector((x,y,z))
    ob.rotation_euler.z=ANG_RAD
    ob['campus_id']='bchm/auditorium/'+key
    ob['campus_role'],ob['campus_action']='seat','sit'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
