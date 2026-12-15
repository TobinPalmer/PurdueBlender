"""Von's gift room. Model the mineral island and mug wall in the shop photos."""
import bpy,bmesh,math,random,hashlib,sys
from mathutils import Matrix,Vector
from pathlib import Path
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='622a05ea24641956203b3887e2f9e5e29d4111fd240ff28c3a03e822ee4e4454'
frame=Matrix.Translation((433.611,-390.894,0))@Matrix.Rotation(math.radians(177.91),4,'Z')
anchor=bpy.data.objects['Refinement Shops Bookcase Walnut.002']
materials=[anchor.data.materials[0],bpy.data.materials['Ivory linen.002']]
for name,rgb in [('ink',(.019,.016,.02)),('quartz',(.88,.79,.65)),('rose',(.84,.42,.38)),
                 ('carnelian',(.58,.092,.03)),('amethyst',(.226,.085,.32)),('amazonite',(.122,.49,.45)),
                 ('lapis',(.055,.14,.33)),('ochre',(.96,.48,.081)),('sage',(.28,.47,.18))]:
    m=bpy.data.materials.new('Vons • '+name)
    m.use_nodes=True
    m.diffuse_color=(*rgb,1)
    shader=m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=m.diffuse_color
    shader.inputs['Roughness'].default_value=.24
    materials.append(m)
bm=bmesh.new()
def box(x,y,z,w,d,h,k):
    vs=bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((x,y,z))@Matrix.Diagonal((w,d,h,1)))['verts']
    for v in vs:
        for f in v.link_faces:f.material_index=k
def mesh(name):
    data=bpy.data.meshes.new(name)
    for m in materials:data.materials.append(m)
    bm.to_mesh(data)
    bm.clear()
    return data
def place(name,data,x,y,z,a=0):
    o=bpy.data.objects.new('Vons • '+name,data)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=frame@Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z')
    return o
def ring(x,y,z,r,n=12):
    return [bm.verts.new((x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n),z)) for i in range(n)]
def join(a,b,k):
    for i in range(len(a)):
        bm.faces.new([a[i-1],a[i],b[i],b[i-1]]).material_index=k
rng=random.Random(124)
box(0,0,.05,1.95,1.08,.10,2)
box(0,0,.449,2.04,1.18,.698,0)
box(0,0,.828,2.24,1.36,.06,2)
box(0,0,1.036,.95,.35,.356,2)
box(0,0,1.237,1.27,.56,.046,2)
for tier,w,d,z,cols,rows in [(0,2.24,1.36,.858,17,10),(1,1.27,.56,1.26,11,5)]:
    for i in range(cols):
        for j in range(rows):
            x=(i-(cols-1)/2)*w/cols
            y=(j-(rows-1)/2)*d/rows
            if not tier and abs(x)<.545 and abs(y)<.225:continue
            k=([7,3,3,4,6][min(4,i//2)] if tier else [5,5,6,7,3,4][i//3])
            r=rng.uniform(.035,.05)
            h=rng.uniform(.096,.178) if not tier else rng.uniform(.132,.32)
            if not tier and i<6:
                vs=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)['verts']
                for v in vs:
                    v.co=Vector((x,y,z+h*.46))+Matrix.Diagonal((r,r,h*.46))@v.co
                    for f in v.link_faces:f.material_index=k;f.smooth=True
            else:
                base=ring(x,y,z,r,6)
                top=ring(x,y,z+h*.75,r*.93,6)
                join(base,top,k)
                bm.faces.new(base[::-1]).material_index=k
                point=bm.verts.new((x+r*.34,y,z+h))
                for a in range(6):bm.faces.new([top[a-1],top[a],point]).material_index=k
for sy in (-1,1):
    for i in range(6):
        box(-.925+i*.37,sy*.661,.869,.155,.035,.022,1)
place('Mineral island',mesh('Mineral island'),13.55,8.25,.39)

# Pigeonholes and open ceramic cups, linked by glaze pattern.
box(.152,0,1.04,.026,1.96,2.08,0)
box(0,0,.165,.278,1.94,.33,0)
for i in range(9):
    box(0,0,.34+i*.215,.278,1.96,.02,1)
for j in range(11):
    box(0,(j-5)*.194,1.2,.273,.012,1.74,0)
place('Mug wall',mesh('Mug wall'),23.39,2.91,.39)
cups=[]
for k in range(3,11):
    prev=ring(0,0,0,.047,20)
    bm.faces.new(prev[::-1]).material_index=k
    for z,r,c in [(.02,.053,k),(.043,.055,1),(.051,.056,2),(.106,.059,k),(.141,.06,1),
                  (.141,.054,1),(.011,.043,1)]:
        nxt=ring(0,0,z,r,20)
        join(prev,nxt,c)
        prev=nxt
    bm.faces.new(prev).material_index=1
    for j in range(13):
        a=-math.pi/2+math.pi*j/12
        loop=[]
        for i in range(8):
            t=i*math.pi/4
            r=.042+.008*math.sin(t)
            loop.append(bm.verts.new((.008*math.cos(t),.048+r*math.cos(a),.074+r*math.sin(a))))
        if j:join(last,loop,k)
        last=loop
    cups.append(mesh('Glaze '+str(k)))
for i in range(8):
    for j in range(10):
        o=place(f'Gift mug {i+1}-{j+1}',rng.choice(cups),23.335,(j-4.5)*.194+2.91,.74+i*.215,rng.uniform(-.42,.42))
        o['campus_role']='prop'
bm.free()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
