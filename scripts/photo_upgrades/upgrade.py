"""Blender -b -P scripts/photo_upgrades/upgrade.py -- RANK OUTPUT.blend

Run at the repository root. The library stays at its survey coordinates.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

rank, output = sys.argv[sys.argv.index("--") + 1:]
records = json.loads(Path("audit/campus_photo_review/results.json").read_text(encoding="utf8"))
source = next(p for p, r in records.items() if str(r["rank"]) == rank)
assert Path(output).resolve() != Path(source).resolve()
entry = next(a for a in json.loads(Path("modular/manifest.json").read_text())["assets"]
             if a["file"] == source[8:])
bpy.ops.wm.open_mainfile(filepath=str(Path(source).resolve()), use_scripts=False)
collection = bpy.data.collections[entry["collection"]]
name = "Photographic revision " + rank
if name in collection.objects:
    bpy.data.objects.remove(collection.objects[name], do_unlink=True)

palette = dict(cream="f2ebdc", paper="fcfaf3", oak="ad7048", walnut="624531",
               steel="919da1", coal="222a32", teal="34787c", navy="253f61",
               gold="cca559", sky="6997bc", rust="a64434", moss="578478")
mesh = bpy.data.meshes.new(name)
bm = bmesh.new()
slots = {}


def frame(x=0, y=0, angle=0):
    global pose
    pose = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(angle), 4, 'Z')


def box(x, y, z, w, d, h, color, angle=0, radius=0):
    if color not in slots:
        key = "Campus finish " + color
        m = bpy.data.materials.get(key) or bpy.data.materials.new(key)
        rgb = bytes.fromhex(palette[color])
        m.diffuse_color = (*(v / 255 for v in rgb), 1)
        m.use_nodes = True
        shader = m.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = (*((v / 255)**2.2 for v in rgb), 1)
        shader.inputs["Roughness"].default_value = .32 if color == "steel" else .63
        shader.inputs["Metallic"].default_value = .72 if color == "steel" else 0
        slots[color] = len(mesh.materials)
        mesh.materials.append(m)
    matrix = pose @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(angle), 4, 'Z')
    verts = bmesh.ops.create_cube(bm, size=1, matrix=matrix @ Matrix.Diagonal((w, d, h, 1)))["verts"]
    for v in verts:
        for f in v.link_faces:
            f.material_index = slots[color]
    if radius:
        edges = list({e for v in verts for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=verts + edges, offset=min(radius, .47*min(w, d, h)),
                        segments=3, affect='EDGES', material=slots[color])


def journal(x, y, z, color, a=0):
    for dz, h, mat in [(.002, .004, color), (.015, .022, "paper"), (.028, .004, color)]:
        box(x, y, z+dz, .208, .273, h, mat, a)
    box(x, y, z+.031, .125, .024, .002, "gold", a)


def lamp(x, y, z):
    box(x, y, z+.012, .21, .15, .024, "coal", radius=.009)
    box(x, y, z+.24, .023, .026, .45, "steel")
    box(x, y, z+.48, .27, .19, .21, "cream", radius=.034)
    box(x, y, z+.39, .274, .194, .014, "gold")


frame()
if rank == "50":
    for x, y in [(-159.4445,242.019), (-164.3995,237.977), (-153.2345,237.484),
                 (-148.8285,232.083), (-146.1735,228.828)]:
        frame(x, y, 39.2)
        box(-.82, 0, .883, .45, .72, .135, "paper", radius=.064)
        box(-.55, 0, .79, .107, .91, .046, "cream", radius=.02)
        for side in (-.475, .475):
            for u in (-.74, -.16, .23, .74):
                box(u, side, .91, .044, .041, .295, "steel", radius=.015)
            for u in (-.45, .485):
                box(u, side, 1.065, .68, .059, .082, "cream", radius=.027)
                box(u, side, .941, .57, .043, .034, "steel", radius=.014)
        box(1.105, 0, .822, .06, .976, .31, "cream", radius=.024)
        box(1.138, 0, .89, .012, .396, .066, "teal")
elif rank == "9":
    frame(angle=.890453)
    for row in range(6):
        for seat in (1.23, 3.6, 6.4, 8.53):
            if (int(seat)+row) % 3:
                journal(seat, -14.4+row*1.65, 7.93-row*.16, ("navy","teal","rust")[row%3], row-4)
    lamp(11.71, -17.5, 3.31)
    journal(11.24, -17.51, 3.31, "teal", 8)
elif rank == "121":
    frame(-65.813, 602.6474, .6145)
    lamp(-11.68, -38.78, 6.522)
    journal(-11.67, -38.22, 6.522, "navy", 84)
    # Island chopping block, recessed sink drainer and fluted canisters.
    box(-8.49,-34.05,6.699,.52,.36,.038,"oak",radius=.016)
    for j in range(8):
        box(-6.73-.048*j,-32.6,6.686,.025,.34,.012,"steel")
    for j in range(3):
        z = .16+.042*j
        box(-10.59+.167*j,-32.49,6.68+z/2,.14,.14,z,"cream",radius=.025)
        box(-10.59+.167*j,-32.49,6.689+z,.143,.143,.018,"walnut",radius=.008)
elif rank == "31":
    frame(angle=-50.8)
    # The photographed detector has a dark core and tightly spaced gold wedges.
    base = pose.copy()
    for r, count, depth, width, col in [(.30,42,.029,.019,"steel"),(.45,52,.025,.015,"steel"),
                                       (.62,64,.032,.016,"cream"),(.74,80,.025,.028,"coal"),
                                       (.87,36,.11,.114,"gold"),(1.03,72,.10,.055,"oak"),
                                       (1.17,36,.13,.108,"gold"),(1.26,84,.035,.04,"cream")]:
        for k in range(count):
            a = k*math.tau/count
            pose = base @ Matrix.Translation((3,16.065,12.75)) @ Matrix.Rotation(a,4,'Y')
            box(0, 0, r, width, .011, depth, col)
    pose = base
    for x in (.5, 5.2, 9.8):
        journal(x-.61,20.31,7.515,"navy",5)
        journal(x+.72,20.93,7.515,"rust",-11)
elif rank == "8":
    for row in range(5):
        x = 33.645+1.7*row
        for j in range(4):
            y = 44.1+1.85*j
            box(x,y,5.628,.125,.24,.016,"coal",radius=.005)
            for side in (-.056,.056):
                box(x,y+side,5.639,.069,.041,.006,"steel")
            if (row+j)%3:
                journal(x,y+.45,5.62,("navy","teal","rust")[j%3],90+row)
elif rank == "113":
    frame(260.91,-503.52)
    for x, y, z, count in [(-2.804,-28.697,.898,4),(-2.794,10.322,12.928,3)]:
        box(x,y,z+.026,.345,.25,.052,"coal",radius=.023)
        box(x,y,z+.055,.155,.09,.008,"sky")
        for side in (-1,1):
            for j in range(count):
                v = y+(j-(count-1)/2)*1.03
                journal(x+.475*side,v,z,"navy" if j%2 else "walnut",90*side)
                box(x+.47*side,v+.142,z+.005,.16,.009,.01,"steel")
    for j in range(3):
        box(-4.775,-1.85+j*.255,1.174,.30,.22,.048,"navy")
        box(-4.775,-1.85+j*.255,1.202,.28,.202,.008,"cream")
elif rank == "14":
    frame(-26.755,193.22,math.degrees(math.atan2(36.23,43.937)))
    # Front screen reveal, return trim and auditorium acoustic treatment.
    for z in (2.04,5.63):
        box(33.04,43.5,z,.11,6.82,.072,"coal")
    for y in (40.16,46.84):
        box(33.04,y,3.835,.11,.08,3.55,"coal")
    for y in (34.665,52.335):
        for j in range(10):
            x = 38.2+j*.94
            box(x,y,5.17,.78,.08,2.96,"oak")
            for k in range(5):
                box(x-.28+.14*k,y+(.05 if y<40 else -.05),5.17,.031,.027,2.89,"walnut")
elif rank == "33":
    frame(-94.5281,317.6418,39.3064)
    for x,y in [(-21.5,-8.5),(-21.5,-3.2),(-17.2,-8.5),(-17.2,-3.2),(-14,-6),(-14,-1.2)]:
        box(x,y,.784,.48,.13,.028,"steel",radius=.01)
        for u in (-.16,0,.16):
            box(x+u,y,.8,.105,.081,.007,"coal")
        journal(x+.56,y-.31,.77,"navy",9)
        journal(x-.42,y+.29,.77,"gold",-19)
    for x in (-1.8,2.5):
        journal(x,-12.1,.48,"teal",30)
elif rank == "140":
    frame(angle=15.19)
    # Opposite the three couches, leave the aisle by the bar unobstructed.
    for y in (-28,-22.2,-16):
        for v in (y-.59,y+.59):
            x = -82.17
            for a in (-.33,.33):
                for b in (-.32,.32):
                    box(x+a,v+b,24.895,.055,.055,.19,"walnut")
            box(x,v,25.032,.86,.88,.136,"coal",radius=.042)
            box(x-.06,v,25.18,.72,.71,.16,"gold",radius=.07)
            box(x+.365,v,25.35,.152,.9,.72,"coal",radius=.047)
            for b in (-.398,.398):
                box(x-.044,v+b,25.24,.766,.102,.42,"coal",radius=.043)
        journal(-83.6,y,25.29,"coal",15)
    for j in range(6):
        y = -30+3.1*j
        box(-92.32,y,25.95,.47,.32,.04,"walnut")
        box(-92.32,y,26.117,.32,.055,.32,"coal")
        box(-92.289,y,26.118,.008,.26,.025,"gold")
    for o in collection.all_objects:
        if not o.name.startswith("RA_Pavilion_Interiors_Furniture"):
            continue
        slots_by_name = {m.name:k for k,m in enumerate(o.data.materials)}
        black = slots_by_name["RA_Int_Leather_Black"]
        choices = {slots_by_name[k] for k in ("RA_Seat_Gold","RA_Int_Leather_Tan")}
        mat = pose.inverted() @ o.matrix_world
        for f in o.data.polygons:
            if f.material_index in choices:
                x,y,z = mat @ f.center
                if -78 < x < -74.65 and 28.9 < z < 36:
                    f.material_index = black
    box(-75.98,-22.009,31.04,1.08,.125,.643,"coal",radius=.038)
    box(-75.98,-21.937,31.04,1.01,.02,.57,"navy")
elif rank == "210":
    frame(angle=32.8)
    # Brick privacy wall and recessed gates. Carry the cap across each pier.
    for y in (-13.9,-11.9,-8.4,-6.4):
        box(-9,y,3.483,.714,.483,.086,"cream")
        box(-9,y,3.545,.622,.392,.038,"steel")
    for y in (-12.9,-7.4):
        for j in range(5):
            box(-9.196,y,1.10+.46*j,.048,1.57,.044,"walnut")
    # Muted masonry and warm gray shingles from the archived street photograph.
    for key, rgb in [("Waldron brick",(.58,.53,.49)),("Charcoal shingle",(.93,.73,.54))]:
        m = bpy.data.materials.get(key)
        if m and m.use_nodes:
            tree = m.node_tree
            socket = tree.nodes.get("Principled BSDF").inputs["Base Color"]
            if socket.links and socket.links[0].from_node.label != name:
                mix = tree.nodes.new("ShaderNodeMixRGB")
                mix.label = name
                mix.blend_type = 'MULTIPLY'
                mix.inputs[0].default_value = .7
                mix.inputs[2].default_value = (*rgb,1)
                tree.links.new(socket.links[0].from_socket,mix.inputs[1])
                tree.links.new(mix.outputs[0],socket)
elif rank == "67":
    frame(175.4,-500,.50)
    # Work in the local coordinates of the actual bedding faces, including mirrored rooms.
    inv = pose.inverted()
    for o in collection.all_objects:
        if o.type != 'MESH' or not o.name.startswith("HAWK_Int_bedding_white"):
            continue
        mat = inv @ o.matrix_world
        for f in o.data.polygons:
            if f.normal.z < .99 or f.area < 1.3:
                continue
            x,y,z = mat @ f.center
            if abs(x+21.38)<.05 or abs(x-9.8)<.05:
                x += .57
                box(x,y,z+.031,.49,.852,.062,"navy",radius=.029)
                for j in range(3):
                    box(x-.174+j*.175,y,z+.0635,.025,.81,.004,"gold")
                for j in range(5):
                    box(x,y-.34+j*.17,z+.066,.46,.019,.003,"cream")
    for y in (3.52,6.98):
        for j in range(3):
            box(-20.01,y+(.302 if y<5 else -.302),4.245+j*.228,.55,.028,.209,"walnut")
            box(-20.01,y+(.326 if y<5 else -.326),4.295+j*.228,.15,.032,.022,"steel")
        lamp(-20.01,y,4.888)
elif rank == "170":
    frame(-111.48,-1037.22,-1.17)
    # Freestanding display trolley visible in the historical interior photograph.
    for x in (-.314,.314):
        for y in (-.21,.21):
            box(x,y,.245,.08,.092,.126,"coal",radius=.036)
            box(x,y,.766,.028,.028,.97,"steel")
    for z in (.365,.742,1.23):
        box(0,0,z,.69,.5,.043,"steel",radius=.014)
    box(0,0,1.46,.54,.39,.416,"cream",radius=.04)
    box(0,-.199,1.46,.454,.024,.34,"coal",radius=.011)
    box(0,-.213,1.46,.39,.01,.283,"navy")
    for j in range(5):
        box(.29,-.202,1.35+j*.047,.023,.022,.018,"steel")
elif rank == "166":
    # Panel reveals, glazed reception screen and information boards.
    for x in range(-4,5):
        box(x,38.586,.803,.016,.025,.945,"walnut")
        box(x,38.72,1.813,.034,.043,.906,"oak")
    for z in (.58,.91):
        box(0,38.582,z,8.39,.014,.012,"walnut")
    box(0,38.72,2.27,8.04,.048,.048,"oak")
    box(0,38.72,1.81,7.98,.016,.89,"sky")
    mesh.materials.append(bpy.data.materials["BRK_GlassInt"])
    for f in bm.faces:
        if f.material_index == slots["sky"]:
            f.material_index = len(mesh.materials)-1
    box(0,37.77,.206,7.83,1.55,.012,"walnut")
    for x in (-2.9,2.9):
        box(x,39.12,1.383,.42,.26,.046,"coal")
        box(x,39.12,1.5,.047,.06,.21,"steel")
        box(x,39.12,1.692,.59,.054,.34,"coal",radius=.016)
        box(x,39.152,1.692,.548,.011,.307,"navy")
    for j in range(2):
        x = 5.4+1.04*j
        box(x,38.62,.239,.9,.42,.078,"steel")
        box(x,38.62,1.23,.83,.055,1.92,"cream")
        box(x,38.579,2.02,.82,.035,.24,"rust" if j else "navy")
        for k in range(3):
            box(x-.18,38.581,.63+k*.47,.31,.03,.31,("teal","navy","oak")[k])
            for l in range(4):
                box(x+.167,38.58,.72+k*.47-.048*l,.29,.025,.018,"coal")
    for x in (-3.98,3.98):
        # Continuous oak cap following the stair pitch.
        pose = Matrix.Translation((x,23.45,3.37)) @ Matrix.Rotation(-math.atan(.4),4,'X')
        box(0,0,0,.102,11.51,.087,"oak",radius=.021)
elif rank == "94":
    frame(-489.29,-180.194,.345)
    palette["sage"] = "94a253"
    for y in (-28.5,-25.4,-22.3,-19.2):
        for x in (-4.95,-1.3):
            box(x,y,.905,.27,.13,.02,"coal")
            for dx in (-.08,0,.08):
                box(x+dx,y,.918,.051,.072,.006,"steel")
            journal(x+.693,y,.895,"sage",8)
    for x in (-8.5,-3.7):
        for y in (21.4,26.6):
            for u in (-1,0,1):
                for side in (-1,1):
                    box(x+u,y+side*1.203,.987,.436,.039,.052,"walnut")
                    for k in range(-2,3):
                        box(x+u+k*.079,y+side*1.203,.784,.024,.037,.37,"walnut")
            journal(x-.84,y-.25,.92,"navy",8)
            journal(x+.46,y+.27,.92,"rust",-6)
    for o in collection.all_objects:
        if o.name != "HCRS_Interior_L1":
            continue
        ids = {m.name:j for j,m in enumerate(o.data.materials)}
        o.data.materials.append(mesh.materials[slots["sage"]])
        for f in o.data.polygons:
            x,y,z = o.matrix_world @ f.center
            if -211<y<-198 and -496<x<-489 and f.material_index == ids.get("HCRS_FabricTeal"):
                f.material_index = len(o.data.materials)-1
    # Reading room settee on the cross axis, between the two groups of tables.
    for x in (-6.98,-5.22):
        for y in (23.99,24.81):
            box(x,y,.306,.081,.081,.25,"walnut")
    box(-6.1,24.4,.47,2.06,1.02,.182,"walnut",radius=.04)
    box(-6.1,24.82,.86,2.04,.211,.78,"navy",radius=.077)
    for x in (-7.05,-5.15):
        box(x,24.35,.74,.184,.88,.44,"navy",radius=.068)
    for x in (-6.53,-5.67):
        box(x,24.29,.64,.846,.746,.191,"navy",radius=.068)
    for j in range(19):
        box(-7+j*.1,24.71,.93,.014,.015,.53,"cream")
    for j in range(6):
        box(-6.1,24.708,.71+j*.091,1.81,.019,.012,"gold")
    # Paired walnut shelves flanking the east door.
    for x in (-3.53,2.1):
        box(x,18.144,1.81,2.54,.055,3.13,"walnut")
        for u in (-1.238,0,1.238):
            box(x+u,18.354,1.81,.064,.366,3.13,"walnut")
        for j in range(7):
            box(x,18.354,.41+j*.47,2.45,.361,.056,"walnut")
    for y in (-28.5,-25.4,-22.3,-19.2):
        for x in (-4.95,-1.3):
            for dx in (-.7,.7):
                box(x+dx,y-1.022,.956,.42,.045,.337,"sage",radius=.019)
    for x in (-5.55,-2.22):
        box(x,-24.3,3.619,.057,12.6,.057,"rust")
        for j in range(5):
            box(x,-29.6+j*2.62,3.69,.104,.045,.16,"steel")
else:
    raise ValueError(rank)
bm.to_mesh(mesh)
bm.free()
mesh.update()
assert not mesh.validate()
collection.objects.link(bpy.data.objects.new(name, mesh))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(output).resolve()), compress=True)
