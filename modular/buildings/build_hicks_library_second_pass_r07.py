"""Extend the Hicks lower levels and fit the Commons from the plans and Purdue Libraries photo."""
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

args = sys.argv[sys.argv.index("--") + 1:]
output, report = map(Path, args)
source = Path(bpy.data.filepath)
expected = "6778b8e563c809fb1509f6e872fc7b1c62d5d66c4bc3cc275a1fe695cace5a23"
assert hashlib.sha256(source.read_bytes()).hexdigest() == expected
asset = bpy.data.collections["Asset_hicks_library"]
root = bpy.data.objects["AssetRoot_hicks_library"]
scene = bpy.context.scene
col = bpy.data.collections.new("HIKS_R06_Lower_Levels")
asset.children.link(col)

def mat(name, color, rough=.72):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color,1)
    material.use_nodes = True
    bsdf = material.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color,1)
    bsdf.inputs["Roughness"].default_value = rough
    return material

slab = mat("HIKS_G_Terrazzo",(.49,.44,.38),.47)
basement = mat("HIKS_B_Concrete",(.33,.34,.35))
wall = mat("HIKS_Lower_Cream",(.73,.68,.59))
oak = mat("HIKS_Study_Maple",(.53,.32,.15))
blue = mat("HIKS_Study_Seat",(.072,.135,.21))
steel = mat("HIKS_Study_Steel",(.21,.23,.24),.35)
angle=math.radians(.38)
def point(p,z):
    scale=2560/1150/18.55
    x=.03+(p[0]-1451.3*1150/2560)*scale
    y=6-(p[1]-482.5*1150/2560)*scale
    return Vector((.025+(x-.025)*math.cos(angle)-(y+.60)*math.sin(angle),
                   -.60+(x-.025)*math.sin(angle)+(y+.60)*math.cos(angle),z))

vertices, faces = [], []
def face(points):
    index=len(vertices)
    vertices.extend(points)
    faces.append(tuple(range(index,index+len(points))))

def prism(ring,lo,hi):
    low,high=[[point(p,z) for p in ring] for z in (lo,hi)]
    for tri in tessellate_polygon([low]):
        face([low[i] for i in reversed(tri)])
    for tri in tessellate_polygon([high]):
        face([high[i] for i in tri])
    for i in range(len(ring)):
        j=(i+1)%len(ring)
        face((low[i],low[j],high[j],high[i]))

def box(a,b,c,d,lo,hi):
    prism([(a,b),(c,b),(c,d),(a,d)],lo,hi)

def strip(a,b,z0,z1,half_width=1.15):
    a,b=Vector(a),Vector(b)
    delta=(b-a).normalized()
    offset=Vector((-delta.y,delta.x))*half_width
    prism([tuple(a-offset),tuple(b-offset),tuple(b+offset),tuple(a+offset)],z0,z1)

def finish(name,material):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    mesh.validate()
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    col.objects.link(obj)
    obj.parent=root
    obj.data.materials.append(material)
    vertices.clear()
    faces.clear()

# Perimeters traced on 1150px copies of Purdue's 2026 OEP plan images.
# Exit stairs and external tunnel extensions are deliberately omitted.
ground=[(99,133),(296,133),(296,151),(463,151),(463,133),(489,133),(489,151),
        (1009,151),(1009,377),(943,377),(943,408),(882,408),(882,508),(814,508),
        (814,479),(732,479),(732,507),(699,507),(699,446),(493,446),(493,507),
        (422,507),(422,479),(164,479),(164,231),(101,231)]
lower=[(36,127),(250,127),(250,153),(1036,153),(1036,189),(1108,189),
       (1108,397),(1033,397),(1033,406),(967,406),(967,440),(895,440),(895,543),
       (821,543),(821,476),(734,476),(734,535),(695,535),(695,476),
       (467,476),(467,543),(391,543),(391,512),(108,512),(108,421),(36,421)]
for old_name in ("04_Subterranean_Structure","HIKS_2013_Study_Furnishing_Interpretation",
                 "HIKS_R2_2013_Furnishing_Details"):
    for obj in list(bpy.data.collections[old_name].all_objects):
        if obj is None:
            continue
        obj.hide_render=True
        obj.hide_set(True)

for name, ring, z, material in [("Ground",ground,-5.304,slab),("Basement",lower,-9.449,basement)]:
    prism(ring,z-.24,z)
    finish("HIKS_R06_"+name+"_Slab",material)
    for a,b in zip(ring, ring[1:]+ring[:1]):
        strip(a,b,z,z+(3.08 if name=="Ground" else 3.22),1.35)
    finish("HIKS_R06_"+name+"_Perimeter",wall)

# Traced long partitions, intentionally open at public circulation junctions.
g=-5.304
for a,b in [((293,154),(293,240)),((293,240),(365,240)),((376,240),(439,240)),
    ((441,240),(441,282)),((489,257),(577,257)),((761,154),(761,281)),
    ((813,155),(813,283)),((876,154),(876,270)),((833,283),(1010,283)),
    ((844,283),(844,347)),((934,283),(934,347)),((424,424),(424,477)),
    ((493,424),(493,477))]:
    strip(a,b,g,g+3.05)
for x in range(230,820,65):
    for y in (217,282,347,412):
        if (285<x<480 and y<270) or (530<x<750 and y<285):
            continue
        box(x-2.45,y-2.45,x+2.45,y+2.45,g,g+3.16)
finish("HIKS_R06_Ground_Partitions_Columns",wall)

# Representative collaborative furniture. Position and count are working estimates.
for x in (238,283,329,374,819,864):
    for y in (323,368,403):
        if x>676 and y<348:
            continue
        box(x-10,y-5,x+10,y+5,g+.72,g+.77)
finish("HIKS_R06_Ground_Study_Tops",oak)
for x in (238,283,329,374,819,864):
    for y in (323,368,403):
        if x>676 and y<348:
            continue
        for dx in (-8,8):
            for dy in (-3.5,3.5):
                box(x+dx-.45,y+dy-.45,x+dx+.45,y+dy+.45,g,g+.72)
        for dx in (-5,5):
            for dy in (-8.5,8.5):
                box(x+dx-1.2,y+dy-1.3,x+dx+1.2,y+dy+1.3,g,g+.45)
finish("HIKS_R06_Ground_Table_Bases",steel)
for x in (238,283,329,374,819,864):
    for y in (323,368,403):
        if x>676 and y<348:
            continue
        for dx in (-5,5):
            for dy in (-8.5,8.5):
                box(x+dx-2.8,y+dy-2.6,x+dx+2.8,y+dy+2.6,g+.45,g+.51)
                ext=y+dy+(2.25 if dy>0 else -2.65)
                box(x+dx-2.8,ext,x+dx+2.8,ext+.4,g+.49,g+.9)
finish("HIKS_R06_Ground_Study_Seating",blue)

b=-9.449
for x0,x1 in [(156,250),(305,446)]:
    for x in range(x0+7,x1-5,7):
        box(x-1.3,250,x+1.3,484,b,b+2.13)
        for y in (253,309,366,423,481):
            box(x-1.39,y-.35,x+1.39,y+.35,b,b+2.15)
finish("HIKS_R06_Basement_Compact_Stack_Rows",steel)

for y in (313,357,405):
    for x in (218,290,360,449,525,625,722,808,912):
        data=bpy.data.lights.new("HIKS_R06_Ground_Troffer","AREA")
        data.shape="RECTANGLE"
        data.size,data.size_y,data.energy=1.25,.62,235
        obj=bpy.data.objects.new(data.name,data)
        col.objects.link(obj)
        obj.parent=root
        obj.location=point((x,y),g+3.04)
for y in (262,327,394,470):
    for x in (169,239,320,392):
        data=bpy.data.lights.new("HIKS_R06_Basement_Panel","AREA")
        data.size,data.energy=1.25,170
        obj=bpy.data.objects.new(data.name,data)
        col.objects.link(obj)
        obj.parent=root
        obj.location=point((x,y),b+3.18)

def ceiling_around_opening(ring, name, height, opening=None):
    # Partition each plan triangle into the part outside the stair aperture.
    # Triangulating first avoids disconnected pieces during clipping.
    for indices in tessellate_polygon([[Vector((x,y,0)) for x,y in ring]]):
        polygon=[ring[i] for i in indices]
        if opening is None:
            prism(polygon,height,height+.095)
            continue
        west,north,east,south=opening
        for axis,threshold,sign in ((0,west,1),(0,east,-1),(1,north,1),(1,south,-1)):
            inside,outside=[],[]
            for a,b in zip(polygon,polygon[1:]+polygon[:1]):
                da,db=sign*(a[axis]-threshold),sign*(b[axis]-threshold)
                if da*db<0:
                    t=da/(da-db)
                    v=tuple(x+(y-x)*t for x,y in zip(a,b))
                    inside.append(v)
                    outside.append(v)
                if db>=0:
                    inside.append(b)
                if db<=0:
                    outside.append(b)
            if len(outside)>=3:
                prism(outside,height,height+.095)
            polygon=inside
            if len(polygon)<3:
                break
    finish(name,wall)

ceiling_around_opening(ground,"HIKS_R06_Ground_Ceiling",g+3.08,(574,203,730,273))
ceiling_around_opening(lower,"HIKS_R06_Basement_Ceiling",b+3.22)

# Room finder sheet G950 and Purdue Libraries' current Commons photo show
# pale carpet, plywood booths, study panels, desktop pods and luminous strips.
carpet=mat("HIKS_Commons_Carpet",(.47,.35,.27),.88)
fabric=mat("HIKS_Commons_Teal",(.079,.229,.253),.83)
cream=mat("HIKS_Workstation_Laminate",(.67,.56,.44),.59)
lens=mat("HIKS_Ground_Troffer_Lens",(.95,.93,.87),.42)
bsdf=lens.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Emission Color"].default_value=(.88,.92,1,1)
bsdf.inputs["Emission Strength"].default_value=2.5
dark=mat("HIKS_Commons_Umber",(.062,.052,.042))
screen=mat("HIKS_Monitor_Glass",(.035,.049,.067),.34)
box(496,306,792,436,g+.003,g+.011)
finish("HIKS_R07_Ground_Carpet",carpet)
# The photograph shows groups of backs and silver bases rather than individual
# modular carrels. Preserve clear cross aisles between the phototyped pods.
for u in (537,580,623,673,725):
    for v in (329,370,411):
        box(u-11,v-5,u+11,v+5,g+.734,g+.765)
        box(u-11,v-.64,u+11,v+.64,g+.765,g+1.245)
        for dx in (-5.5,5.5):
            for sign in (-1,1):
                y=v+sign*2.6
                box(u+dx-1.75,y-.24,u+dx+1.75,y+.24,g+.91,g+1.235)
                box(u+dx-.16,y-.16,u+dx+.16,y+.16,g+.769,g+.925)
                box(u+dx-1.30,y-1.05,u+dx+1.22,y-.35,g+.765,g+.793)
finish("HIKS_R07_Ground_Computer_Pods",cream)
for u in (537,580,623,673,725):
    for v in (329,370,411):
        for dx in (-5.5,5.5):
            for sign in (-1,1):
                y=v+sign*2.6
                front=y-.26 if sign==-1 else y+.24
                box(u+dx-1.60,front,u+dx+1.60,front+.018,g+.94,g+1.202)
finish("HIKS_R07_Ground_Monitor_Glass",screen)
for u in (537,580,623,673,725):
    for v in (329,370,411):
        for dx in (-9,9):
            for side in (-1,1):
                y=v+side*3.65
                box(u+dx-.48,y-.48,u+dx+.48,y+.48,g,g+.735)
        for dx in (-5.5,5.5):
            for side in (-1,1):
                x,y=u+dx,v+side*7.65
                box(x-1.9,y-.46,x+1.9,y+.46,g+.045,g+.11)
                box(x-.46,y-1.9,x+.46,y+1.9,g+.045,g+.11)
                box(x-.37,y-.37,x+.37,y+.37,g+.11,g+.455)
                edge=y+side*2.15
                box(x-.36,edge-.30,x+.36,edge+.30,g+.42,g+.74)
finish("HIKS_R07_Ground_Pod_Supports",steel)
for u in (537,580,623,673,725):
    for v in (329,370,411):
        for dx in (-5.5,5.5):
            for side in (-1,1):
                x,y=u+dx,v+side*7.65
                box(x-2.06,y-2.16,x+2.06,y+2.16,g+.455,g+.52)
                edge=y+side*2.15
                box(x-2.05,edge-.29,x+2.05,edge+.29,g+.50,g+.91)
finish("HIKS_R07_Ground_Pod_Chairs",dark)
for x in (530,586,642,698,754):
    for y in (292,301):
        box(x-16,y-3.4,x+16,y+3.4,g+.29,g+.49)
        box(x-16,y+(-3.4 if y==292 else 2.22),x+16,y+(-2.22 if y==292 else 3.4),g+.42,g+.97)
    box(x-16,295.4,x+16,296.65,g+.49,g+1.57)
finish("HIKS_R07_Ground_Acoustic_Booths",fabric)
for y in range(294,433,20):
    box(496,y-.68,792,y+.68,g+2.91,g+3.08)
finish("HIKS_R07_Ground_Ceiling_Beams",dark)
for x in range(506,786,30):
    for y in range(304,434,20):
        box(x-7.6,y-1.52,x+7.6,y+1.52,g+3.057,g+3.08)
finish("HIKS_R07_Ground_Troffer_Faces",lens)
# Two wider lift cores flank the approach to the pavilion stairs.
for a,c in [(597,622),(683,705)]:
    for x in (a,c):
        box(x-.6,277,x+.6,310,g,g+3.08)
    box(a,277,c,278.1,g,g+3.08)
    box(a,308.6,c,309.5,g+2.13,g+3.08)
finish("HIKS_R07_Ground_Lift_Core_Walls",wall)
for a,c in [(597,622),(683,705)]:
    u=(a+c)/2
    for lo,hi in [(u-3.9,u-.09),(u+.09,u+3.9)]:
        box(lo,309.13,hi,309.49,g,g+2.13)
    box(u+5.1,309.07,u+5.9,309.52,g+.96,g+1.26)
finish("HIKS_R07_Ground_Lift_Doors",steel)

scene.render.filepath="//"
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
report.write_text(json.dumps({"base_sha256":expected,
    "asset_sha256":hashlib.sha256(output.read_bytes()).hexdigest(),
    "ground_outline_pixels":ground,"basement_outline_pixels":lower,
    "plan_preview_width":1150,"plan_registration_scale":2560/1150/18.55,
    "ground_finished_floor":g,"basement_finished_floor":b},indent=2)+"\n")
