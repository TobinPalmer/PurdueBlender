"""Vanguard study hall and west elevation. Run on 6b327329 with -- output.blend."""
import bpy,bmesh,math,sys,hashlib,random
from pathlib import Path
from mathutils import Matrix,Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='6b327329a8a1fb301a1ce8f4242200cf8bd4a3d68497099b89d62a561faeb16d'
frame=Matrix.Rotation(math.radians(2.735),4,'Z')
anchor=bpy.data.objects['BRES_Interior_1F_Furnishings']
b=bmesh.new()
b.from_mesh(anchor.data)
xf=frame.inverted()@anchor.matrix_world
dead=[]
for v in b.verts:
    if v.tag:continue
    group={v}
    queue=[v]
    while queue:
        a=queue.pop()
        a.tag=True
        for e in a.link_edges:
            u=e.other_vert(a)
            if u not in group:group.add(u);queue.append(u)
    x,y,z=sum((xf@u.co for u in group),Vector())/len(group)
    r=math.hypot(x+8.4,y-14.8)
    if (abs(r-2.55)<.002 and z<.45) or (abs(r-2.85)<.002 and abs(z-.653)<.003):
        dead.append(group)
assert len(dead)==30,len(dead)
bmesh.ops.delete(b,geom=[v for group in dead for v in group],context='VERTS')
b.to_mesh(anchor.data)
b.free()
mats=[bpy.data.materials['BRES_'+m] for m in ('Taupe_Fabric','Charcoal_Fabric','Black_Storefront','White_Laminate','Brushed_Stainless','Boston_Ivy_Bright','Boston_Ivy_Deep','OldGold_AccentWall')]
bm=bmesh.new()
def place(name,at=(0,0,0),angle=0,data=None,seat=False):
    global bm
    if data is None:
        data=bpy.data.meshes.new('BRES '+name)
        for m in mats:data.materials.append(m)
        bm.to_mesh(data)
        bm.free()
        bm=bmesh.new()
    o=bpy.data.objects.new('BRES '+name,data)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=frame@Matrix.Translation(at)@Matrix.Rotation(angle,4,'Z')
    if seat:
        o['campus_id']='bres/vanguard/'+name
        o['campus_role'],o['campus_action']='seat','sit'
    return data

def surface(name,color):
    mat=bpy.data.materials.new('BRES_'+name)
    mat.use_nodes=True
    mat.diffuse_color=(*color,1)
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=mat.diffuse_color
    shader.inputs['Roughness'].default_value=.74
    mats.append(mat)

surface('Ivy new growth',(.092,.185,.026))
surface('Ivy mid green',(.035,.104,.018))
surface('Ivy forest',(.017,.058,.009))
surface('Vanguard woven back',(.315,.284,.231))
surface('Vanguard welt',(.19,.17,.15))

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

# Form each upholstered section around a common centre with a narrow seam.
def curved(r0,r1,z0,z1,m):
    rows=[]
    for i in range(9):
        a=math.radians(-11.9+i*23.8/8)
        rows.append([bm.verts.new((r*math.cos(a)-2.08,r*math.sin(a),z))
                     for r,z in ((r0,z0),(r1,z0),(r1,z1),(r0,z1))])
    for s,t in zip(rows,rows[1:]):
        for j in range(4):
            k=(j+1)%4
            bm.faces.new((s[j],s[k],t[k],t[j])).material_index=m
    for row in (rows[0],rows[-1]):bm.faces.new(row).material_index=m
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    edges=[e for row in (rows[0],rows[-1]) for v in row for e in v.link_edges]
    edges.extend(e for row in rows[1:-1] for v in row for e in v.link_edges if e.other_vert(v) not in row)
    bmesh.ops.bevel(bm,geom=list(set(edges)),offset=.014,segments=2,affect='EDGES')

curved(1.69,2.46,.156,.304,1)
curved(1.69,2.30,.304,.451,1)
curved(2.30,2.48,.304,.866,11)
for k in range(17):
    a=math.radians(-11.2+1.4*k)
    x,y=2.48*math.cos(a)-2.08,2.48*math.sin(a)
    rod((x,y,.326),(x,y,.845),.003,12,5)
for r in (1.8,2.35):
    for a in (-.153,.153):
        x,y=r*math.cos(a)-2.08,r*math.sin(a)
        rod((x,y,0),(x,y,.156),.021,2)
data=None
for side in range(2):
    for j in range(5):
        a=math.radians(180*side+(j-2)*24)
        data=place(f'arc{side+1}-seat{j+1}',(-8.36+2.08*math.cos(a),14.85+2.08*math.sin(a),.02),a,data,True)
# Paired white power tables and low pedestal feet.
for y in (13.6,16.1):
    rod((-8,y,.02),(-8,y,.041),.24,2,24)
    rod((-8,y,.42),(-8,y,.428),.125,2)
for x in (-9.5,-7.22):
    box(x,14.85,.304,.36,.38,.568,3)
    box(x,14.85,.607,.42,.44,.038,3)
    box(x,14.85,.628,.19,.073,.004,2)
    for dx in (-.047,.047):rod((x+dx,14.85,.63),(x+dx,14.85,.632),.024,4)
place('Vanguard power tables')
for y in (5.4,8.2,11,13.8,16.6,19.4):
    for sign in (-1,1):
        box(-4.625,y+sign*.485,.999,.012,.102,.682,2)
        box(-4.15,y+sign*.418,.734,.63,.024,.012,2)
    rod((-3.77,y+.31,.775),(-3.77,y+.31,1.075),.011,2)
    rod((-3.77,y+.31,1.075),(-3.97,y+.31,1.105),.01,2)
    rod((-3.97,y+.31,1.095),(-3.97,y+.31,1.114),.06,2)
place('Carrel trims and reading lights')

# The second line on the fascia spans nearly the first line in the west photo.
o=bpy.data.objects['BRES_Exterior_Signage_Ivy_Banner']
xf=frame.inverted()@o.matrix_world
inv=xf.inverted()
gold={n for p in o.data.polygons if o.data.materials[p.material_index].name=='BRES_Purdue_Gold_Metal' for n in p.vertices}
for n in gold:
    v=o.data.vertices[n]
    x,y,z=xf@v.co
    if z<8.25:
        v.co=inv@Vector((x,(y+.8)*1.52-.8,8.03+(z-8.03)*1.22))
# Individual folded leaves on the existing irregular ivy surface. Keep banner unobstructed.
rng=random.Random(154)
count=0
# Reduce the deep lobes on the old ivy mesh to a shallow climbing mat.
ivy={n for p in o.data.polygons if o.data.materials[p.material_index].name in ('BRES_Boston_Ivy_Bright','BRES_Boston_Ivy_Deep') for n in p.vertices}
for n in ivy:
    v=o.data.vertices[n]
    x,y,z=xf@v.co
    wall=-32.02 if z>7.05 else -31.93
    v.co=inv@Vector((wall+(x-wall)*.30,y,z))
o.data.update()
for p in o.data.polygons:
    if 'Boston_Ivy_' not in o.data.materials[p.material_index].name:continue
    if p.normal.x>-.38:continue
    a,c,d=[xf@o.data.vertices[n].co for n in p.vertices[:3]]
    u,w=rng.random(),rng.random()
    if u+w>1:u,w=1-u,1-w
    base=a+(c-a)*u+(d-a)*w
    x,y,z=base
    if x>(-32.03 if z>7.05 else -31.95) or (8.23<y<14.17 and 5.84<z<8.36):continue
    r=rng.uniform(.050,.106)
    slope=rng.uniform(-.65,.65)
    pts=[bm.verts.new(base+Vector((dx,dy+slope*dz,dz))*r) for dx,dy,dz in ((0,0,0),(-.39,-.67,-.29),(-.73,0,-1.3),(-.38,.67,-.29),(-.64,0,-.42))]
    color=rng.choice((8,9,9,10,10))
    for face in ((0,1,4,3),(1,2,4),(4,2,3)):
        bm.faces.new(tuple(pts[i] for i in reversed(face))).material_index=color
    count+=1
print('Leaves',count)
place('West climbing ivy leaf canopy')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
