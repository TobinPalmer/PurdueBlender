"""R04 for PMUC. Open the verified R02 and run this file in Blender 5.3."""
from collections import defaultdict
import hashlib
import math
from pathlib import Path
import random

import bpy
import bmesh
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "massing_union_club_hotel_0d22460.blend"
BASE = "eb2f11307edb67b0ba97b2124ea9833edba84fb792a6855ca4c71339e5052ce2"
if hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() != BASE:
    raise ValueError("This revision requires the exact R02 asset")

OFFSET = Vector((235.802, -284.826, 0))
asset = bpy.data.collections["Asset_massing_union_club_hotel_0d22460"]
parent = bpy.data.objects["AssetRoot"]
rng = random.Random(663)
staging = {}
group = asset

def color(name, rgb, rough=.5, metal=0, emission=0, transmission=0):
    material = bpy.data.materials.new("UCH Interior " + name)
    material.diffuse_color = (*rgb, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    for key, value in {"Base Color": (*rgb, 1), "Roughness": rough, "Metallic": metal,
                       "Emission Color": (*rgb, 1), "Emission Strength": emission,
                       "Transmission Weight": transmission}.items():
        shader.inputs[key].default_value = value
    return material

def pattern(material, colors, scale, kind, distortion=0):
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    shader = nodes.get("Principled BSDF")
    coord = nodes.new("ShaderNodeTexCoord")
    vector = nodes.new("ShaderNodeVectorMath")
    vector.operation = "MULTIPLY"
    vector.inputs[1].default_value = scale
    links.new(coord.outputs["Object"], vector.inputs[0])
    tex = nodes.new(kind)
    links.new(vector.outputs[0], tex.inputs["Vector"])
    tex.inputs["Scale"].default_value = 1
    name = "Fac"
    if kind == "ShaderNodeTexWave":
        tex.inputs["Distortion"].default_value = distortion
        tex.inputs["Detail Scale"].default_value = 1.5
    ramp = nodes.new("ShaderNodeValToRGB")
    for i, (at, rgb) in enumerate(colors):
        el = ramp.color_ramp.elements[i] if i < 2 else ramp.color_ramp.elements.new(at)
        el.position = at
        el.color = (*rgb, 1)
    links.new(tex.outputs[name], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], shader.inputs["Base Color"])

oak = color("Planked white oak", (.21,.105,.05), .37)
pattern(oak, [(0,(.095,.038,.014)),(.12,(.24,.12,.052)),(.8,(.31,.16,.069)),(.99,(.08,.032,.012))],
        (7,.27,2), "ShaderNodeTexWave", 2.5)
marble = color("Honed veined marble", (.69,.68,.65), .25)
pattern(marble, [(0,(.72,.71,.68)),(.76,(.74,.72,.70)),(.87,(.62,.61,.59)),(.94,(.43,.46,.48)),(1,(.68,.67,.65))],
        (1.5,1.2,2.8), "ShaderNodeTexWave", 11)
carpet = color("Charcoal and cream woven carpet", (.14,.12,.10), .88)
pattern(carpet, [(0,(.065,.061,.057)),(.45,(.10,.095,.08)),(.53,(.29,.25,.19)),(1,(.48,.43,.36))],
        (25,24,10), "ShaderNodeTexNoise")
rubber = color("Grey speckled rubber", (.13,.13,.12), .84)
pattern(rubber, [(0,(.05,.05,.05)),(1,(.27,.27,.25))], (18,18,18), "ShaderNodeTexNoise")
panel = color("Blue charcoal panels", (.025,.038,.056), .48)
rail = color("Dark bronze frames", (.025,.021,.016), .32, .72)
brass = color("Satin brass", (.51,.29,.079), .3, .73)
timber = color("Dark oak millwork", (.070,.036,.020), .45)
plaster = color("Ivory plaster", (.78,.76,.70), .75)
paint = color("Guestroom grey", (.39,.41,.40), .8)
linen = color("White cotton", (.83,.81,.75), .84)
gray = color("Grey linen upholstery", (.28,.27,.25), .83)
cognac = color("Cognac leather", (.28,.085,.023), .45)
navy = color("Blue wool", (.027,.052,.125), .78)
gold = color("Old gold fabric", (.47,.29,.063), .64)
concrete = color("Structural slab and stair", (.29,.28,.26), .88)
enamel = color("Bath enamel and subway tile", (.79,.79,.75), .31)
glass = color("Clear guard and door glass", (.94,.97,.97), .08, transmission=.92)
lamp = color("Frosted warm light", (1,.77,.43), .32, emission=3.2)
fire = color("Hearth ember", (1,.23,.028), .4, emission=4)
books = [color("Book cloth "+str(i), c, .77) for i,c in enumerate(
    ((.35,.28,.17),(.47,.43,.35),(.61,.54,.40),(.15,.073,.046),(.19,.24,.18),(.13,.19,.28)))]
tiles = [color("Geometric mosaic "+str(i), c, .44) for i,c in enumerate(
    ((.08,.055,.042),(.47,.30,.21),(.67,.56,.42),(.38,.155,.081)))]

def mesh_obj(name, v, f, material, collection=None):
    collection = collection or group
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([Vector(p)+OFFSET for p in v], [], f)
    mesh.update()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.parent = parent
    return obj

def prism(name, ring, low, high, mat):
    n = len(ring)
    vertices = [(x,y,z) for z in (low,high) for x,y in ring]
    faces = [tuple(range(n-1,-1,-1)), tuple(range(n,n*2))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return mesh_obj(name,vertices,faces,mat)

def collection(name):
    global group
    group = bpy.data.collections.new(name)
    asset.children.link(group)
    return group

def box(name, x1,x2,y1,y2,z1,z2,mat, angle=0, pivot=None):
    if not (x2>x1 and y2>y1 and z2>z1):
        return
    points = [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]
    if angle:
        cx,cy = pivot or ((x1+x2)/2,(y1+y2)/2)
        cos,sin = math.cos(angle),math.sin(angle)
        points = [(cx+(x-cx)*cos-(y-cy)*sin,cy+(x-cx)*sin+(y-cy)*cos) for x,y in points]
    v,f = staging.setdefault((group,name,mat), ([],[]))
    n = len(v)
    v.extend((x,y,z) for z in (z1,z2) for x,y in points)
    f.extend(tuple(n+i for i in face) for face in
             ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

def cylinder(name, p, r, h, mat, count=20, r2=None):
    x,y,z=p
    v,f = staging.setdefault((group,name,mat), ([],[]))
    n = len(v)
    for dz,radius in ((0,r),(h,r if r2 is None else r2)):
        v.extend((x+radius*math.cos(i*2*math.pi/count),y+radius*math.sin(i*2*math.pi/count),z+dz) for i in range(count))
    f += [tuple(range(n+count-1,n-1,-1)),tuple(range(n+count,n+2*count))]
    f.extend((n+i,n+(i+1)%count,n+count+(i+1)%count,n+count+i) for i in range(count))

def sphere(name, p, scales, mat):
    bm=bmesh.new()
    transform = Matrix.Translation(Vector(p)) @ Matrix.Diagonal(Vector((*scales,1)))
    bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=8,radius=1,matrix=transform)
    v,f=staging.setdefault((group,name,mat),([],[]))
    bm.verts.index_update()
    n=len(v)
    v.extend(tuple(vert.co) for vert in bm.verts)
    f.extend(tuple(n+vert.index for vert in face.verts) for face in bm.faces)
    bm.free()

def beam(name,p,q,width,material):
    v,f = staging.setdefault((group,name,material),([],[]))
    a,b=Vector(p),Vector(q)
    orient=Vector((0,0,1)).rotation_difference(b-a)
    points=[orient @ Vector((x*width/2,y*width/2,0)) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
    n=len(v)
    v.extend(tuple(c+pt) for c in (a,b) for pt in points)
    f.extend(tuple(n+i for i in face) for face in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

def fixture(name, p, target, power, size, col=(1,.80,.62)):
    data=bpy.data.lights.new(name,"AREA")
    data.energy=power
    data.color=col
    data.shape="DISK"
    data.size=size
    obj=bpy.data.objects.new(name,data)
    group.objects.link(obj)
    obj.parent=parent
    obj.location=Vector(p)+OFFSET
    obj.rotation_euler=(Vector(target)-Vector(p)).to_track_quat("-Z","Y").to_euler()
    return obj

def cut(obj, xyz):
    x0,x1,y0,y1,z0,z1=xyz
    tool=prism("Temporary portal cutter",[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,plaster)
    mod=obj.modifiers.new("Registered opening","BOOLEAN")
    mod.object=tool
    mod.solver="EXACT"
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool,do_unlink=True)
    if not obj.data.polygons:
        raise RuntimeError("Empty mesh after portal: "+obj.name)

def inward_ring(ring, setback):
    points = [Vector(point) for point in ring]
    inset = []
    for index, point in enumerate(points):
        previous = (point-points[index-1]).normalized()
        following = (points[(index+1)%len(points)]-point).normalized()
        n1 = Vector((-previous.y,previous.x))
        n2 = Vector((-following.y,following.x))
        direction = n1+n2
        inset.append(tuple(point+setback*direction/(1+max(-.8,n1.dot(n2)))))
    return inset

def clear_volume(obj, polygon, bottom, top):
    cutter=prism("Temporary inside shell cutter",polygon,bottom,top,plaster)
    mod=obj.modifiers.new("Interior shell excavation","BOOLEAN")
    mod.object=cutter
    mod.solver="EXACT"
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
    if not obj.data.polygons:
        raise RuntimeError("Failed to retain facade shell for "+obj.name)

# R02 represented each wing as an exterior solid with shallow facade pockets.
# Keep its surveyed exterior ring and facade details while removing the full-height
# interior volume, including the horizontal caps. A 0.125 m display shell permits
# the retained R02 glazing rebates to open into the rooms. The shallow projections
# receive a 0.095 m shell to avoid pinching across their narrow sides.
for obj in list(asset.objects):
    if not obj.name.endswith("_Walls") or not obj.data.polygons:
        continue
    vertices=obj.data.vertices
    upper=max(v.co.z for v in vertices)
    lower=min(v.co.z for v in vertices)
    tops=[face for face in obj.data.polygons if face.normal.z>.9
          and all(abs(vertices[i].co.z-upper)<1e-4 for i in face.vertices)]
    if len(tops)!=1:
        raise RuntimeError("Ambiguous R02 wing boundary for "+obj.name)
    polygon=[tuple((vertices[i].co-OFFSET)[:2]) for i in tops[0].vertices]
    inset=.095 if tops[0].area<4 else .125
    clear_volume(obj,inward_ring(polygon,inset),lower-.11,upper+.11)

# Run the openings in facade step-outs through the adjacent main wing skin.
# Each box is bounded by the extant glazing, so the visible stone reveals stay.
for bay, wing, axis in [
    ("DBay","SBody",0),("FBay","SBody",0),("WBay","SBody",0),
    ("MidGableBay","MidBlock",0),("MidWestBay","MidBlock",0),
    ("NBStepSW","NorthBlock",0),("NBStepNW","NorthBlock",0),
    ("NBStepN","NorthBlock",1),("NBStepNE","NorthBlock",1),("NCrossBay","NorthBlock",1),
]:
    glazing=bpy.data.objects["UCH_"+bay+"_Glass"]
    targets=bpy.data.objects["UCH_"+wing+"_Walls"]
    mesh=bmesh.new()
    mesh.from_mesh(glazing.data)
    remainder=set(mesh.verts)
    openings=[]
    while remainder:
        first=remainder.pop()
        queue=[first]
        points=[first.co-OFFSET]
        while queue:
            item=queue.pop()
            for edge in item.link_edges:
                vertex=edge.other_vert(item)
                if vertex in remainder:
                    remainder.remove(vertex)
                    queue.append(vertex)
                    points.append(vertex.co-OFFSET)
        lo=[min(point[i] for point in points) for i in range(3)]
        hi=[max(point[i] for point in points) for i in range(3)]
        lo[axis]-=.57
        hi[axis]+=.57
        openings.append((lo[0],hi[0],lo[1],hi[1],lo[2],hi[2]))
    mesh.free()
    for opening in openings:
        cut(targets,opening)

# Reconstruct the failed canted bay walls without overlapping Boolean cutters.
old = bpy.data.objects["UCH_CantedBay_Walls"]
stone = old.data.materials[0]
bpy.data.objects.remove(old, do_unlink=True)
canted = [(4.71,0),(4.71,4.29),(4.50,4.29),(3.53,3.31),(3.53,.97),(4.50,0)]
bay_vertices, bay_faces = [], []
for index,(a,b) in enumerate(zip(canted,canted[1:]+canted[:1])):
    a,b=Vector(a),Vector(b)
    tangent=(b-a).normalized()
    normal=Vector((-tangent.y,tangent.x))
    length=(b-a).length
    front=index==3
    openings=[]
    if index in (2,3,4):
        for z,h in ((.35,1.47),(3.08,2.3),(7.78,1.62)):
            if front:
                openings.extend((length*.5+d-.325,length*.5+d+.325,z,z+h,True) for d in (-.435,.435))
            else:
                openings.append((length*.5-.29,length*.5+.29,z,z+h,True))
        half=.76 if front else .29
        openings.extend((length*.5-half,length*.5+half,z0,z1,False) for z0,z1 in ((1.98,2.68),(5.75,7.35)))
        openings.append((.09,length-.09,9.65,10.25,False))
    axes=sorted({0.,length,*[v for item in openings for v in item[:2]]})
    heights=sorted({0.,10.3,*[v for item in openings for v in item[2:4]]})
    for u0,u1 in zip(axes,axes[1:]):
        for z0,z1 in zip(heights,heights[1:]):
            u,z=(u0+u1)/2,(z0+z1)/2
            match=next((p for p in openings if p[0]<u<p[1] and p[2]<z<p[3]),None)
            if match and match[4]:
                continue
            inset=.041 if match else 0
            points=[tuple(a+tangent*s+normal*d) for s,d in ((u0,inset),(u1,inset),(u1,.24),(u0,.24))]
            start=len(bay_vertices)
            bay_vertices.extend((x,y,z) for z in (z0,z1) for x,y in points)
            bay_faces.extend(tuple(start+i for i in face) for face in (
                (3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
mesh_obj("UCH_CantedBay_Walls",bay_vertices,bay_faces,stone)

# Remove only the upper of the two ornamental bands in the southern entrance gable.
obj=bpy.data.objects["UCH_EPartS_GableStone"]
bm=bmesh.new()
bm.from_mesh(obj.data)
remaining=set(bm.verts)
while remaining:
    seed=remaining.pop()
    island={seed}
    queue=[seed]
    while queue:
        for e in queue.pop().link_edges:
            v=e.verts[0] if e.verts[0] in remaining else e.verts[1]
            if v in remaining:
                remaining.remove(v)
                island.add(v)
                queue.append(v)
    heights=[v.co.z for v in island]
    if min(heights)>5.28 and max(heights)<5.48:
        bmesh.ops.delete(bm,geom=list(island),context="VERTS")
bm.to_mesh(obj.data)
bm.free()

obj=bpy.data.objects["UCH_PorteS_Letters"]
center=sum((v.co.x for v in obj.data.vertices))/len(obj.data.vertices)
for v in obj.data.vertices:
    v.co.x=center+(v.co.x-center)*.79
slate=bpy.data.materials["UCH_Slate"]
metal=bpy.data.materials["UCH_BlackMetal"]
for y in (11.03,17.76):
    box("UCH Porte continuous slate eave",32.94,40.75,y-.095,y+.10,5.13,5.23,slate)
for x,y in ((33.62,11.04),(40.06,17.77)):
    cylinder("UCH Porte rain leader",(x,y,.55),.036,4.61,metal)
window=bpy.data.objects["UCH_CLinkUpper_Glass"]
vx=min(v.co.x for v in window.data.vertices)-OFFSET.x+.012
frame=bpy.data.materials["UCH_CreamFrame"]
for y in (6.45,6.7,6.95):
    box("UCH C-link divided light",vx-.042,vx+.016,y-.014,y+.014,6.02,8.22-(abs(y-6.7)*.6),frame)
for z in (6.50,7.02,7.54,7.98):
    box("UCH C-link divided light",vx-.042,vx+.016,6.21,7.19,z-.014,z+.014,frame)

for name in ("UCH_Glass","UCH_SkyGlass"):
    m=bpy.data.materials[name]
    m.node_tree.nodes.clear()
    n=m.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
    out=m.node_tree.nodes.new("ShaderNodeOutputMaterial")
    m.node_tree.links.new(n.outputs["BSDF"],out.inputs["Surface"])
    n.inputs["Base Color"].default_value=(.83,.90,.87,1)
    n.inputs["Roughness"].default_value=.075 if name=="UCH_Glass" else .04
    n.inputs["Transmission Weight"].default_value=.69 if name=="UCH_Glass" else .91
    n.inputs["IOR"].default_value=1.52

cut(bpy.data.objects["UCH_EPart_Roof"],(27.045,28.335,19.061,22.939,5.5,7.7))
# A pair of openings through shared walls restores the ground-level entry route.
for name,bounds in [
    ("UCH_Vestibule_Walls",(29.74,30.43,12.10,15.00,-.03,2.84)),
    ("UCH_EPart_Walls",(29.13,30.43,12.10,15.00,-.03,2.84)),
    ("UCH_EPart_Walls",(21.28,21.84,13.62,16.08,-.03,2.98)),
    ("UCH_SBody_Walls",(20.90,21.51,13.62,16.08,-.03,2.98)),
]:
    cut(bpy.data.objects[name],bounds)

def sofa(label,x,y,z,width,depth,mat,angle=0):
    def seat(x0,x1,y0,y1,z0,z1,m):
        box(label,x+x0,x+x1,y+y0,y+y1,z+z0,z+z1,m,angle,(x,y))
    seat(-width/2,width/2,-depth/2,depth/2,.08,.30,timber)
    for j in range(max(1,round(width/.68))):
        n=max(1,round(width/.68))
        a=-width/2+width*j/n+.026
        b=-width/2+width*(j+1)/n-.026
        seat(a,b,-depth/2+.026,depth/2-.12,.29,.46,mat)
        seat(a,b,depth/2-.16,depth/2-.012,.40,.90,mat)
    for sign in (-1,1):
        a,b=sorted((sign*(width/2-.11),sign*width/2))
        seat(a,b,-depth/2,depth/2,.30,.64,mat)

def table(label,x,y,z,r=.42,h=.50,top=marble):
    cylinder(label,(x,y,z+.02),r*.54,.035,rail)
    cylinder(label,(x,y,z+.04),.035,h-.06,brass)
    cylinder(label,(x,y,z+h-.05),r,.055,top,32)

def wallpanels(name,x,y,l,h,z=.052,axis="y"):
    def piece(u0,u1,v0,v1,h0,h1,mat):
        if axis=="y":
            box(name,x+v0,x+v1,y+u0,y+u1,z+h0,z+h1,mat)
        else:
            box(name,x+u0,x+u1,y+v0,y+v1,z+h0,z+h1,mat)
    piece(0,l,0,.09,0,h,panel)
    for hh in (.13,h-.09):
        piece(0,l,-.026,.115,hh-.018,hh+.018,timber)
    n=max(1,round(l/.91))
    for i in range(n):
        a,b=i*l/n,(i+1)*l/n
        for lo,hi in ((.18,h*.40),(h*.43,h-.13)):
            for uu in (a+.055,b-.055):
                piece(uu-.017,uu+.017,-.025,.115,lo,hi,panel)
            for hz in (lo,hi):
                piece(a+.055,b-.055,-.025,.115,hz-.014,hz+.014,panel)

def sconce(label,x,y,z):
    box(label,x-.07,x+.07,y-.055,y+.055,z-.14,z+.14,brass)
    cylinder(label,(x+.04,y,z-.13),.055,.25,lamp,12)

collection("UCH 01 Vestibule and vaulted fireplace lounge")
box("Entry oak",21.44,32.99,11.1,17.7,0,.051,oak)
box("Entry oak",21.42,29.97,8.91,26.17,0,.052,oak)
box("Entrance mat",30.55,32.91,11.46,14.86,.053,.066,carpet)
# Cylindrical vestibule, two stationary curved wings and four revolving leaves.
cx,cy=31.90,13.08
for z in (.068,2.53):
    cylinder("Revolving door drum",(cx,cy,z),1.10,.086,rail,48)
for index in range(48):
    a=index*math.tau/48
    if index in range(7,18) or index in range(30,42):
        p=(cx+1.06*math.cos(a),cy+1.06*math.sin(a),.16)
        b=a+math.tau/48
        q=(cx+1.06*math.cos(b),cy+1.06*math.sin(b),.16)
        ring=[p,q,(q[0],q[1],2.53),(p[0],p[1],2.53)]
        mesh_obj("Revolving door curved glazing",ring,[(0,1,2,3)],glass)
        if index%4==0:
            beam("Revolving door bronze stiles",p,(p[0],p[1],2.53),.04,rail)
cylinder("Revolving door center post",(cx,cy,.14),.041,2.42,rail)
for i in range(4):
    rad=.28+i*math.pi/2
    edge=(cx+1.02*math.cos(rad),cy+1.02*math.sin(rad))
    mesh_obj("Revolving door leaf",[(cx,cy,.19),(*edge,.19),(*edge,2.51),(cx,cy,2.51)],[(0,1,2,3)],glass)
    beam("Revolving door bronze stiles",(*edge,.16),(*edge,2.53),.042,rail)
    beam("Revolving door brass rail",(cx,cy,1.05),(*edge,1.05),.033,brass)
for y1,y2 in ((8.99,10.0),(11.92,13.6),(16.15,17.48),(19.51,26.1)):
    wallpanels("Entry raised panel woodwork",24.59,y1,y2-y1,3.49)
for y1,y2 in ((17.76,19.89),(21,21.53),(22.66,23.19),(24.31,26.07)):
    wallpanels("Entry east window piers",29.64,y1,y2-y1,3.46)
box("Entry panel sill",29.64,29.93,18.02,26.12,.062,.98,panel)
box("Entry panel header",29.64,29.93,18.02,26.12,2.58,3.54,panel)
for y in (10.94,18.48):
    sofa("Cognac alcove banquette",24.93,y,.052,1.65,.70,cognac,math.pi/2)
    box("Tufted leather inset",24.55,24.64,y-.82,y+.82,.90,2.50,cognac)
    for i in range(7):
        for j in range(7):
            sphere("Tufted inset buttons",(24.649,y-.66+i*.21,.96+j*.22),(.022,.025,.025),timber)
    table("Alcove brass cocktail table",25.65,y,.052,.29,.46,brass)
for i,y in enumerate((19.32,20.84,22.40,24.08)):
    table("Window cafe table",29.13,y,.052,.32,.74)
    sofa("Window dining chair",28.66,y-.41,.052,.45,.43,cognac,math.pi*.75)
for y in (19.92,21.61,23.27,25.04):
    sconce("Entry east brass wall lantern",29.63,y,1.98)
for y in (9.68,12.15,16.55,19.68,22.2,24.1):
    sconce("Entry west brass wall lantern",24.73,y,1.99)
# The tour records the Boilermaker sculpture in the entryway. Approximate the bronze pose
# with a raised hammer, bent figure and anvil on the existing square pedestal.
sculpture=color("Cast patinated bronze",(.29,.147,.063),.41,.69)
box("Boilermaker blue stone pedestal",24.80,25.63,16.67,17.53,.052,.89,navy)
box("Boilermaker anvil base",25.34,25.53,16.99,17.32,.91,1.01,sculpture)
box("Boilermaker anvil working face",25.23,25.65,16.97,17.35,1.07,1.17,sculpture)
beam("Boilermaker figure",(25.16,17.26,.92),(25.07,17.16,1.29),.12,sculpture)
beam("Boilermaker figure",(24.90,17.00,.92),(25.03,17.16,1.29),.12,sculpture)
beam("Boilermaker figure",(25.03,17.16,1.26),(25.07,17.10,1.61),.19,sculpture)
sphere("Boilermaker figure",(25.10,17.068,1.71),(.09,.10,.12),sculpture)
beam("Boilermaker figure",(25.07,17.10,1.58),(25.42,17.13,1.19),.086,sculpture)
beam("Boilermaker figure",(25.06,17.15,1.59),(24.91,17.23,1.83),.085,sculpture)
beam("Boilermaker figure",(24.91,17.23,1.83),(24.96,17.16,2.015),.074,sculpture)
beam("Boilermaker hammer handle",(24.94,17.18,1.97),(24.97,17.10,2.19),.045,sculpture)
box("Boilermaker hammer head",24.89,25.06,17.05,17.15,2.17,2.25,sculpture)
sofa("Cognac north gable sofa",27.16,25.47,.05,3.6,.82,cognac)
table("North gable cocktail table",27.39,24.62,.052,.40,.45)
# White plaster vault under the extant slopes, with a separate curb aperture.
roof_z=lambda x: 6.96-.95*abs(x-26.85)
for x0,x1,y0,y1 in ((23.51,26.85,9,26.1),(26.85,29.94,9,19.06),(26.85,29.94,22.94,26.1),
                    (26.85,27.045,19.06,22.94),(28.335,29.94,19.06,22.94)):
    # Open lower route from the vestibule below the vault.
    mesh_obj("Vaulted plaster ceiling",[(x0,y0,roof_z(x0)),(x0,y1,roof_z(x0)),
        (x1,y1,roof_z(x1)),(x1,y0,roof_z(x1))],[(0,1,2,3)],plaster)
for y in (11.32,14.95,18.59,23.55):
    beam("Heavy oak roof truss",(23.66,y,3.83),(26.85,y,6.89),.24,timber)
    beam("Heavy oak roof truss",(26.85,y,6.89),(29.92,y,3.89),.24,timber)
    beam("Heavy oak collar",(24.43,y,4.63),(29.26,y,4.63),.26,timber)
for x in (23.70,29.80):
    box("Oak vault rim",x-.10,x+.1,9.02,26.14,3.67,3.86,timber)
for x in (24.22,29.5):
    for y in (10.18,13.42,17.69,20.79,24.73):
        cylinder("Entry recessed downlight",(x,y,3.94),.075,.025,lamp,12)
        fixture("Entry downlight",(x,y,3.92),(x,y,0),65,.35)
box("Fireplace island plinth",25.56,28.35,19.55,23.17,.083,.34,timber)
box("Fireplace island underglow",25.53,28.38,19.52,23.2,.098,.125,lamp)
for x1,x2,y1,y2 in ((25.54,26.59,19.55,23.17),(27.47,28.37,19.55,23.17),
                      (26.59,27.47,19.55,20.60),(26.59,27.47,21.80,23.17)):
    box("Four-sided grey fireplace banquette",x1,x2,y1,y2,.32,.48,gray)
box("Suspended Carrara hearth flue",26.59,27.48,20.6,21.8,1.60,6.30,marble)
box("Linear gas fireplace plinth",26.58,27.49,20.58,21.82,.47,.58,marble)
for x in (26.60,27.45):
    box("Glass-enclosed linear gas fire",x-.006,x+.006,20.61,21.79,.58,1.60,glass)
for y in (20.61,21.79):
    box("Glass-enclosed linear gas fire",26.60,27.45,y-.006,y+.006,.58,1.60,glass)
for i in range(12):
    sphere("Fire bed and flames",(27.03,20.66+i*.094,.596),(.047,.052,rng.uniform(.07,.17)),fire)
for x in (26.49,27.56):
    for y in (20.02,22.60):
        box("Fireplace sofa cushion",x-.11,x+.11,y-.23,y+.23,.50,.67,linen)
fixture("Skylight bounce",(27.65,20.30,5.63),(26.9,21,1.6),130,2.1,(.78,.87,1))
fixture("Entry window bounce",(29.30,22.11,2.67),(26.5,21,1),115,2,(.85,.92,1))
fixture("Entry indirect vault fill",(27.7,17.83,2.74),(27.0,21,5.2),90,1.65,(1,.87,.74))

collection("UCH 02 Main atrium, bridge, desk and hidden bar")
box("Main lobby oak floor",5.26,21.32,8.79,24,.0,.049,oak)
for ix in range(25):
    for iy in range(48):
        x,y=16.08+ix*.205,9.86+iy*.215
        box("Main lobby geometric floor",x,x+.201,y,y+.211,.050,.057,tiles[(ix+iy+(ix%4)*(iy%3))%4])
cylinder("Purdue-style seal field",(14.8,14.8,.052),1.80,.015,navy,96)
cylinder("Purdue-style seal inset",(14.8,14.8,.067),1.68,.006,brass,96)
cylinder("Purdue-style seal center",(14.8,14.8,.073),1.59,.005,navy,96)
for i in range(24):
    phase=math.tau*i/24
    x,y=14.8+1.33*math.cos(phase),14.8+1.33*math.sin(phase)
    cylinder("Seal perimeter inlay",(x,y,.079),.022,.003,brass,8)
for x0,x1,y0,y1 in ((5.46,21.03,9.06,10.00),(5.46,10.1,10,12.2),(10.1,16.3,9.8,20.3),
                    (5.46,21.08,19.8,20.34)):
    box("Lobby L02 slab leaving both atrium voids",x0,x1,y0,y1,3.4,3.60,concrete)
    box("Lobby L02 white oak finish",x0,x1,y0,y1,3.6,3.65,oak)
box("Double-height lobby ceiling",5.45,21.10,9.0,20.34,6.43,6.50,plaster)
for x in (10.10,16.30):
    ystart=12.20 if x==10.10 else 10.0
    box("Paneled balcony fascia",x-.071,x+.071,ystart,19.80,3.40,3.72,panel)
    box("Bronze balcony rail",x-.045,x+.045,ystart,19.80,4.63,4.72,rail)
    for i in range(8):
        y=ystart+i*(19.80-ystart)/7
        box("Bronze balcony rail",x-.036,x+.036,y-.035,y+.035,3.66,4.66,rail)
        if i<7:
            box("Mezzanine glass guards",x-.009,x+.009,y+.037,y+(19.80-ystart)/7-.037,3.73,4.64,glass)
for x in (10.28,15.80):
    box("Mezzanine structural piers",x-.24,x+.24,15.73,16.29,.05,6.43,panel)
    box("Mezzanine pier base",x-.275,x+.275,15.69,16.32,.05,.23,timber)
    sconce("Main atrium pier sconce",x,15.67,1.86)
for x in (6.7,9.30,11.78,14.46,17.60,19.65):
    for y in (11.7,15.0,17.7,19.1):
        z=3.37 if 10.1<x<16.3 else 6.41
        cylinder("Main atrium ceiling cans",(x,y,z),.088,.026,lamp,12)
        fixture("Main atrium downlight",(x,y,z-.04),(x,y,1),115 if z>4 else 60,.58)
wallpanels("Reception woodwork",16.38,19.87,4.76,6.36,axis="x")
box("Two-story ebonized bookcase back",16.64,20.64,19.42,19.86,1.10,6.32,timber)
for x in (16.64,17.96,19.26,20.64):
    box("Two-story bookcase division",x-.057,x+.057,19.15,19.86,1.10,6.36,timber)
for row in range(8):
    z=2.02+row*.53
    box("Two-story bookcase shelf",16.64,20.64,19.12,19.86,z,z+.06,timber)
    box("Warm shelf lighting",16.69,20.59,19.18,19.24,z-.016,z-.002,lamp)
    for col in range(40):
        x=16.71+col*.096
        if any(abs(x-a)<.11 for a in (17.96,19.26,20.64)):
            continue
        width=rng.uniform(.046,.081)
        box("Book spines",x,x+width,19.20+rng.uniform(0,.08),19.55,z+.062,z+rng.uniform(.30,.49),books[rng.randrange(len(books))])
box("Reception Carrara desk",16.90,20.34,17.97,18.72,.055,.92,marble)
for a,b in ((16.90,18.02),(19.25,20.34)):
    box("Reception stepped Carrara counter",a,b,17.91,18.76,.91,1.12,marble)
for x in (17.20,20.01):
    cylinder("Reception banker lamp base",(x,18.26,1.12),.13,.027,brass)
    cylinder("Reception banker lamp stem",(x,18.26,1.14),.013,.30,brass)
    cylinder("Reception banker lamp shade",(x,18.26,1.41),.17,.081,brass,20,.04)
    fixture("Reception desk lamp",(x,18.26,1.40),(x,18.13,.50),26,.15)
for x in (17.12,20.25):
    fixture("Reception joinery wash",(x,18.71,5.92),(x,19.47,3.76),125,1.5)
for y in (13.16,16.25,18.50):
    sofa("West atrium lounge seating",8.38,y,.055,1.75,.72,gray,math.pi/2)
    sofa("West atrium blue lounge chair",6.82,y+.14,.055,.70,.68,navy,-math.pi/2)
    table("West atrium coffee table",7.60,y,.055,.39,.41)
for x,y in ((12.18,13.48),(14.98,17.87)):
    sofa("Library landing seating",x,y,3.65,1.8,.76,gray,math.pi)
    sofa("Library landing cognac chair",x+.24,y+1.14,3.65,.76,.70,cognac)
    table("Library limestone cocktail table",x+.13,y+.58,3.65,.39,.35)
for x in (11.26,15.02):
    table("Library study tables",x,19.24,3.65,.41,.74)
wallpanels("Hidden bar perimeter panels",5.63,20.13,3.56,3.10)
wallpanels("Hidden bar rear panels",5.66,23.49,5.36,3.10,axis="x")
for x in (5.85,6.47,10.46):
    wallpanels("Concealed bar folding door leaves",x,20.04,.60,2.95,axis="x")
box("Hidden bar Carrara counter",6.42,10.35,21.04,21.77,.055,1.13,marble)
box("Hidden bar Carrara return",9.92,10.50,21.71,22.53,.055,1.13,marble)
beam("Hidden bar brass footrail",(6.52,20.84,.23),(10.23,20.84,.23),.038,brass)
box("Hidden bar ebonized shelf",6.15,10.60,22.98,23.43,.12,2.77,timber)
for z in (1.02,1.56,2.14):
    box("Hidden bar backlit bottle shelf",6.15,10.6,22.75,23.0,z,z+.07,timber)
    box("Hidden bar shelf strip",6.21,10.54,22.79,22.84,z-.015,z-.002,lamp)
    for j in range(17):
        x=6.3+j*.241
        r=rng.uniform(.038,.075)
        h=rng.uniform(.14,.27)
        mat=books[rng.randrange(len(books))]
        cylinder("Bar bottle assortment",(x,22.86,z+.07),r,h,mat,10,.67*r)
        cylinder("Bar bottle assortment",(x,22.86,z+.07+h),r*.44,.064,mat,10)
fixture("Concealed bar bottle lighting",(8.42,22.52,2.84),(8.42,23.4,1.6),115,1.56)
fixture("West curtain wall fill",(5.73,15.80,4.45),(9.3,16,1.2),205,3.1,(.78,.88,1))

collection("UCH 03 PMU junction, grand stair, and fitness center")
box("South junction walkout base",4.73,14.49,.43,8.82,0,.052,oak)
for z,h in ((2.55,.23),(6.85,.24)):
    prism("Canted bay stepped slab",canted,z-h,z,concrete)
    box("South junction stepped slab",4.72,14.50,.43,5.08,z-h,z,concrete)
    box("Alumni Room stepped slab",14.53,24.99,.65,4.64,z-h,z,concrete)
box("C-Link upper isolated slab",14.55,20.20,4.69,8.72,5.15,5.4,concrete)
box("PMU transition top landing",15.59,19.53,.45,4.84,2.32,2.55,oak)
for i in range(14):
    y=9.80-(i+1)*5/14
    z=.05+(i+1)*2.5/14
    box("Grand South 14 oak risers",15.60,19.50,y,y+5/14,.05,z,oak)
    box("Grand South tread nosing",15.6,19.50,y-.023,y+.031,z-.035,z,timber)
for x in (15.68,17.55,19.43):
    beam("Grand South inclined brass rail",(x,9.76,.98),(x,4.78,3.52),.042,brass)
    for i in range(8):
        y=9.76-i*4.98/7
        z=.05+i*2.5/7
        beam("Grand South handrail balusters",(x,y,z),(x,y,z+.91),.025,rail)
for x in (15.45,19.55):
    for i in range(14):
        y=9.80-(i+1)*5/14
        z=.05+(i+1)*2.5/14
        box("Grand South navy cheek",x,x+.13,y,y+5/14,.05,z+.71,panel)
for i,x in enumerate((7.47,9.86)):
    box("South twin elevator hoistways",x-1.02,x+1.02,6.97,9.05,.052,9.76,paint)
    for level in (.05,3.65,6.85):
        box("South elevator split bronze car doors",x-.66,x+.66,6.926,6.974,level+.02,level+2.14,brass)
        box("South elevator door seam",x-.012,x+.012,6.916,6.927,level+.05,level+2.1,rail)
        box("South elevator call panel",x+.76,x+.86,6.916,6.944,level+.99,level+1.25,rail)
box("Fitness speckled resilient floor",5.32,11.49,24.0,41.51,0,.052,rubber)
box("Fitness gypsum ceiling",5.45,11.55,24.0,41.50,3.24,3.31,plaster)
box("Fitness mirror wall",11.44,11.55,24.02,41.50,.065,3.22,paint)
mirror=color("Fitness mirrors",(.84,.86,.88),.085,.95)
for y in (26,29.9,33.8,37.7):
    box("Fitness wall mirrors",11.42,11.44,y-.93,y+.93,.52,2.62,mirror)
for y in (29.8,34.8):
    box("Fitness white columns",9.38,9.82,y-.22,y+.22,.05,3.27,plaster)
for y in (27.2,28.4,32.8,34.0,37.6,38.8):
    box("Treadmill running deck",5.99,7.98,y-.31,y+.31,.075,.21,rail)
    for dy in (-.24,.24):
        beam("Treadmill handlebars",(6.21,y+dy,.19),(6.32,y+dy,1.17),.047,rail)
    box("Treadmill screen",6.18,6.54,y-.29,y+.29,1.08,1.19,panel)
for y in (25.6,29.1,33.0,37.1,40.2):
    box("Fitness linear light",8.68,9.76,y-.05,y+.05,3.196,3.215,lamp)
    fixture("Fitness ceiling light",(9.1,y,3.15),(8.6,y,0),85,1)
for y in (25.38,38.63):
    box("Gym upholstery bench",9.74,10.94,y-.23,y+.23,.41,.50,panel)
    for x in (9.86,10.85):
        box("Gym bench pedestal",x-.04,x+.04,y-.17,y+.17,.065,.45,rail)
for i in range(12):
    y=25.22+i*.23
    for z in (.34,.64):
        beam("Fitness free weights",(10.94,y-.05,z),(11.29,y+.05,z),.08,rail)

def floor_rect(name,x0,x1,y0,y1,z,mat=carpet):
    if z>.1:
        box(name+" structural floor",x0,x1,y0,y1,z-.25,z-.026,concrete)
    box(name+" finish",x0,x1,y0,y1,max(z-.025,0),z,mat)

def dogleg(name,x0,x1,y0,y1,levels,rotation=0):
    w=x1-x0
    run=y1-y0
    cx=(x0+x1)/2
    cy=(y0+y1)/2
    for z0,z1 in zip(levels,levels[1:]):
        for leg in range(2):
            lift=(z1-z0)/2
            for i in range(9):
                y=y0+.56+i*(run-1.1)/9
                if leg==1:
                    y=y1-.56-(i+1)*(run-1.1)/9
                xx=x0+(.07 if leg==0 else w/2+.05)
                height=z0+leg*lift+(i+1)*lift/9
                box(name+" treads",xx,xx+w/2-.11,y,y+(run-1.1)/9,height-.19,height,concrete,rotation,(cx,cy))
            height=z0+leg*lift
            box(name+" landings",x0+.05,x1-.05,y0+.02 if leg==0 else y1-.56,
                y0+.56 if leg==0 else y1-.02,height-.14,height,concrete,rotation,(cx,cy))

dogleg("Enclosed south stair",11.85,14.37,5.18,9.58,[.05,3.65,6.85])
dogleg("Enclosed midwing stair",14.03,16.15,39.06,41.63,[.05,3.65,6.85])
dogleg("West six-level stair tower",6.41,9.36,75.33,81.77,[.05,3.65,6.85,9.95,13.05,16.05],math.pi/2)
dogleg("North east egress stair",32.58,34.88,110.62,116.54,[.05,3.65,6.85,9.95,13.05])

# Standard room layouts are oriented in their local corridor-to-window direction.
rooms = []
def room(key,cx,cy,width,depth,angle,z,top,double=False):
    rooms.append({"name":key,"center":[cx,cy],"floor":z,"width":width,"depth":depth,"type":"double" if double else "king"})
    w,d=width/2,depth/2
    def cr(label,x0,x1,y0,y1,z0,z1,mat):
        box(label,cx+x0,cx+x1,cy+y0,cy+y1,z+z0,z+z1,mat,angle,(cx,cy))
    cr("Guest corridor entry wall",-w,-w+.18,-d,-d+.12,0,top,paint)
    cr("Guest corridor entry wall",-w+1.12,w,-d,-d+.12,0,top,paint)
    cr("Guest corridor door lintel",-w+.18,-w+1.12,-d,-d+.12,2.12,top,paint)
    cr("Guestroom door leaf",-w+.18,-w+.235,-d+.05,-d+1.01,.025,2.075,timber)
    cr("Guestroom demising wall",-w,-w+.105,-d,d,0,top,paint)
    cr("Guestroom ceiling",-w,w,-d,d,top,top+.075,plaster)
    bath=min(1.75,width-.93)
    cr("Guest bath hex-tile floor",w-bath,w,-d+.13,-d+2.13,.002,.013,rubber)
    cr("Guest bath pod",w-bath,w-bath+.095,-d+.12,-d+1.14,0,top,paint)
    cr("Guest bath pod",w-bath,w,-d+2.02,-d+2.12,0,top,paint)
    cr("Guest bath threshold lintel",w-bath,w-bath+.095,-d+1.14,-d+2.03,2.03,top,paint)
    cr("Guest shower tiled pan",w-.91,w-.10,-d+1.20,-d+1.99,.014,.067,enamel)
    cr("Guest shower divider",w-.91,w-.893,-d+1.2,-d+1.97,.068,1.94,glass)
    cr("Guest bath vanity",w-.55,w-.10,-d+.18,-d+.99,.41,.86,timber)
    cr("Guest bath vanity marble",w-.58,w-.07,-d+.15,-d+1.02,.86,.91,marble)
    cr("Guest bath above-counter basin",w-.49,w-.14,-d+.31,-d+.69,.91,1.01,enamel)
    cr("Guest bath mirror",w-.113,w-.091,-d+.19,-d+.94,1.16,2.05,mirror)
    cr("Guest bath toilet",w-.65,w-.26,-d+.99,-d+1.36,.01,.45,enamel)
    cr("Dark guestroom wardrobe",-w+.14,-w+.77,-d+.98,-d+1.77,0,2.11,timber)
    bx0,bx1=-w+.26,w-.26
    bedcount=2 if double and width>3.55 else 1
    for index in range(bedcount):
        bw=min(1.94 if bedcount==1 else 1.20,(bx1-bx0)/bedcount-.18)
        bc=0 if bedcount==1 else (index-.5)*(bw+.26)
        head_y=d-.56
        foot_y=head_y-2.04
        cr("Dark upholstery bed base",bc-bw/2,bc+bw/2,foot_y,head_y,.095,.38,timber)
        cr("Tucked cotton mattress",bc-bw/2,bc+bw/2,foot_y,head_y,.38,.57,linen)
        cr("White quilt",bc-bw/2-.019,bc+bw/2+.019,foot_y-.044,head_y-.44,.55,.621,linen)
        cr("Old Gold upholstered headboard",bc-bw/2-.057,bc+bw/2+.057,head_y,head_y+.12,.38,1.37,gold)
        for b in (-.23,.23):
            cr("Guest bed pillow",bc+b-.19,bc+b+.19,head_y-.51,head_y-.19,.58,.70,linen)
        cr("Guest bed navy throw",bc-bw/2,bc+bw/2,foot_y+.08,foot_y+.41,.621,.644,navy)
    cr("Guest blackout lining",-w+.21,w-.21,d-.14,d-.08,top-.45,top-.055,linen)
    cr("Guest writing desk",-w+.21,-w+1.30,d-.68,d-.22,.66,.725,timber)
    cr("Guest writing chair",-w+.47,-w+.98,d-1.10,d-.70,.33,.46,cognac)
    cr("Guest bedside table",w-.65,w-.18,.06,.52,.38,.52,timber)
    cr("Guest bedside light",w-.55,w-.28,.16,.40,.76,.95,lamp)
    cr("Guest casework bench",w-.82,w-.17,d-.67,d-.24,.28,.47,cognac)
    return None

levels=[.05,3.65,6.85,9.95,13.05]
def room_row(key,z,top,axes,start,end,interior,exterior,side):
    breaks=[start,*[(a+b)/2 for a,b in zip(axes,axes[1:])],end]
    for index,(left,right) in enumerate(zip(breaks,breaks[1:])):
        u=(left+right)/2
        v=(interior+exterior)/2
        x,y=(v,u) if side in ("W","E") else (u,v)
        angle={"W":math.pi/2,"E":-math.pi/2,"N":0,"S":math.pi}[side]
        room(key+" segment "+str(index+1),x,y,right-left,abs(exterior-interior),
             angle,z,top,index%4==2)

for idx,z in enumerate(levels,1):
    collection("UCH L%02d guest floors and corridors"%idx)
    top=[3.25,6.35,9.45,12.55,15.65][idx-1]-z
    prefix="L"+str(idx)
    if idx<=3:
        floor_rect(prefix+" south wing",5.49,21.05,24 if idx==1 else 20.33 if idx==2 else 8.97,40.65,z)
        floor_rect(prefix+" south wing corridor",11.80,13.8,20.34 if idx<3 else 9.1,44.12,z,carpet)
        floor_rect(prefix+" floor at knuckle",8.97,24.45,41.12,44.06,z)
        floor_rect(prefix+" middle wing",14.45,30.38,44.25,76.71,z)
        floor_rect(prefix+" tower",24.74,30.56,41.05,47.31,z,oak)
        floor_rect(prefix+" connector",15.53,23.80,76.89,82.28,z)
        floor_rect(prefix+" connector",23.79,27.11,77.10,79.37,z)
        floor_rect(prefix+" low east guest rooms",13.86,21.08,26.41,40.64,z)
        if idx>1:
            west_axes=[21.88,28.02,34.13,38.73]
            west_start=20.35
            if idx==3:
                west_axes=[10.35,15.50,*west_axes]
                west_start=9.18
            room_row(prefix+" south west wing",z,top,west_axes,west_start,41.35,11.78,5.50,"W")
        east_axes=[28.26,34.34,38.95] if idx==1 else [22.19,28.26,34.34,38.95]
        east_start=26.49 if idx==1 else 20.35
        if idx==3:
            east_axes=[15.72,*east_axes]
            east_start=9.22
        room_row(prefix+" south east wing",z,top,east_axes,east_start,40.57,13.83,21.08,"E")
        room_row(prefix+" middle west wing",z,top,[46.0,50.45,56.43,62.5,68.68,74],44.12,76.62,20.79,14.48,"W")
        room_row(prefix+" middle east wing",z,top,[50.60,56.68,62.72,68.77,74.22],47.37,76.76,22.84,30.36,"E")
        for x,y in ((13.1,25.6),(21.79,55.3),(21.79,71.9)):
            box("Guest corridor ceiling trim",x-.95,x+.95,y-4.5,y+4.5,z+top,z+top+.12,plaster)
            box("Guest corridor ceiling luminaire",x-.12,x+.12,y-.29,y+.29,z+top-.024,z+top,lamp)
        prism("Bay Suite canted timber floor",[(30.33,42.52),(31.91,43.66),(31.91,44.98),(30.33,46.08)],z-.025,z,oak)
        sofa("Bay Suite cognac sofa",29.57,44.58,z,1.95,.68,cognac,math.pi/2)
        sofa("Bay Suite lounge chair",30.91,44.92,z,.69,.63,gray,-math.pi/2)
        table("Bay Suite round dining table",26.18,43.04,z,.59,.74)
        for a in range(6):
            phase=math.tau*a/6
            sofa("Bay suite dining chairs",26.18+.86*math.cos(phase),43.04+.86*math.sin(phase),
                 z,.43,.4,cognac,phase-math.pi/2)
        box("Bay suite king upholstered base",26.89,28.52,45.36,47.21,z+.1,z+.38,timber)
        box("Bay suite king mattress",26.85,28.56,45.32,47.13,z+.38,z+.59,linen)
        box("Bay suite Old Gold headboard",26.8,28.61,47.03,47.18,z+.38,z+1.27,gold)
        box("Bay suite living and sleeping division",24.84,28.91,44.97,45.10,z,z+top,paint)
        box("Bay suite wet bar",25.00,25.55,45.61,47.05,z,z+.83,timber)
        box("Bay suite wet bar marble top",24.94,25.60,45.55,47.11,z+.83,z+.89,marble)
    floor_rect(prefix+" north west wing",.24,15.04,78.76,114.99,z)
    floor_rect(prefix+" north bar",6.80,32.06,104.20,119.08,z)
    floor_rect(prefix+" north fire-stair landings",32.26,34.70,106.79,110.60,z)
    room_row(prefix+" north block west outer",z,top,[81,85.21,86.92,92.42,94.15,99.62,101.36,107.73,112.62],
             79.31,113.74,5.80,.28,"W")
    room_row(prefix+" north block west courtyard",z,top,[85.22,86.92,92.48,94.13,99.72,101.36],
             83.02,103.77,7.80,15.05,"E")
    room_row(prefix+" north block north facing",z,top,[8.38,13.02,14.73,18.48,20.19,24.75,29.66],
             7.13,31.98,112.80,119.08,"N")
    room_row(prefix+" north block courtyard south",z,top,[16.68,18.41,24.79,29.70],
             15.62,32.19,111.0,104.19,"S")
    for x,y in ((6.8,90.22),(6.8,100.22),(20.33,111.9),(27.91,111.9)):
        box("North gallery ceiling",x-.67,x+.67,y-1.5,y+1.5,z+top,z+top+.08,plaster)
        box("North gallery ceiling luminaire",x-.15,x+.15,y-.28,y+.28,z+top-.027,z+top,lamp)
    box("North elevator tower enclosure",12.22,14.79,105.81,109.20,z,z+top,paint)
    box("North elevator trim panel",12.32,14.68,109.19,109.3,z,z+2.23,panel)
    box("North elevator pair of doors",12.68,14.28,109.29,109.326,z+.04,z+2.11,brass)
    box("North elevator meeting line",13.46,13.49,109.325,109.337,z+.06,z+2.13,rail)

# Structural connections are cut only through the walls on the documented corridor path.
for z in levels[:3]:
    for name,bounds in [
        ("UCH_SBody_Walls",(11.82,13.74,43.54,44.49,z+.002,z+2.22)),
        ("UCH_MidBlock_Walls",(14.03,14.72,42.04,44.02,z+.002,z+2.22)),
        ("UCH_MidBlock_Walls",(20.80,22.77,76.49,77.28,z+.002,z+2.22)),
        ("UCH_Connector_Walls",(20.80,22.77,76.63,77.49,z+.002,z+2.22)),
        ("UCH_Connector_Walls",(15.22,15.87,80.27,82.11,z+.002,z+2.22)),
        ("UCH_NorthBlock_Walls",(14.86,15.64,80.27,82.11,z+.002,z+2.22)),
        ("UCH_Tower_Walls",(24.42,24.94,43.96,45.53,z+.002,z+2.22)),
        ("UCH_Tower_Walls",(30.22,30.78,43.44,45.21,z+.002,z+2.24)),
        ("UCH_Oriel_Walls",(30.37,30.77,43.44,45.21,z+.002,z+2.24)),
    ]:
        cut(bpy.data.objects[name],bounds)

for (col,name,material),(v,f) in staging.items():
    mesh_obj(name,v,f,material,col)
asset["PMUC revision"]="R04"
asset["Interior documentation"]="2019 Purdue BOT room plan; 2020 Purdue for Life tour; Marriott Autograph Collection photography"
asset["Interior qualifications"]="Above grade. Facade shell 0.095–0.125 m model thickness; original wall buildup unavailable. Guestroom fit-outs are typological and serve the measured wing and corridor arrangement. Concealed services and basement layout lack plan documentation."
asset["Exterior qualifications"]="Northern and western unphotographed elevations retain R02 plan- and aerial-derived geometry."
asset["Guest room typologies modeled"]=len(rooms)
asset["R02 input SHA256"]=BASE
for data in (bpy.data.meshes,bpy.data.libraries):
    for block in list(data):
        if not block.users:
            data.remove(block)
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True)
import json
(ROOT/"guestroom_schedule.json").write_text(json.dumps(rooms,indent=2))
