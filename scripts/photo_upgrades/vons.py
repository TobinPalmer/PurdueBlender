"""Generate the original atlas with python3 vons.py atlas.png, then use
Blender on 0c27e7fb with -P vons.py -- atlas.png output.blend.
"""
import sys, random, math, hashlib
from pathlib import Path


def artwork(path):
    from PIL import Image, ImageDraw, ImageFont
    rng=random.Random(124)
    atlas=Image.new('RGB',(1024,1024))
    palette=['#273443','#ded5b3','#4e6357','#a73227','#daa441','#eee7d8','#1b2123',
             '#195967','#364976','#b16150','#3b212c','#c7baba','#663f38','#b6b6a3']
    def font(n):
        return ImageFont.truetype('DejaVuSans-Bold.ttf',n)
    for j in range(64):
        bg,ink,accent=rng.sample(palette,3)
        im=Image.new('RGB',(256,64),bg)
        d=ImageDraw.Draw(im)
        title=rng.choice(['VERNAL','PICTURES','FIELD NOTES','ATLAS','SEASONS','MOTION','READER',
                          'METALS','RIVER ROAD','SURVEY','GARDENS','SKETCHES','PRAIRIE','FORM'])
        d.text((116,31),title,font=font(rng.randrange(15,24)),fill=ink,anchor='mm')
        d.rectangle((217,4,246,59),fill=accent)
        d.text((231,29),str(j+1),font=font(15),fill=ink,anchor='mm')
        for x in [8,13,207,211]:
            d.line((x,2,x,61),fill=ink,width=2)
        atlas.paste(im.transpose(Image.Transpose.ROTATE_90),(j%16*64,j//16*256))
    # Repack the top half with square jacket tiles. Lower 32 spine tiles remain.
    for j in range(32):
        bg,ink,accent=rng.sample(palette,3)
        im=Image.new('RGB',(128,128),bg)
        d=ImageDraw.Draw(im)
        if j%3==0:
            for k in range(6):
                d.ellipse((12+7*k,17+7*k,116-7*k,121-7*k),fill=accent if k%2 else ink)
        elif j%3==1:
            for k in range(9):
                d.polygon([(k*16,26),(k*16+8,116),(k*16+29,101)],fill=ink if k%2 else accent)
        else:
            d.ellipse((55,26,104,75),fill=ink)
            for k in range(4):
                d.polygon([(0,54+13*k),(43,37+19*k),(98,83+8*k),(127,62+15*k),(127,127),(0,127)],
                          fill=accent if k%2 else ink)
        d.text((6,4),rng.choice(['DUSK','STEREO','LEVELS','ECHO','TRIO','NORTH','LOW TIDE']),font=font(16),fill=ink)
        d.rectangle((104,6,120,15),fill='#f9edd6')
        atlas.paste(im,(j%8*128,j//8*128))
    atlas.save(path)


if '--' not in sys.argv:
    artwork(sys.argv[-1])
    raise SystemExit

import bpy
from mathutils import Matrix,Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='0c27e7fbc2d23458053aa0a8be539400180063ab58d09baf98892599257e863a'
frame=Matrix.Translation((433.611,-390.894,0))@Matrix.Rotation(math.radians(177.91),4,'Z')
art=bpy.data.images.load(str(Path(sys.argv[-2]).resolve()))
art.name='Vons original spine and jacket designs'
art.pack()
art.filepath='//vons-stock.png'
mat=bpy.data.materials.new('Vons printed stock')
nt=mat.node_tree
tex=nt.nodes.new('ShaderNodeTexImage')
tex.image=art
nt.links.new(tex.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
rng=random.Random(315)


def tile(i,record,u,v):
    if record:
        return ((i%8+.019+.962*u)/8,1-(i//8+.981-.962*v)/8)
    return ((i%16+.04+.92*u)/16,(i//16+.013+.974*v)/4)


# Printed jackets replace the 72 exposed disks in front of the bins.
discs=[o for o in bpy.context.scene.objects if o.name.split('.')[0] in ('Record','Record label')]
assert len(discs)==144
for o in discs:
    bpy.data.objects.remove(o,do_unlink=True)
count=[0,0]
for o in list(bpy.context.scene.objects):
    record=o.name.startswith('Refinement Shops Sleeve ')
    if not record and not o.name.startswith('Refinement Shops Books '):
        continue
    data=o.data
    local=frame.inverted() @ o.matrix_world
    points=[local@v.co for v in data.vertices]
    uv=data.uv_layers.new(name='Print')
    uv.active_render=True
    idx=len(data.materials)
    data.materials.append(mat)
    covers={}
    for poly in data.polygons:
        vs=[points[i] for i in poly.vertices]
        if max(v.y for v in vs)-min(v.y for v in vs)>.001:
            continue
        group=poly.vertices[0]//8
        if group not in covers:
            covers[group]=rng.randrange(32)
        x0=min(v.x for v in vs)
        z0=min(v.z for v in vs)
        w=max(v.x for v in vs)-x0
        h=max(v.z for v in vs)-z0
        reverse=vs[0].y>sum(v.y for v in points[group*8:group*8+8])/8
        for li,v in zip(poly.loop_indices,vs):
            u=(v.x-x0)/w
            uv.data[li].uv=tile(covers[group],record,1-u if reverse else u,(v.z-z0)/h)
        poly.material_index=idx
    count[int(record)]+=len(covers)
    data.update()
assert count==[2502,504],count

# Low stacks at the bottom of the bookcases, with open bays for browsing.
anchor=bpy.data.objects['Refinement Shops Bookcase Walnut.002']
wood=anchor.data.materials[0]
paper=bpy.data.materials['Ivory linen.002']
verts,faces,mids,coords=[],[],[],[]
def block(x,y,z,w,d,h,index,design=None):
    b=len(verts)
    verts.extend((x+a*w/2,y+c*d/2,z+e*h/2) for e in (-1,1) for c in (-1,1) for a in (-1,1))
    for j,f in enumerate([(0,1,5,4),(3,2,6,7),(0,4,6,2),(1,3,7,5),(0,2,3,1),(4,5,7,6)]):
        faces.append(tuple(b+i for i in f))
        if j==0 and design is not None:
            mids.append(2)
            coords.extend(tile(design,False,u,v) for u,v in [(1,0),(1,1),(0,1),(0,0)])
        else:
            mids.append(index)
            coords.extend([(0,0)]*4)

for y in (7,10.3,13.6,16.9,20.2,23.5):
    for x in (2.7,5.11,7.52):
        for dx in (-1.175,1.175):
            block(x+dx,y-.245,1.653,.043,.68,2.526,0)
        for dx in (-.88,-.55,.18,.51,.84):
            z=.39
            for j in range(rng.randrange(4,12)):
                h=rng.uniform(.027,.054)
                block(x+dx+rng.uniform(-.012,.012),y-.566,z+h/2,rng.uniform(.248,.296),.301,h,1,rng.randrange(32))
                z+=h
# White dividers and tabs in the record department.
for y in (7.4,10.9,14.4,17.9):
    for x in (25.5,28.72,31.94):
        for k in range(6):
            u=x-.997+.4*k
            block(u,y-.008,1.545,.344,.012,.39,1)
            block(u+(.076 if k%2 else -.076),y-.008,1.764,.16,.012,.049,1)
# Keep the existing back-wall sign visible above four tiers of stock.
for i in range(9):
    block(24.28+i*1.106,19.59,1.237,.039,.385,1.694,0)
for j in range(5):
    block(28.704,19.59,.507+j*.389,8.818,.37,.037,0)
    if j==4:
        continue
    for i in range(8):
        for k in range(22):
            block(24.34+i*1.106+k*.0467,19.599,.693+j*.389,.043,.319,rng.uniform(.313,.334),1,rng.randrange(32))
mesh=bpy.data.meshes.new('Vons stacks and dividers')
mesh.from_pydata(verts,[],faces)
for m in (wood,paper,mat):
    mesh.materials.append(m)
uv=mesh.uv_layers.new()
for i,xy in enumerate(coords):
    uv.data[i].uv=xy
for f,idx in zip(mesh.polygons,mids):
    f.material_index=idx
mesh.update()
obj=bpy.data.objects.new(mesh.name,mesh)
anchor.users_collection[0].objects.link(obj)
obj.parent=anchor.parent
obj.matrix_world=frame
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
