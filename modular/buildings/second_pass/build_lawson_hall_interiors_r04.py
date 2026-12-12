"""Commons, Kurz lobby and room 1142, based on the Purdue plans and Gibraltar photos."""
import math

import bpy
from mathutils import Vector

import build_lawson_hall_lib as L

Z1, Z2 = .90, 5.40
GALLERY_X, STAIR_SOUTH, ATRIUM_NORTH = 1.25, -20.10, -.80
LOWER_X, SPLIT_X, UPPER_X = 1.46, 3.58, 5.68
TURN_Y = -16.90


def box(key, x0, x1, y0, y1, z0, z1):
    L.wbox(L.A(key), x0, x1, y0, y1, z0, z1)


def prism(key, ring, low, high):
    L.prism(L.A(key), L.cw(ring), low, high)


def tube(key, start, end, radius, sides=10):
    a, b = Vector(start), Vector(end)
    axis = (b - a).normalized()
    u = axis.cross(Vector((1, 0, 0)))
    if u.length < .01:
        u = axis.cross(Vector((0, 0, 1)))
    u.normalize()
    v = axis.cross(u)
    ring = [(math.cos(i * math.tau / sides) * u + math.sin(i * math.tau / sides) * v) * radius for i in range(sides)]
    for i, r in enumerate(ring):
        n = ring[(i + 1) % sides]
        L.opoly(L.A(key), [a+r, a+n, b+n, b+r], r+n)
    L.opoly(L.A(key), [a+r for r in ring], -axis)
    L.opoly(L.A(key), [b+r for r in ring], axis)


def guard(path, posts=True):
    for a, b in zip(path, path[1:]):
        ax, ay, az = a
        bx, by, bz = b
        L.opoly(L.A("clear"), [(ax, ay, az+.14), (bx, by, bz+.14),
                              (bx, by, bz+1.045), (ax, ay, az+1.045)], (by-ay, ax-bx, 0))
        tube("steel", (ax, ay, az+1.075), (bx, by, bz+1.075), .025)
        if posts:
            tube("steel", (ax, ay, az+.025), (ax, ay, az+1.07), .014, 8)


def remove_inherited(coll, report):
    removed = []
    for ob in list(coll.all_objects):
        name = ob.name
        generic_stair = (name.startswith("LWSN_Stair_Flight.") and
                         38 <= int(name.rsplit(".", 1)[1]) <= 56)
        lecture_support = (name.startswith(("LWSN_Chair_Support", "LWSN_Chair_Base")) and
                           1.1 < ob.matrix_world.translation.x < 14.7 and
                           -.5 < ob.matrix_world.translation.y < 15.7)
        if (generic_stair or lecture_support or name.startswith("LWSN_1142_") or
            name in {"LWSN_R3_Stair_Landing_Lower_2", "LWSN_R3_Stair_Landing_Upper_2", "LWSN_R3_Stair_Steel_Rail_2"}):
            removed.append(name)
            bpy.data.objects.remove(ob, do_unlink=True)
    report["superseded_interior_objects"] = removed


def enclosed_landing_support():
    # Lower and upper runs flank the open center. The rounded end connects the two runs.
    mid = (Z1+Z2)/2
    count = 12
    run = (TURN_Y - STAIR_SOUTH) / count
    rise = (mid - Z1) / count
    for i in range(count):
        y = STAIR_SOUTH + i*run
        top = Z1 + (i+1)*rise
        box("structure", LOWER_X, SPLIT_X-.05, y, y+run, top-.18, top-.025)
        box("carpet", LOWER_X, SPLIT_X-.05, y, y+run, top-.025, top)
        top = Z2-i*rise
        box("structure", SPLIT_X+.05, UPPER_X, y, y+run, top-.18, top-.025)
        box("carpet", SPLIT_X+.05, UPPER_X, y, y+run, top-.025, top)
    for x in (LOWER_X+.11, SPLIT_X-.13, SPLIT_X+.13, UPPER_X-.11):
        lower = x < SPLIT_X
        a, b = (Z1, mid) if lower else (Z2, mid)
        tube("structure", (x, STAIR_SOUTH, a-.19), (x, TURN_Y, b-.19), .12, 4)
        guard([(x, STAIR_SOUTH+(TURN_Y-STAIR_SOUTH)*i/3, a+(b-a)*i/3) for i in range(4)])
    radius = (UPPER_X-LOWER_X)/2
    cx = LOWER_X+radius
    landing = [(cx+radius*math.cos(math.pi*i/28), TURN_Y+1.26*math.sin(math.pi*i/28)) for i in range(29)]
    prism("maple", landing, mid-.38, mid-.035)
    prism("carpet", landing, mid-.035, mid)
    guard([(x,y,mid) for x,y in landing], False)
    for x, y in landing[::7]:
        tube("steel", (x,y,mid), (x,y,mid+1.07), .015, 8)
    # Close the remaining slot where the stair arrives and guard the edge opposite the upper flight.
    box("carpet", LOWER_X, SPLIT_X+.05, STAIR_SOUTH-.29, STAIR_SOUTH+.012, Z2-.04, Z2)
    guard([(LOWER_X,STAIR_SOUTH,Z2),(SPLIT_X+.04,STAIR_SOUTH,Z2)])
    guard([(UPPER_X,STAIR_SOUTH,Z2),(8.0,STAIR_SOUTH,Z2),(10.4,STAIR_SOUTH,Z2),(12.6,STAIR_SOUTH,Z2),(14.56,STAIR_SOUTH,Z2)])


def commons(p1, p3):
    enclosed_landing_support()
    box("maple", GALLERY_X-.06, GALLERY_X+.055, STAIR_SOUTH, ATRIUM_NORTH, 5.00, Z2)
    # Timber fascia and frameless glass at the west edge and short north return.
    guard([(GALLERY_X,y,Z2) for y in (-20.10,-17.8,-15.5,-13.2,-10.9,-8.6,-6.3,-4.0,-2.4,-.80)])
    guard([(x,ATRIUM_NORTH,Z2) for x in (1.25,3.7,6.15,8.6,11.05,13.5,14.8)])
    box("white", .76, 1.21, STAIR_SOUTH, ATRIUM_NORTH, 4.04, 4.98)
    box("structure", 1.195, 1.234, STAIR_SOUTH, ATRIUM_NORTH, 4.41, 4.56)
    for y in (-12.8,-6.0):
        tube("steel", (1.40,y,Z1), (1.40,y,9.61), .275, 24)
        tube("structure", (1.40,y,Z1), (1.40,y,1.22), .285, 24)
    edge = p3.offset(p1.RING[12:41], -.28)
    ring = [(.52,-20.10),(.52,-.80)] + sorted(edge, key=lambda point: point[1], reverse=True)
    prism("white", ring, 9.60, 9.665)
    # Thin cobalt-lit serpentine ceiling groove.
    for i in range(64):
        y0, y1 = -19.9+19*i/64, -19.9+19*(i+1)/64
        x0, x1 = (7.7+1.2*math.sin((y+17)*.50) for y in (y0,y1))
        tube("blue", (x0,y0,9.591), (x1,y1,9.591), .028, 6)
    # Pale gallery tile and slate carpet, with an S-shaped transition.
    transition = [(5.1+.93*math.sin((y+13)*.26),y) for y in (-19.1,-17.4,-15.,-12.5,-10.,-7.5,-5.,-2.5,-.82)]
    prism("tile", [(.55,-19.1), *transition, (.55,-.82)], .899, .924)
    arc = [p for p in sorted(edge,key=lambda point: point[1],reverse=True) if -19.4 < p[1] < -.7]
    prism("commons_carpet", transition+arc, .900, .924)


def lecture_room():
    x0, x1 = 1.11, 14.57
    y0, y1 = -.40, 15.53
    box("tan", x0, x1, y0, y0+.05, .90, 4.04)
    box("steel", 3.97, 11.31, y0+.06, y0+.098, 1.46, 2.88)
    box("blackboard", 4.015, 11.265, y0+.101, y0+.119, 1.52, 2.82)
    for x in (1.56, 13.46):
        box("structure", x-.48, x+.48, y0+.052, y0+.125, .90, 3.015)
        box("maple", x-.433, x+.433, y0+.13, y0+.17, .925, 2.975)
        box("clear", x+.11, x+.25, y0+.174, y0+.179, 1.34, 2.65)
        tube("steel", (x-.33,y0+.19,1.89),(x+.31,y0+.19,1.89), .018)
    for x in (6.09, 9.73):
        box("maple", x-.34, x+.34, .33, .79, .90, 1.97)
        box("structure", x-.42, x+.42, .25, .85, 1.97, 2.035)
    # Side aisles stay clear. Six rows step north toward the rear.
    for index, seats in enumerate((16, 16, 17, 17, 17, 17)):
        front = 4.78+1.66*index
        z = .90+.18*(index+1)
        box("carpet", 2.18, 13.40, front, front+1.66, .91, z)
        for a,b in ((1.16,2.18),(13.40,14.57)):
            box("carpet", a,b,front,front+.83,.908,z-.09)
            box("carpet", a,b,front+.83,front+1.66,.908,z)
        box("laminate", 2.31, 13.25, front+.26, front+.80, z+.69,z+.734)
        box("structure", 2.35,13.20,front+.32,front+.36,z+.25,z+.69)
        for x in (2.52, 5.20, 7.80, 10.40, 13.00):
            tube("structure",(x,front+.53,z),(x,front+.53,z+.69),.026,8)
        for col in range(seats):
            x = 2.58+(13.00-2.58)*(col+.5)/seats
            c = front+1.12
            box("chair",x-.21,x+.21,c-.22,c+.17,z+.403,z+.47)
            box("chair",x-.21,x+.21,c+.13,c+.198,z+.46,z+.93)
            tube("structure",(x,c,z+.015),(x,c,z+.40),.027,8)
            tube("structure",(x-.17,c,z+.02),(x+.17,c,z+.02),.023,8)
    box("carpet",1.15,14.60,14.74,y1,.91,1.98)
    for i in range(22):
        for j in range(25):
            x,y = x0+i*.61,y0+j*.61
            if x+.06 < x1 and y+.06 < y1:
                key = "fixture" if (i,j) in {(a,b) for a in (2,7,12,17,20) for b in (3,8,13,18,23)} else "white"
                box(key,x+.003,min(x+.607,x1),y+.003,min(y+.607,y1),4.075,4.132)
    for x in (1.08,14.55):
        box("white",x,x+.045,0.0,15.48,3.689,4.075)
    box("white",1.12,14.58,15.47,15.51,1.98,4.075)


def lobby(coll):
    # Circular terrazzo medallion, white acoustic deck and the photographed blue cove.
    center_x, center_y = 3.2, -32.0
    def ring(radius, angles):
        return [(center_x+radius*math.cos(a),center_y+radius*math.sin(a)) for a in angles]
    angles = [math.tau*i/96 for i in range(97)]
    outer, inner = ring(2.75,angles),ring(2.10,angles)
    box("tile",-4.98,9.75,-37.75,-26.1,.905,.925)
    prism("cooltile",ring(1.78,angles[:-1]),.925,.936)
    for x0,x1,y0,y1 in ((-5.0,.45,-36.1,-27.7),(5.95,9.7,-36.1,-27.7),(.45,5.95,-36.1,-34.75),(.45,5.95,-29.25,-27.7)):
        box("white",x0,x1,y0,y1,4.08,4.155)
    # Fill the corners between the rectangular suspended deck and circular well.
    for i in range(96):
        a,b = angles[i:i+2]
        corners = []
        for angle in (a,b):
            radial = 2.75/max(abs(math.cos(angle)),abs(math.sin(angle)))
            corners.append((center_x+radial*math.cos(angle),center_y+radial*math.sin(angle)))
        if i % 24 not in (0,):
            prism("white",[outer[i],outer[i+1],corners[1],corners[0]],4.08,4.155)
        else:
            prism("white",[outer[i],outer[i+1],corners[1]],4.08,4.155)
        prism("maple",[outer[i],outer[i+1],inner[i+1],inner[i]],4.10,4.20)
        tube("blue",(*inner[i],4.295),(*inner[i+1],4.295),.028,6)
    prism("cooltile",ring(2.20,angles[:-1]),4.44,4.49)
    for name in ("LWSN_R5_Echo_Spiral_Base","LWSN_R5_Echo_Spiral_Schematic"):
        ob=coll.all_objects.get(name)
        if ob:
            bpy.data.objects.remove(ob,do_unlink=True)
    # Open brushed ribbon oval rather than the inherited cylindrical placeholder.
    cx, cy = 3.20,-33.05
    path=[]
    for i in range(71):
        a = -1.42+i*5.58/70
        r = 1.28+.30*i/70
        path.append((cx+r*math.cos(a),cy+.19*math.sin(1.2*a),2.40+r*math.sin(a)))
    for i,(a,b) in enumerate(zip(path,path[1:])):
        tube("steel",a,b,.152+.023*math.sin(i/70*math.pi),8)
    box("structure",cx-.43,cx+.43,cy-.30,cy+.30,.92,1.01)


def light(coll,root,label,location,energy,colour,size):
    data=bpy.data.lights.new(label,"AREA")
    data.energy=energy
    data.color=colour
    data.shape="DISK"
    data.size=size
    ob=bpy.data.objects.new(label,data)
    coll.objects.link(ob)
    ob.parent=root
    ob.location=location


def build(coll,root,p1,p3,cut_slab,report):
    bpy.context.view_layer.update()
    remove_inherited(coll,report)
    f2=coll.all_objects["LWSN_R8_Floor_2_GIS_Outline_Slab"]
    cut_slab(f2,[((GALLERY_X,0,0),(1,0,0)),((0,STAIR_SOUTH,0),(0,1,0)),((0,ATRIUM_NORTH,0),(0,1,0))],
             lambda c: c.x>GALLERY_X and STAIR_SOUTH<c.y<ATRIUM_NORTH,
             "Commons Below opening and monumental stair, Purdue L2 plan")
    # Bring finish height to the photo/section datum while preserving the exterior footprint.
    for vertex in f2.data.vertices:
        local = f2.matrix_world @ vertex.co
        if local.z > 5.05:
            local.z=Z2
            vertex.co=f2.matrix_world.inverted() @ local
    f2.data.update()
    for floor,z in ((2,Z2),(3,10.0)):
        walls=coll.all_objects[f"LWSN_R8_Floor_{floor}_Plan_Derived_Partitions"]
        inv=walls.matrix_world.inverted()
        base = min((walls.matrix_world @ v.co).z for v in walls.data.vertices)
        for vertex in walls.data.vertices:
            world=walls.matrix_world @ vertex.co
            if abs(world.z-base)<.005:
                world.z=z
                vertex.co=inv @ world
        walls.data.update()
    L.ACC.clear()
    palette = {
        "structure": ((.055,.055,.058),.48,.30), "carpet": ((.19,.17,.145),.95,0),
        "commons_carpet": ((.085,.101,.129),.95,0), "maple": ((.52,.29,.135),.52,0),
        "steel": ((.54,.56,.57),.30,.82), "white": ((.73,.70,.65),.82,0),
        "tile": ((.52,.41,.287),.37,0), "cooltile": ((.23,.27,.29),.40,0),
        "tan": ((.39,.25,.134),.78,0), "blackboard": ((.016,.019,.020),.84,0),
        "laminate": ((.73,.71,.66),.40,0), "chair": ((.142,.155,.159),.68,0),
    }
    mats ={key:L.mat_plain("Lawson r04 "+key,rgb,rough,metal,.13 if key in {"commons_carpet","carpet","maple","tile"} else 0,18)
           for key,(rgb,rough,metal) in palette.items()}
    mats["clear"] = L.mat_glass("Lawson r04 clear frameless glass",(.96,.975,.968),(.65,.69,.71),.035,.025)
    mats["blue"] = L.mat_emit("Lawson r04 blue cove source",(.045,.21,1),3.5)
    mats["fixture"] = L.mat_emit("Lawson r04 acoustic fixture panel",(1,.89,.75),2.6)
    commons(p1,p3)
    lecture_room()
    lobby(coll)
    report["r04_interior_meshes"]=[ob.name for ob in L.flush(coll,root,mats,prefix="LWSN_R04_")]
    for space, x_values, y_values, z, energy, size in (
        ("Commons", (4.5,11.8),(-17.2,-11.1,-5.0), 9.52, 245, 3.1),
        ("gallery", (-.10,),(-16.7,-11.6,-6.4,-1.6), 4.01, 165, 1.57),
        ("1142",(3.5,8.0,12.5),(1.8,7.0,12.7),4.02,120,1.4),
        ("Kurz",(0,6.3),(-35.1,-29.0),4.04,165,1.8),
    ):
        for x in x_values:
            for y in y_values:
                light(coll,root,f"LWSN_R04_{space}_light_{x}_{y}",(x,y,z),energy,(1,.92,.83),size)
    report["r04_1142_seats"]=100
    report["r04_commons_stair"]={"rise":[Z1,Z2],"intermediate":3.15,"risers_each_flight":12,"turn_y":TURN_Y}
