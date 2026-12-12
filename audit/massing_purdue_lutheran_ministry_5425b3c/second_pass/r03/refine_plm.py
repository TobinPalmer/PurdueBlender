"""Refine Purdue Lutheran Ministry's photographed finishes and stair guards."""
import hashlib
import math
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector

root_dir, base, output, sign_source = map(Path, sys.argv[sys.argv.index("--")+1:])
sys.path.insert(0,str(root_dir/"scripts"/"second_pass"))
from sp_kit import bm_prism, mat_plain, uv_walls

expected = "62025910b0fb1be509807ee069ebf00b274c222ffa2cea3941631ff72e939c8f"
assert hashlib.sha256(base.read_bytes()).hexdigest() == expected
bpy.ops.wm.open_mainfile(filepath=str(base))
asset_id = output.stem
collection = bpy.data.collections["Asset_"+asset_id]
root = bpy.data.objects["AssetRoot_"+asset_id]

def material(name):
    return bpy.data.materials["PLM | "+name]

def make_mesh(name, verts, faces, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    obj = bpy.data.objects.new(name,mesh)
    collection.objects.link(obj)
    obj.parent = root
    mesh.materials.append(mat)
    return obj

def boxes(name, dimensions, key):
    mesh = bmesh.new()
    for x0,x1,y0,y1,z0,z1 in dimensions:
        bm_prism(mesh,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1)
    bmesh.ops.recalc_face_normals(mesh,faces=list(mesh.faces))
    data=bpy.data.meshes.new(name)
    mesh.to_mesh(data)
    mesh.free()
    obj=bpy.data.objects.new(name,data)
    collection.objects.link(obj)
    obj.parent=root
    data.materials.append(material(key))
    return obj

def guard(name,start,end,z,key,height):
    x0,y0=start
    x1,y1=end
    n=math.ceil(math.dist(start,end)/.11)
    r=.019
    pieces=[]
    for i in range(n+1):
        x=x0+(x1-x0)*i/n
        y=y0+(y1-y0)*i/n
        pieces.append((x-r,x+r,y-r,y+r,z,z+height))
    pieces.append((min(x0,x1)-.036,max(x0,x1)+.036,
                   min(y0,y1)-.036,max(y0,y1)+.036,z+height-.04,z+height+.02))
    boxes(name,pieces,key)

guard("Upper stair west fall guard",(.004,-5.58),(.004,-1.69),3.92,"oak",.91)
guard("Rear landing north fall guard",(-1.93,7.28),(-.20,7.28),3.92,"white",.97)
guard("Rear landing west fall guard",(-1.93,6.08),(-1.93,7.25),3.92,"white",.97)

for obj in collection.all_objects:
    if obj.type=="MESH" and bpy.data.materials["PLM | brick chimney"] in list(obj.data.materials):
        uv_walls(obj)

# Shift material ownership at the joint to avoid coplanar exterior faces.
slab=bpy.data.objects["Ground floor slab"]
for v in slab.data.vertices:
    if abs(abs(v.co.x)-4.155)<.001:
        v.co.x-=math.copysign(.018,v.co.x)
    if abs(v.co.y+7.75)<.001 or abs(v.co.y-6.06)<.001:
        v.co.y-=math.copysign(.019,v.co.y)
    if 3.65<v.co.y<6.07 and (abs(v.co.x+3.95)<.001 or abs(v.co.x-3.75)<.001):
        v.co.x-=math.copysign(.016,v.co.x)

# Bring exterior sash trim out from behind the siding, with mortar-color roof
# and clapboard tones controlled by their own material nodes.
for name in ("Upper south one-over-one frame","West one-over-one frame","Two-light vestibule return frame"):
    obj=bpy.data.objects[name]
    axis=1 if name.startswith("Upper south") else 0
    obj.location[axis]=-.080
for name,axis,line in (("Glazed entry door frame",1,-7.61),
                       ("Entry sidelight frame",1,-7.61),
                       ("Projecting four-light box frame",1,-7.99)):
    obj=bpy.data.objects[name]
    for index,vert in enumerate(obj.data.vertices):
        if (index//8)%2==0 and name=="Projecting four-light box frame":
            continue
        vert.co[axis] = line + (vert.co[axis]-line)*.98
for center in (-1.85,1.85):
    panels=[]
    for x in (center-.74,center+.74):
        panels.append((x-.175,x+.175,-5.884,-5.854,4.49,5.985))
        for i in range(1,24):
            z=4.50+i*.064
            panels.append((x-.149,x+.149,-5.899,-5.884,z,z+.024))
    boxes("South upper louvered shutters",panels,"blue")

# A thin inside face hides the lap siding without blocking the furnished-room
# apertures or touching the main stair.
def liner(name, axis,line,start,end,openings):
    ranges=[]
    edge=start
    for a,b,low,high in openings:
        ranges.extend([(edge,a,1.083,3.50),(a,b,1.083,low),(a,b,high,3.50)])
        edge=b
    ranges.append((edge,end,1.083,3.50))
    def orient(a,b,z0,z1):
        if axis=="X":
            return (line-.013,line+.013,a,b,z0,z1)
        return (a,b,line-.013,line+.013,z0,z1)
    boxes(name,[orient(a,b,z0,z1) for a,b,z0,z1 in ranges if b>a and z1>z0],"wall")

liner("West first-floor interior lining","X",-3.90,-5.62,3.43,
      [(-3.5,-2.4,1.50,2.95),(.90,2.00,1.50,2.95)])
liner("East first-floor lounge lining","X",3.90,-5.62,3.43,[])
liner("West porch interior lining","X",-3.90,-7.51,-5.91,[(-7.09,-6.41,1.95,2.57)])
liner("East porch interior lining","X",3.90,-7.51,-5.91,[])
liner("Rear pantry interior lining","Y",5.80,-3.69,3.49,[])

# Room anchors from IN4 and IN8, including the sign ordering and Purdue wall flag.
label=bpy.data.objects["Dining wall lettering"]
label.location=(-2.97,3.348,2.96)
label.data.size=.142
boxes("Dining signature wall panel",[(-3.77,-2.15,3.351,3.363,1.43,3.30)],"white")
boxes("Coffee Station nameplate",[(-1.94,-.54,3.346,3.358,2.67,2.93)],"oak")

def text(name,body,location,rotation,scale,key):
    curve=bpy.data.curves.new(name,"FONT")
    curve.body=body
    curve.align_x="CENTER"
    curve.size=scale
    obj=bpy.data.objects.new(name,curve)
    collection.objects.link(obj)
    obj.parent=root
    obj.location=location
    obj.rotation_euler=rotation
    curve.materials.append(material(key))

text("Coffee Station lettering","Coffee Station",(-1.24,3.342,2.76),(math.pi/2,0,0),.123,"white")
text("Purdue gold letter","P",(2.61,-1.523,2.44),(math.pi/2,0,math.pi),.43,"siding")
boxes("Black Purdue lounge pennant",[(2.27,2.95,-1.552,-1.529,2.18,2.94)],"black")
boxes("Lounge bulletin board trim",[(3.866,3.885,-1.32,-.21,2.17,2.95)],"oak")
boxes("Lounge bulletin board blue",[(3.854,3.867,-1.28,-.25,2.20,2.92)],"blue")
boxes("Studying-room TV media cart",[(1.30,2.15,-1.508,-1.19,1.09,1.18),
                                     (1.31,2.14,-1.50,-1.21,1.65,1.69)],"black")

for name in ("Study chair seat","Study chair back","Sofa base","Sofa back","Sofa cushion","Sofa track arm"):
    obj=bpy.data.objects[name]
    bevel=obj.modifiers.new("Rounded upholstery edges","BEVEL")
    bevel.width=.016
    bevel.segments=3

lens=mat_plain("PLM | diffused fluorescent lens",(.87,.85,.78),rough=.33)
bsdf=lens.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Emission Color"].default_value=(.89,.93,1,1)
bsdf.inputs["Emission Strength"].default_value=1.2
for obj in collection.all_objects:
    if obj.name.endswith("luminous panel"):
        obj.data.materials[0]=lens

# Pack the logo pixels already documented in the building's source record.
source=bpy.data.images.load(str(sign_source),check_existing=False)
width,height=source.size
assert width==1200 and height==1080
rgba=source.pixels[:]
left,right,top,bottom=103,1098,97,433
texture=bpy.data.images.new("PLM public sign graphic",right-left,bottom-top,alpha=False)
texture.pixels=tuple(channel
                     for y in range(height-bottom,height-top)
                     for channel in rgba[(width*y+left)*4:(width*y+right)*4])
texture.pack()
bpy.data.images.remove(source)
art=mat_plain("PLM | current sign print",(1,1,1),rough=.75)
node=art.node_tree.nodes.new("ShaderNodeTexImage")
node.image=texture
art.node_tree.links.new(node.outputs["Color"],art.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
obj=make_mesh("Rebranded entry sign artwork",
              [(-1.637,-7.798,2.35),(-.093,-7.798,2.35),(-.093,-7.798,2.87),(-1.637,-7.798,2.87)],
              [(0,1,2,3)],art)
uv=obj.data.uv_layers.new(name="Sign graphic").data
for entry,coord in zip(uv,[(0,0),(1,0),(1,1),(0,1)]):
    entry.uv=coord
sign=bpy.data.objects["South sign lettering"]
sign.data.body="plm.org"
sign.data.size=.105
sign.location=(-.36,-7.802,2.24)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
