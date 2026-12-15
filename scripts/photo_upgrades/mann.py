"""Mann Hall clerestory and mezzanine. Run on 84e76ae2 with -- output.blend."""
import bpy,bmesh,math,sys,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='84e76ae2352f7b4b918ac22f76556d796f7cb19d4965c771d622cacb2611794b'
frame=Matrix.Identity(4)
anchor=bpy.data.objects['Mann_Int_Furniture_Fixtures']
mats=[bpy.data.materials['MANN_'+m] for m in ('Int_Plaster','Int_Chrome','Alum_Silver','Luminaire','Int_Seat_White','Int_Fabric_Olive')]
bm=bmesh.new()
def place(name,at=(0,0,0),angle=0,data=None,seat=False):
    global bm
    if data is None:
        data=bpy.data.meshes.new('MANN '+name)
        for m in mats:data.materials.append(m)
        bm.to_mesh(data)
        bm.free()
        bm=bmesh.new()
    o=bpy.data.objects.new('MANN '+name,data)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=frame@Matrix.Translation(at)@Matrix.Rotation(angle,4,'Z')
    if seat:
        o['campus_id']='mann/bridge/'+name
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

# The built-up glazing absorbs too much light through both faces.
# Retain Fresnel reflection and permit daylight through the thin panes.
glass=bpy.data.materials['MANN_Glass_Vision']
nt=glass.node_tree
bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
bs.inputs['Base Color'].default_value=(.26,.55,.50,1)
bs.inputs['Transmission Weight'].default_value=.86
bs.inputs['Alpha'].default_value=1
def thin(mat,weight,tint):
    tree=mat.node_tree
    nodes=tree.nodes
    trans=nodes.new('ShaderNodeBsdfTransparent')
    trans.inputs[0].default_value=(*tint,1)
    mix=nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=weight
    orig=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    target=next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
    tree.links.new(orig.outputs[0],mix.inputs[1])
    tree.links.new(trans.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],target.inputs[0])
high=glass.copy()
high.name='MANN_Clerestory_daylight'
thin(high,.79,(.94,.99,1))
thin(glass,.36,(.75,.94,.95))
roof=bpy.data.objects['Mann_Ext_CurtainWall_Glass']
drum=glass.copy()
drum.name='MANN_Drum_teal'
next(n for n in drum.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.064,.221,.212,1)
next(n for n in drum.node_tree.nodes if n.type=='MIX_SHADER').inputs[0].default_value=.18
roof.data.materials.append(drum)
roof.data.materials.append(high)
for p in roof.data.polygons:
    if roof.data.materials[p.material_index]==glass:
        x,y,z=roof.matrix_world@p.center
        if z>9.5:
            p.material_index=len(roof.data.materials)-(1 if math.hypot(x+764.48,y+473.48)>7.25 else 2)
assert any(p.material_index==len(roof.data.materials)-1 for p in roof.data.polygons)
# Retain the packed geometric textile but bring the overly red dye closer to P07.
tree=bpy.data.materials['Tex_F2_Geo_Carpet'].node_tree
socket=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color']
source=socket.links[0].from_socket
hue=tree.nodes.new('ShaderNodeHueSaturation')
hue.inputs['Saturation'].default_value=.43
hue.inputs['Value'].default_value=1.11
tree.links.new(source,hue.inputs['Color'])
tree.links.new(hue.outputs[0],socket)
# Parallel standing ribs and transverse carriers following the actual sloped soffit.
def height(y):return 10.52+(y+513.50)*1.36/52.6-.24
def west(y):return -772.7433-(y+517.9575)*6.9686/57.4527+3.38
def east(y):
    return -764.48-math.sqrt(7.23**2-(y+473.48)**2) if -480.65<y<-466.3 else -760.72
def rib(x,lo,hi):
    mid=(lo+hi)*.5
    mat=Matrix.Translation((x,mid,height(mid)-.032))@Matrix.Rotation(math.atan(1.36/52.6),4,'X')@Matrix.Diagonal((.052,(hi-lo)*1.00034,.067,1))
    paint(bmesh.ops.create_cube(bm,size=1,matrix=mat)['verts'],0)
for n in range(35):
    x=-776.05+.455*n
    start=None
    for j in range(498):
        y=-510.7+j*.1
        if j<497 and west(y)<x<east(y):
            if start is None:start=y
        elif start is not None:
            if y-start>.4:rib(x,start,y-.1)
            start=None
for j in range(14):
    y=-509.4+3.6*j
    a,b=west(y),east(y)
    box((a+b)/2,y,height(y)-.151,b-a,.122,.17,0)
    box((a+b)/2,y,height(y)-.243,b-a,.204,.023,0)
place('Clerestory ribbed deck')
for i,y in enumerate((-479.9,-476.44,-473.04,-469.64,-466.54,-463.15)):
    a,b=west(y)+.19,east(y)-.19
    z=height(y)-1.27
    for x in (a+.24,b-.24):rod((x,y,z+.052),(x,y,height(y)),.009,1)
    box((a+b)/2,y,z,b-a,.146,.104,2)
    n=max(2,round((b-a)/1.1))
    span=(b-a)/n
    for j in range(n):box(a+(j+.5)*span,y,z-.058,span-.074,.109,.012,3)
    centre=Vector(((a+b)/2,y,z))
    bmesh.ops.translate(bm,verts=list(bm.verts),vec=-centre)
    place(f'Clerestory linear pendant {i+1}',centre)

# Reuse the original chrome footrests and shells with individual pivot origins.
src=bmesh.new()
src.from_mesh(anchor.data)
chairs=[(-770.35+dx,-473.8+dy,0 if dx<0 else math.pi) for dx in (-.72,.72) for dy in (-.62,.62)]
components=[[] for _ in chairs]
for v in src.verts:
    if v.tag:continue
    group={v}
    queue=[v]
    while queue:
        u=queue.pop()
        u.tag=True
        for edge in u.link_edges:
            w=edge.other_vert(u)
            if w not in group:group.add(w);queue.append(w)
    x,y,z=sum((anchor.matrix_world@u.co for u in group),Vector())/len(group)
    for i,(cx,cy,ang) in enumerate(chairs):
        if math.hypot(x-cx,y-cy)<.23 and 4.57<z<5.58:
            components[i].append(group)
print([len(groups) for groups in components])
assert all(len(groups)==20 for groups in components)
for group in components[0]:
    remap={v:bm.verts.new(anchor.matrix_world@v.co-Vector((*chairs[0][:2],4.57))) for v in group}
    for f in {f for v in group for f in v.link_faces}:
        bm.faces.new([remap[v] for v in f.verts]).material_index=mats.index(anchor.data.materials[f.material_index])
bmesh.ops.delete(src,geom=[v for groups in components for group in groups for v in group],context='VERTS')
src.to_mesh(anchor.data)
src.free()
data=None
for i,(x,y,angle) in enumerate(chairs):
    data=place(f'stool-{i+1}',(x,y,4.58),angle,data,True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
