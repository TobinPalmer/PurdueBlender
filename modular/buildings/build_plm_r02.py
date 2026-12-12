"""Rebuild PLM from the assessor, LiDAR, and photographic second-pass dossier."""
import hashlib
import math
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector

asset_id = "massing_purdue_lutheran_ministry_5425b3c"
repo, baseline, output = map(Path, sys.argv[sys.argv.index("--") + 1:])
sys.path.insert(0, str(repo / "scripts" / "second_pass"))
from sp_kit import Asset, bm_prism, mat_brick, mat_plain

assert hashlib.sha256(baseline.read_bytes()).hexdigest() == "7af28c9b8afe5f84a21506b5de2661d9c08e5f8079dee29364ff91ac6e26d6ec"
asset = Asset(str(baseline), asset_id, prefix="PLM")
for library in list(bpy.data.libraries):
    bpy.data.libraries.remove(library)
for img in list(bpy.data.images):
    if img.source == "FILE":
        bpy.data.images.remove(img)
asset.path = str(output)

palette = {
    "siding": (.65, .46, .16), "white": (.84, .82, .74),
    "roof": (.065, .072, .073), "base": (.045, .045, .047),
    "blue": (.024, .039, .065), "floor": (.27, .258, .24),
    "carpet": (.095, .098, .103), "wall": (.66, .618, .506),
    "ceiling": (.72, .72, .69), "grid": (.43, .42, .39),
    "oak": (.47, .255, .11), "pine": (.66, .43, .205),
    "fabric": (.16, .16, .17), "black": (.018, .019, .021),
    "paving": (.38, .36, .33), "steel": (.43, .45, .46),
}
for key, color in palette.items():
    asset.mats[key] = mat_plain("PLM | " + key, color)
asset.mats["brick"] = mat_brick("PLM | brick chimney", (.31, .102, .067), mortar=(.45,.39,.34))
glass = mat_plain("PLM | clear glazing", (.83, .91, .93), rough=.07)
shader = glass.node_tree.nodes.get("Principled BSDF")
shader.inputs["Transmission Weight"].default_value = .96
shader.inputs["IOR"].default_value = 1.45
asset.mats["glass"] = glass

def texture(key, axis, spacing, strength, depth):
    material = asset.mats[key]
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    position = nodes.new("ShaderNodeNewGeometry")
    separate = nodes.new("ShaderNodeSeparateXYZ")
    divide = nodes.new("ShaderNodeMath")
    divide.operation = "DIVIDE"
    divide.inputs[1].default_value = spacing
    fract = nodes.new("ShaderNodeMath")
    fract.operation = "FRACT"
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = .02
    ramp.color_ramp.elements[1].position = .13
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = depth
    links.new(position.outputs["Position"], separate.inputs[0])
    links.new(separate.outputs[axis], divide.inputs[0])
    links.new(divide.outputs[0], fract.inputs[0])
    links.new(fract.outputs[0], ramp.inputs[0])
    links.new(ramp.outputs[0], bump.inputs["Height"])
    links.new(bump.outputs[0], nodes.get("Principled BSDF").inputs["Normal"])

texture("siding", "Z", .145, .48, .022)
texture("floor", "X", .18, .23, .004)
texture("roof", "Y", .155, .19, .009)

# Batch rectangular solids by semantic group and material.
parts = {}
def box(name, x0, x1, y0, y1, z0, z1, mat):
    if min(x1-x0, y1-y0, z1-z0) <= .0001:
        return
    mesh = parts.setdefault((name, mat), None)
    if mesh is None:
        mesh = parts[name, mat] = bmesh.new()
    bm_prism(mesh, [(x0,y0), (x1,y0), (x1,y1), (x0,y1)], z0, z1)

def wall(name, axis, line, a, b, z0, z1, mat, openings=(), thickness=.24):
    def segment(c, d, bottom, top):
        radius = thickness / 2
        if axis == "X":
            box(name, line-radius, line+radius, c, d, bottom, top, mat)
        else:
            box(name, c, d, line-radius, line+radius, bottom, top, mat)
    cursor = a
    for lo, hi, low, high in sorted(openings):
        assert cursor <= lo < hi <= b and z0 <= low < high <= z1
        segment(cursor, lo, z0, z1)
        segment(lo, hi, z0, low)
        segment(lo, hi, high, z1)
        cursor = hi
    segment(cursor, b, z0, z1)

def panel(name, axis, line, a, b, z0, z1, mat, depth=.04):
    wall(name, axis, line, a, b, z0, z1, mat, thickness=depth)

def window(name, axis, line, opening, cols=1, rows=2, blind=True, interior=1):
    a, b, z0, z1 = opening
    panel(name, axis, line, a, b, z0, z1, "glass", .012)
    for c in range(cols+1):
        p = a + (b-a)*c/cols
        panel(name+" frame", axis, line, p-.033, p+.033, z0-.035, z1+.035, "white", .085)
    for r in range(rows+1):
        p = z0+(z1-z0)*r/rows
        panel(name+" frame", axis, line, a, b, p-.033, p+.033, "white", .085)
    if blind:
        for i in range(int((z1-z0)/.055)):
            zz = z0+.048+i*.055
            panel(name+" slats", axis, line+.13*interior, a+.035, b-.035, zz, zz+.024, "ceiling", .027)

def roof(name, geometry, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(geometry, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    asset.col.objects.link(obj)
    obj.parent = asset.root
    obj.data.materials.append(asset.mats["roof"])
    modifier = obj.modifiers.new("Shingle plywood and roofing", "SOLIDIFY")
    modifier.thickness = .10
    return obj

x0,x1 = -4.155,4.155
south,north = -5.85,3.65
floor1,floor2 = 1.08,3.92
west, east = x0+.12,x1-.12
south_wall,north_wall = south+.12,north-.12
entry = (-3.68,-1.80,floor1,3.24)
bay = (.25,3.05,1.48,3.08)
porch_side = (-7.09,-6.41,1.95,2.57)
front_up = [(-2.4,-1.30,4.50,5.97),(1.30,2.4,4.50,5.97)]
side = [(y-.55,y+.55,a,b) for y in (-2.95,1.45) for a,b in ((1.50,2.95),(4.48,5.95))]
upper_exit = (-1.55,-.65,3.92,5.95)
for name, a,b,c,d in (
    ("Main foundation",x0,x1,south,north),
    ("Vestibule foundation",x0,x1,-7.75,south),
    ("Rear foundation",-3.95,3.75,north,6.06),
):
    box(name,a,b,c,d,0,.80,"base")
    box("Ground floor slab",a,b,c,d,.80,floor1,"floor")

# Frame the main west sash openings by floor to keep the lower and upper apertures aligned.
for low, high, openings in ((.80,3.92,side[::2]),(3.92,6.25,side[1::2])):
    wall("West lap siding","X",west,south,north,low,high,"siding",openings)
wall("East lap siding","X",east,south,north,.80,6.25,"siding")
wall("Main south upper","Y",south_wall,x0+.24,x1-.24,3.32,6.25,"siding",front_up)
wall("Main north upper","Y",north_wall,x0+.24,x1-.24,3.55,6.25,"siding",[upper_exit])
wall("Vestibule street wall","Y",-7.63,x0+.24,x1-.24,.80,3.39,"siding",[entry,bay])
wall("Vestibule west return","X",west,-7.75,south,.80,3.39,"siding",[porch_side])
wall("Vestibule east return","X",east,-7.75,south,.80,3.39,"siding")
wall("Rear west return","X",-3.83,north,6.06,.80,3.86,"siding")
wall("Rear east return","X",3.63,north,6.06,.80,3.86,"siding")
wall("Rear north wall","Y",5.94,-3.71,3.51,.80,3.86,"siding")
for op in front_up:
    window("Upper south one-over-one","Y",south_wall,op)
for op in side:
    window("West one-over-one","X",west,op)
    a,b,lo,hi = op
    for center in (a-.20,b+.20):
        panel("West shutter base","X",x0-.015,center-.18,center+.18,lo,hi,"blue")
        for i in range(1,20):
            z = lo+(hi-lo)*i/20
            panel("West shutter louvers","X",x0-.045,center-.15,center+.15,z,z+.021,"blue")
window("Two-light vestibule return","X",west,porch_side,cols=2,rows=1)
window("Projecting four-light box","Y",-7.99,bay,cols=4,rows=1)
for xx in (.25,3.05):
    box("Box window return",xx-.035,xx+.035,-8.02,-7.51,1.18,3.22,"white")
box("Box window apron",.215,3.085,-8.04,-7.51,1.18,1.48,"white")
box("Box window head",.215,3.085,-8.03,-7.51,3.08,3.26,"white")
for xx in (.44,2.86):
    box("Box window brackets",xx-.062,xx+.062,-7.91,-7.73,1.02,1.18,"white")
window("Glazed entry door","Y",-7.61,(-3.68,-2.51,1.08,3.24),rows=1,blind=False)
window("Entry sidelight","Y",-7.61,(-2.50,-1.80,1.08,3.24),rows=1,blind=False)
box("Entry kick rail",-3.64,-2.55,-7.68,-7.54,1.11,1.30,"white")
box("Entry pull",-2.70,-2.65,-7.714,-7.658,1.85,2.12,"steel")
panel("Upper deck door","Y",north_wall,*upper_exit[:2],*upper_exit[2:],"oak",.08)
panel("Basement vent","X",x0-.022,1.18,1.72,.28,.60,"steel")
for xx in (x0,x1):
    for yy in (-7.73,south,3.62):
        z = 3.40 if yy < -6 else 6.25
        box("Painted corner boards",xx-.027,xx+.027,yy-.065,yy+.065,.80,z,"white")

main_edges = [(-4.575,-6.27,6.35),(4.575,-6.27,6.35),(4.575,4.07,6.35),(-4.575,4.07,6.35)]
roof("Measured four-sided main hip", main_edges+[(0,-1.71,9.30),(0,-.32,9.30)],
     [(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)])
porch_edges = [(-4.43,-8.04,3.56),(4.43,-8.04,3.56),(4.43,south,3.56),(-4.43,south,3.56)]
roof("Three-sided vestibule hip",porch_edges+[(-2.84,south,4.18),(2.84,south,4.18)],
     [(0,1,5,4),(1,2,5),(3,0,4)])
for n,a,b,c,d,z,t in (
    ("Main boxed eaves",-4.575,4.575,-6.27,4.07,6.35,.12),
    ("Vestibule boxed eaves",-4.43,4.43,-8.04,south,3.56,.17),
):
    box(n,a,b,c,d,z-t,z,"white")
box("Dual-flue chimney",-2.35,-1.54,-.65,-.05,6.9,9.86,"brick")
box("Chimney cap",-2.40,-1.49,-.70,0,9.86,9.91,"paving")
for xx in (-2.16,-1.76):
    box("Flue liner",xx-.105,xx+.105,-.50,-.20,9.86,9.916,"black")
for xx,yy in ((.15,-3.65),(1.95,-.95),(-.52,-1.4),(.83,-.34)):
    zz = 6.35+2.95*min(1-abs(xx)/4.575,(yy+6.27)/4.56,(4.07-yy)/4.39)
    box("Static roof ventilators",xx-.18,xx+.18,yy-.19,yy+.19,zz-.18,zz+.12,"black")

box("Rear membrane deck",-3.95,3.75,3.65,6.06,3.86,3.92,"roof")
box("Balcony threshold",-1.55,-.65,3.40,3.65,3.81,3.92,"steel")
roof("Rear deck curb hood",[(.40,4.37,4.12),(2.25,4.37,4.12),(2.25,5.94,4.67),(.40,5.94,4.67)],[(0,1,2,3)])
box("Rear deck curb",.40,2.25,4.37,5.94,3.90,4.12,"roof")
box("Rear stair landing",-1.95,-.20,6.06,7.30,3.79,3.92,"pine")

def rail(name, start, end, bottom0, bottom1, height, color):
    a,b = Vector((*start,bottom0)),Vector((*end,bottom1))
    distance = (a-b).length
    for i in range(max(2,int(distance/.115))+1):
        f = i/max(2,int(distance/.115))
        x,y,z = a.lerp(b,f)
        box(name+" balusters",x-.021,x+.021,y-.021,y+.021,z,z+height,color)
    a.z += height
    b.z += height
    cross = Vector((b.y-a.y,a.x-b.x,0)).normalized()*.036
    verts = [tuple(v) for v in (a-cross,a+cross,b+cross,b-cross)]
    obj = roof(name+" handrail",verts,[(0,1,2,3)])
    obj.data.materials[0] = asset.mats[color]
    obj.modifiers[0].thickness = .055

for start,end in (((-3.90,3.67),(-3.90,6.01)),((-3.90,6.01),(-1.95,6.01)),((-.20,6.01),(3.70,6.01)),((3.70,6.01),(3.70,3.67))):
    rail("Rear balcony",start,end,3.92,3.92,1.05,"white")
for i in range(20):
    xx = -.20 + i*.1525
    z = 3.92-i*.196
    box("Rear stair timber treads",xx,xx+.1525,6.10,7.28,z-.062,z,"pine")
rail("Rear stair south",(-.19,6.13),(2.84,6.13),3.92,.196,.97,"white")
rail("Rear stair north",(-.19,7.24),(2.84,7.24),3.92,.196,.97,"white")
for i in range(6):
    z = (i+1)*.18
    box("South concrete entry steps",-3.95,-1.75,-8.95+i*.20,-8.75+i*.20,0,z,"paving")
box("South concrete landing",-3.95,-1.75,-7.75,-7.64,0,1.08,"paving")
for xx in (-3.90,-1.80):
    rail("South porch stair",(xx,-8.90),(xx,-7.68),.18,1.08,.88,"siding")

def label(name, content, pos, size, mat="blue", rotate=(math.pi/2,0,0)):
    data = bpy.data.curves.new(name, "FONT")
    data.body = content
    data.align_x = "CENTER"
    data.size = size
    obj = bpy.data.objects.new(name,data)
    asset.col.objects.link(obj)
    obj.parent = asset.root
    obj.location, obj.rotation_euler = pos, rotate
    obj.data.materials.append(asset.mats[mat])

panel("South PLM sign","Y",-7.779,-1.68,-.05,2.15,3.02,"white",.032)
label("South sign lettering","Purdue\nLUTHERAN MINISTRY\nplm.org",(-.865,-7.799,2.78),.127)
panel("Sign light","Y",-7.789,-1.40,-.32,3.135,3.21,"white",.12)
panel("Entry mailbox","Y",-7.778,-.56,-.14,1.78,2.00,"black",.13)
panel("West PLM sign","X",x0-.028,-1.65,.70,3.05,4.20,"white",.034)
label("West sign lettering","Purdue Lutheran\nMinistry\nwww.plm.org",(x0-.049,-.475,3.90),.206,rotate=(math.pi/2,0,-math.pi/2))

# Photo-supported first-floor rooms. Interior circulation and upper partitions follow
# the published room list and explicitly estimated dimensions in the dossier.
def partition(name, axis, line, a,b,z0,z1,passages=(),material="wall"):
    wall(name,axis,line,a,b,z0,z1,material,[(lo,hi,z0,z0+2.08) for lo,hi in passages],.12)
    for lo,hi in passages:
        for p in (lo,hi):
            panel(name+" door jamb",axis,line,p-.027,p+.027,z0,z0+2.11,"white",.15)
        panel(name+" door head",axis,line,lo,hi,z0+2.08,z0+2.14,"white",.15)

partition("Vestibule interior partition","Y",south,-3.915,3.915,floor1,3.49,[(-2.85,-1.95)])
partition("NW coffee room south","Y",-.10,-3.915,.05,floor1,3.50,[(-1.08,-.17)])
partition("Photo-matched lounge spine","X",.08,-1.65,3.41,floor1,3.50,[(2.35,3.25)])
partition("Lounge south end","Y",-1.65,.94,3.915,floor1,3.50,[(2.78,3.68)])
partition("Staff room foyer wall","X",-1.10,-5.61,-.10,floor1,3.50,[(-4.38,-3.48)])
partition("Pastor room stair side wall","X",.95,-5.61,-1.65,floor1,3.50)
partition("Dining and pantry divider","Y",3.42,-3.915,3.915,floor1,3.50,[(-2.11,-1.17),(2.40,3.32)])
partition("Rear room divider","X",1.05,3.48,5.82,floor1,3.50,[(4.03,4.94)])
for a,b,c,d in (
    (-3.91,.05,-5.61,-.16),(.10,3.914,-1.65,3.42),(.96,3.914,-5.61,-1.65),
):
    box("F1 fitted carpet",a,b,c,d,floor1+.003,floor1+.018,"carpet")
for a,b,c,d in ((-3.915,.05,-5.61,3.41),(.95,3.915,-5.61,3.41),(.05,.95,-1.65,3.41)):
    box("Upper floor with open stairwell",a,b,c,d,3.69,floor2,"floor")
for i in range(16):
    y = -5.61+i*.2475
    z = 1.08+(i+1)*.1775
    box("Interior main staircase",.055,.945,y,y+.2475,z-.073,z,"oak")
rail("Upper stair guard",(.966,-5.60),(.966,-1.66),3.92,3.92,.91,"oak")
for a,b,c,d in ((-3.915,.05,-5.61,3.41),(.95,3.915,-5.61,3.41),(.05,.95,-1.65,3.41)):
    box("Upper flat carpet",a,b,c,d,floor2+.003,floor2+.015,"carpet")
partition("Upper reconstructed west rooms","X",-1.65,-1.65,3.41,floor2,6.18,[(.14,1.05)])
partition("Upper reconstructed east rooms","X",.95,-1.65,3.41,floor2,6.18,[(-1.25,-.34),(1.47,2.38)])
partition("Upper reconstructed bathroom","Y",1.20,.95,3.915,floor2,6.18)
partition("Upper reconstructed south bedroom","Y",-1.65,-3.915,.05,floor2,6.18,[(-1.07,-.16)])
partition("Upper east study south divider","Y",-1.65,.95,3.915,floor2,6.18,[(1.16,2.07)])
box("Upper ceiling",-3.91,3.91,-5.61,3.41,6.18,6.225,"ceiling")
box("Vestibule ceiling",-3.91,3.91,-7.51,-5.85,3.32,3.37,"ceiling")
box("Rear ceiling",-3.70,3.50,3.66,5.82,3.52,3.58,"ceiling")

def ceiling(name,a,b,c,d):
    box(name,a,b,c,d,3.50,3.55,"ceiling")
    for i in range(1,int((b-a)/.61)+1):
        x = a+i*.61
        box(name+" T-bars",x-.007,x+.007,c,d,3.494,3.50,"grid")
    for i in range(1,int((d-c)/.61)+1):
        y = c+i*.61
        box(name+" T-bars",a,b,y-.007,y+.007,3.494,3.50,"grid")

ceiling("Dining acoustic ceiling",-3.91,.015,-.04,3.36)
ceiling("Lounge acoustic ceiling",.142,3.91,-1.58,3.36)
ceiling("Staff office ceiling",-3.91,-1.17,-5.61,-.16)
ceiling("West foyer ceiling",-1.04,.045,-5.61,-.16)
ceiling("Pastor office ceiling",1.02,3.91,-5.61,-1.72)

def light(name,x,y,z,w,h,power):
    box(name+" luminous panel",x-w/2,x+w/2,y-h/2,y+h/2,z-.038,z,"white")
    data = bpy.data.lights.new(name,"AREA")
    data.energy = power
    data.shape = "RECTANGLE"
    data.size,data.size_y = w,h
    obj = bpy.data.objects.new(name,data)
    asset.col.objects.link(obj)
    obj.parent = asset.root
    obj.location = (x,y,z-.042)

light("Vestibule fluorescent",-1.55,-6.67,3.32,1.22,.61,35)
for x in (1.08,2.93):
    for y in (-.31,2.11):
        light("Student lounge troffer",x,y,3.49,.61,1.22,42)
for at in ((-2,1.7,3.49),(-2.5,-2.8,3.48),(2.1,-3.7,3.49),(-.7,4.7,3.51),
           (-.6,.8,6.17),(-2.8,1,6.17),(2,1.8,6.17),(-2.5,-4.1,6.17)):
    light("Room ceiling fixture",*at,1.22,.61,44)

def table(name,x,y,w,d,z,mat):
    box(name+" top",x-w/2,x+w/2,y-d/2,y+d/2,z+.73,z+.78,mat)
    for xx in (x-w/2+.08,x+w/2-.08):
        for yy in (y-d/2+.08,y+d/2-.08):
            box(name+" legs",xx-.022,xx+.022,yy-.022,yy+.022,z,z+.73,"steel")

def seat(name,x,y,z,w=.45,d=.42,mat="fabric",back=True):
    box(name+" seat",x-w/2,x+w/2,y-d/2,y+d/2,z+.43,z+.50,mat)
    if back:
        box(name+" back",x-w/2,x+w/2,y+d/2-.065,y+d/2,z+.48,z+.89,mat)
    for xx in (x-w/2+.034,x+w/2-.034):
        for yy in (y-d/2+.035,y+d/2-.035):
            box(name+" legs",xx-.018,xx+.018,yy-.018,yy+.018,z,z+.43,"steel")

table("Fellowship pine dining table",-2.13,1.88,1.80,.85,floor1,"pine")
for y in (1.18,2.59):
    seat("Pine dining bench",-2.13,y,floor1,1.56,.33,"pine",False)
box("Coffee cabinet",-3.35,-2.34,2.93,3.37,floor1,floor1+.9,"oak")
box("Coffee station counter",-3.39,-2.30,2.91,3.39,floor1+.9,floor1+.95,"pine")
box("Coffee machine",-3.11,-2.82,3.10,3.33,floor1+.95,floor1+1.33,"black")
label("Dining wall lettering","United by Faith",(-2.10,3.344,2.72),.173)
panel("Dining copper wall relief","X",-3.876,2.77,3.18,2.04,2.59,"oak",.035)
for y in (-.94,.55,1.96):
    panel("Lounge dry erase board","X",.165,y-.60,y+.60,2.10,3.01,"steel")
    panel("Lounge ceramic board face","X",.191,y-.577,y+.577,2.12,2.99,"white",.016)
for y in (-.42,1.34):
    table("Study folding table",1.89,y,1.49,.69,floor1,"paving")
    for x in (1.40,2.37):
        for yy in (y-.59,y+.59):
            seat("Study chair",x,yy,floor1)
box("Sofa base",3.08,3.88,.33,2.55,1.22,1.48,"fabric")
box("Sofa back",3.69,3.88,.26,2.62,1.47,2.01,"fabric")
for i in range(3):
    y = .43+i*.691
    box("Sofa cushion",3.06,3.71,y,y+.675,1.45,1.58,"fabric")
for y in (.26,2.45):
    box("Sofa track arm",3.06,3.87,y,y+.17,1.45,1.76,"fabric")
panel("Lounge media display","Y",-1.542,1.25,2.22,2.26,2.85,"black",.064)
table("Staff desk",-2.76,-2.94,1.48,.66,floor1,"oak")
seat("Staff chair",-2.76,-2.40,floor1)
box("Staff chimney and bookcase return",-2.55,-1.75,-.65,-.10,1.08,6.22,"brick")
for i in range(5):
    box("Staff bookcase shelves",-3.16,-2.57,-.63,-.24,1.22+i*.33,1.25+i*.33,"pine")

def kitchenette(name, a,b,c,d,z):
    box(name+" oak base",a,b,c,d,z,z+.87,"oak")
    box(name+" counter",a-.02,b+.02,c-.022,d+.02,z+.87,z+.917,"paving")
    box(name+" inset sink",a+.30,a+.68,c+.10,d-.09,z+.917,z+.922,"steel")
    box(name+" refrigerator",b+.13,b+.725,c,d,z,z+1.64,"black")

kitchenette("2024 rear kitchenette",-3.61,-1.65,5.22,5.78,floor1)
kitchenette("Estimated upstairs kitchenette",-3.83,-2.05,2.74,3.31,floor2)
for x,y in ((2.95,4.98),(2.86,2.61)):
    z = floor1 if y>4 else floor2
    box("Utility fixture plinth",x-.18,x+.18,y-.18,y+.18,z,z+.38,"white")
    box("Utility fixture cistern",x-.2,x+.2,y+.09,y+.30,z+.38,z+.72,"white")
table("Upper study furnishings",-2.77,-4.3,1.30,.64,floor2,"oak")
seat("Upper study chair",-2.8,-3.70,floor2)
table("Upper workroom desk",2.6,-.12,1.34,.64,floor2,"oak")
seat("Upper workroom chair",2.6,.45,floor2)
box("Vestibule walk-off mat",-3.58,-2.58,-7.43,-6.07,1.082,1.093,"black")

for (name,material), mesh in parts.items():
    bmesh.ops.recalc_face_normals(mesh,faces=list(mesh.faces))
    asset.add_mesh(name,mesh,[asset.mats[material]])
bpy.context.preferences.filepaths.save_version=0
asset.save()
