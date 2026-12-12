"""NACC R04 reconstruction carried in the tracked FID 927 asset local frame."""
from collections import defaultdict
import hashlib
import math
from pathlib import Path

import bpy
from mathutils import Vector

base=Path(bpy.data.filepath)
target=Path(__file__).resolve().parent
expected="e442e099cf94dde2b0d95f87e336ac550daf3445c56a3129c078ae64657e3305"
if hashlib.sha256(base.read_bytes()).hexdigest()!=expected:
    raise ValueError("Open the exact tracked NACC asset")
asset=bpy.data.collections["Asset_native_american_educational_and_cultural_center_nacc"]
old=bpy.data.objects["native_american_educational_and_cultural_center_nacc_official_GIS_wall_shell"]
source_ring=[tuple(v.co[:2]) for v in old.data.vertices if abs(v.co.z+2.35)<.0001]
assert len(source_ring)==20
for ob in list(asset.all_objects):
    if not ob.name.startswith(("NACC_detached_single_car","NACC_garage_")):
        bpy.data.objects.remove(ob,do_unlink=True)
for c in list(asset.children):
    if not c.all_objects:
        bpy.data.collections.remove(c)
root=bpy.data.objects.new("AssetRoot",None)
asset.objects.link(root)
for ob in asset.objects:
    if ob!=root:
        ob.parent=root

col=asset
groups=defaultdict(lambda:([],[]))
cube_faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
f1=.76
f2=3.59
eave=6.16
ridge=8.57

def material(name,color,rough=.7,met=0,trans=0,emit=0):
    m=bpy.data.materials.new("NACC "+name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=rough
    p.inputs["Metallic"].default_value=met
    p.inputs["Emission Color"].default_value=(*color,1)
    p.inputs["Emission Strength"].default_value=emit
    p.inputs["Transmission Weight"].default_value=trans
    return m

siding=material("Ivory lap siding",(.66,.63,.54))
trim=material("Cream painted millwork",(.79,.75,.66))
plaster=material("Warm interior wall",(.65,.61,.54))
white=material("Painted interior trim",(.82,.77,.69))
roof=material("Charcoal-brown composition shingle",(.12,.106,.087),.79)
masonry=material("Dark weathered foundation",(.105,.082,.062),.87)
steps=material("Weathered entry concrete",(.212,.174,.135),.85)
porch=material("Light cedar porch floor",(.31,.23,.15),.57)
brick=material("Soot-darkened chimney brick",(.15,.091,.059),.84)
glass=material("Clear residential vision glass",(.96,.98,.99),.037,0,1)
wood=material("Warm finished oak",(.25,.13,.064),.43)
cased=material("Dark stained furniture wood",(.13,.073,.041),.44)
painted=material("Blue-gray library casework",(.18,.23,.26),.58)
navy=material("Soft deep blue upholstery",(.035,.064,.10),.78)
sand=material("Neutral flax cushions",(.41,.37,.29),.85)
metal=material("Black field fixtures",(.028,.029,.030),.38,.5)
brass=material("Antique sign lettering",(.37,.25,.115),.37,.63)
lamp=material("Even warm hood light",(.96,.86,.66),.47,0,0,2.2)
paper=material("Warm archival book covers",(.53,.405,.29))
linen=material("White fabric window shade",(.65,.63,.55),.92)
fern=material("Muted green upholstery",(.115,.17,.105),.80)

def surfacing(m,colors,spacing,direction="Z"):
    nodes=m.node_tree.nodes
    links=m.node_tree.links
    coord=nodes.new("ShaderNodeTexCoord")
    wave=nodes.new("ShaderNodeTexWave")
    wave.bands_direction=direction
    wave.inputs["Scale"].default_value=math.tau/(spacing*20)
    wave.wave_profile="SAW"
    ramp=nodes.new("ShaderNodeValToRGB")
    for i,(at,c) in enumerate(colors):
        element=ramp.color_ramp.elements[i] if i<2 else ramp.color_ramp.elements.new(at)
        element.position=at
        element.color=(*c,1)
    links.new(coord.outputs["Object"],wave.inputs["Vector"])
    links.new(wave.outputs["Fac"],ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"],nodes.get("Principled BSDF").inputs["Base Color"])
    bump=nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value=.32
    bump.inputs["Distance"].default_value=.006
    links.new(wave.outputs["Fac"],bump.inputs["Height"])
    links.new(bump.outputs["Normal"],nodes.get("Principled BSDF").inputs["Normal"])

surfacing(siding,[(0,(.51,.47,.38)),(.07,(.74,.70,.61)),(.9,(.69,.65,.56)),(1,(.51,.47,.38))],.217)
surfacing(roof,[(0,(.071,.062,.053)),(.10,(.145,.124,.102)),(.80,(.118,.103,.086)),(1,(.081,.070,.060))],.095,"Y")
surfacing(wood,[(0,(.15,.066,.025)),(.23,(.26,.134,.060)),(1,(.19,.093,.038))],.157,"Y")
surfacing(brick,[(0,(.39,.34,.26)),(.1,(.19,.112,.071)),(.94,(.13,.082,.052)),(1,(.34,.28,.22))],.073)

def mesh(name,vertices,faces,mat,collection=None):
    data=bpy.data.meshes.new(name)
    data.from_pydata(vertices,[],faces)
    data.update()
    data.materials.append(mat)
    ob=bpy.data.objects.new(name,data)
    (collection or col).objects.link(ob)
    ob.parent=root
    return ob

def rect(x0,x1,y0,y1):
    return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]

def volume(name,polygon,z0,z1,mat):
    if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(polygon,polygon[1:]+polygon[:1]))<0:
        polygon=list(reversed(polygon))
    n=len(polygon)
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return mesh(name,[(x,y,z) for z in (z0,z1) for x,y in polygon],faces,mat)

def add(name,v,f,m):
    vv,ff=groups[col,name,m]
    n=len(vv)
    vv.extend(v)
    ff.extend(tuple(n+i for i in face) for face in f)

def box(name,x0,x1,y0,y1,z0,z1,m):
    if x1>x0 and y1>y0 and z1>z0:
        add(name,[(x,y,z) for z in (z0,z1) for x,y in rect(x0,x1,y0,y1)],cube_faces,m)

def rod(name,p,q,d,mat):
    a,b=Vector(p),Vector(q)
    rot=Vector((0,0,1)).rotation_difference(b-a)
    corners=[rot@Vector((x*d/2,y*d/2,0)) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
    add(name,[tuple(r+c) for r in (a,b) for c in corners],cube_faces,mat)

def cylinder(name,p,r,h,m,n=20):
    x,y,z=p
    v=[(x+r*math.cos(i*math.tau/n),y+r*math.sin(i*math.tau/n),z+dz) for dz in (0,h) for i in range(n)]
    f=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]
    f.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    add(name,v,f,m)

def sub(ob,helper):
    m=ob.modifiers.new("Architectural opening","BOOLEAN")
    m.object=helper
    m.solver="EXACT"
    bpy.context.view_layer.objects.active=ob
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(helper,do_unlink=True)
    assert ob.data.polygons,ob.name

def area(name):
    c=bpy.data.collections.new(name)
    asset.children.link(c)
    return c

def illuminate(name,x,y,z,size,power):
    light=bpy.data.lights.new(name,"AREA")
    light.energy=power
    light.shape="DISK"
    light.size=size
    light.color=(1,.91,.77)
    ob=bpy.data.objects.new(name,light)
    col.objects.link(ob)
    ob.parent=root
    ob.location=(x,y,z)

def strip(name,axis,k,u0,u1,z0,z1,m,th=.20):
    if axis=="x":
        box(name,u0,u1,k-th/2,k+th/2,z0,z1,m)
    else:
        box(name,k-th/2,k+th/2,u0,u1,z0,z1,m)

def solid_wall(name,axis,k,u0,u1,z0,z1,holes=(),m=siding,th=.24):
    plan=rect(u0,u1,k-th/2,k+th/2) if axis=="x" else rect(k-th/2,k+th/2,u0,u1)
    wall=volume(name,plan,z0,z1,m)
    for a,b,low,high in holes:
        cut=rect(a,b,k-th,k+th) if axis=="x" else rect(k-th,k+th,a,b)
        sub(wall,volume("Temporary wall opening",cut,low,high,plaster))
    return wall

def sash(name,axis,k,u,width,sill,head,s=1,upper_div=True):
    a,b=u-width/2,u+width/2
    outer=.029 if width<.64 else .074
    for lo,hi in ((a-outer,a+.047),(b-.047,b+outer)):
        strip(name+" white sash casing",axis,k+.107*s,lo,hi,sill+.050,head-.048,trim,.103)
    for z0,z1 in ((sill-.070,sill+.05),(head-.048,head+.072)):
        strip(name+" white sash casing",axis,k+.107*s,a-outer,b+outer,z0,z1,trim,.103)
    strip(name+" double hung glass",axis,k+.023*s,a+.04,b-.04,sill+.045,head-.042,glass,.015)
    mid=(sill+head)*.5
    strip(name+" meeting rail",axis,k+.094*s,a+.035,b-.035,mid-.028,mid+.028,trim,.070)
    if upper_div:
        for u in (u-width*.155,u+width*.155):
            strip(name+" fine upper sash divisions",axis,k+.091*s,u-.012,u+.012,mid+.024,head-.044,trim,.038)

foundation=volume("NACC exact FID927 foundation perimeter",source_ring,.013,.46,masonry)
foundation["GIS_FID"]=927
foundation["Registered vertices"]=20
west,east,back,front=-4.563,5.004,-4.729,4.611
north=[
    (-2.25,1.31,.735,3.20),
    (.06,.82,1.27,2.82),(1.02,.82,1.27,2.82),(1.97,.82,1.27,2.82),(2.93,.82,1.27,2.82),
    (-2.28,.95,4.19,5.69),(.32,.95,4.19,5.69),(2.91,.95,4.19,5.69),
]
wall=solid_wall("NACC Fifth Street main north wall","x",front,west,east,.39,eave,
           [(u-w/2,u+w/2,z0,z1) for u,w,z0,z1 in north])
for idx,(u,w,low,high) in enumerate(north[1:],1):
    sash("Fifth Street N%02d"%idx,"x",front,u,w,low,high)
for a,b in ((-.46,-.34),(3.40,3.58)):
    strip("Four-sash group continuous surround","x",front+.12,a,b,1.16,2.93,trim,.109)
for low,high in ((1.15,1.26),(2.82,2.95)):
    strip("Four-sash group header and sill","x",front+.13,-.46,3.58,low,high,trim,.115)

south=[(-3.24,.95,1.35,2.74),(1.42,.95,1.30,2.79),(3.65,.97,1.30,2.79),
       (-2.85,.97,4.22,5.65),(.35,.97,4.22,5.65),(3.38,.96,4.22,5.65)]
solid_wall("NACC parking side south wall","x",back,west,east,.39,eave,
    [(u-w/2,u+w/2,z0,z1) for u,w,z0,z1 in south]+[(-1.45,.31,.738,2.93)])
for idx,(u,w,low,high) in enumerate(south):
    sash("Parking side inferred sash %02d"%idx,"x",back,u,w,low,high,-1)

sides={
    "West alley":(west,-1,[(-3.68,.89,.74,2.85),(0,.94,.74,2.98),(-2.39,.89,4.23,5.63),(1.23,.94,4.23,5.63)]),
    "East University":(east,1,[(.28,1.15,.735,2.98),(.16,1.03,3.585,5.61),(3.39,.88,4.22,5.63)])}
for name,(x,sign,openings) in sides.items():
    solid_wall("NACC "+name+" wall","y",x,back,front,.39,eave,
              [(u-w/2,u+w/2,lo,hi) for u,w,lo,hi in openings])
    for i,(u,w,z0,z1) in enumerate(openings):
        if z0>4:
            sash(name+" estimated upper sash "+str(i),"y",x,u,w,z0,z1,sign)

# Closed sloping house roof and its short returns. The ridge height and clipped end
# lengths are inferred from the front photograph and roof orthophoto.
r0,r1=-4.93,5.37
f,b=4.96,-5.03
p=[(r0,b,eave),(r1,b,eave),(r1,f,eave),(r0,f,eave),(r0+.57,-.05,ridge),(r1-.57,-.05,ridge)]
mesh("Broad long-ridge dark roof",p+[(x,y,z-.13) for x,y,z in p],
     [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(6,10,11,7),(7,11,8),(8,11,10,9),(9,10,6),
      (0,6,7,1),(1,7,8,2),(2,8,9,3),(3,9,6,0)],roof)
for y in (b,f):
    box("Continuous thin eave fascia",r0,r1,y-.087,y+.087,eave-.16,eave+.018,trim)
for x in (r0,r1):
    box("Roof return fascia",x-.086,x+.086,b,f,eave-.145,eave+.02,trim)
for i in range(17):
    x=-4.55+i*.59
    box("Fifth eave small exposed rafter tails",x-.035,x+.038,4.60,4.93,6.018,6.139,trim)
box("Central brick chimney",-.37,.49,-.12,.63,7.2,9.37,brick)
box("Chimney cap",-.43,.56,-.18,.68,9.34,9.45,masonry)
for x in (-2.87,-1.61,1.52,2.74):
    seat=ridge-(ridge-eave)*(.475+.05)/(f+.05)
    box("Small north roof vent cap",x-.14,x+.14,.36,.59,seat-.022,seat+.085,roof)

def glazed_wing():
    x0,x1,y0,y1=-8.31,-4.56,-2.225,2.074
    for yy,sign in ((y1,1),(y0,-1)):
        strip("Enclosed porch lower brick knee wall","x",yy,x0,x1,.40,.765,masonry,.19)
        for x in (x0+.10,x0+1.04,x0+2.05,x0+3.05,x1-.069):
            strip("Enclosed porch cream mullions","x",yy,x-.045,x+.045,.758,2.83,trim,.145)
        for z in (.78,1.42,2.77):
            strip("Enclosed porch horizontal sash rails","x",yy,x0,x1,z-.044,z+.044,trim,.139)
        strip("Enclosed porch vision panels","x",yy-.025*sign,x0+.05,x1-.045,.82,2.74,glass,.019)
    for y in (y0+.068,-.74,.68,y1-.08):
        strip("Porch west return posts","y",x0,y-.045,y+.045,.72,2.85,trim,.135)
    strip("Porch west glazing","y",x0+.055,y0+.064,y1-.06,.83,2.72,glass,.016)
    strip("Porch west rail","y",x0,y0,y1,1.37,1.46,trim,.148)
    strip("Porch west knee wall","y",x0,y0,y1,.45,.77,masonry,.16)
    geom=[(x0-.19,y0-.19,2.83),(x1+.073,y0-.19,3.05),(x1+.073,y1+.20,3.05),(x0-.19,y1+.20,2.83)]
    mesh("Low glazed wing dark roof cover",geom,[(0,1,2,3)],roof)
    box("Porch north overhanging fascia",x0-.20,x1+.07,y1+.115,y1+.205,2.79,2.91,trim)

glazed_wing()
# Purdue's official 2020 tour (00:13–00:16) exposes the east projection.
# It is two storeys, including a narrow clerestory row above the longer lower sash bank.
for yy,sgn in ((2.326,1),(-2.622,-1)):
    framed=[(5.69,.80,1.25,2.79),(6.83,.83,1.25,2.79),
            (5.48,.50,4.97,5.79),(6.05,.50,4.97,5.79),(6.62,.50,4.97,5.79),(7.19,.50,4.97,5.79)]
    solid_wall("NACC east two-story return wall","x",yy,east,7.897,.39,6.10,
               [(u-w/2,u+w/2,z0,z1) for u,w,z0,z1 in framed])
    for i,(u,w,lo,hi) in enumerate(framed):
        sash("East projection return sash "+str(i),"x",yy,u,w,lo,hi,sgn,i<2)
east_bank=[(y,.80,1.24,2.82) for y in (-1.82,-.88,.06,1.0)]
east_bank.extend((y,.50,4.97,5.83) for y in (-1.99,-1.40,-.81,-.22,.37,.96,1.55))
solid_wall("East projection end wall","y",7.897,-2.622,2.326,.39,6.1,
          [(u-w/2,u+w/2,z0,z1) for u,w,z0,z1 in east_bank])
for i,(u,w,lo,hi) in enumerate(east_bank):
    sash("East projection facing University sash "+str(i),"y",7.897,u,w,lo,hi,1,i<4)
mesh("Shed roof of eastern two-story projection",[(east-.11,-2.82,6.49),(8.15,-2.82,6.13),
      (8.15,2.54,6.13),(east-.11,2.54,6.49)],[(0,1,2,3)],roof)
box("Eastern white eave fascia",8.09,8.18,-2.84,2.55,6.00,6.14,trim)
for y in (2.326,-2.622):
    end=[(east-.04,y,6.055),(7.90,y,6.055),(7.90,y,6.159),(east-.04,y,6.478)]
    mesh("East projection roof cheek siding",end,[(0,1,2,3)],siding)

# Fifth Street enclosed gabled entrance, located on the registered north bump.
x0,x1,north_end=-3.494,-.996,5.978
xc=(x0+x1)*.5
gap=.54
spring=2.61
def arch(poly_center,rad,base,arch_spring):
    return [(poly_center-rad,base),(poly_center+rad,base),
            *[(poly_center+rad*math.cos(i*math.pi/24),arch_spring+rad*math.sin(i*math.pi/24)) for i in range(25)]]
def north_profile(name,profile,y0,y1,mat):
    n=len(profile)
    faces=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return mesh(name,[(x,y,z) for y in (y0,y1) for x,z in profile],faces,mat)
nw=solid_wall("NACC Fifth Street gabled entry wall","x",north_end,x0,x1,.42,3.22,th=.19)
sub(nw,north_profile("Temporary arched entry opening",arch(xc,gap,.738,spring),north_end-.27,north_end+.27,plaster))
for x in (x0,x1):
    solid_wall("Enclosed porch cheek wall","y",x,front-.04,north_end,.43,3.22,th=.176)
north_profile("Clapboard entrance gable",[(x0,3.19),(x1,3.19),(xc,4.05)],north_end-.12,north_end+.098,siding)
for xx in (x0-.14,x1+.14):
    rod("Fifth Street gable painted rake",(xx,north_end+.19,3.15),(xc,north_end+.19,4.08),.105,trim)
    r=[(xx,front-.13,3.18),(xc,front-.13,4.08),(xc,north_end+.23,4.08),(xx,north_end+.23,3.18)]
    mesh("Shingled entrance gable slope",r,[(0,1,2,3)],roof)
    rod("Painted narrow porch bracket",(xx+.13 if xx<xc else xx-.13,north_end+.086,2.94),
        (xx+.13 if xx<xc else xx-.13,north_end+.19,3.25),.071,trim)
for j in range(24):
    a,b=j*math.pi/24,(j+1)*math.pi/24
    rod("Arched cream door lintel",(xc+(gap+.034)*math.cos(a),north_end+.122,spring+(gap+.034)*math.sin(a)),
        (xc+(gap+.034)*math.cos(b),north_end+.122,spring+(gap+.034)*math.sin(b)),.075,trim)
for x in (xc-gap,xc+gap):
    rod("Cream arched door jamb", (x,north_end+.13,.751),(x,north_end+.13,spring+.011),.076,trim)
north_profile("Fifth front arched storm door vision",arch(xc,gap-.07,1.32,spring-.032),
              north_end-.011,north_end+.006,glass)
for z0,z1 in ((.79,1.34),(1.86,1.91)):
    box("Fifth entry storm door rails",xc-gap+.038,xc+gap-.038,north_end-.029,north_end+.025,z0,z1,trim)
box("Fifth entry lock handle",xc+.43,xc+.47,north_end+.025,north_end+.083,1.60,1.73,brass)
box("Five-step Fifth Street landing",x0-.048,x1+.048,north_end-.38,north_end+.51,.39,f1,steps)
for i in range(5):
    y=north_end+.49+i*.314
    top=f1-(i+1)*(.76/6)
    box("Fifth Street large entry steps",xc-1.02,xc+1.02,y,y+.314,.013,top,steps)
box("North vestibule floor",x0+.075,x1-.074,front-.218,north_end+.123,.608,f1,porch)

def label(name,body,pos,rotation,height,mat):
    data=bpy.data.curves.new(name,"FONT")
    data.body=body
    data.align_x="CENTER"
    data.size=height
    data.extrude=.004
    obj=bpy.data.objects.new(name,data)
    col.objects.link(obj)
    obj.parent=root
    obj.location=pos
    obj.rotation_euler=rotation
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.convert(target="MESH")

label("Fifth street 903 address","903",(xc,north_end+.132,3.162),(math.pi/2,0,math.pi),.14,metal)
plaque=[(3.69,1.91),(4.73,1.91),(4.73,2.63),(4.64,2.72),(3.79,2.72),(3.69,2.63)]
north_profile("Black campus center wall plaque",plaque,front+.131,front+.159,metal)
for i,title in enumerate(("NATIVE AMERICAN","EDUCATIONAL","AND","CULTURAL CENTER")):
    label("Center plaque lettering "+str(i),title,(4.21,front+.16,2.56-.14*i),(math.pi/2,0,math.pi),.080,trim)

# The gravel-parking entrance faces south. The service route stays independent,
# ending at the retained Room 110 porch on the west alley side.
secx=-.55
for x in (-1.60,.492):
    solid_wall("Parking entry bump cheek","y",x,-5.591,back,.43,3.19,th=.16)
solid_wall("Parking accessible north-bound door wall","x",-5.590,-1.60,.49,.41,3.19,[(-1.12,.04,.738,2.88)])
sash("Parking-lot accessible door vision","x",-5.59,secx,1.16,.76,2.87,-1,False)
mesh("Parking accessible vestibule shed roof",[(-1.76,-5.81,3.17),(.66,-5.81,3.17),(.66,back+.18,3.35),(-1.76,back+.18,3.35)],[(0,1,2,3)],roof)
box("Accessible level landing",-1.49,.57,-6.87,-5.29,.60,f1,porch)
box("Accessible vestibule clear threshold",-1.07,.04,-5.64,-5.48,.64,f1,porch)
# Ramp follows the long drive edge to the east, matching the south lot orientation.
ramp=rect(.47,8.08,-6.89,-5.65)
add("Parking access sloped ramp",[(x,y,.024) for x,y in ramp]+
    [(x,y,z) for (x,y),z in zip(ramp,(.76,.055,.055,.76))],cube_faces,porch)
for y in (-6.90,-5.63):
    rod("Ramp continuously sloped side rails",(.47,y,1.62),(8.08,y,.915),.057,trim)
    for i in range(7):
        x=.48+i*7.56/6
        z=.76-(x-.47)/7.61*(.76-.055)
        rod("Ramp handrail posts",(x,y,z),(x,y,z+.858),.052,trim)
box("Room 110 rear alley porch deck",west-1.91,west+.17,-4.89,-2.62,.55,f1,porch)
for y in (-4.78,-2.75):
    box("Alley porch painted supporting columns",west-1.83,west-1.69,y-.071,y+.071,.75,3.14,trim)
mesh("Low covered Room 110 alley porch",[(-6.49,-5.04,3.13),(west+.05,-5.04,3.34),
      (west+.05,-2.54,3.34),(-6.49,-2.54,3.13)],[(0,1,2,3)],roof)
sash("Alley kitchen door vision","y",west,-3.68,.89,.76,2.85,-1,False)
for i in range(3):
    x=west-1.91-(i+1)*.28
    box("Alley porch wood steps",x,x+.28,-4.42,-3.06,.03,.586-i*.177,porch)

def partition(name,axis,k,start,end,z,top,doors=(),mat=plaster):
    left=start
    for a,b in doors:
        strip(name,axis,k,left,a,z,top,mat,.136)
        strip(name,axis,k,a,b,z+2.075,top,mat,.136)
        for t in (a,b):
            strip(name+" opening casing",axis,k,t-.027,t+.027,z,z+2.08,white,.159)
        left=b
    strip(name,axis,k,left,end,z,top,mat,.136)

def stair(name,x0,x1,start,end,z0,z1,rails=True):
    count=round((z1-z0)/.18)
    rise=(z1-z0)/count
    run=(end-start)/count
    for i in range(count):
        a=start+i*run
        b=a+run
        low=min(a,b)
        high=max(a,b)
        z=z0+(i+1)*rise
        box(name+" individual wood treads",x0,x1,low,high,z-rise-.035,z,wood)
        box(name+" visible edge nosings",x0-.018,x1+.018,low-.025,low+.063,z-.037,z,cased)
        if rails:
            x=x1-.05
            rod(name+" newel and slim balusters",(x,(a+b)*.5,z),(x,(a+b)*.5,z+.86),.028,white)
    if rails:
        rod(name+" oak handrail",(x1-.05,start,z0+.865),(x1-.05,end,z1+.865),.049,cased)

def table(name,x,y,z,w,d,finish=wood):
    box(name,x-w/2,x+w/2,y-d/2,y+d/2,z+.704,z+.766,finish)
    for xx in (x-w/2+.105,x+w/2-.105):
        for yy in (y-d/2+.10,y+d/2-.10):
            box(name,xx-.040,xx+.04,yy-.04,yy+.04,z+.019,z+.73,cased)

def chair(name,x,y,z,m,face=1,w=.55):
    box(name,x-w/2,x+w/2,y-.24,y+.24,z+.419,z+.489,m)
    box(name,x-w/2+.036,x+w/2-.036,y+face*.192-.04,y+face*.192+.04,z+.485,z+.90,m)
    for xx in (x-w/2+.07,x+w/2-.07):
        for yy in (y-.16,y+.16):
            rod(name+" wooden legs",(xx,yy,z+.009),(xx,yy,z+.441),.039,cased)

def sofa(name,x,y,z,w,d,m,face=1):
    box(name,x-w/2,x+w/2,y-d/2,y+d/2,z+.092,z+.337,cased)
    for j in range(3):
        a=x-w/2+.07+j*(w-.14)/3
        b=a+(w-.14)/3-.023
        box(name,a,b,y-d/2+.051,y+d/2-.06,z+.332,z+.499,m)
        yy=y+face*(d/2-.11)
        box(name,a,b,yy-.102,yy+.101,z+.476,z+.927,m)
    for xx in (x-w/2+.048,x+w/2-.051):
        box(name,xx-.048,xx+.051,y-d/2+.021,y+d/2-.02,z+.336,z+.673,m)

def books(name,x,y,z,w,levels=4):
    box(name+" bookcase backing",x-w/2,x+w/2,y+.23,y+.28,z,z+.48*levels+.13,painted)
    for xx in (x-w/2,x+w/2):
        box(name+" bookcase sides",xx-.039,xx+.039,y-.24,y+.26,z,z+.48*levels+.13,painted)
    for i in range(levels+1):
        vz=z+.09+i*.48
        box(name+" horizontal book shelves",x-w/2,x+w/2,y-.245,y+.264,vz,vz+.033,painted)
        if i<levels:
            for j in range(round(w/.144)-1):
                xx=x-w/2+.087+j*.143
                m=[paper,fern,navy,cased][(i*3+j)%4]
                box(name+" individual book spines",xx,xx+.11,y-.179+.015*((i+j)%3),y+.163,
                    vz+.036,vz+.285+.037*((j+3*i)%4),m)

def disk_light(name,x,y,z):
    cylinder(name+" ceiling globe",(x,y,z-.116),.14,.071,lamp,16)
    illuminate(name,x,y,z-.13,1.02,95)

col=area("NACC basement, steps and structural floors")
floor0=volume("Basement original slab elevation",rect(-4.40,4.84,-4.57,4.46),-2.34,-2.22,steps)
basement=volume("Basement approximate masonry perimeter",rect(west,east,back,front),-2.35,.52,masonry)
sub(basement,volume("Temporary basement interior",rect(west+.245,east-.245,back+.245,front-.245),-2.20,.61,plaster))
plate1=volume("NACC first occupied floor",source_ring,.52,f1,wood)
basement_hole=rect(-4.17,-3.01,-3.37,.312)
for ob in (plate1,foundation):
    sub(ob,volume("Temporary basement stair void",basement_hole,-.06,.87,plaster))
upper=[(west+.08,back+.095),(east-.08,back+.095),(east-.08,-2.51),(7.79,-2.51),(7.79,2.22),
       (east-.08,2.22),(east-.08,front-.095),(west+.08,front-.095)]
plate2=volume("NACC second occupied floor",upper,3.36,f2,wood)
top_hole=rect(-1.51,-.29,-2.62,1.52)
sub(plate2,volume("Temporary stairhead void",top_hole,3.29,3.66,plaster))
stair("Kitchen-basement stair",-4.12,-3.07,.286,-3.355,-2.22,f1)
stair("Wood stair to second floor",-1.47,-.35,-2.60,1.47,f1,f2)
box("Upper stair landing", -1.512,-.27,1.45,2.00,3.39,f2,wood)
partition("Basement two storage room partitions","x",-.77,-4.17,4.39,-2.21,.47,[(-3.05,-2.11),(.41,1.28)],masonry)
partition("Basement east service room division","y",1.24,-4.39,-.79,-2.21,.48,mat=masonry)
box("Basement sheet-metal furnace",-1.69,-.62,-2.46,-1.39,-2.22,-.42,metal)
box("Basement furnace supply plenum",-1.59,-.68,-2.44,-1.43,-.43,.26,painted)
for x in (-1.32,2.69):
    disk_light("Basement utility ceiling lamp",x,.71,.41)

col=area("NACC first floor welcome, map room and kitchen")
partition("Living to service transition partition","x",.85,-4.31,4.75,.769,3.31,
          [(-3.27,-2.19),(-1.48,-.31),(1.17,2.25)])
partition("Welcome room near entry closet","y",-3.52,.99,4.46,.769,3.31,[(2.13,3.06)])
partition("Map room office boundary","y",3.47,.96,4.46,.769,3.31,[(2.20,3.31)])
partition("Kitchen restroom division","y",.65,-4.48,.80,.769,3.28,[(-3.31,-2.36)])
partition("First-floor restroom inner partition","x",-2.10,.70,4.75,.769,3.28,[(2.96,3.82)])
box("Welcome room ceiling",-4.321,4.73,.96,4.37,3.315,3.367,white)
box("Service room ceiling",-4.31,-1.57,-4.48,.671,3.31,3.365,white)
box("Restroom ceiling",.75,4.75,-4.47,.71,3.31,3.365,white)
box("Glazed wing oiled timber finish",-8.20,-4.40,-2.12,1.96,.763,.784,porch)
box("Map room interior labor table",5.37,7.15,-.87,.65,1.50,1.55,wood)
for x in (5.54,7.06):
    for y in (-.71,.47):
        rod("Map room table leg",(x,y,.768),(x,y,1.51),.062,cased)
for x in (5.77,6.69):
    chair("Map room study chairs",x,1.01,.775,navy)
    chair("Map room study chairs",x,-1.25,.775,fern,-1)
for x in (-6.80,-5.63):
    chair("Enclosed porch wood chairs",x,1.05,.784,wood)
table("Enclosed porch reading table",-7.03,-.27,.784,1.08,.67)
leather=material("Dark warm living-room leather",(.095,.051,.032),.42)
sofa("Welcome room brown leather sofa",.69,3.76,.777,2.26,.79,leather)
hearth=material("Gray brick living-room fireplace",(.18,.158,.132),.85)
surfacing(hearth,[(0,(.32,.285,.25)),(.09,(.17,.15,.12)),(.94,(.15,.133,.113)),(1,(.32,.285,.25))],.072)
fp=volume("Living-room fireplace masonry breast",rect(-.93,1.22,.724,1.15),.775,2.057,hearth)
sub(fp,volume("Temporary firebox opening",rect(-.43,.72,.82,1.20),.826,1.63,plaster))
box("Fireplace oak mantel",-.98,1.27,.695,1.197,2.054,2.14,cased)
box("Brick hearth and inset firebox backing",-1.04,1.29,.925,1.515,.776,.825,hearth)
box("Black firebox rear shroud",-.43,.72,.825,.834,.84,1.63,metal)
box("Living room black display over mantel",-.65,.96,.845,.899,2.24,3.16,metal)
# Document the architectural alcove while leaving its cultural collection undesigned.
profile=arch(2.01,.53,.78,2.39)
north_profile("Curved living-room display alcove backdrop",profile,.927,.951,paper)
for i in range(4):
    z=.94+i*.408
    box("Arched display alcove timber shelves",1.49,2.53,.934,1.22,z,z+.047,cased)
for j in range(22):
    aa=j*math.pi/22
    bb=(j+1)*math.pi/22
    rod("Living room alcove cream arched trim",(2.01+.55*math.cos(aa),.982,2.39+.55*math.sin(aa)),
        (2.01+.55*math.cos(bb),.982,2.39+.55*math.sin(bb)),.074,white)
chair("Welcome room soft blue chair",2.61,2.37,.777,navy,-1,.70)
chair("Welcome room soft blue chair",-.32,1.97,.777,navy,-1,.70)
table("Welcome room reading table",.87,2.67,.777,1.31,.68,cased)
table("First-floor welcome desk",2.35,1.52,.777,1.48,.68,cased)
chair("Welcome desk chair",2.35,1.07,.777,fern,-1)
box("Desk screen",2.05,2.47,1.74,1.791,1.59,1.96,metal)
box("Desk monitor stand",2.18,2.31,1.72,1.78,1.54,1.80,metal)
box("Welcome room framed map backing",-1.12,1.11, .905,.932,2.01,2.98,cased)
box("Welcome room archival display matte",-1.05,1.04,.935,.94,2.08,2.92,paper)
books("Living room accessible books",3.97,1.42,.773,1.20,3)
for x in (-1.82,-.81,.25,1.31):
    box("Kitchen light painted base cabinets",x-.48,x+.48,-4.48,-3.85,.766,1.63,white)
    box("Kitchen recessed drawer fronts",x-.405,x+.405,-3.84,-3.81,1.28,1.59,white)
    rod("Kitchen simple cabinet pulls",(x-.08,-3.795,1.46),(x+.08,-3.795,1.46),.019,metal)
    box("Kitchen overhead white cupboard",x-.48,x+.48,-4.47,-4.06,2.12,2.91,white)
box("Kitchen charcoal worktop",-2.36,1.89,-4.49,-3.82,1.63,1.69,metal)
box("Kitchen stainless sink",-.26,.28,-4.17,-3.89,1.67,1.706,metal)
rod("Kitchen satin faucet",(.10,-4.22,1.68),(.10,-4.22,1.92),.028,metal)
box("Kitchen enameled refrigerator",-2.43,-1.72,-1.83,-1.20,.78,2.65,white)
box("Kitchen refrigerator handle",-2.01,-1.96,-1.192,-1.17,1.85,2.17,metal)
table("Kitchen informal table",-.30,-2.73,.776,1.14,.78)
for x in (-.62,.03):
    chair("Kitchen chairs",x,-3.23,.776,wood,-1,.41)
box("First-floor restroom white vanity",3.83,4.52,-3.81,-3.31,.777,1.62,white)
box("First-floor restroom mirror",4.51,4.54,-3.83,-3.28,1.86,2.54,metal)
cylinder("First floor porcelain bathroom fixture",(3.68,-4.19,.78),.232,.41,white)
for x,y,z in ((.44,2.62,3.32),(3.47,2.51,3.32),(-3.02,2.84,3.31),(-2.23,-2.75,3.33),
              (3.68,-2.51,3.33),(6.12,.76,3.0),(-6.61,-.57,2.81)):
    disk_light("Residential warm ceiling fixture",x,y,z)

col=area("NACC second floor library, meeting room and offices")
partition("Upper library and offices transverse walls","x",1.62,-4.33,4.73,3.601,5.95,
          [(-3.45,-2.51),(-1.44,-.34),(1.53,2.45),(3.26,4.14)])
partition("Upper service and rooms transverse walls","x",-1.52,-4.29,4.72,3.601,5.95,
          [(-3.89,-2.99),(.15,1.08),(2.79,3.75)])
partition("North upper west-to-central partition","y",-1.66,1.65,4.44,3.601,5.95,[(2.15,3.06)])
partition("North upper central-to-east partition","y",1.72,1.62,4.44,3.601,5.95,[(2.16,3.06)])
partition("South upper west-to-central partition","y",-1.70,-4.44,-1.54,3.60,5.95)
partition("South upper central-to-east partition","y",1.55,-4.44,-1.53,3.60,5.95)
box("Second-floor ceiling",west+.16,east-.163,back+.16,front-.17,5.951,6.023,white)
books("206 Library west bookcases",-3.14,2.59,3.604,2.05,4)
books("206 Library east bookcases",-2.95,3.71,3.604,1.73,4)
chair("206 library reading chair",-3.86,3.47,3.607,navy)
x,y,z=6.4,.28,3.61
ov=[(x+.73*math.cos(i*math.tau/48),y+1.03*math.sin(i*math.tau/48)) for i in range(48)]
volume("210 rounded upper conference table",ov,z+.716,z+.78,wood)
for yy in (y-.55,y+.55):
    cylinder("210 thick wooden pedestal",(x,yy,z+.041),.22,.69,cased)
for yy in (y-.66,y+.029,y+.71):
    chair("210 gray conference chairs",x-.98,yy,z,navy,1,.45)
    chair("210 gray conference chairs",x+.98,yy,z,navy,-1,.45)
box("Upper east projection plaster ceiling",5.07,7.83,-2.54,2.22,5.93,6.015,white)
disk_light("210 east conference ceiling globe",6.37,.39,5.92)
for i,x in enumerate((-3.56,-2.67,-1.95)):
    table("204 computer lab work surfaces",x,-3.42,3.61,.75,.58,painted)
    box("204 computer display",x-.24,x+.24,-3.29,-3.24,4.43,4.77,metal)
    chair("204 computer lab task chairs",x,-3.93,3.61,navy,-1,.44)
for x,y in ((.01,2.98),(3.02,-3.18)):
    table("Upper offices work desk",x,y,3.61,1.25,.66)
    chair("Upper office seat",x,y-.66,3.61,navy,-1)
box("Upper washroom vanity",.42,1.19,-3.64,-3.11,3.601,4.43,white)
cylinder("Upper washroom porcelain fixture",(.37,-4.09,3.60),.231,.40,white)
for x,y in ((-3.36,3.29),(-.07,3.48),(3.07,3.45),(-3.22,-3.69),(.68,-3.27),(3.24,-3.98)):
    disk_light("Upstairs neutral room light",x,y,5.94)

# Finish the rooms to the interior painted edge of the outer wall. Retain the
# exterior lap siding and the documented pine-brown inside sash lining.
inner_faces=(
    ("NACC Fifth Street main north wall",1,front-.12),
    ("NACC parking side south wall",1,back+.12),
    ("NACC West alley wall",0,west+.12),
    ("NACC East University wall",0,east-.12),
    ("East projection end wall",0,7.897-.12),
)
for name,axis,plane in inner_faces:
    ob=bpy.data.objects[name]
    ob.data.materials.append(plaster)
    mi=len(ob.data.materials)-1
    for face in ob.data.polygons:
        if abs(face.normal[axis])>.97 and abs(face.center[axis]-plane)<.004:
            face.material_index=mi

for (group,name,mat),(vertices,faces) in groups.items():
    ob=mesh(name,vertices,faces,mat,group)
    if mat in (navy,sand,fern):
        bevel=ob.modifiers.new("Soft furnishings edge ease","BEVEL")
        bevel.width=.026
        bevel.segments=2
for data in (bpy.data.images,bpy.data.materials,bpy.data.meshes):
    for obj in list(data):
        if not obj.users:
            data.remove(obj)
for scene in bpy.data.scenes:
    scene.render.engine="CYCLES"
    scene.render.filepath="//"
asset["NACC revision"]="R04"
asset["GIS feature"]=927
asset["Editorial provenance"]="Fifth Street north orientation controlled by Indiana 2023 orthophoto and Purdue for Life facade image."
asset["Interior and rear limitations"]="Private current floor stays a room-list interpretation. Secondary exterior faces, west/east glazing, ramp and roof datums inferred."
asset["Rear storage garage"]="Retained from prior asset as an explicitly approximate secondary component."
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target/"native_american_educational_and_cultural_center_nacc.blend"),compress=True)
