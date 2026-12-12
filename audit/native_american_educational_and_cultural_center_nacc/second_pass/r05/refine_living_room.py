"""NACC R05 visible living-room correction from Purdue's 2020 tour."""
import hashlib
import math
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

source=Path(bpy.data.filepath)
out=Path(__file__).resolve().parent
expected="786be8dd918c559b33a40026f1b110fd520fe4f410645d447194b36225c4ec7f"
if hashlib.sha256(source.read_bytes()).hexdigest()!=expected:
    raise ValueError("Open the exact frozen NACC R04 asset")
asset=bpy.data.collections["Asset_native_american_educational_and_cultural_center_nacc"]

def move_y(name,delta):
    for v in bpy.data.objects[name].data.vertices:
        v.co.y+=delta

move_y("Black firebox rear shroud",.114)
move_y("Living room black display over mantel",.134)

# Preserve the representative map display in the map-room zone, clear of
# the living-room mantel and the narrow east exterior sash bank.
for name in ("Welcome room framed map backing","Welcome room archival display matte"):
    obj=bpy.data.objects[name]
    obj.name=name.replace("Welcome room","Map room")
    for vertex in obj.data.vertices:
        x,y,z=vertex.co
        vertex.co.x=5.174+(y-.932)*.68
        vertex.co.y=-1.28+x*.69
        vertex.co.z=z-.20

# The video shows the arched case to the hearth's right when looking south.
# Keep both existing doorways intact by fitting the alcove into its wall pier.
for obj in asset.all_objects:
    if not obj.name.startswith(("Curved living-room display alcove","Arched display alcove","Living room alcove cream")):
        continue
    for v in obj.data.vertices:
        v.co.x=-1.824+(v.co.x-2.01)*.606

# Brick coursing runs across the fireplace with alternating stagger, unlike
# the horizontal clapboards used on the exterior.
hearth=bpy.data.materials["NACC Gray brick living-room fireplace"]
nodes=hearth.node_tree.nodes
links=hearth.node_tree.links
shader=nodes.get("Principled BSDF")
for link in list(links):
    if link.to_node==shader and link.to_socket.name in ("Base Color","Normal"):
        links.remove(link)
tex=nodes.new("ShaderNodeTexCoord")
sep=nodes.new("ShaderNodeSeparateXYZ")
vector=nodes.new("ShaderNodeCombineXYZ")
links.new(tex.outputs["Object"],sep.inputs["Vector"])
links.new(sep.outputs["X"],vector.inputs["X"])
links.new(sep.outputs["Z"],vector.inputs["Y"])
brick=nodes.new("ShaderNodeTexBrick")
brick.offset=.5
brick.inputs["Scale"].default_value=1.0
brick.inputs["Brick Width"].default_value=.235
brick.inputs["Row Height"].default_value=.071
brick.inputs["Mortar Size"].default_value=.007
brick.inputs["Color1"].default_value=(.119,.098,.082,1)
brick.inputs["Color2"].default_value=(.166,.145,.126,1)
brick.inputs["Mortar"].default_value=(.33,.30,.264,1)
links.new(vector.outputs["Vector"],brick.inputs["Vector"])
links.new(brick.outputs["Color"],shader.inputs["Base Color"])
bump=nodes.new("ShaderNodeBump")
bump.invert=True
bump.inputs["Strength"].default_value=.34
bump.inputs["Distance"].default_value=.004
links.new(brick.outputs["Fac"],bump.inputs["Height"])
links.new(bump.outputs["Normal"],shader.inputs["Normal"])

root=bpy.data.objects["AssetRoot"]
first=bpy.data.collections["NACC first floor welcome, map room and kitchen"]
upper=bpy.data.collections["NACC second floor library, meeting room and offices"]
plaster=bpy.data.materials["NACC Warm interior wall"]
siding=bpy.data.materials["NACC Ivory lap siding"]
trim=bpy.data.materials["NACC Cream painted millwork"]
wood=bpy.data.materials["NACC Warm finished oak"]

def mesh(name,verts,faces,material,col):
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces)
    me.update()
    me.materials.append(material)
    ob=bpy.data.objects.new(name,me)
    col.objects.link(ob)
    ob.parent=root
    return ob

def box(name,x0,x1,y0,y1,z0,z1,material,col):
    return mesh(name,[(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))],
                [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],material,col)

def profile(name,poly,y0,y1,mat,col):
    n=len(poly)
    faces=[tuple(range(n)),tuple(reversed(range(n,n*2)))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return mesh(name,[(x,y,z) for y in (y0,y1) for x,z in poly],faces,mat,col)

# An unmistakable semicircular living-room portal appears at the left side
# of the fireplace at 00:25. Fit its shoulder beneath the existing header.
mid=1.712
rad=.541
arch_spring=2.280
curve=[(mid+rad*math.cos(i*math.pi/32),arch_spring+rad*math.sin(i*math.pi/32)) for i in range(33)]
shape=[(mid-rad,2.847),(mid+rad,2.847),*curve]
profile("Living-room arched side passage",shape,.779,.921,plaster,first)

# The tour's upper meeting room has two nearby floor-length sash assemblies
# on perpendicular walls. The assignment is inferred to the NE corner of
# the main house, whose existing north/east tall sashes can support that view.
for ob in list(upper.objects):
    if ob.name.startswith(("210 rounded upper conference","210 thick wooden pedestal","210 gray conference")):
        for v in ob.data.vertices:
            v.co.x-=3.28
            v.co.y+=2.74
for x in (2.435,3.385):
    box("Conference north dark sash casing",x-.033,x+.033,4.423,4.47,4.155,5.736,wood,upper)
for z in (4.178,5.708):
    box("Conference north dark head and sill",2.418,3.402,4.406,4.478,z-.032,z+.033,wood,upper)
for y in (2.949,3.831):
    box("Conference east dark sash casing",4.838,4.881,y-.034,y+.034,4.190,5.677,wood,upper)
for z in (4.192,5.657):
    box("Conference east dark head and sill",4.821,4.881,2.923,3.856,z-.031,z+.035,wood,upper)
lamp=bpy.data.objects["210 east conference ceiling globe ceiling globe"]
for vertex in lamp.data.vertices:
    vertex.co.x-=3.21
    vertex.co.y+=2.66
light=bpy.data.objects["210 east conference ceiling globe"]
light.location.x-=3.21
light.location.y+=2.66

# The visible University Street gable end is vertical pale clapboard. Open
# the old model's eastern hip plane and carry the shingled ridge to the rake.
roof=bpy.data.objects["Broad long-ridge dark roof"]
old=roof.data
verts=[list(v.co) for v in old.vertices]
for i in (5,11):
    verts[i][0]=5.37
faces=[tuple(p.vertices) for p in old.polygons if p.index not in (1,5)]
replacement=bpy.data.meshes.new(roof.name)
replacement.from_pydata(verts,[],faces)
replacement.update()
for material in old.materials:
    replacement.materials.append(material)
roof.data=replacement
bpy.data.meshes.remove(old)
east_face=[(5.009,-4.73,6.104),(5.009,4.612,6.104),(5.009,-.05,8.415)]
mesh("University Street white siding gable end",east_face,[(0,1,2)],siding,asset)
for p,q in (((5.363,-5.027,6.143),(5.363,-.050,8.550)),((5.363,4.959,6.143),(5.363,-.050,8.550))):
    a,b=Vector(p),Vector(q)
    rot=Vector((0,0,1)).rotation_difference(b-a)
    corner=[rot@Vector((x*.069,y*.069,0)) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
    mesh("University Street white gable rake",[tuple(v+c) for v in (a,b) for c in corner],
         [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],trim,asset)

asset["NACC revision"]="R05"
asset["R04 input SHA256"]=expected
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/source.name),compress=True)
