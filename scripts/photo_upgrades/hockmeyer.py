"""Restore the missing Hockmeyer gallery landing. Run on e8dbe734 with -- output.blend."""
import bpy,bmesh,math,sys,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='e8dbe734d23433c3611f56091c38a469b0a18aa3703585b813fed1451e16b649'
frame=Matrix.Translation((-635.9855,-687.8624,0))@Matrix.Rotation(math.radians(7.4),4,'Z')
anchor=bpy.data.objects['HOCK_Int_Stairs']
b=bmesh.new()
b.from_mesh(anchor.data)
xf=frame.inverted()@anchor.matrix_world
dead=[]
for f in b.faces:
    p=xf@f.calc_center_median()
    if abs(p.x-5.2)<.001 and 1.5<p.y<9.8 and abs(f.normal.z)>.999 and abs(f.calc_area()-1.84*(8.3/22-.04))<.001:
        dead.extend(f.verts)
assert len(set(dead))==22*8,len(set(dead))
bmesh.ops.delete(b,geom=list(set(dead)),context='VERTS')
# Reprofile stringers below the tread undersides, including the exposed toe.
changed=0
for v in b.verts:
    x,y,z=xf@v.co
    if min(abs(x-a) for a in (4.48,4.66,5.74,5.92))<.001 and min(abs(y-1.5),abs(y-9.8))<.001:
        top=4.95*(9.8-y)/8.3-.08
        v.co=xf.inverted()@Vector((x,y,max(.001 if z<.1 else .012,top-(.25 if z<4.7 else 0))))
        changed+=1
assert changed==16,changed
b.to_mesh(anchor.data)
b.free()
mats=[bpy.data.materials['HOCK_'+m] for m in ('Int_AtriumTerrazzo','Int_WarmOak','Int_Chrome','Glass_Atrium',
    'Mullion_DarkBronze','Int_Stainless','Int_PlasterWhite','Int_FabricCharcoal','Int_QuartzCounter','Int_Walnut','Int_PurdueBrass')]
bm=bmesh.new()
def place(name,at=(0,0,0),angle=0,data=None,seat=False):
    global bm
    if data is None:
        data=bpy.data.meshes.new('HOCK '+name)
        for m in mats:data.materials.append(m)
        bm.to_mesh(data)
        bm.free()
        bm=bmesh.new()
    o=bpy.data.objects.new('HOCK '+name,data)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=frame@Matrix.Translation(at)@Matrix.Rotation(angle,4,'Z')
    if seat:
        o['campus_id']='hock/atrium/'+name
        o['campus_role'],o['campus_action']='seat','sit'
    return data

def paint(verts,m):
    for v in verts:
        for f in v.link_faces:f.material_index=m

def box(x,y,z,w,d,h,m):
    mat=Matrix.Translation((x,y,z))@Matrix.Diagonal((w,d,h,1))
    verts=bmesh.ops.create_cube(bm,size=1,matrix=mat)['verts']
    paint(verts,m)
    return verts

def rod(a,b,r,m,n=12):
    v=Vector(b)-Vector(a)
    mat=Matrix.Translation((Vector(a)+Vector(b))/2)@v.to_track_quat('Z','Y').to_matrix().to_4x4()
    paint(bmesh.ops.create_cone(bm,segments=n,cap_ends=True,radius1=r,radius2=r,depth=v.length,matrix=mat)['verts'],m)

# Maintain the existing sloping glass, steel framing and rail line.
pitch=8.3/28
for j in range(28):
    y=9.8-j*pitch
    z=4.95*(j+1)/28
    box(5.2,y-pitch/2,z-.039,1.84,pitch,.078,1)
    box(5.2,y-.035,z+.001,1.59,.024,.002,4)
    for x in (4.57,5.83):
        # Steel tread brackets on the twin inclined stringers.
        box(x,y-.092,z-.146,.115,.13,.136,5)
place('Atrium oak flight')
box(5.2,1,4.8,1.88,1,.30,0)
for x in (4.57,5.83):
    box(x,1,4.564,.18,1,.172,4)
for x in (4.34,6.06):
    box(x,1,4.997,.064,1,.094,4)
    box(x,1,5.945,.064,1,.07,1)
    box(x,1,5.478,.016,.944,.852,3)
    box(x,.537,5.477,.044,.044,.866,2)
for z,w,h,m in ((5,.081,.1,4),(5.945,.081,.07,1),(5.478,.018,.852,3)):
    for x,d in ((4.30,.08),(6.32,.52)):
        box(x,.54,z,d,w,h,m)
place('Gallery landing and glass returns')
# Support the two suspended reception screens. Add recessed walnut panels and keyboard trays.
for x in (-5.85,-4.75):
    box(x,5.62,1.112,.32,.21,.024,4)
    box(x,5.634,1.241,.05,.048,.234,2)
    box(x,5.335,1.114,.431,.155,.028,4)
    for n in range(4):
        for i in range(13):box(x+(i-6)*.031,5.285+n*.032,1.13,.028,.026,.004,5)
for n in range(6):
    box(-6.55+.5*n,6.114,.578,.484,.028,.90,9)
box(-5.3,6.132,.27,2.988,.008,.019,10)
box(-5.3,6.132,.92,2.988,.008,.019,10)
box(-5.3,5.65,1.0425,2.99,.89,.005,4)
place('Walnut reception workstations')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
