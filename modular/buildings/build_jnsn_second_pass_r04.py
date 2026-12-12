import bpy, json, math, os
from mathutils import Vector

ASSET_ID='massing_johnson_hall_of_nursing_jnsn_823fca7'
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
ASSET_PATH=os.path.join(ROOT,'modular','buildings',ASSET_ID+'.blend')
AUDIT=os.path.join(ROOT,'audit',ASSET_ID)
SOURCE=os.path.join(AUDIT,'sources','purdue_building_shapes_fid218_jnsn.json')
RENDER=os.path.join(AUDIT,'renders')
os.makedirs(RENDER,exist_ok=True)
COLLECTION_NAME='Asset_'+ASSET_ID
SCENE_NAME='Building_'+ASSET_ID

with open(SOURCE,encoding='utf-8-sig') as f:
    feature=json.load(f)['feature']
assert feature['attributes']['FID']==218 and feature['attributes']['BLDG_ABBR']=='JNSN'
assert feature['attributes']['BUILDING_N']=='Helen R. Johnson Hall Of Nursing'
raw=feature['geometry']['rings'][0]
ring=[((lon+86.9137)*111412.84*math.cos(math.radians(40.4274)),(lat-40.4274)*111040.0) for lon,lat in raw]
if ring and math.dist(ring[0],ring[-1])<1e-8: ring=ring[:-1]
clean=[]
for p in ring:
    if not clean or math.dist(p,clean[-1])>.01: clean.append(p)
if len(clean)>2 and math.dist(clean[0],clean[-1])<=.01: clean.pop()
ring=clean
assert len(ring)==12
area2=sum(ring[i][0]*ring[(i+1)%len(ring)][1]-ring[(i+1)%len(ring)][0]*ring[i][1] for i in range(len(ring)))
ccw=area2>0
ring_area=abs(area2)/2

# The manifest classifies JNSN as simple campus-coordinate massing. Preserve its ID,
# scene, collection and direct world-coordinate placement. Build only this building.
scene=bpy.data.scenes.get(SCENE_NAME) or bpy.context.scene
scene.name=SCENE_NAME
scene['building_id']=ASSET_ID
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob,do_unlink=True)
for child in list(scene.collection.children): scene.collection.children.unlink(child)
for col in list(bpy.data.collections):
    if col.users==0: bpy.data.collections.remove(col)
coll=bpy.data.collections.new(COLLECTION_NAME); scene.collection.children.link(coll)
rig=bpy.data.collections.new('Render_Setup_JNSN'); scene.collection.children.link(rig)

mats={}
def material(name,color,rough=.8,metal=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(*color,1); bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metal
    mats[name]=m; return m
brick=material('JNSN | brick (Purdue historic record)',(.40,.13,.085),.84)
glass=material('JNSN | upper ribbon glazing (2007 panorama)',(.035,.15,.20),.28,.08)
frame=material('JNSN | restrained ribbon separators',(.075,.09,.095),.55,.18)
roofmat=material('JNSN | flat roof membrane',(.22,.23,.23),.9)
parts=[]
def add_mesh(name,verts,faces,mat):
    me=bpy.data.meshes.new(name+' mesh'); me.from_pydata(verts,[],faces); me.materials.append(mat); me.update()
    ob=bpy.data.objects.new(name,me); coll.objects.link(ob); parts.append(ob); return ob

def add_box(name,center,dims,mat,angle=0.0):
    x,y,z=center; dx,dy,dz=[v/2 for v in dims]
    local=[(-dx,-dy,-dz),(dx,-dy,-dz),(dx,dy,-dz),(-dx,dy,-dz),(-dx,-dy,dz),(dx,-dy,dz),(dx,dy,dz),(-dx,dy,dz)]
    c,s=math.cos(angle),math.sin(angle)
    verts=[(x+u*c-v*s,y+u*s+v*c,z+w) for u,v,w in local]
    faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    ob=add_mesh(name,verts,faces,mat)
    uv=ob.data.uv_layers.new(name="UVMap")
    # Meter-scale facade UVs keep a common brick course elevation.
    for face in ob.data.polygons:
        coords=[ob.data.vertices[j].co for j in face.vertices]
        horizontal=(coords[1]-coords[0]).normalized()
        for i,co in zip(face.loop_indices,coords):
            uv.data[i].uv=(co.dot(horizontal),co.z)
    return ob

def extruded_footprint(name,poly,z0,z1,mat,top_mat=None):
    n=len(poly); verts=[(x,y,z0) for x,y in poly]+[(x,y,z1) for x,y in poly]
    # Cap uses the source outline as one n-gon. The ring is a valid, simple footprint.
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    ob=add_mesh(name,verts,faces,mat)
    if top_mat:
        ob.data.materials.append(top_mat)
        ob.data.polygons[1].material_index=1
    return ob

def outward(a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; length=math.hypot(dx,dy)
    return (dy/length,-dx/length) if ccw else (-dy/length,dx/length)
precast=material("JNSN exposed aggregate",(.65,.60,.52),.78)
warm=material("JNSN painted walls",(.78,.72,.62),.74)
vct=material("JNSN pale linoleum",(.49,.46,.396),.54)
steel=material("JNSN stainless and rail",(.42,.43,.44),.34,.62)
sable=material("JNSN black casework",(.064,.071,.075),.61)
maple=material("JNSN light wood",(.53,.32,.16),.49)
linen=material("JNSN white covers",(.86,.84,.76),.8)
teal=material("JNSN nursing lab blue",(.028,.24,.32),.48)
roofmat.diffuse_color=(.5,.48,.45,1)
roofmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.5,.48,.45,1)
lens=glass.node_tree.nodes["Principled BSDF"]
lens.inputs["Transmission Weight"].default_value=.80
lens.inputs["Roughness"].default_value=.08
lens.inputs["Base Color"].default_value=(.55,.63,.70,1)

# World-metre mortar courses and two subdued brick tones in the archive photos.
nodes=brick.node_tree.nodes
links=brick.node_tree.links
source=nodes.new("ShaderNodeTexCoord")
bond=nodes.new("ShaderNodeTexBrick")
bond.offset=.5
bond.offset_frequency=2
bond.inputs["Scale"].default_value=1
bond.inputs["Brick Width"].default_value=.203
bond.inputs["Row Height"].default_value=.0677
bond.inputs["Mortar Size"].default_value=.0047
bond.inputs["Mortar Smooth"].default_value=.0005
bond.inputs["Color1"].default_value=(.147,.057,.037,1)
bond.inputs["Color2"].default_value=(.31,.134,.078,1)
bond.inputs["Mortar"].default_value=(.49,.45,.39,1)
links.new(source.outputs["UV"],bond.inputs["Vector"])
shader=nodes.get("Principled BSDF")
links.new(bond.outputs["Color"],shader.inputs["Base Color"])
bump=nodes.new("ShaderNodeBump")
bump.invert=True
bump.inputs["Strength"].default_value=.28
bump.inputs["Distance"].default_value=.007
links.new(bond.outputs["Fac"],bump.inputs["Height"])
links.new(bump.outputs["Normal"],shader.inputs["Normal"])

nodes=precast.node_tree.nodes
links=precast.node_tree.links
shader=nodes.get("Principled BSDF")
source=nodes.new("ShaderNodeTexCoord")
aggregate=nodes.new("ShaderNodeTexNoise")
aggregate.inputs["Scale"].default_value=80
links.new(source.outputs["Object"],aggregate.inputs["Vector"])
ramp=nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position=.2
ramp.color_ramp.elements[0].color=(.23,.211,.185,1)
ramp.color_ramp.elements[1].position=.82
ramp.color_ramp.elements[1].color=(.67,.63,.56,1)
links.new(aggregate.outputs["Fac"],ramp.inputs["Fac"])
links.new(ramp.outputs["Color"],shader.inputs["Base Color"])
bump=nodes.new("ShaderNodeBump")
bump.inputs["Strength"].default_value=.17
bump.inputs["Distance"].default_value=.003
links.new(aggregate.outputs["Fac"],bump.inputs["Height"])
links.new(bump.outputs["Normal"],shader.inputs["Normal"])

# Each edge uses the validated FID 218 ring in existing campus coordinates.
def edge_box(name,i,s0,s1,z0,z1,depth,width,mat):
    if s1-s0<.003 or z1-z0<.003: return
    a,b=Vector(ring[i]),Vector(ring[(i+1)%len(ring)])
    t=(b-a).normalized(); n=Vector(outward(a,b))
    p=a+t*((s0+s1)/2)+n*depth
    return add_box(name,(p.x,p.y,(z0+z1)/2),(s1-s0,width,z1-z0),mat,math.atan2(t.y,t.x))

def face_band(i,name,z0,z1,depth,width,mat,openings=()):
    d=math.dist(ring[i],ring[(i+1)%len(ring)])
    stops=sorted({0,d,*[x for a,b,p,q in openings for x in (a,b)]})
    for a,b in zip(stops,stops[1:]):
        z=z0
        for p,q in sorted((p,q) for lo,hi,p,q in openings if lo<=(a+b)/2<=hi):
            edge_box(name,i,a,b,z,p,depth,width,mat);z=max(z,q)
        edge_box(name,i,a,b,z,z1,depth,width,mat)

precast_counts={0:16,1:4,5:2,6:16,7:4,11:2}
for i in range(len(ring)):
    d=math.dist(ring[i],ring[(i+1)%len(ring)])
    openings=[]
    depth=-.64 if i in precast_counts else -.17
    if i in (0,6):
        for x in (.22,.42,.62,.82):
            for j in (-1,0,1):
                c=x*d+j*.66
                openings.append((c-.19,c+.19,.71,3.08))
    if i in (1,7):
        depth=-1.45
        c=d*.55
        openings=[(c-.89,c+.89,.02,2.53)]
    if i==10:
        openings=[(d*f-.19,d*f+.19,.67,2.89) for f in (.28,.5,.72)]
    face_band(i,"JNSN ground brick",0,3.15,depth,.33,brick,openings)
    for a,b,lo,hi in openings:
        for x,y in ((a,a+.032),(b-.032,b)):
            edge_box("JNSN L1 bronze jamb",i,x,y,lo,hi,depth-.03,.065,frame)
        for z in (lo,hi-.036):
            edge_box("JNSN L1 bronze rail",i,a,b,z,z+.036,depth-.03,.065,frame)
        if hi-lo>2.4:
            c=(a+b)/2
            edge_box("JNSN entry meeting stile",i,c-.022,c+.022,lo,hi,depth-.03,.065,frame)

        edge_box("JNSN L1 vision pane",i,a+.033,b-.033,lo+.045,hi-.037,depth+.015,.029,glass)
    if i in (1,7):
        a=Vector(ring[i])
        add_box("JNSN arcade corner pier",(a.x,a.y,1.57),(.65,.65,3.14),brick)
    if i in precast_counts:
        count=precast_counts[i]
        s=.55 if count>=4 else .12
        pitch=(d-2*s)/count
        openings=[(s+j*pitch+.10,s+(j+1)*pitch-.10,4.95,5.83) for j in range(count)]
        face_band(i,"JNSN exposed aggregate upper wall",3.15,8.55,-.115,.23,precast,openings)
        for j in range(count+1):
            u=s+pitch*j
            edge_box("JNSN projecting fin",i,u-.089,u+.089,3.33,5.83,.08,.29,precast)
            if 0<j<count:
                edge_box("JNSN fascia sealant joint",i,u-.008,u+.008,5.83,8.49,.003,.008,frame)
        for a,b,lo,hi in openings:
            edge_box("JNSN recessed upper glazing",i,a,b,lo,hi,-.153,.046,glass)
            for z in (lo,hi):
                edge_box("JNSN bronze head and sill",i,a,b,z-.023,z+.023,-.114,.063,frame)
            edge_box("JNSN sill angle",i,a-.035,b+.035,lo-.06,lo-.025,-.057,.25,precast)
    else:
        openings=[(d*.5-.83,d*.5+.83,4.95,5.83)] if i==10 and d>2.3 else []
        face_band(i,"JNSN raised brick core",3.15,8.95,-.182,.36,brick,openings)
        edge_box("JNSN soldier belt",i,0,d,2.85,3.15,.016,.042,brick)
        for a,b,lo,hi in openings:
            edge_box("JNSN brick core window",i,a,b,lo,hi,-.19,.052,glass)

# Ground and roof follow the same registered polygon. L2 slab holes are
# subtracted using actual volumes before saving so stair paths remain open.
extruded_footprint("JNSN light membrane roof",ring,7.86,8.135,roofmat)
extruded_footprint("JNSN Ground slab",ring,0,.02,vct)
deck=extruded_footprint("JNSN L2 slab",ring,3.15,3.45,precast)
origin=Vector((-176.384,226.407))
uaxis=Vector((.632104,-.774883))
vaxis=Vector((.774883,.632104))
angle=math.atan2(uaxis.y,uaxis.x)
def uv(name,a,b,c,d,lo,hi,mat):
    p=origin+uaxis*((a+c)/2)+vaxis*((b+d)/2)
    return add_box(name,(p.x,p.y,(lo+hi)/2),(c-a,d-b,hi-lo),mat,angle)

staircores=[(-2.24,8.31,2.78,11.35),(28.90,16.79,34.82,20.19)]
def hole(a,b,c,d):
    tool=uv("stair/elevator cutter",a,b,c,d,2.9,3.75,precast)
    bpy.context.view_layer.objects.active=deck
    cut=deck.modifiers.new("Turn and lift opening","BOOLEAN")
    cut.object=tool
    cut.operation="DIFFERENCE"
    bpy.ops.object.modifier_apply(modifier=cut.name)
    parts.remove(tool)
    bpy.data.objects.remove(tool,do_unlink=True)
for a,b,c,d in staircores:
    hole(a+.07,b+.07,c-.07,d-.07)
    mid=(b+d)*.5
    start=a+1.05
    far=c-.94
    r=(3.45-.02)*.5
    h=.02+r
    uv("JNSN stair intermediate landing",far,b+.09,c-.07,d-.09,h-.16,h,precast)
    uv("JNSN stair floor landing",a+.07,b+.09,start,d-.09,3.30,3.45,precast)
    for x,y,p,q,z0,z1 in ((start,far,b+.10,mid-.025,.02,h),(far,start,mid+.025,d-.10,h,3.45)):
        for j in range(9):
            t=(y-x)/9
            z=z0+(z1-z0)*(j+1)/9
            lo,hi=sorted((x+j*t,x+(j+1)*t))
            uv("JNSN stair concrete tread",lo,p,hi,q,z-.195,z,precast)
            if j%2==0:
                uv("JNSN bronzed guard post",lo,p-.02,lo+.035,p+.02,z,z+.93,steel)
            uv("JNSN bronzed guard cap",lo,p-.025,hi,p+.026,z+.905,z+.955,steel)
hole(29.70,14.35,32.49,16.59)

def room(name,a,b,c,d,m,z,door):
    h=z+2.71
    for u in (a,c):
        uv(name+" side partition",u-.046,b,u+.046,d,z,h,warm)
    uv(name+" rear partition",a,b-.049,c,b+.049,z,h,warm)
    uv(name+" door jamb wall",a,d-.049,door-.47,d+.049,z,h,warm)
    uv(name+" door jamb wall",door+.47,d-.049,c,d+.049,z,h,warm)
    uv(name+" transom wall",door-.47,d-.049,door+.47,d+.049,z+2.12,h,warm)
    uv(name+" ceiling",a,b,c,d,h,h+.025,linen)

def light(name,u,v,z,energy):
    p=origin+uaxis*u+vaxis*v
    d=bpy.data.lights.new(name,"AREA")
    d.energy,d.size,d.color=energy,1.4,(1,.945,.85)
    ob=bpy.data.objects.new(name,d)
    coll.objects.link(ob)
    ob.location=(p.x,p.y,z)
    ob.visible_camera=False

labs=[(-2.33,20.34,4.80,24.69),(-2.33,14.16,4.28,18.08),(5.11,22.62,10.06,26.30),
      (12.08,22.62,16.17,26.30),(16.28,22.62,20.37,26.30)]
for i,(a,b,c,d) in enumerate(labs,1):
    name=f"JNSN Simulation {i}"
    u=a+.94; v=(b+d)*.5
    room(name,a,b,c,d,teal,.02,c-.84)
    uv(name+" hospital bed frame",u-.50,v-.62,u+.50,v+1.60,.22,.56,steel)
    uv(name+" hospital mattress",u-.47,v-.61,u+.47,v+1.57,.56,.76,linen)
    uv(name+" bed cover",u-.47,v+.02,u+.47,v+1.53,.755,.789,teal)
    uv(name+" pillow",u-.42,v-.58,u+.42,v-.17,.758,.852,linen)
    uv(name+" bed head board",u-.51,v-.675,u+.51,v-.605,.32,1.07,teal)
    for x in (-.39,.39):
        for y in (-.50,1.48):
            uv(name+" bed foot",u+x-.041,v+y-.036,u+x+.041,v+y+.036,.02,.25,steel)
    uv(name+" equipment cart",u+.88,v-.56,u+1.43,v-.16,.12,.92,steel)
    uv(name+" monitor",u+.91,v-.48,u+1.41,v-.43,1.03,1.36,sable)
    uv(name+" operator counter",c-.64,b+.11,c-.09,b+1.6,.02,.88,maple)
    uv(name+" maple headwall",u-.71,b+.046,u+1.05,b+.12,1.14,1.65,maple)
    uv(name+" wall mounted monitor",u-.27,b+.122,u+.39,b+.217,1.77,2.25,sable)
    uv(name+" bedside casework",u+.65,b+.14,u+1.17,b+.59,.08,.95,maple)
    uv(name+" bedside cabinet top",u+.63,b+.115,u+1.19,b+.62,.95,.981,warm)
    for side in (-1,1):
        x=u+side*.495
        uv(name+" bed rail",x-.027,v-.32,x+.027,v+.88,.88,.927,steel)
        for y in (v-.31,v+.43,v+.86):
            uv(name+" bed rail support",x-.024,y-.024,x+.024,y+.024,.70,.924,steel)
    pulse=material(name+" monitor waveform",(.028,.35,.11),.45)
    shader=pulse.node_tree.nodes["Principled BSDF"]
    shader.inputs["Emission Color"].default_value=(.011,.53,.13,1)
    shader.inputs["Emission Strength"].default_value=1.1
    for idx,(f,h) in enumerate(zip((.0,.05,.11,.15,.17,.19,.23,.28,.36,.42,.55),(.0,.0,.015,.082,-.065,.004,0,.025,0,0,.008))):
        x=u-.24+f
        uv(name+" simulated monitor trace",x,b+.219,x+.027,b+.224,1.96+h,1.968+h,pulse)
    for x in (u-.34,u-.16,u+.04,u+.23):
        uv(name+" headwall connector",x-.034,b+.13,x+.034,b+.16,1.31,1.40,teal)
    light(name+" panel",(a+c)/2,(b+d)/2,2.68,125)

for i in range(10):
    a=5.15+i*2.14
    c=a+2.1
    for b,d in ((1.10,7.91),(20.31,26.27)):
        room("JNSN estimated faculty suite",a,b,c,d,maple,3.45,a+.69)
        uv("JNSN faculty desk",a+.22,b+.46,c-.21,b+1.24,4.19,4.245,maple)
        for x in (a+.29,c-.29):
            uv("JNSN faculty desk leg",x-.04,b+.54,x+.04,b+1.18,3.45,4.19,steel)
        uv("JNSN faculty screen",a+.41,b+.65,a+1.13,b+.70,4.35,4.75,sable)
        light("JNSN office troffer",(a+c)/2,(b+d)/2,6.12,69)
for z in (.02,3.45):
    for a in (5.6,9.3,13,16.7,20.4,24.1):
        light("JNSN corridor panel",a,9.14,z+2.66,90)
    for y in (14.31,16.65):
        uv("JNSN elevator shaft wall",29.66,y-.055,32.56,y+.055,z,z+2.70,precast)
    uv("JNSN elevator pair",29.68,14.45,29.73,16.52,z,z+2.14,steel)
    uv("JNSN elevator door seam",29.666,15.46,29.672,15.476,z+.025,z+2.13,sable)

for x,y,wx,wy in ((-149.2,212.3,3.2,1.8),(-151.2,212.4,.91,.91),(-147.5,214.72,.48,.62)):
    add_box("JNSN surveyed roof equipment",(x,y,8.61),(wx,wy,.95),steel,angle)

anchor=bpy.data.objects.new("AssetRoot_"+ASSET_ID,None)
coll.objects.link(anchor)
for ob in list(coll.all_objects):
    if ob and ob!=anchor:
        ob.parent=anchor
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=ASSET_PATH,compress=True)
