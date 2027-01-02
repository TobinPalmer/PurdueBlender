"""Felix Haas Hall west entrance, matched to the April 2026 Street View photos in
audit/felix_haas_hall/second_pass/sources (color_west_entry, streetview_university_entry):
glazed doors under a three-part transom, concrete retaining walls without handrails,
clipped hedges in two tiers and the building sign. Sizes are estimates from the photos.

Run once on the unmodified library, from the repo root:
  blender -b modular/buildings/felix_haas_hall.blend --disable-autoexec \
    --python modular/buildings/fix_felix_haas_west_entry.py
"""
import bpy,bmesh,random,math,collections
from mathutils import Vector, noise
random.seed(7)
col=bpy.data.collections['Asset_felix_haas_hall']
D=bpy.data
def mat(name,color,rough=0.7,metal=0.0,emit=None,estr=0.0,var=0.0,scale=3.0):
    m=D.materials.new(name); m.use_nodes=True; m.diffuse_color=(*color,1)
    nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit:
        b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=estr
    if var:
        tc=nt.nodes.new('ShaderNodeNewGeometry'); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.inputs['Detail'].default_value=6
        rp=nt.nodes.new('ShaderNodeValToRGB')
        rp.color_ramp.elements[0].position=0.3; rp.color_ramp.elements[0].color=(*[c*(1-var) for c in color],1)
        rp.color_ramp.elements[1].position=0.7; rp.color_ramp.elements[1].color=(*[min(1,c*(1+var)) for c in color],1)
        nt.links.new(tc.outputs['Position'],nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'],rp.inputs['Fac']); nt.links.new(rp.outputs['Color'],b.inputs['Base Color'])
    return m
concrete=mat('HAAS_West_Concrete_estimated',(0.27,0.26,0.235),0.9,var=0.18,scale=2.5)
walk=mat('HAAS_West_Walk_estimated',(0.40,0.39,0.36),0.9,var=0.08,scale=1.5)
leafA=mat('HAAS_West_Hedge_estimated',(0.030,0.085,0.018),0.85,var=0.45,scale=14)
leafB=mat('HAAS_West_HedgeTip_estimated',(0.075,0.17,0.035),0.8,var=0.3,scale=9)
frame=D.materials['HAAS_New_Dark_Window_Frames']
transom=mat('HAAS_West_TransomGlass_estimated',(0.012,0.014,0.016),0.08)
lit=mat('HAAS_West_DoorGlass_estimated',(0.16,0.12,0.055),0.06,emit=(0.55,0.40,0.16),estr=0.22,var=0.5,scale=1.8)
white=mat('HAAS_West_SignLettering',(0.8,0.8,0.76),0.6)
black=mat('HAAS_West_SignPanel',(0.008,0.008,0.009),0.5)
gold=mat('HAAS_West_SignGold',(0.45,0.31,0.08),0.4,0.6)
blue=mat('HAAS_West_AccessBlue',(0.01,0.08,0.45),0.5)
def add(name,mesh):
    o=D.objects.new(name,mesh); col.objects.link(o); return o
def box(name,lo,hi,m,bevel=0.0):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:
        v.co=Vector([(lo[i]+hi[i])/2+v.co[i]*(hi[i]-lo[i]) for i in range(3)])
    if bevel: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bevel,segments=2,affect='EDGES')
    me=D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); return add(name,me)
def remove(o):
    me=o.data; D.objects.remove(o)
    if me and me.users==0: (D.meshes if isinstance(me,bpy.types.Mesh) else D.curves).remove(me)
# 1. no handrails on the real cheek walls
for o in list(D.objects):
    if o.name.startswith('West railing') or o.name.startswith('Refinement Split entry West railing'): remove(o)
# 2. concrete retaining walls and walk
for n in ('Cheek_-1','Cheek_1','Cap_-1','Cap_1'):
    o=D.objects['HAAS_Detail_WestRetaining'+n]; o.data.materials.clear(); o.data.materials.append(concrete)
D.objects['HAAS_Detail_WestApproach'].data.materials[0]=walk
area=D.objects['Haas • west areaway planting and scored walk']; me=area.data
names=[m.name for m in me.materials]
bm=bmesh.new(); bm.from_mesh(me)
drop=[f for f in bm.faces if names[f.material_index] in('Haas • Boxwood','Haas • Foliage')]
bmesh.ops.delete(bm,geom=drop,context='FACES')
bm.to_mesh(me); bm.free()
xmax={p.index:max((area.matrix_world@me.vertices[v].co).x for v in p.vertices) for p in me.polygons}
me.materials.append(concrete); me.materials.append(walk)
ci,wi=len(me.materials)-2,len(me.materials)-1
for p in me.polygons:
    n=names[p.material_index]
    zmax=max((area.matrix_world@me.vertices[v].co).z for v in p.vertices)
    xmin=min((area.matrix_world@me.vertices[v].co).x for v in p.vertices)
    if n in('Limestone trim','HAAS_New_Bedford_Limestone'):
        p.material_index = wi if (zmax<0.1 and xmin<-31.3 and xmax[p.index]<-31.0) else ci
# 3. clipped hedges in two tiers on each side, with loose leaves
def hedge(name,x0,x1,y0,y1,z0,z1):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector(((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0)))
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=0.16,segments=3,affect='EDGES')
    for _ in range(4):
        long=[e for e in bm.edges if e.calc_length()>0.17]
        bmesh.ops.subdivide_edges(bm,edges=long,cuts=1,use_grid_fill=True)
    bmesh.ops.triangulate(bm,faces=bm.faces[:])
    bm.normal_update()
    for v in bm.verts:
        d=noise.noise(v.co*4.3)*0.06+noise.noise(v.co*11)*0.035
        v.co+=v.normal*d
    bm.normal_update()
    faces=bm.faces[:]; areas=[f.calc_area() for f in faces]
    leaves=[]
    for f in random.choices(faces,areas,k=int(sum(areas)*330)):
        a,b,c=[v.co for v in f.verts][:3]; r1=math.sqrt(random.random()); r2=random.random()
        p=a*(1-r1)+b*(r1*(1-r2))+c*(r1*r2)+f.normal*random.uniform(0.0,0.045)
        u=f.normal.orthogonal().normalized(); w=f.normal.cross(u)
        ang=random.uniform(0,6.283); u,w=u*math.cos(ang)+w*math.sin(ang), w*math.cos(ang)-u*math.sin(ang)
        u=(u+f.normal*random.uniform(-0.6,0.6)).normalized()
        leaves.append((p-u*0.045,p+w*0.024,p+u*0.045,p-w*0.024))
    for q in leaves:
        f=bm.faces.new([bm.verts.new(p) for p in q]); f.material_index=1 if random.random()<0.55 else 0
    me=D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(leafA); me.materials.append(leafB); add(name,me)
for side,(y0,y1) in (('south',(5.48,9.9)),('north',(14.05,18.42))):
    hedge('HAAS_West_Hedge_front_'+side,-31.05,-29.45,y0,y1,0.45,1.36)
    hedge('HAAS_West_Hedge_rear_'+side,-29.25,-26.55,y0+0.03,y1-0.03,0.9,1.93)
# 4. doorway: transom over two leaves with a narrow fixed light between them
for n in ('Glass','Mullions'): remove(D.objects['HAAS_Rebuild_WestDoor_'+n])
for o in list(D.objects):
    if o.name.startswith('HAAS_Detail_WestDoorKickPlate') or o.name.startswith('HAAS_Detail_WestDoorPull'): remove(o)
Y=lambda px:13.16-(px-265)/485*2.38
Z=lambda px:2.89-(px-85)/665*2.63
def pane(name,l,r,t,b,m,x=-25.93): box(name,(x,Y(r),Z(b)),(x+0.02,Y(l),Z(t)),m)
def bar(name,l,r,t,b,x=-26.04,depth=0.09): box(name,(x,Y(r),Z(b)),(x+depth,Y(l),Z(t)),frame,0.006)
for i,(l,r) in enumerate(((282,470),(482,540),(550,732))):
    for j,(t,b) in enumerate(((103,199),(211,303))):
        pane(f'HAAS_West_Transom_{i}_{j}',l-3,r+3,t-3,b+3,transom)
for i,(l,r) in enumerate(((265,282),(470,482),(540,550),(732,750))): bar(f'HAAS_West_Stile_{i}',l,r,85,750 if i in(0,3) else 303)
bar('HAAS_West_TransomHead',265,750,85,103); bar('HAAS_West_TransomMid',265,750,199,211); bar('HAAS_West_TransomBar',265,750,303,342,-26.07,0.12)
pane('HAAS_West_Sidelight',484,542,340,692,lit)
bar('HAAS_West_SidelightBase',475,550,692,750); bar('HAAS_West_SidelightLeft',475,485,342,692); bar('HAAS_West_SidelightRight',542,550,342,692)
for side,(l,r,gl,gr) in (('L',(265,475,316,444)),('R',(550,750,580,701))):
    pane(f'HAAS_West_Leaf{side}_Glass',gl-2,gr+2,363,692,lit)
    bar(f'HAAS_West_Leaf{side}_StileA',l,gl,342,750); bar(f'HAAS_West_Leaf{side}_StileB',gr,r,342,750)
    bar(f'HAAS_West_Leaf{side}_Top',gl,gr,342,365); bar(f'HAAS_West_Leaf{side}_Bottom',gl,gr,690,750)
    bar(f'HAAS_West_Leaf{side}_PushBar',gl,gr,556,570,-26.09,0.05)
box('HAAS_West_Pull_L',(-26.13,Y(466),Z(590)),(-26.08,Y(456),Z(520)),D.materials['Stainless.001'],0.008)
box('HAAS_West_Pull_R',(-26.13,Y(566),Z(590)),(-26.08,Y(556),Z(520)),D.materials['Stainless.001'],0.008)
def text(name,body,pos,size,m):
    cu=D.curves.new(name,'FONT'); cu.body=body; cu.size=size; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=0.002; cu.materials.append(m)
    o=add(name,cu); o.location=pos; o.rotation_euler=(math.radians(90),0,math.radians(-90)); return o
text('HAAS_West_DoorLettering','FELIX\nHAAS HALL',(-26.055,Y(380),Z(455)),0.085,white)
box('HAAS_West_AccessPlate',(-26.37,10.47,1.08),(-26.345,10.63,1.24),blue,0.004)
# 5. building sign in the north (left) planter
sy=14.75
for k,dy in enumerate((-0.42,0.42)):
    box(f'HAAS_West_SignPost_{k}',(-30.98,sy+dy-0.025,0.4),(-30.93,sy+dy+0.025,1.9),black)
box('HAAS_West_Sign_Panel',(-31.01,sy-0.52,1.44),(-30.97,sy+0.52,1.86),black,0.006)
box('HAAS_West_Sign_GoldBand',(-31.015,sy-0.52,1.86),(-30.965,sy+0.52,1.96),gold,0.006)
text('HAAS_West_Sign_Name','FELIX HAAS HALL',(-31.014,sy,1.68),0.105,white)
text('HAAS_West_Sign_Purdue','PURDUE UNIVERSITY',(-31.019,sy,1.91),0.062,black)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True,relative_remap=False)
