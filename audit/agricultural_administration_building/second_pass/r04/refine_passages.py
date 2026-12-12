"""AGAD R04, glazing assemblies and working stair transfer landings."""
from pathlib import Path
import hashlib
import math

import bpy
import bmesh
from mathutils import Vector

folder=Path(__file__).resolve().parent
previous="525f4060458bbfe6273c035e632e208dc6b2e99e101f14aa3aa6015963daf52d"
source=Path(bpy.data.filepath)
if hashlib.sha256(source.read_bytes()).hexdigest()!=previous:
    raise ValueError("Open the exact R03 asset before refining")
asset=bpy.data.collections["Asset_agricultural_administration_building"]
cores=bpy.data.collections["AGAD Vertical circulation and formal entry"]
root=bpy.data.objects["AssetRoot"]
bronze=bpy.data.materials["AGAD Interior Bronzed ironwork"]
glass=bpy.data.materials["AGAD Interior Door glass"]
slate=bpy.data.materials["AGAD Interior Slate stair treads"]
tile=bpy.data.materials["AGAD Interior Warm terrazzo"]
oak=bpy.data.materials["AGAD Interior Stained oak trim"]

def oriented_box(name, a, b, z0, z1, depth, material, collection=cores):
    a,b=Vector(a),Vector(b)
    axis=(b-a).normalized()
    normal=depth*.5*Vector((-axis.y,axis.x))
    ring=(a-normal,b-normal,b+normal,a+normal)
    faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
    me=bpy.data.meshes.new(name)
    me.from_pydata([(xy.x,xy.y,z) for z in (z0,z1) for xy in ring],[],faces)
    me.update()
    me.materials.append(material)
    obj=bpy.data.objects.new(name,me)
    collection.objects.link(obj)
    obj.parent=root
    return obj

for name in (
    "North inner bronze glazed assembly frames","North inner bronze glazed assembly rails",
    "North internal vestibule vision glass","East inner bronze vestibule stile",
    "East inner bronze vestibule rail","East vestibule interior glazing",
):
    bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)

def inner_assembly(name,start,stop,entry,z0,head,top,open_directions):
    start,stop=Vector(start),Vector(stop)
    along=(stop-start).normalized()
    span=(stop-start).length
    normal=Vector((-along.y,along.x))
    left,right=entry
    def strip(label,u0,u1,bottom,upper,depth,material):
        oriented_box(name+" "+label,start+along*u0,start+along*u1,bottom,upper,depth,material)
    for t in (0,left,right,span):
        strip("bronze jamb",t-.039,t+.039,z0,top,.078,bronze)
    for u0,u1 in ((.042,left-.041),(right+.041,span-.042)):
        strip("fixed sidelight",u0,u1,z0+.077,head-.038,.009,glass)
        for h in (z0+.046,z0+1.12):
            strip("sidelight cross bar",u0,u1,h-.028,h+.028,.071,bronze)
    strip("glazed transom",.039,span-.039,head+.046,top-.039,.009,glass)
    for h in (head,top):
        strip("full-width bronze transom rail",0,span,h-.04,h+.04,.073,bronze)
    gap=right-left
    for i,(hinge,sign) in enumerate(((left,1),(right,-1))):
        origin=start+along*hinge
        direction=math.cos(math.radians(81))*along*sign+math.sin(math.radians(81))*normal*open_directions[i]
        width=(gap-.08)*.5
        outer=origin+direction*width
        oriented_box(name+" hinged vision leaf",origin+direction*.051,outer-direction*.048,z0+.15,head-.093,.009,glass)
        for p0,p1 in ((origin,origin+direction*.055),(outer-direction*.055,outer)):
            oriented_box(name+" operable leaf stile",p0,p1,z0+.018,head-.056,.056,bronze)
        for low,high in ((z0+.018,z0+.17),(head-.10,head-.056),(z0+1.00,z0+1.052)):
            oriented_box(name+" operable leaf rail",origin,outer,low,high,.061,bronze)

inner_assembly("North inner vestibule",(-4.39,11.963),(.33,11.963),(.89,3.82),
               2.526,4.757,5.42,(-1,-1))
inner_assembly("East inner vestibule",(26.184,2.63),(26.184,6.27),(.92,2.54),
               .059,2.235,4.39,(-1,-1))

# Align narrow stair-side bridges with both the open main corridor and the dog-leg
# return landings. Each bridge runs alongside the stringer, outside the tread run.
for level in (2.5,7.53):
    for label,x0,x1,y0,y1,edge in (
        ("West stair path", -30.15,-29.44,4.32,6.96,-30.10),
        ("East stair path", 24.36,25.03,2.17,5.73,24.99),
    ):
        oriented_box(label+" landing",(x0,(y0+y1)*.5),(x1,(y0+y1)*.5),level-.14,level,
                     y1-y0,slate)
        for y in (y0+.46,y0+1.10,y0+1.74,y0+2.37,y1-.17):
            oriented_box(label+" guard upright",(edge-.019,y),(edge+.019,y),level+.015,level+.93,.038,bronze)
        oriented_box(label+" solid oak guard rail",(edge,y0+.42),(edge,y1-.13),level+.923,level+.973,.057,oak)

# S09 shows the horizontal blocking level terminating beside the tympanum.
# Recover the R03 box for that molding and retain only its end sections.
origin=Vector((-7.787,14.711))
axis=(Vector((3.831,14.591))-origin).normalized()
normal=Vector((-axis.y,axis.x))
center=5.807
trim_obj=bpy.data.objects["AGAD_Limestone_Trim"]
bm=bmesh.new()
bm.from_mesh(trim_obj.data)
remain=set(bm.verts)
seen=0
while remain:
    first=remain.pop()
    stack=[first]
    shell={first}
    while stack:
        current=stack.pop()
        for edge in current.link_edges:
            v=edge.other_vert(current)
            if v in remain:
                remain.remove(v)
                stack.append(v)
                shell.add(v)
    if len(shell)!=8:
        continue
    aa=[(Vector(v.co[:2])-origin).dot(axis) for v in shell]
    zz=[v.co.z for v in shell]
    if abs(min(aa)-(center-2.295))<.006 and abs(max(aa)-(center+2.295))<.006 and (
            abs(min(zz)-5.59)<.003 and abs(max(zz)-5.71)<.003):
        bmesh.ops.delete(bm,geom=list(shell),context="VERTS")
        seen+=1
assert seen==1, seen
bm.to_mesh(trim_obj.data)
bm.free()
trim_mat=trim_obj.data.materials[0]
for u0,u1 in ((center-2.295,center-1.475),(center+1.475,center+2.295)):
    oriented_box("North portal tympanum lateral molding",origin+axis*u0+normal*.03,
                 origin+axis*u1+normal*.03,5.59,5.71,.26,trim_mat,asset)
inscription=bpy.data.objects["AGAD_Inscription"]
for vertex in inscription.data.vertices:
    d=(Vector(vertex.co[:2])-origin).dot(normal)
    moved=.042+(d-.030)*2.65
    vertex.co.x+=normal.x*(moved-d)
    vertex.co.y+=normal.y*(moved-d)
stone_letters=inscription.data.materials[0].node_tree.nodes.get("Principled BSDF")
stone_letters.inputs["Base Color"].default_value=(.36,.337,.285,1)
for m in bpy.data.objects["AGAD_Glass"].data.materials:
    shader=next(n for n in m.node_tree.nodes if n.bl_idname=="ShaderNodeBsdfPrincipled")
    shader.inputs["IOR"].default_value=1.52
    shader.inputs["Roughness"].default_value=.025

asset["AGAD release"]="R04 exterior and interior"
asset["R03 input SHA256"]=previous
bpy.context.preferences.filepaths.save_version=0
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(folder/source.name),compress=True)
