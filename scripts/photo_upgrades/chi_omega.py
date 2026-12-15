import bpy,bmesh,hashlib,math,sys
from mathutils import Matrix,Vector
from pathlib import Path
frame=Matrix.Translation((-336.039915,113.894891,0))@Matrix.Rotation(math.radians(-.135665),4,'Z')
trim=bpy.data.objects['CO_ArchitecturalTrim']
bm=bmesh.new()
bm.from_mesh(trim.data)
inv=frame.inverted()@trim.matrix_world
group=set()
for v in bm.verts:
    u,w,z=inv@v.co
    if .75<u<.95 and abs(w-11.39)<.53 and .46<z<2.75:
        group.add(v)
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='5229e2d553143ea6efaf66b13680836232e3e3b376f90b6e860c02a908f42f37'
assert len(group)==64 and all(e.other_vert(v) in group for v in group for e in v.link_edges)
# Extract the original leaf, four panels and brass pull from the portico batch.
hinge=Vector((.97,11.91,.47))
vs=sorted(group,key=lambda v:v.index)
for v in vs:
    p=inv@v.co
    if p.z<.475:
        p.z=.482
        v.co=inv.inverted()@p
    if p.z>2.735:
        p.z=2.732
        v.co=inv.inverted()@p
indices={v:i for i,v in enumerate(vs)}
faces=sorted({f for v in group for f in v.link_faces},key=lambda f:f.index)
data=bpy.data.meshes.new('402 Waldron • paneled entry')
data.from_pydata([inv@v.co-hinge for v in vs],[],[[indices[v] for v in f.verts] for f in faces])
for mat in trim.data.materials:
    data.materials.append(mat)
for face,src in zip(data.polygons,faces):
    face.material_index=src.material_index
    face.use_smooth=src.smooth
bmesh.ops.delete(bm,geom=list(group),context='VERTS')
bm.to_mesh(trim.data)
bm.clear()
bm.from_mesh(data)
brass=data.materials.find('CO_Brass')
wood=data.materials.find('CO_Mahogany')
assert min(wood,brass)>=0


def box(x,y,z,w,d,h,mat):
    m=Matrix.Translation(Vector((x,y,z))-hinge) @ Matrix.Diagonal((w,d,h,1))
    for v in bmesh.ops.create_cube(bm,size=1,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


for y in [11.15,11.63]:
    for z,h in [(1,.70),(2.02,1)]:
        box(.946,y,z,.012,.36,h,wood)
        for side in [-1,1]:
            box(.959,y+.165*side,z,.014,.024,h,wood)
            box(.959,y,z+side*(h/2-.014),.014,.308,.028,wood)
for x in [.834,.946]:
    box(x,10.99,1.469,.012,.079,.242,brass)
for z in [1.417,1.523]:
    box(.971,10.99,z,.058,.025,.022,brass)
    box(.81,10.99,z,.036,.025,.022,brass)
box(1.01,10.99,1.47,.026,.029,.146,brass)
for z in [.74,1.61,2.45]:
    box(.954,11.87,z,.028,.078,.121,brass)
    m=Matrix.Translation((0,-.006,z-.47))
    for v in bmesh.ops.create_cone(bm,cap_ends=True,segments=12,radius1=.009,radius2=.009,depth=.126,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=brass
bm.to_mesh(data)
bm.free()
door=bpy.data.objects.new('Chi Omega • 402 Waldron foyer door',data)
trim.users_collection[0].objects.link(door)
door.parent=trim.parent
door.matrix_world=frame@Matrix.Translation(hinge)
door['campus_id']='chi-omega/402/foyer'
door['campus_role'],door['campus_action']='door','swing'
door['campus_axis'],door['campus_open_deg']='Z',95.
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
