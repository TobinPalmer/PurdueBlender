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
already_revised = name in collection.objects
if already_revised:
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


def finish_slot(color):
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
    return slots[color]


def box(x, y, z, w, d, h, color, angle=0, radius=0, tilt=0):
    finish_slot(color)
    matrix = pose @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(angle), 4, 'Z')
    if tilt:
        matrix @= Matrix.Rotation(math.radians(tilt), 4, "Y")
    if not radius:
        # Avoid scanning the whole accumulated bmesh for every rectangular part.
        corners = [bm.verts.new(matrix @ Vector((a*w/2,b*d/2,c*h/2)))
                   for c in (-1,1) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
        for order in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            bm.faces.new([corners[k] for k in order]).material_index = slots[color]
        return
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
    # R8. Work from the wall monitors, whose offset from the beds varies.
    palette.update(black50="10141b")
    for room in range(1,6):
        monitor=collection.all_objects[f"JNSN Simulation {room} wall mounted monitor"]
        center=monitor.matrix_world @ (sum((Vector(v) for v in monitor.bound_box),Vector())/8)
        frame(center.x,center.y,39.2)
        # Use the existing round socket and the outer display casing.
        box(.135,.25,1.34,.082,.05,.048,"black50",radius=.008)
        box(.108,-.025,1.763,.032,.046,.032,"coal",radius=.004)
        def wire(t):
            return Vector((.174+.14*math.sin(math.pi*t)-.066*t,
                           .25-.275*t,1.34+.423*t-1.98*t*(1-t)))
        for j in range(32):
            a,b=wire(j/32),wire((j+1)/32)
            tr=pose @ Matrix.Translation((a+b)/2) @ (b-a).to_track_quat('Z','Y').to_matrix().to_4x4()
            vs=bmesh.ops.create_cone(bm,cap_ends=True,segments=8,radius1=.006,radius2=.006,
                                     depth=(b-a).length+.002,matrix=tr)['verts']
            for v in vs:
                for face in v.link_faces:
                    face.material_index=slots["black50"]
        for z in (1.82,1.92,2.02,2.12):
            box(.12,.295,z,.014,.021,.021,"steel",radius=.004)
        for z in (1.80,2.20):
            box(.119,-.062,z,.012,.722,.023,"black50")
        for y in (-.425,.305):
            box(.119,y,2.0,.012,.018,.38,"black50")
    # Oval debrief tables, aligned with the two separate seating groups.
    for o in collection.all_objects:
        if o.name != "L1 Tabletop Walnut":
            continue
        bt = bmesh.new()
        for x,y in ((-150.5055,219.90),(-148.565,217.521)):
            frame(x,y,39.2)
            transform = (o.matrix_world.inverted() @ pose @ Matrix.Translation((0,0,.7945))
                         @ Matrix.Diagonal((1.185,.663,1,1)))
            bmesh.ops.create_cone(bt,cap_ends=True,segments=64,radius1=1,radius2=1,
                                  depth=.083,matrix=transform)
        bt.to_mesh(o.data)
        bt.free()
        bevel = o.modifiers.get("Debrief eased edges") or o.modifiers.new("Debrief eased edges",'BEVEL')
        bevel.width = .009
        bevel.segments = 3
        bevel.limit_method = 'ANGLE'
    for o in collection.all_objects:
        if not o.name.startswith("JNSN projecting fin") or o.get("ribbed"):
            continue
        o["ribbed"] = True
        # Preserve inside faces and increase relief along the deep axis.
        center = sum((v.co for v in o.data.vertices),Vector()) / len(o.data.vertices)
        edge = max(o.data.edges,key=lambda e: (o.data.vertices[e.vertices[1]].co-o.data.vertices[e.vertices[0]].co).xy.length)
        axis = (o.data.vertices[edge.vertices[1]].co-o.data.vertices[edge.vertices[0]].co).normalized()
        if axis.dot(center-Vector((-154,225,4.5)))<0:
            axis.negate()
        for v in o.data.vertices:
            if (v.co-center).dot(axis)>0:
                v.co += axis*.152
        o.data.update()
elif rank == "9":
    frame(angle=.890453)
    for row in range(6):
        for seat in (1.23, 3.6, 6.4, 8.53):
            if (int(seat)+row) % 3:
                journal(seat, -14.4+row*1.65, 7.93-row*.16, ("navy","teal","rust")[row%3], row-4)
    lamp(11.71, -17.5, 3.31)
    journal(11.24, -17.51, 3.31, "teal", 8)
    # Paired desktop power inserts at SC239.
    for j in range(6):
        y = -14.39+1.65*j
        for x in (2.55,7.45):
            box(x,y,7.941-.16*j,.314,.094,.022,"coal",radius=.008)
            for dx in (-.081,.081):
                box(x+dx,y,7.955-.16*j,.068,.046,.007,"steel")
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
    palette.update(aqua="12a6ac", crimson="c52648", pool="214c91")
    # Clubhouse media wall, console and lounge group from the property photo tour.
    box(-23.805,19.70,2.07,.044,10.77,4.08,"aqua")
    box(-23.73,20.34,2.22,.094,2.84,1.64,"coal",radius=.042)
    box(-23.677,20.34,2.22,.019,2.70,1.51,"navy")
    for k in range(8):
        box(-23.661,19.31+k*.10,2.28,.008,.038,1.02-.067*k,"sky")
    box(-23.66,20.85,2.23,.009,.93,.06,"paper")
    box(-23.66,20.85,2.06,.009,.93,.031,"gold")
    for y in (19.02,21.66):
        for x in (-23.65,-23.25):
            box(x,y,.143,.035,.035,.23,"coal")
    box(-23.45,20.34,.495,.57,3.02,.51,"walnut",radius=.016)
    for j in range(4):
        box(-23.156,19.215+.75*j,.49,.029,.73,.46,"oak")
    for x,w in ((-11.555,2.07),(-4.445,2.07)):
        box(x,14.123,2.08,w,.043,4.09,"aqua")
    box(-8,14.122,.688,5.027,.041,1.302,"aqua")
    box(-8,14.122,3.79,5.027,.041,.66,"aqua")
    box(-8,16.80,.039,6.2,4.26,.019,"steel")
    for x,y,angle,mat in [(-8,18.24,0,"crimson"),(-10.29,16.43,90,"coal"),(-5.71,16.43,-90,"coal")]:
        frame(-65.813,602.6474,.6145)
        pose = pose @ Matrix.Translation((x,y,0)) @ Matrix.Rotation(math.radians(angle),4,'Z')
        w = 2.43 if angle == 0 else 1.16
        for u in (-w/2+.105,w/2-.105):
            for v in (-.346,.346):
                box(u,v,.136,.07,.07,.18,"coal")
        box(0,0,.293,w,.91,.2,mat,radius=.063)
        box(0,.37,.64,w,.22,.69,mat,radius=.084)
        for side in (-1,1):
            box(side*(w/2-.082),-.061,.52,.17,.81,.44,mat,radius=.069)
            box(side*(w-.36)/4,-.085,.46,(w-.37)/2,.67,.16,mat,radius=.064)
    frame(-65.813,602.6474,.6145)
    for x in (-8.69,-7.31):
        for y in (16.09,16.72):
            box(x,y,.24,.042,.042,.381,"coal")
    box(-8,16.405,.448,1.56,.805,.06,"walnut",radius=.018)
    journal(-8.45,16.45,.478,"teal",7)
    felt = bpy.data.materials.get("FUSE_Int_BilliardFelt")
    if felt:
        felt.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (.019,.085,.342,1)
    # White wall units and dark base units occur together in the furnished suite.
    for o in collection.all_objects:
        if not o.name.startswith("FUSE_Interior_Furnishings"):
            continue
        for color in ("paper","walnut"):
            o.data.materials.append(mesh.materials[slots[color]])
        mat = pose.inverted() @ o.matrix_world
        for face in o.data.polygons:
            x,y,z = mat @ face.center
            if -10.84<x<-5.41 and -32.95<y<-32.23 and 5.78<z<8.05:
                if o.data.materials[face.material_index].name.startswith("FUSE_Int_Walnut"):
                    face.material_index = len(o.data.materials)-(2 if z>7 else 1)
    for j in range(6):
        x = -10.51+.565*j
        box(x,-32.759,7.661,.551,.032,.67,"paper",radius=.008)
        box(x+.205,-32.794,7.475,.023,.038,.18,"steel")
    for j in range(6):
        x = -10.502+.565*j
        box(x,-32.937,6.16,.55,.036,.716,"walnut",radius=.009)
        box(x,-32.968,6.434,.244,.036,.019,"steel")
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
    # Purdue Physics R5: dark aperture, concentric broken highlights,
    # staggered gold modules and copper runs. Keep the gallery footprint.
    palette.update(copper31="d17732",core31="231e1d",rim31="5e5048",foil31="ffc258")
    center = base @ Matrix.Translation((3,16.052,12.75))
    disc = bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=96,
                                 radius1=.725,radius2=.725,depth=.009,
                                 matrix=center @ Matrix.Rotation(math.pi/2,4,'X'))
    for v in disc["verts"]:
        for f in v.link_faces:
            f.material_index=finish_slot("core31")
    for j,r in enumerate((.066,.124,.177,.212,.27,.318,.365,.416,.473,.55,.632,.698)):
        count=round(r*93)+8
        for k in range(count):
            a=math.tau*(k+j*.38)/count
            pose=center @ Matrix.Rotation(a,4,'Y')
            box(0,-.009,r,math.tau*r/count*.89,.007,.023,"rim31")
            box(.002,-.015,r,math.tau*r/count*(.36+.22*math.sin(k*31+j)),.004,.01,
                ("paper","steel","cream","coal","steel","foil31" if j==3 else "rim31")[k%6])
    for j in range(120):
        pose=center @ Matrix.Rotation(j*math.tau/120,4,'Y')
        box(0,-.006-.001*(j%5),.994,.009,.001,.49,
            ("copper31","coal","steel","gold","rust")[j%5],tilt=12*math.sin(j*1.45))
    for j,r in enumerate((.83,1.02,1.204)):
        for k in range(20):
            pose=center @ Matrix.Rotation((k+.43*j)*math.tau/20,4,'Y')
            box(0,-.024,r,.148,.012,.104,"foil31")
            box(.019,-.033,r,.038,.005,.098,"copper31")
            box(-.054,-.033,r,.022,.005,.094,"cream")
    pose = base
    for x in (.5, 5.2, 9.8):
        journal(x-.61,20.31,7.515,"navy",5)
        journal(x+.72,20.93,7.515,"rust",-11)
    # Engraved labels, metal plinths and individual faceplates inside the glazed cases.
    for j,x in enumerate((16.15,18.15,20.15,22.15)):
        for k,z in enumerate((3.685,4.225,4.705)):
            box(x-.32,8.12,z+.009,.282,.274,.018,"walnut")
            box(x-.32,8.12,z+.305,.21,.21,.019,"steel",radius=.009)
            for l in range(3):
                box(x+.493,8.25,z+.062+l*.064,.039,.03,.037,"gold",radius=.014)
            box(x-.071,8.307,z-.018,.384,.015,.047,"cream")
            box(x-.071,8.317,z-.015,.215,.005,.009,"coal")
            for l in range(7):
                box(x+.15+l*.039,8.262,z+.135+math.sin(l+k)*.029,.025,.01,.011,"navy")
    # Three seven-metre glass block panels and the four peaked limestone crests.
    palette["joint"] = "617274"
    for x in (15.8,19.2,22.6):
        for j in range(1,8):
            box(x-.84+.21*j,25.099,6.75,.013,.014,6.83,"joint")
        for j in range(1,33):
            box(x,25.105,3.33+j*6.84/33,1.68,.01,.013,"joint")
    for x in (14.1,17.5,20.9,24.3):
        base = pose.copy()
        for side in (-1,1):
            pose = base @ Matrix.Translation((x+side*.224,25.466,12.034)) @ Matrix.Rotation(side*.84,4,'Y')
            box(0,0,0,.71,.097,.094,"cream")
        pose = base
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
    # Two bench printers from the POTR 141 SmartLab contact sheet.
    palette.update(bed="bd6035", orange="ea6323", lcd="237ff1")
    for side, x in enumerate((17.87,19.72)):
        box(x,28,1.40,.724,.604,.08,"coal",radius=.022)
        box(x,28.02,1.471,.55,.49,.062,"steel")
        box(x,28.02,1.508,.51,.45,.012,"bed")
        # Twin uprights, guide rails and X carriage.
        for dx in (-.304,.304):
            box(x+dx,28.04,1.744,.038,.055,.608,"coal")
            box(x+dx,28.005,1.744,.013,.015,.608,"steel")
            box(x+dx,28.04,1.995,.07,.078,.075,"coal")
        box(x,28.04,2.069,.649,.063,.042,"coal")
        z = 1.693+.062*side
        box(x,27.992,z,.65,.035,.039,"coal")
        for offset in (-.014,.014):
            box(x,27.971,z+offset,.64,.008,.005,"steel")
        u = x+.066-.154*side
        box(u,27.952,z,.098,.051,.092,"coal")
        box(u,27.952,z-.058,.051,.048,.024,"steel")
        box(u,27.952,z-.082,.015,.019,.024,"gold")
        # Open demonstration part and the front control fascia.
        if side:
            for i in range(7):
                box(x-.05,27.968,1.523+i*.018,.16-i*.013,.135-i*.01,.018,"orange")
        else:
            for d in (-.06,.06):
                box(x+d,27.958,1.566,.012,.132,.104,"rust")
                box(x,27.958+d,1.566,.108,.012,.104,"rust")
        box(x+.212,27.681,1.409,.18,.048,.084,"orange")
        box(x+.19,27.655,1.41,.106,.006,.051,"lcd")
        box(x+.277,27.65,1.409,.023,.018,.023,"coal")
        box(x-.294,28.193,1.684,.092,.16,.488,"coal")
        box(x-.294,28.1095,1.858,.047,.007,.055,"lcd")
        # Spool supported by a bracket at the top crossbar.
        box(x,28.093,2.184,.038,.043,.188,"coal")
        box(x,28.026,2.254,.023,.14,.024,"steel")
        for y,r,depth,mat in ((28.006,.127,.08,"cream"),(27.961,.141,.01,"steel"),
                              (28.051,.141,.01,"steel"),(27.953,.03,.006,"coal")):
            verts = bmesh.ops.create_cone(bm,cap_ends=True,segments=32,
                radius1=r,radius2=r,depth=depth,
                matrix=Matrix.Translation((x,y,2.254)) @ Matrix.Rotation(math.pi/2,4,'X'))['verts']
            slot=finish_slot(mat)
            for vert in verts:
                for face in vert.link_faces:
                    face.material_index=slot
    for x,y in ((54,8.6),(55.6,12.2)):
        journal(x,y,1.35,"navy",17)
        journal(x+.02,y,1.38,"gold",9)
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
    # Reading strips along the curved auditorium writing surfaces.
    for j in range(10):
        x = 37.95+j*1.05
        z = .9+j*.35
        box(x,43.59,z+.009,.12,.278,.018,"steel")
        for y in (43.52,43.66):
            box(x,y,z+.021,.072,.083,.006,"coal")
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
    # Historic approach photograph and the Engineering facade close-up.
    # The old top rails are single quads. Give them a rounded solid section.
    palette["aluminum33"]="d1cfbf"
    for v in (-11.2,-7.85,-4.25,.8):
        box(-30.50,v,1.25,1.48,.084,.084,"aluminum33",radius=.04,tilt=-13.65)
        for u,z in ((-31.15,.14),(-29.85,.48)):
            box(u,v,z+.026,.15,.15,.052,"aluminum33",radius=.022)
    for v in (-10.82,-8.53,-6.31,-4.09,-1.87,.42):
        for z in (2.73,3.17):
            box(-27.86,v,z,.312,.314,.036,"aluminum33",radius=.014)
            box(-27.972,v,z,.046,.317,.039,"steel")
        for side in (-1,1):
            box(-27.964,v+side*.134,2.95,.035,.029,.431,"steel")
            box(-27.88,v+side*.147,2.95,.145,.011,.417,"cream")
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
    # Gate K lounge grouping and tops for the standing area of the indoor club.
    for x in (-89.64,-86.76):
        for u in (-.315,.315):
            for v in (-.32,.32):
                box(x+u,-16.36+v,9.68,.048,.048,.2,"walnut")
        box(x,-16.36,9.854,.83,.85,.193,"teal",radius=.074)
        box(x+(-.331 if x < -88 else .331),-16.36,10.076,.18,.86,.634,"teal",radius=.081)
        for v in (-.37,.37):
            box(x,-16.36+v,10.003,.812,.123,.397,"teal",radius=.049)
    journal(-88.24,-16.36,10.01,"navy",-10)
    for x in (-95.54,-94.11,-92.68):
        box(x,-26.68,10.652,.37,.21,.044,"coal")
        box(x,-26.68,10.8,.057,.048,.29,"steel")
        box(x,-26.68,10.98,.617,.055,.372,"coal",radius=.023)
        box(x,-26.71,10.98,.56,.01,.307,"navy")
    for y in (-28.7,-24.6,-20.5,-16.4):
        box(-88.28,y,20.453,.56,.56,.046,"coal",45,.021)
        box(-88.28,y,20.982,.072,.072,1.044,"coal")
        verts = bmesh.ops.create_cone(bm,cap_ends=True,segments=32,radius1=.49,radius2=.49,
                                      depth=.052,matrix=pose @ Matrix.Translation((-88.28,y,21.53)))["verts"]
        for vertex in verts:
            for f in vertex.link_faces:
                f.material_index = slots["gold"]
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
    # Low drawer banks under the existing paired nightstands, clear of the beds.
    for story in (0,3.12):
        for center in (-9.8,-4.2,4.2,9.8):
            for x in (center-.33,center+.33):
                for j in range(3):
                    z = 3.834+.192*j+story
                    box(x,9.187,z,.483,.024,.169,"oak",radius=.007)
                    box(x,9.157,z+.018,.174,.046,.021,"steel")
    # Historic photograph shows brown-grey brick, warm slate and solid screen infills.
    for key,colors in [
        ("Waldron brick",((.29,.221,.177),(.15,.125,.097),(.48,.425,.356))),
        ("Charcoal shingle",((.164,.161,.129),(.231,.218,.189),(.074,.063,.05)))]:
        node = bpy.data.materials[key].node_tree.nodes.get("Brick Texture")
        for socket,rgb in zip(list(node.inputs)[1:4],colors):
            socket.default_value = (*rgb,1)
    palette["bronze"] = "534c40"
    for y in (-12.9,-7.4):
        box(-9.231,y,1.964,.046,1.59,1.77,"bronze")
        box(-9.228,y,.652,.041,1.59,.816,"walnut")
        for z in (.262,1.067,2.866):
            box(-9.267,y,z,.049,1.61,.073,"coal")
        for j in range(11):
            box(-9.262,y-.73+j*.146,.66,.024,.016,.723,"bronze")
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
    # The historical photograph shows ribbed tambour doors beside a small screen.
    frame(-133.207,-1036.858,-1.174)
    for x in (.97,1.85):
        for row in range(15):
            box(x,.285,1.64+row*.04,.759,.018,.018,"steel",radius=.006)
        box(x,.268,1.687,.24,.025,.034,"coal",radius=.009)
    for x in (-.242,.242):
        box(x,-.22,1.421,.028,.029,.388,"cream")
    for z in (1.244,1.607):
        box(0,-.22,z,.473,.028,.026,"cream")
    for j in range(4):
        box(.245,-.241,1.308+.043*j,.021,.012,.016,"coal")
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
elif rank == "3":
    # Four saddles at the intersections of the rotated belfry frame.
    frame(0, 0, 39.35)
    for x, y, top in [(-.55,-.55,37.89),(.55,.55,38.14),(-.55,.55,38.36),(.55,-.55,38.535)]:
        box(x,y,38.75,.36,.32,.04,"coal",radius=.008)
        box(x,y,38.99,.36,.32,.04,"coal",radius=.008)
        for side in (-1,1):
            box(x+side*.144,y,(38.75+top)/2,.023,.046,38.75-top,"steel")
            for end in (-1,1):
                box(x+side*.144,y+end*.125,38.88,.024,.024,.32,"steel")
                box(x+side*.144,y+end*.125,39.02,.041,.041,.026,"coal",radius=.004)
        box(x,y,top,.344,.13,.042,"coal",radius=.009)
    frame()
    for k in range(17):
        z=7.85+1.59*k
        box(-2.47,-.21,z,.114,.43,.045,"steel",39.35)
        for j in (-1,1):
            box(-2.47-.116*j,-.21+.14*j,z,.12,.026,.084,"coal",39.35)
elif rank == "15":
    # Dudley, level 3. BSA N299 shows paired banded white service pipes,
    # a wire tray and suspended transverse black lighting at the lounge edge.
    palette.update(dudley_led="fff5e0", pipeband="307c59", basket="694a76", graphite="252932")
    for j in range(9):
        x = 188.6 + j*3.12
        for y,r in ((-29.4,.11),(-29.9,.08),(-27.1,.24)):
            for offset,w,mat in ((0,.078,"steel"),(.15,.092,"pipeband")):
                if y == -27.1 and offset:
                    continue
                # Thin annular clamp over the existing run, not a solid plug.
                loops=[]
                for k in range(24):
                    a=math.tau*k/24
                    loops.append([bm.verts.new((x+offset+dx,y+rad*math.cos(a),(11.78 if y==-27.1 else 11.82)+rad*math.sin(a)))
                                  for dx,rad in ((-w/2,r),(w/2,r),(w/2,r+.011),(-w/2,r+.011))])
                for a,b in zip(loops,loops[1:]+loops[:1]):
                    for k in range(4):
                        bm.faces.new([a[k-1],a[k],b[k],b[k-1]]).material_index=finish_slot(mat)
            top = (11.78 if y == -27.1 else 11.82) + r + .011
            box(x,y,(top+12.26)/2,.017,.017,12.26-top,"steel")
        for y in (-30.58,-27.61):
            box(x+.68,y,11.875,.012,.012,.77,"graphite")
        box(x+.68,-29.095,11.435,.088,3.07,.11,"graphite")
        box(x+.68,-29.095,11.374,.058,2.96,.012,"dudley_led")
    for y in (-28.4,-28.26,-28.12,-27.98,-27.84,-27.7):
        box(201.1,y,11.744,26.4,.012,.012,"basket")
    for j in range(133):
        box(187.9+.20*j,-28.05,11.733,.011,.714,.010,"steel")
    strip = mesh.materials[slots['dudley_led']].node_tree.nodes.get('Principled BSDF')
    strip.inputs['Emission Color'].default_value=(1,.92,.8,1)
    strip.inputs['Emission Strength'].default_value=3
elif rank == "13":
    frame()
    # Limestone drip edges and panel reveals at the twin entrance piers.
    for x in (10.5,17.8):
        for z,w in ((9.36,1.99),(12.9,1.96),(13.01,1.84)):
            box(x,-43.992,z,w,.18,.092,"cream",radius=.018)
        for dx in (-.54,.54):
            box(x+dx,-43.79,10.84,.085,.08,2.85,"cream",radius=.015)
    original = collection.all_objects['PMU_Art_glass_and_tracery']
    legacy = bmesh.new()
    legacy.from_mesh(original.data)
    selected = []
    for v in legacy.verts:
        x, y, z = original.matrix_world @ v.co
        if abs(x-14.15)<2.18 and abs(y+20.3)<.105 and 2.22<z<3.53:
            selected.append(v)
    # Remove whole islands only, preserving the tower and the pedestal.
    region = set(selected)
    while selected:
        v = selected.pop()
        for edge in v.link_edges:
            w = edge.other_vert(v)
            if w not in region:
                region.add(w)
                selected.append(w)
    assert all(abs((original.matrix_world @ v.co).y+20.3)<.12 for v in region)
    if region:
        bmesh.ops.delete(legacy, geom=list(region), context='VERTS')
        legacy.to_mesh(original.data)
    legacy.free()
    # Memorial glass, 2021 Purdue News image and CLA frontal view.
    # Subdivide the existing shallow ellipse into five broad lights. Curved
    # lead lines rise in mirrored pairs at the central mullion.
    palette.update(lead="2c2831", iris="435bab", straw="dbbb74", mist="a0bfd6",
                   violet="8b698c", sea="67978c", honey="a97737", ice="d4d9cb")
    tones=["iris","straw","mist","violet","sea","honey","ice"]
    for tone in tones:
        node=mesh.materials[finish_slot(tone)].node_tree.nodes.get("Principled BSDF")
        node.inputs['Roughness'].default_value=.22
        node.inputs['Emission Color'].default_value=node.inputs['Base Color'].default_value
        node.inputs['Emission Strength'].default_value=.32
    def panel(x):
        u=abs(x)
        rise=math.sqrt(max(0,1-((u-.402)/.402)**2)) if u<.402 else 1
        arc=1-rise if u<.402 else 0
        return [2.248,2.413+.039*arc,2.617+.137*arc,
                2.863+.16*arc-.115*min(1,max(0,(u-1.25)/.14)),
                3.035+.18*arc-.121*min(1,max(0,(u-.46)/.14)),
                2.24+1.14*math.sqrt(max(0,1-(x/2.09)**2))]
    for face in (-1,1):
        def band(a,b,c,d,depth,mat):
            pts=[bm.verts.new((14.15+u,-20.3+face*depth,z)) for u,z in (a,b,c,d)]
            bm.faces.new(pts if face<0 else pts[::-1]).material_index=finish_slot(mat)
        for j in range(30):
            start=(j-15)*.137
            for part in range(8):
                a=start+part*.137/8
                b=a+.137/8
                h1,h2=panel(a),panel(b)
                for k in range(5):
                    low1,low2=h1[k],h2[k]
                    top1,top2=min(h1[k+1],h1[-1]),min(h2[k+1],h2[-1])
                    if min(top1-low1,top2-low2)<.001:
                        continue
                    color=tones[(j*3+k*2+(j//4)*k)%len(tones)]
                    band((a,low1),(b,low2),(b,top2),(a,top1),.058,color)
                    band((a,low1),(b,low2),(b,low2+.012),(a,low1+.012),.060,"lead")
            if j:
                w=.045 if j%6==0 else .012
                top=panel(start)[-1]
                box(14.15+start,-20.3+face*.067,(top+2.248)/2,w,.012,top-2.248,"lead")
    for x in (-19.75,-12.75,-6.25,.25):
        box(x,-18.6,7.69,1.08,.86,.23,"walnut",radius=.035)
        box(x,-18.6,7.55,.97,.76,.09,"paper")
        for j in (-1,0,1):
            box(x+.24*j,-18.6,7.498,.014,.78,.018,"steel")
        for sign in (-1,1):
            y=-18.6+sign*2.44
            box(x,y,5.42,5.66,.24,3.06,"oak",radius=.026)
            for z in (4.05,4.81,6.53,6.91):
                box(x,y-.13*sign,z,5.72,.14,.105,"walnut",radius=.018)
            for j in range(-2,3):
                a=x+j*1.08
                box(a,y-.13*sign,5.67,1.01,.04,1.54,"navy")
                for n in range(3):
                    box(a+.27*(n-1),y-.16*sign,5.74,.19,.025,.27,("paper","gold","cream")[(n+j)%3])
                box(a,y-.16*sign,6.22,.57,.025,.055,"gold")
elif rank == "18":
    frame()
    # Jointed oak slats and recessed end supports on the atrium benches.
    for x,y in ((-44.8,-1.15),(-28.8,-1.15),(-24.8,-1.15),(-42.8,-11.05),(-39.3,-11.05)):
        for j in range(6):
            box(x,y+(j-2.5)*.081,.526,2.38,.074,.032,"oak",radius=.005)
        for j in (-1,1):
            box(x+j*.91,y,.288,.065,.505,.445,"steel",radius=.01)
    # Follow the segmented metal rim just outside the capsule heat shield.
    for j in range(64):
        a=j*math.tau/64
        x,y=-35.5+2.055*math.cos(a),-5.8+2.055*math.sin(a)
        box(x,y,7.745,.032,.198,.08,"steel",math.degrees(a))
        box(x,y,7.747,.049,.025,.025,"coal",math.degrees(a))
    # Downlights below the north-west vestibule canopy.
    for j in range(4):
        x,y=-70.925-.64*j,5.978+.768*j
        box(x,y,3.795,.11,.11,.18,"steel")
        box(x,y,3.69,.15,.15,.04,"cream")
elif rank == "5":
    # The commons photograph shows a lit landscape display in a dark oak grid.
    frame(-7.53,.39,1.12)
    box(1.93,5.206,5.08,2.39,.085,1.34,"walnut",radius=.016)
    box(1.93,5.158,5.08,2.26,.026,1.22,"sky")
    for j in range(42):
        h=.32+.09*math.sin(j*.21)+.08*math.cos(j*.31)
        box(.83+j*.0535,5.134,4.48+h/2,.054,.025,h,"moss")
    for j in range(7):
        box(1.4+.18*j,5.107,4.89,.18,.03,.21,"rust")
        box(1.4+.18*j,5.088,4.91,.07,.018,.115,"cream")
    box(1.94,5.097,5.03,1.3,.032,.075,"coal")
    box(1.94,5.097,5.21,.115,.032,.36,"cream")
    for z in (3.7,6,7.2,8.25,9.3):
        for j in (0,1,2,3):
            box(-.24+j*1.34,5.255,z,.97,.042,.024,"gold")
elif rank == "1":
    frame()
    # Hiler's paired projection surfaces and the vertical acoustic battens.
    for x in (-8.08,-3.55):
        box(x,-41.48,3.08,4.34,.15,2.61,"coal",radius=.032)
        box(x,-41.39,3.08,4.13,.04,2.4,"paper")
        box(x,-41.35,4.45,4.45,.16,.13,"steel")
        box(x,-41.33,1.81,4.3,.09,.055,"coal")
    for k in range(69):
        box(-11.03+k*.151,-41.6,2.83,.072,.09,3.93,"oak",radius=.008)
elif rank == "6":
    # Waiting group on each side of the portrait hall. Local X runs southeast.
    frame(0,0,-50.70)
    for u,side in ((14.16,1),(24.8,-1)):
        for v in (4.46,7.44):
            for du in (-.29,.29):
                for dv in (-.28,.28):
                    box(-u+du,v+dv,4.12,.055,.055,.26,"walnut")
            box(-u,v,4.34,.79,.76,.22,"cream",radius=.065)
            box(-u+side*.34,v,4.58,.15,.8,.74,"cream",radius=.07)
            for dv in (-.39,.39):
                box(-u,v+dv,4.44,.76,.105,.37,"oak",radius=.035)
                box(-u,v+dv,4.65,.77,.12,.09,"cream",radius=.03)
        box(-u,5.95,4.27,.42,.52,.55,"walnut")
        box(-u,5.95,4.57,.55,.68,.055,"oak",radius=.018)
        for j in range(3):
            box(-u,5.95,4.606+j*.014,.22,.31,.012,"paper",j*7)
    # Room 200, measured on the saved service fittings. Replace the four
    # white proxy bars with a mesh inscription, using Blender's built-in font.
    service = collection.all_objects["HOVD2_Service_Fittings"]
    room = Matrix(((-.6334,.7738,0,0),(.7738,.6334,0,0),(0,0,1,0),(0,0,0,1)))
    local = room.inverted() @ service.matrix_world
    sign = bmesh.new()
    sign.from_mesh(service.data)
    bars = [v for v in sign.verts if 7.07 < (local@v.co).x < 7.34
            and 1.521 < (local@v.co).y < 1.526 and 9.57 < (local@v.co).z < 9.60]
    assert len(bars) in (0, 80), len(bars)
    if bars:
        bmesh.ops.delete(sign, geom=bars, context='VERTS')
        sign.to_mesh(service.data)
    sign.free()
    font = bpy.data.curves.new('HOVD inscription', 'FONT')
    font.body = 'Office of the President'
    font.align_x = 'CENTER'
    font.align_y = 'CENTER'
    font.extrude = .015
    lettering = bpy.data.objects.new('Temporary inscription', font)
    collection.objects.link(lettering)
    bpy.context.view_layer.update()
    letters = lettering.to_mesh()
    scale = .289 / lettering.dimensions.x
    slot = finish_slot("paper")
    points = [bm.verts.new(room @ Vector((7.2-v.co.x*scale, 1.5245-v.co.z*scale,
                                          9.584+v.co.y*scale))) for v in letters.vertices]
    for poly in letters.polygons:
        bm.faces.new([points[i] for i in poly.vertices]).material_index = slot
    lettering.to_mesh_clear()
    bpy.data.objects.remove(lettering, do_unlink=True)
    bpy.data.curves.remove(font)
    # Cream floral upholstery visible from the glazed entrance. Small
    # stitched loops use an object-space weave across the two waiting chairs.
    cloth = bpy.data.materials['HOVD2_Upholstery_Cream']
    nt = cloth.node_tree
    if not nt.nodes.get('HOVD embroidered loops'):
        coord = nt.nodes.new('ShaderNodeTexCoord')
        pattern = nt.nodes.new('ShaderNodeTexVoronoi')
        pattern.inputs['Scale'].default_value = 14
        pattern.inputs['Randomness'].default_value = .14
        nt.links.new(coord.outputs['Object'], pattern.inputs['Vector'])
        yarn = nt.nodes.new('ShaderNodeValToRGB')
        yarn.name = 'HOVD embroidered loops'
        c = yarn.color_ramp
        c.elements[0].position = .29
        c.elements[0].color = (.43,.34,.25,1)
        c.elements[1].position = .38
        c.elements[1].color = (.43,.34,.25,1)
        c.elements.new(.335).color = (.78,.68,.51,1)
        nt.links.new(pattern.outputs['Distance'], yarn.inputs['Fac'])
        shader = next(node for node in nt.nodes if node.type == 'BSDF_PRINCIPLED')
        nt.links.new(yarn.outputs['Color'], shader.inputs['Base Color'])
elif rank == "16":
    # West lobby poster vitrines and the vertical ribs surrounding Loeb's doors.
    frame()
    for y in (19.94,22.5,25.06):
        box(-68.08,y,2.64,.15,1.27,1.96,"coal",radius=.022)
        box(-68.17,y,2.64,.04,1.13,1.82,"gold")
        box(-68.20,y,2.64,.024,1.065,1.75,"rust" if y==22.5 else "navy")
        for j in range(9):
            box(-68.23,y+.095*(j-4),2.55,.018,.079,.48+.31*math.cos(j*.84),"coal")
        for z,w in ((3.34,.82),(3.23,.64),(1.99,.46),(1.91,.72)):
            box(-68.23,y,z,.02,w,.044,"paper")
    for y in (16.2,28.4):
        for j in range(7):
            box(-74.16,y+.14*(j-3),4.58,.21,.065,2.34,"cream")
        box(-74.19,y,3.44,.24,1.08,.115,"steel")
elif rank == "135":
    frame(-740,113,-1.5274)
    # Long track edges with a gold fascia and infill below the handrail.
    for y in (13.0,36.2):
        box(1.75,y,8.20,63.95,.075,.34,"gold")
        for z in (8.5,9.42):
            box(1.75,y,z,64,.052,.05,"steel")
        for j in range(49):
            x=-30.15+j*1.33
            box(x,y,8.92,.045,.045,1.04,"steel")
            if j<48:
                for k in range(1,9):
                    box(x+k*1.33/9,y,8.94,.012,.012,.88,"steel")
    for y in (10.08,12.20,37.01,39.13):
        box(1.75,y,8.42,63.2,.045,.012,"paper")
    for x in (-26,-10,6,22):
        for j in (-1,1):
            box(x,10.98+j*.14,8.42,.52,.065,.012,"paper",j*32)
elif rank == "45":
    frame()
    # Jointed bronze soffit and recessed lighting along the north canopy.
    for j in range(13):
        box(-5.5+1.4*j,19.65,3.487,.029,4.23,.044,"walnut")
    for x in (-4.8,-2,.8,3.6,6.4,9.2):
        box(x,20.72,3.47,.44,.44,.07,"coal")
        box(x,20.72,3.426,.37,.37,.025,"paper")
    # Parrish study stations and stock lab cable troughs.
    for x in (-22.2,-16):
        for y in (8.2,12.6):
            box(x,y,5.396,4.08,.115,.057,"coal",radius=.012)
            for j in (-1,0,1):
                u=x+1.4*j
                box(u,y,5.44,.29,.12,.06,"steel",radius=.013)
                for k in (-1,1):
                    box(u+k*.072,y,5.473,.047,.051,.009,"coal")
                box(u+.42,y-.32,5.378,.29,.34,.024,"navy",radius=.005)
                box(u+.42,y-.32,5.393,.265,.306,.01,"paper")
    for x in (10.5,14.5,18.5):
        box(x,-1.6,5.393,.43,.31,.04,"walnut",radius=.01)
        box(x,-1.6,5.418,.39,.28,.012,"paper")
        box(x,-1.6,5.54,.34,.021,.25,"coal",radius=.008)
        box(x,-1.615,5.54,.313,.01,.22,"navy")
    # Curved upholstered study screens around the library group tables.
    palette.update(claret="953442")
    for x in (10.5,14.5,18.5):
        for j in range(23):
            a=math.radians(-28+6.5*j)
            box(x+1.54*math.cos(a),-1.60+1.54*math.sin(a),5.24,
                .105,.181,1.28,"claret",math.degrees(a),.014)
elif rank == "26":
    # Keep the archived off-site reference available as an unlinked datablock.
    old = bpy.data.collections.get("LWSN_Previous_Interior_Reference")
    if old:
        old.use_fake_user = True
        for parent in [bpy.context.scene.collection, *bpy.data.collections]:
            if old.name in parent.children:
                parent.children.unlink(old)
    frame()
    cove = bpy.data.objects["LWSN_R04_blue"].data.materials[0]
    shader = cove.node_tree.nodes.get("Principled BSDF") if cove.use_nodes else None
    if shader:
        shader.inputs['Emission Color'].default_value = (.015,.32,1,1)
        shader.inputs['Emission Strength'].default_value = 4
    for j in range(48):
        a=j*math.tau/48
        x,y=3.2+2.22*math.cos(a),-32+2.22*math.sin(a)
        box(x,y,4.265,.09,.292,.052,"steel",math.degrees(a))
        if j%4==0:
            box(x,y,4.229,.08,.118,.026,"paper",math.degrees(a))
    # Suspended line of pendants along the two-storey commons.
    for y in (-16,-13,-10,-7,-4):
        box(8.45,y,8.45,.025,.025,2.24,"steel")
        box(8.45,y,7.32,.38,.38,.12,"steel",radius=.045)
        box(8.45,y,7.21,.34,.34,.12,"paper",radius=.054)
elif rank == "11":
    frame()
    # Vision 21. Four satin sections and a dark planted core (R10).
    palette.update(sapele="44312c", leaf="103321", bud="354827", shade="0d2019",
                   soil="2e2420")
    x,y=33.357,8.519
    finish=finish_slot("sapele")
    shader=mesh.materials[finish].node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value=.295

    def polar(r,a,z):
        return bm.verts.new((x+r*math.cos(a),y+r*math.sin(a),z))

    for q in range(4):
        strip=[]
        for k in range(33):
            a=q*math.pi/2+.002+k*(math.pi/2-.004)/32
            strip.append([polar(r,a,z) for r,z in (
                (.749,25.66),(1.799,25.66),(1.799,25.683),
                (1.795,25.687),(.752,25.687),(.749,25.684))])
        for l,r in zip(strip,strip[1:]):
            for k in range(6):
                bm.faces.new([l[k-1],r[k-1],r[k],l[k]]).material_index=finish
        bm.faces.new(strip[0]).material_index=finish
        bm.faces.new(strip[-1][::-1]).material_index=finish
    disk=bmesh.ops.create_cone(bm,segments=64,cap_ends=True,radius1=.675,radius2=.675,
                               depth=.006,matrix=Matrix.Translation((x,y,25.679)))
    soil=finish_slot("soil")
    for vert in disk['verts']:
        for face in vert.link_faces:
            face.material_index=soil
    for i in range(115):
        theta=i*2.39996
        rad=.598*math.sqrt(i/115)
        base=Vector((x+rad*math.cos(theta),y+rad*math.sin(theta),25.682))
        for k in range(5):
            a=theta+k*math.tau/5
            along=Vector((math.cos(a),math.sin(a),0))
            across=Vector((-math.sin(a),math.cos(a),0))
            height=(.065+.12*(1-rad)+.03*math.sin(7*i+k))*(1-.11*k)
            mid=base+along*(.024+.009*k)+Vector((0,0,height))
            tip=mid+along*.063-Vector((0,0,.012*k))
            pts=[bm.verts.new(v) for v in (base,mid-.021*across,mid+Vector((0,0,.008)),mid+.021*across,tip)]
            mat=finish_slot(("leaf","shade","bud","leaf")[(i+k)%4])
            for tri in ((0,1,2),(0,2,3),(1,4,2),(2,4,3)):
                bm.faces.new([pts[j] for j in tri]).material_index=mat
    # Projection housings, metal pull bars and a continuous chalk tray.
    for y in (-22.58,-12.48):
        box(-6.49,y,8.76,.19,3.55,.14,"coal",radius=.024)
        box(-6.59 if y < -20 else -6.54,y,6.12,.09,3.36,.05,"steel",.29)
    box(-6.44,-17.53,5.56,.24,5.98,.04,"steel")
elif rank == "97":
    frame(-362.1071,501.3711,-1.399474)
    # Derive the folds and piping from the actual coverlets on all three floors.
    suites = collection.all_objects["CQS_Int_Suites_Furniture"]
    local = pose.inverted() @ suites.matrix_world
    for face in suites.data.polygons:
        material = suites.data.materials[face.material_index]
        if material.name != "CQS_Fabric_Navy" or face.normal.z < .99:
            continue
        pts = [local @ suites.data.vertices[k].co for k in face.vertices]
        w,d = [max(p[k] for p in pts)-min(p[k] for p in pts) for k in range(2)]
        if abs(max(w,d)-1.39) > .04 or abs(min(w,d)-1.03) > .04:
            continue
        x,y,z = local @ face.center
        for side in (-1,1):
            if w>d:
                box(x,y+side*.50,z+.006,1.38,.021,.012,"cream")
                box(x+side*.57,y,z+.008,.047,.99,.016,"gold")
            else:
                box(x+side*.50,y,z+.006,.021,1.38,.012,"cream")
                box(x,y+side*.57,z+.008,.99,.047,.016,"gold")
    # Heritage lounge panel returns, hearth trim and upholstery.
    for y in (15.08,15.70,16.32):
        box(-23.27,y,1.305,.205,.586,.46,"navy",radius=.062,tilt=-9)
        box(-23.38,y,1.30,.028,.036,.036,"gold",radius=.009)
    for y in (14.94,16.48):
        box(-28.55,y,1.38,.21,.135,1.43,"cream",radius=.023)
    box(-28.54,15.71,2.105,.32,1.83,.122,"walnut",radius=.022)
    for y in (11.6,19.82):
        for j in range(6):
            box(-28.92,y+.43*(j-2.5),1.245,.07,.033,1.12,"walnut")
        box(-28.92,y,1.82,.09,2.29,.06,"oak")
elif rank == "32":
    frame(235.802,-284.826)
    # Tailored headboard panels and runner on each of the three bay beds.
    for z in (.64,4.24,7.44):
        for j in range(7):
            x=27.705+(j-3)*.246
            box(x,46.992,z+.31,.235,.091,.65,"walnut",radius=.034)
        for y in (45.455,45.79):
            box(27.705,y,z+.077,1.738,.021,.014,"gold")
        for x in (27.38,28.03):
            box(x,46.403,z+.177,.48,.181,.319,"cream",radius=.072)
            box(x,46.307,z+.17,.062,.016,.282,"gold")
    # Lounge back cushions with piped seams and button tufts.
    for k in range(5):
        x=25.57+.695*k
        box(x+.208,25.58,.714,.673,.227,.477,"oak",radius=.058)
        for dx in (-.144,.144):
            box(x+.208+dx,25.46,.71,.029,.023,.029,"walnut",radius=.01)
        box(x+.208,25.456,.878,.578,.018,.015,"gold")
    for y in (43.93,44.58,45.23):
        box(29.76,y,.732,.165,.62,.464,"oak",radius=.046)
        for j in (-1,1):
            box(29.665,y+j*.155,.73,.022,.033,.033,"walnut",radius=.01)
    for y in (20.1,22.4):
        box(27.035,y,.705,.58,.19,.46,"cream",radius=.08)
        for dx in (-.18,.18):
            box(27.035+dx,y,.712,.052,.201,.41,"gold",radius=.009)
elif rank == "10":
    frame()
    # Aluminum return, panel seams and drip along the north entry box.
    for x in (-2.31, 8.37):
        for j in range(1,10):
            box(x,35.737,j*.89,.24,.018,.018,"steel")
        box(x,35.74,4.45,.039,.034,8.87,"steel")
    for j in range(1,12):
        box(-2.31+j*.89,35.739,8.63,.017,.023,.52,"steel")
    box(3.03,35.752,8.38,10.67,.095,.042,"steel")
    for x in (3.18,4.05,4.92,5.79,6.66):
        box(x,35.42,3.46,.155,.155,.05,"paper",radius=.012)
    # Painted stair returns terminate against the existing landing edges.
    for j in range(4):
        box(20.012,29.07,2.02+4.05*j,.032,5.91,3.94,"gold")
        box(19.985,29.07,.135+4.05*j,.038,5.91,.154,"steel")
        box(18.33,32.262,2.0+4.05*j,3.32,.033,3.94,"gold")
    # Instrument racks on the six north-south pairs of epoxy worktops.
    for x,y in ((-1.386,3.556),(-1.386,7.23),(3.997,3.556),(3.997,7.23),
                (9.38,3.556),(8.48,7.23)):
        for sign in (-1,1):
            v=y+sign*.393
            for off in (-1.08,1.08):
                u=x+off
                box(u,v,17.255,.472,.35,.31,"steel",radius=.018)
                box(u,v+sign*.179,17.268,.421,.016,.236,"coal")
                box(u-.054,v+sign*.19,17.27,.267,.009,.158,"teal")
                for a in range(3):
                    box(u+.111+a*.035,v+sign*.194,17.258,.021,.015,.095,"cream")
                box(u,y+sign*.59,17.114,.31,.105,.027,"coal",radius=.006)
        for off in (-1.58,0,1.58):
            box(x+off,y,17.49,.035,.038,.78,"steel")
        box(x,y,17.857,3.36,.09,.07,"steel")
elif rank == "4":
    # Wetherill, east study bar. Restrict the new reeded finish to the
    # 5.8 m screen, leaving the cafe and lobby panels on their old shader.
    frame(0, 0, .38)
    glazing = collection.all_objects['WTHR2_Interior_Glass'].data
    key = 'Leighty | horizontal satin glass'
    mat = bpy.data.materials.get(key)
    if not mat:
        mat = bpy.data.materials['WTHR2 | glass_reeded'].copy()
        mat.name = key
        nt = mat.node_tree
        bs = next(node for node in nt.nodes if node.type == 'BSDF_PRINCIPLED')
        mix = next(node for node in nt.nodes if node.type == 'MIX_SHADER')
        mix.inputs[0].default_value = .44
        coord = nt.nodes.new('ShaderNodeTexCoord')
        wave = nt.nodes.new('ShaderNodeTexWave')
        wave.bands_direction = 'Z'
        wave.inputs['Scale'].default_value = 16.0
        nt.links.new(coord.outputs['Object'], wave.inputs['Vector'])
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color = (.14, .15, .17, 1)
        ramp.color_ramp.elements[1].color = (.23, .24, .26, 1)
        nt.links.new(wave.outputs['Fac'], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'], bs.inputs['Base Color'])
        bump = nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = .16
        bump.inputs['Distance'].default_value = .001
        nt.links.new(wave.outputs['Fac'], bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
        glazing.materials.append(mat)
    idx = glazing.materials.find(key)
    inv = pose.inverted()
    panel = []
    for poly in glazing.polygons:
        x, y, z = inv @ poly.center
        if abs(x-4.95)<.009 and -29.901<y<-24.099 and 3.579<z<4.051:
            panel.append(poly)
    assert len(panel) == 6, len(panel)
    for poly in panel:
        poly.material_index = idx
    # Duplex receptacles on the seven existing riser plates.
    for k in range(7):
        y = -29.3 + .8*k
        for dy in (-.022, .022):
            box(5.262, y+dy, 3.465, .004, .039, .047, 'cream')
            for shift in (-.006, .006):
                box(5.2645, y+dy+shift, 3.471, .001, .0028, .009, 'coal')
            box(5.2645, y+dy, 3.456, .001, .005, .005, 'coal')
    # Slim open laptops, loose papers and a folded paper journal as seen
    # on the study ledge. Keep two seats clear for the counter comparison.
    for y in (-28.5, -26.9, -24.5):
        box(5.665, y, 3.388, .226, .329, .016, 'steel')
        box(5.63, y, 3.397, .119, .289, .002, 'coal')
        for row in range(5):
            for col in range(13):
                box(5.59+row*.021, y+(col-6)*.021, 3.399, .017, .018, .002, 'navy')
        box(5.728, y, 3.397, .065, .115, .002, 'sky')
        box(5.53, y, 3.505, .011, .328, .224, 'coal', tilt=-12)
        box(5.536, y, 3.506, .002, .307, .202, 'sky', tilt=-12)
    for y in (-29.3, -25.3):
        journal(5.644, y, 3.38, 'navy', 9)
        box(5.19, y+.19, 3.584, .183, .26, .008, 'paper', -7)
elif rank == "2":
    # Gatewood display cases. The original glass shelf tops are the support
    # planes. Keep the contents inside the corner posts and off the glass doors.
    palette.update(carbon="20242a", cherry="bd3020", lemon="ffcc32",
                   enamel="1d735b", azure="2768ac", copper="b66530")

    def wheel(x, y, z, r, depth, color, axis="Y"):
        transform = pose @ Matrix.Translation((x, y, z))
        if axis != "Z":
            transform @= Matrix.Rotation(math.pi / 2, 4, axis)
        verts = bmesh.ops.create_cone(bm, cap_ends=True, segments=24,
            radius1=r, radius2=r, depth=depth, matrix=transform)["verts"]
        slot = finish_slot(color)
        for vert in verts:
            for face in vert.link_faces:
                face.material_index = slot

    def exhibit(kind, y, z, paint):
        def block(x, dy, dz, w, d, h, mat):
            box(x, y+dy, z+dz, w, d, h, mat)
        if kind in (0, 1):  # delivery truck and open construction tractor
            for dy in (-.085, .085):
                for x in (-.078, .078):
                    wheel(x, y+dy, z+.041, .041, .032, "carbon")
                    wheel(x*1.24, y+dy, z+.041, .021, .006, "steel")
            block(0, 0, .073, .124, .256, .032, paint)
            block(0, .067, .12, .12, .093, .062, paint)
            block(0, .067, .174, .113, .088, .046, "navy")
            block(0, .067, .204, .133, .105, .014, paint)
            block(0, -.055, .111, .12, .137, .044, "walnut" if kind else paint)
            if kind:
                wheel(0, y-.08, z+.174, .012, .082, "carbon", "Z")
            else:
                block(0, -.055, .166, .128, .145, .066, "cream")
        elif kind == 2:  # mantel clock with brass bezel
            block(0, 0, .021, .14, .252, .042, "walnut")
            block(0, 0, .135, .119, .207, .186, paint)
            for x, radius, mat in [(-.065, .09, "gold"), (-.074, .079, "paper")]:
                wheel(x, y, z+.134, radius, .01, mat)
            for i in range(12):
                a = math.tau*i/12
                block(-.081, .066*math.sin(a), .134+.066*math.cos(a), .004, .006, .009, "coal")
            block(-.081, .021, .134, .004, .048, .006, "coal")
            block(-.081, 0, .159, .004, .006, .055, "coal")
        elif kind == 3:  # steam plant, flywheel and connecting shaft
            block(0, 0, .014, .205, .254, .028, "walnut")
            wheel(.026, y+.064, z+.118, .049, .18, paint, "Z")
            wheel(.026, y+.064, z+.217, .052, .018, "copper", "Z")
            block(.002, -.047, .078, .041, .045, .10, "steel")
            wheel(-.053, y-.047, z+.13, .012, .147, "steel")
            wheel(-.106, y-.047, z+.13, .077, .023, "gold")
            for i in range(6):
                a = i*math.tau/6
                wheel(-.119, y-.047+.049*math.sin(a), z+.13+.049*math.cos(a), .017, .003, "carbon")
        elif kind == 4:  # radio with tuning dials and grille
            block(0, 0, .091, .137, .242, .182, paint)
            block(-.072, 0, .14, .008, .201, .039, "cream")
            for i in range(7):
                block(-.072, -.09+i*.018, .068, .008, .009, .073, "carbon")
            for dy in (.053, .09):
                wheel(-.08, y+dy, z+.073, .017, .023, "gold")
        else:  # stacking rings
            wheel(0, y, z+.012, .108, .024, "walnut", "Z")
            for i, mat in enumerate(("azure","enamel","lemon","cherry",paint)):
                wheel(0, y, z+.042+.036*i, .096-.014*i, .036, mat, "Z")

    for bay, (cx, cy) in enumerate(((-13.707,-.363),(-11.013,-3.65),(-8.47,-6.751))):
        frame(cx, cy, 39.35)
        for level, z in enumerate((.55, .894, 1.304, 1.714, 2.124)):
            for j, y in enumerate((-.302, 0, .302)):
                kind = (bay*3 + level*5 + j*2) % 6
                paint = ("lemon","azure","cherry","enamel","copper")[(bay+level+2*j)%5]
                exhibit(kind, y, z, paint)
    frame(-49.394,-3.26,39.35)
    for x in (-1.41,1.41):
        for z in (1.15,1.47,4.92):
            box(x,0,z,.16,.64,.08,"cream",radius=.009)
    for j in range(11):
        box(-1.25+j*.25,0,4.945,.034,.68,.025,"steel")
elif rank == "7":
    frame(0,0,-50.8)
    for x in (-22,-14,-6,2):
        for y in (-18,-14.5,-10.8):
            for j in (-1,1):
                u=y+j*.396
                box(x,u,4.452,3.13,.18,.065,"coal")
                for k in range(9):
                    box(x+.34*(k-4),u,4.494,.13,.11,.023,"cream")
                    for s in (-1,1):
                        box(x+.34*(k-4),u+s*.022,4.507,.042,.012,.006,"coal")
                for k in (-1,1):
                    v=x+k*.82
                    box(v,y+j*.55,4.44,.56,.24,.04,"teal",radius=.006)
                    for q in range(4):
                        box(v-.18+q*.12,y+j*.55,4.481,.073,.156,.05,"coal")
                        for r in (-1,1):
                            box(v-.18+q*.12,y+j*.55+r*.093,4.47,.076,.028,.036,"steel")
elif rank == "20":
    frame()
    # Use each furniture object's top surface as the station datum.
    for o in collection.all_objects:
        if not o.name.startswith("KNOY2_LabBench_L3_"):
            continue
        for f in o.data.polygons:
            if "EpoxyTop" not in o.data.materials[f.material_index].name or f.normal.z < .99 or f.area<1:
                continue
            x,y,z=o.matrix_world@f.center
            for side in (-1,1):
                u=x+.729*side
                box(u,y+.13,z+.022,.39,.247,.042,"coal",radius=.012)
                box(u,y+.17,z+.21,.056,.05,.4,"steel")
                box(u,y+.14,z+.41,.681,.078,.407,"coal",radius=.019)
                box(u,y+.095,z+.41,.635,.015,.362,"navy")
                for k in range(9):
                    box(u-.251+k*.061,y+.083,z+.41+.077*math.sin(k*.8),.063,.007,.016,"teal",tilt=-34*math.cos(k*.8))
                box(u,y-.198,z+.019,.466,.167,.035,"coal",radius=.009)
                for k in range(4):
                    box(u,y-.256+.039*k,z+.041,.409,.024,.011,"steel")
                box(u+.35,y-.2,z+.034,.085,.127,.064,"coal",radius=.03)
    for j in range(15):
        box(8.59,-12.03+.35*j,3.31,2.79,.038,.064,"steel")
    for y in (-11.55,-9.83,-8.11):
        box(8.57,y,3.265,.33,.33,.056,"coal")
        box(8.57,y,3.223,.27,.27,.03,"paper")
elif rank == "28":
    frame(.025,-.60,.38)
    for x in (-13.10,13.10):
        for k in range(9):
            box(x,-6.72+k*1.68,4.78,.115,.026,.055,"steel")
    for y in (-6.94,6.94):
        for k in range(15):
            box(-12.72+k*1.81,y,4.783,.026,.183,.05,"steel")
        box(0,y,4.739,26.18,.118,.052,"coal")
    frame(0,0,.38)
    # Match the underground workstation grid and repeated suspended strips.
    for y in (-7.47,-12.39,-17.31):
        for x in (-13.77,-8.61,-3.45,2.55,8.79):
            for dx in (-.647,.647):
                for side in (-1,1):
                    u=x+dx
                    v=y+side*.439
                    box(u,v,-4.549,.386,.136,.041,"coal",radius=.008)
                    for k in range(4):
                        box(u,v+(k-1.5)*.031,-4.523,.351,.018,.011,"steel")
                    box(u+.31*side,v,-4.539,.074,.114,.058,"coal",radius=.026)
            box(x,y,-4.532,2.53,.054,.072,"steel")
    for x in (-16,-10.7,-5.4,-.1,5.2,10.5,15.8):
        box(x,-11.3,-2.437,.245,16.1,.09,"steel")
        for j in range(10):
            box(x,-18.54+j*1.61,-2.493,.207,1.55,.035,"paper")
        for y in (-17.55,-12.75,-7.95,-3.15):
            box(x,y,-2.312,.047,.05,.18,"coal")
elif rank == "25":
    frame()
    # Stone collars at the eight individually surveyed column centers.
    for x,y in ((-29.572,-12.833),(-26.32,-14.281),(-19.423,-16.453),
                (-12.276,-17.552),(-5.044,-17.552),(2.103,-16.453),
                (9,-14.281),(12.252,-12.833)):
        for j in range(32):
            a=math.tau*j/32
            for z in (1.146,8.233):
                box(x+.628*math.cos(a),y+.628*math.sin(a),z,.045,.125,.069,
                    "cream",math.degrees(a))
    for x in (-12.26,-5.06):
        box(x,13.68,6.52,5.45,.221,.165,"coal",radius=.021)
        box(x,13.718,3.562,5.25,.092,.05,"steel")
    for x in (-18.8,-17.25,-.07,1.48):
        for j in range(10):
            box(x+.074*j,13.76,4.37,.037,.095,5.55,"oak")
    for j in range(8):
        x=-15.66+2*j
        box(x,13.777,1.092,1.98,.19,.055,"steel")
        box(x,13.70,1.158,.232,.091,.071,"coal",radius=.012)
    for x in (-14.1,-10.5,-6.9,-3.3):
        box(x,13.71,7.19,.134,.47,.123,"steel")
        box(x,13.45,7.07,.334,.263,.249,"coal",radius=.025)
        box(x,13.45,6.939,.263,.211,.026,"paper")
    # Trace tonal marks radiating from the drain locations in the aerial.
    # Thin surface overlays only. There is no evidence for raised pipes.
    palette.update(runoff="b9b5ad",wash="cecac3")
    for x,y in ((-26.2,-9),(-26.2,4.5),(-15.5,-11.5),(-1.8,-11.5),
                (-15.5,13.5),(-1.8,13.5),(8.4,-9),(8.4,4.5)):
        central = -20 < x < 3
        for sx in (-1,1):
            for sy in (-1,1):
                if y>10 and sy>0:
                    continue
                dx = sx*(5 if central and y<0 and sy>0 else 2.1)
                dy = sy*(2.8 if central else 1.95)
                length = math.hypot(dx,dy)
                angle = math.degrees(math.atan2(dy,dx))
                for start,end,width,color in ((.38,.64,.27,"runoff"),(.64,length,.19,"wash")):
                    t=(start+end)/(2*length)
                    box(x+t*dx,y+t*dy,10.181,end-start,width,.002,color,angle)
elif rank == "19":
    # Preserve the interactive artwork object and its local coordinates.
    art = collection.all_objects['STON_122_Connex_profiles']
    assert art.get('campus_action') == 'inspect'
    # Tone-on-tone ornamental marks, estimated from the Purdue HHS Hub photo.
    for idx in (1,2,4,6,7):
        mat = art.data.materials[idx]
        nt = mat.node_tree
        if nt.nodes.get('Connex motif'):
            continue
        shader = next(node for node in nt.nodes if node.type=='BSDF_PRINCIPLED')
        tex = nt.nodes.new('ShaderNodeTexCoord')
        split = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(tex.outputs['Object'],split.inputs[0])

        def op(kind, a, b=0):
            node=nt.nodes.new('ShaderNodeMath')
            node.operation=kind
            for k,s in enumerate((a,b)):
                if isinstance(s,(float,int)):
                    node.inputs[k].default_value=s
                else:
                    nt.links.new(s,node.inputs[k])
            return node.outputs[0]

        if idx==2:
            u=op('ADD',split.outputs['Y'],2.45)
            v=op('SUBTRACT',split.outputs['Z'],1.65)
        else:
            pitch={1: .66,4: .63,6: .204,7: .37}[idx]
            u,v=[op('SUBTRACT',op('FRACT',op('DIVIDE',coord,pitch)),.5)
                 for coord in (split.outputs['Y'],split.outputs['Z'])]
        angle=op('ARCTAN2',v,u)
        radius=op('SQRT',op('ADD',op('MULTIPLY',u,u),op('MULTIPLY',v,v)))
        petal=op('COSINE',op('MULTIPLY',angle,{1:10,2:24,4:6,6:3,7:4}[idx]))
        ring=op('SUBTRACT',radius,op('MULTIPLY',petal,.079))
        mask=op('GREATER_THAN',petal,.98) if idx==2 else op('LESS_THAN',
            op('ABSOLUTE',op('SUBTRACT',ring,.31)),.036)
        ink=nt.nodes.new('ShaderNodeMixRGB')
        ink.name='Connex motif'
        ink.inputs[1].default_value=mat.diffuse_color
        ink.inputs[2].default_value=(*(v*.64 for v in mat.diffuse_color[:3]),1)
        nt.links.new(mask,ink.inputs[0])
        nt.links.new(ink.outputs[0],shader.inputs['Base Color'])
    # White outlines between successive profile layers, including the
    # smaller figures whose existing margin was lost to overlap.
    for v in art.data.vertices:
        layer=round(-v.co.x/.0015)
        if layer%3==0 and not art.get('margin_adjusted'):
            mid=(-2.59,-1.82,-1.17,-.61,.09,.8,1.43,2.1,2.75)[layer//3]
            v.co.y=(v.co.y+mid)*1.026-mid
    art['margin_adjusted']=True
elif rank == "17":
    # The punched wall already includes the sill. Remove only the duplicate
    # shallow box occupying its front 215 mm, which renders black in Cycles.
    hall = collection.all_objects["Armory_Exterior_DrillHall"]
    sill = bmesh.new()
    sill.from_mesh(hall.data)
    for island_start in list(sill.verts):
        if not island_start.is_valid:
            continue
        p = hall.matrix_world @ island_start.co
        if abs(p.x+35.100137)>.001 or abs(p.z-.136)>.001 or abs(p.y-7.239)>1.26:
            continue
        island = {island_start}
        pending = [island_start]
        while pending:
            for edge in pending.pop().link_edges:
                for v in edge.verts:
                    if v not in island:
                        island.add(v)
                        pending.append(v)
        assert len(island)==8
        bmesh.ops.delete(sill, geom=list(island), context='VERTS')
    sill.to_mesh(hall.data)
    sill.free()
    # University Street. Two anniversary numerals visible in the dated west
    # view. Leave the illegible photo montage and small text unclaimed.
    start = -29.661137
    for i in (2,3):
        y = start + (i+.5)*8.2 + 1.28
        for rad,depth,color in ((.402,.008,"gold"),(.365,.014,"navy")):
            verts=bmesh.ops.create_cone(bm,cap_ends=True,segments=64,radius1=rad,radius2=rad,
                depth=.006,matrix=Matrix.Translation((-35.282137-depth,y,4.0)) @
                Matrix.Rotation(math.pi/2,4,'Y'))['verts']
            slot=finish_slot(color)
            for v in verts:
                for f in v.link_faces:
                    f.material_index=slot
        font = bpy.data.curves.new('Anniversary numerals','FONT')
        font.body='250'
        font.align_x=font.align_y='CENTER'
        font.size=.304
        font.extrude=.002
        ob=bpy.data.objects.new('Numeral source',font)
        collection.objects.link(ob)
        bpy.context.view_layer.update()
        glyph=ob.to_mesh()
        pts=[bm.verts.new((-35.301-v.co.z,y-v.co.x,3.96+v.co.y)) for v in glyph.vertices]
        for f in glyph.polygons:
            bm.faces.new([pts[k] for k in f.vertices]).material_index=finish_slot("paper")
        ob.to_mesh_clear()
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.curves.remove(font)
        for k in range(5):
            a=math.radians(54+18*k)
            box(-35.301,y+.276*math.cos(a),4+.276*math.sin(a),.004,.027,.027,"gold")
    for i in (1,2,4,5,7,8):
        y=start+i*8.2+.62
        for z in (.32,.895,1.04,2.81,4.81):
            w=.144 if z<.95 else .11
            box(-35.425137-w/2-.005,y,z,.01,w+.026,.04,"coal")
            for side in (-1,1):
                box(-35.425137,y+side*(w/2+.006),z,w,.012,.04,"coal")
    # Headhouse classroom, writing surfaces facing the east wall.
    for row, x in enumerate((-32.835, -30.685, -28.535)):
        for col, y in enumerate((-41.617, -39.217, -36.817)):
            journal(x+.04, y+.46, 1.76, ("navy", "rust", "moss")[(row+col)%3], -83+3*col)
            if row != col:
                box(x, y, 1.765, .29, .42, .01, "cream")
                for side in (-.104, .104):
                    box(x, y+side, 1.775, .282, .201, .012, "paper")
                    for line in range(9):
                        box(x+.09-.016*line, y+side, 1.782, .002, .149, .002, "steel")
            box(x, y-.276, 1.765, .179, .009, .01, "gold", 8)
    journal(-25.011, -38.967, 2.12, "walnut", 90)
    box(-24.085, -39.017, 2.04, .13, 4.6, .04, "oak")
    box(-24.09, -38.76, 2.086, .078, .16, .052, "coal", radius=.009)
    for y in (-39.15, -39.31):
        box(-24.093, y, 2.067, .014, .105, .014, "paper", 5)
elif rank == "130":
    # Mirrored second-floor bunks, leave the ladder end accessible.
    for x, y, sign, cloth in [(-41.746, 3.305, -1, "navy"), (36.016, 3.145, 1, "teal")]:
        for dx in (.05, .73, 1.41):
            box(x+sign*dx, y-.013, 6.301, .044, .046, .448, "oak", radius=.005)
        for z in (6.35, 6.478):
            box(x+sign*.73, y-.042, z, 1.411, .035, .069, "oak", radius=.008)
        box(x+sign*1.664, y+.468, 6.301, .483, .935, .058, cloth, radius=.024)
        for dx in (1.475, 1.516):
            box(x+sign*dx, y+.468, 6.331, .018, .91, .003, "cream")
    journal(-7.57, -10.04, 2.15, "navy", 15)
    journal(-7.58, -10.03, 2.18, "gold", 8)
    journal(-6.34, -10.31, 2.15, "rust", -16)
elif rank == "125":
    # The corner glazing wraps around two unequal spans above Java House.
    for level in range(5):
        z=4.16+3.10*level
        for x,y,length,rotation in [(488.38,-169.76,5.56,0),(488.12,-164.33,5.17,-90)]:
            frame(x,y,rotation)
            for j in range(1,5):
                box(j*length/5,-.054,z+1.33,.046,.114,2.66,"coal")
                box(j*length/5,-.116,z+1.33,.031,.014,2.66,"steel")
            box(length/2,-.055,z+2.14,length,.115,.056,"steel")
            box(length/2,-.071,z+.014,length,.16,.044,"steel")
    frame()
    def cup(x,y,z):
        for dz,r,h,mat in ((.053,.041,.106,"paper"),(.054,.042,.043,"oak"),(.111,.046,.012,"coal")):
            box(x,y,z+dz,2*r,2*r,h,mat,radius=.011)
    for x in (489.6,492.4):
        for y in (-165.4,-167.8):
            cup(x-.178,y+.06,.82)
            box(x+.194,y,.83,.105,.142,.02,"walnut",radius=.006)
            box(x+.194,y,.917,.092,.008,.17,"cream")
            for k in range(4):
                box(x+.194,y-.005,.97-.017*k,.064,.004,.005,"rust")
    for side in (-1,1):
        x=491.5+side*1.08
        box(x,-162.76,1.087,.255,.227,.034,"coal",radius=.015)
        box(x,-162.73,1.18,.035,.061,.18,"steel")
        box(x,-162.73,1.32,.338,.045,.212,"coal",radius=.011)
        box(x,-162.755,1.32,.31,.008,.188,"teal")
    # Outfit the apartment coffee tables, desk surfaces and stone worktops.
    for o in collection.all_objects:
        if o.name != "HV_Int_Apartments_SkyLounge":
            continue
        for f in o.data.polygons:
            if f.normal.z<.99:
                continue
            x,y,z=o.matrix_world@f.center
            mat=o.data.materials[f.material_index].name
            if mat=="HV_Wood_Oak" and .70<f.area<.73:
                journal(x+.19,y,z,"teal",-11)
                cup(x-.27,y+.06,z)
            if mat=="HV_Granite_Dark" and .42<f.area<.49:
                box(x,y,z+.013,.33,.231,.026,"oak",radius=.012)
                for j,col in enumerate(("cream","teal","navy")):
                    box(x+.103*(j-1),y,z+.1,.088,.088,.148,col,radius=.014)
                    box(x+.103*(j-1),y,z+.182,.094,.094,.016,"walnut",radius=.006)
    journal(490.72,-166.85,4.55,"rust",19)
    journal(490.71,-166.85,4.58,"navy",6)
    cup(490.79,-166.18,4.55)
elif rank == "164":
    # Use the existing monitor feet to identify the back of each desk,
    # including mirrored doubles on the four diagonal wings.
    from mathutils.kdtree import KDTree
    for o in collection.all_objects:
        if not o.name.startswith("MRDH_Furnishings_F"):
            continue
        desks, feet = [], []
        for f in o.data.polygons:
            if f.normal.z < .99:
                continue
            mat=o.data.materials[f.material_index].name
            if mat=="MRDH_Oak" and abs(f.area-.6048)<.001:
                desks.append(o.matrix_world@f.center)
            if mat=="MRDH_DarkBronze" and abs(f.area-.0216)<.0002:
                feet.append(o.matrix_world@f.center)
        if not feet:
            continue
        tree=KDTree(len(feet))
        for j,p in enumerate(feet):
            tree.insert(p,j)
        tree.balance()
        for j,p in enumerate(desks):
            foot,_,distance=tree.find(p)
            if not .097<distance<.106:
                continue
            z=p.z
            frame(p.x,p.y,math.degrees(math.atan2(foot.y-p.y,foot.x-p.x))-90)
            for x in (-.539,.539):
                box(x,.112,z+.328,.03,.31,.656,"oak")
            box(0,.241,z+.34,1.05,.025,.677,"oak")
            box(0,.11,z+.494,1.06,.296,.028,"oak")
            box(0,.215,z+.557,1.05,.025,.095,"walnut")
            for k in range(3+j%4):
                h=.18+.016*((k+j)%4)
                box(-.476+.048*k,.078,z+.508+h/2,.045,.148,h,
                    ("rust","teal","cream","navy")[(k+j)%4])
            box(.286,.102,z+.628,.195,.045,.24,"walnut")
            box(.286,.077,z+.628,.166,.009,.21,"cream")
            box(.286,.071,z+.633,.142,.008,.169,"sky")
    frame(-836.893,-121.121,.14)
    for y in (-2.55,2.55):
        for z in (.556,3.475):
            box(0,y,z,.493,.493,.071,"cream",radius=.008)
        for j in range(1,6):
            box(0,y,.52+j*.505,.444,.444,.012,"steel")
    box(-.645,0,3.664,.035,12.73,.036,"coal")
elif rank == "66":
    # The parcel record identifies three residential units. The east wing
    # has its own entrance. Keep the desk and window hardware unit-local.
    for x,y,a in [(312,146.08,0),(318,146.08,0),(313,153.05,180),
                  (318.7,153.05,180),(321.65,151.5,90)]:
        frame(x,y,a)
        box(0,-.119,2.249,1.383,.103,.084,"cream")
        box(0,-.147,.879,1.367,.225,.066,"cream")
        box(0,.127,2.111,1.115,.079,.077,"cream")
        for k in range(9):
            box(0,.133,2.058-.039*k,1.024,.045,.015,"paper")
        for u in (-.4,.4):
            box(u,.155,1.926,.008,.009,.365,"oak")
        for u in (-.628,.628):
            box(u,-.112,1.559,.078,.068,1.312,"cream")
    frame(321.65,149.4,90)
    box(0,-.144,2.318,1.33,.173,.096,"cream")
    box(0,-.159,.172,1.203,.238,.051,"steel")
    box(.324,-.123,1.158,.091,.062,.239,"gold")
    box(.278,-.169,1.156,.146,.045,.028,"coal")
    frame()
    lamp(314.672,151.986,1.243)
    box(314.159,151.976,1.043,.391,.254,.034,"steel")
    box(314.159,152.084,1.175,.393,.024,.259,"coal")
    box(314.159,152.069,1.175,.367,.009,.235,"navy")
    box(314.159,151.977,1.062,.348,.128,.009,"coal")
    for j in range(5):
        x=305.69+j*.164
        box(x,155.983,1.927,.137,.14,.23,("teal","cream","navy")[j%3],radius=.009)
        box(x,155.983,2.057,.148,.15,.03,"walnut")
        box(x,155.909,1.928,.089,.009,.058,"paper")
    # Grant Street assessor record S13 includes a full basement under the
    # original house only. Partitions are a reconstruction of the room count.
    palette.update(sand="b5ac98", linen="eee5cb")
    bpy.data.objects.remove(bpy.data.objects["main foundation"],do_unlink=True)
    def wall(x0,x1,y0,y1,z0,z1,c="cream"):
        box((x0+x1)/2,(y0+y1)/2,(z0+z1)/2,x1-x0,y1-y0,z1-z0,c)
    floor=-1.77
    wall(295,309,147.88,156.42,-1.94,floor,"sand")
    wall(295,309,147.88,148.09,floor,.8)
    for x in (295,308.79):
        wall(x,x+.21,148.09,156.42,floor,.8)
    for x0,x1 in [(295.21,302.34),(303.94,308.79)]:
        wall(x0,x1,156.22,156.42,floor,.8)
    for x in (302.23,303.94):
        wall(x,x+.11,156.42,158.79,floor,.08)
    for j in range(10):
        wall(302.34,303.94,156.42+j*.237,156.657+j*.237,floor,floor+.18*(j+1),"steel")
    for x in (299.06,305.07):
        for a,b in [(148.09,151.06),(152.02,156.22)]:
            wall(x,x+.12,a,b,floor,.79)
        wall(x,x+.12,151.06,152.02,.35,.79)
        for y in (151.04,152.04):
            box(x+.06,y,-.7,.174,.066,2.14,"oak")
    for x,sign in ((295.95,1),(308.02,-1)):
        box(x,149.63,floor+.228,1.28,2.12,.456,"walnut")
        box(x,149.63,floor+.554,1.31,2.127,.204,"paper",radius=.055)
        box(x,149.945,floor+.678,1.329,1.55,.073,"navy",radius=.035)
        box(x,148.867,floor+.715,.953,.427,.16,"linen",radius=.075)
        x1=x+sign*1.31
        box(x1,148.906,floor+.293,.53,.548,.586,"oak")
        lamp(x1,148.906,floor+.586)
        box(x,151.824,floor+.77,.616,1.51,.065,"oak")
        for dy in (-.675,.675):
            box(x,151.824+dy,floor+.37,.57,.055,.74,"walnut")
        journal(x,151.92,floor+.803,"rust",14)
        box(x+sign*.697,151.88,floor+.226,.448,.445,.452,"teal",radius=.024)
        box(x+sign*.898,151.88,floor+.641,.051,.445,.408,"teal")
        box(x+sign*1.18,150.44,.734,.96,.49,.104,"paper")
    def washroom(x,y,z):
        box(x,y+.48,z+.044,1.17,.895,.088,"paper")
        box(x,y+.888,z+1.65,.16,.073,.16,"steel")
        box(x,y+.064,z+.95,1.12,.027,1.78,"sky")
        box(x,y+2.639,z+.426,1.07,.57,.852,"oak")
        box(x,y+2.639,z+.88,1.14,.601,.057,"paper")
        box(x,y+2.591,z+.916,.52,.301,.026,"steel")
        box(x,y+2.88,z+1.51,.792,.051,.86,"steel")
        box(x+.34,y+1.637,z+.426,.212,.505,.852,"paper",radius=.046)
        box(x+.019,y+1.637,z+.222,.531,.441,.444,"paper",radius=.092)
    for x in (297.58,306.61):
        wall(x-.72,x+.72,153.18,153.3,floor,.79)
        for x1 in (x-.72,x+.62):
            for a,b in [(153.3,154.29),(155.21,156.22)]:
                wall(x1,x1+.10,a,b,floor,.79)
            wall(x1,x1+.10,154.29,155.21,.35,.79)
        wall(x+.62,x+.72,154.29,155.21,floor,.35)
        washroom(x,153.3,floor)
    for a,b in [(148.09,149.15),(150.13,151.26)]:
        wall(307.404,307.51,a,b,.87,3.55)
    wall(307.404,307.51,149.15,150.13,3.04,3.55)
    wall(307.404,308.85,151.26,151.37,.87,3.55)
    washroom(308.15,148.155,.87)
    for x in (300,301,304.28):
        box(x,148.6,floor+.47,.882,.798,.94,"paper")
        box(x,149.003,floor+.47,.604,.027,.537,"steel")
        box(x,149.022,floor+.47,.47,.017,.415,"navy")
    for y in (149.48,152.32,154.95):
        box(302,y,.73,1.286,.311,.111,"paper")
    wall(308.762,308.84,148.07,151.27,.87,3.55)
    for x in (295.95,308.02):
        box(x,150.15,-1.754,1.89,3.7,.026,"rust")
        box(x,148.136,-.709,1.493,.076,1.442,"walnut")
        for j in range(6):
            box(x-.59+j*.236,148.183,-.693,.211,.033,1.31,"oak")
        box(x,148.149,-.003,1.284,.03,.456,"walnut")
        box(x,148.17,-.003,1.195,.026,.397,"paper")
        box(x,148.19,-.003,.979,.027,.285,"teal")
    for x in (300,301,304.28):
        for y in (148.188,148.958):
            box(x,y,-.919,.765,.023,.084,"steel")
        for dx in (-.238,-.084,.07):
            box(x+dx,149.02,-.944,.084,.028,.054,"coal")
        box(x,148.352,-.137,.972,.471,.77,"oak")
        for off in (-.231,.231):
            box(x+off,148.601,-.137,.45,.034,.73,"cream")
            box(x+off*.26,148.629,-.267,.025,.028,.168,"steel")
    box(300.5,148.608,-.791,1.965,.95,.064,"cream")
    for j in range(4):
        box(300.34,148.648,-.723+j*.073,.536,.39,.07,
            ("linen","teal")[j%2],radius=.028)
    for x,y in [(307.51,148.155),(296.94,153.3),(305.97,153.3)]:
        z=.87 if y<150 else floor
        box(x+.64,y+2.83,z+1.015,.035,.058,.217,"steel")
        box(x+.64,y+2.75,z+1.105,.035,.189,.039,"steel")
elif rank == "160":
    # Set the well on the end axis of the lap pool, with its own deck.
    # Keep the surveyed shell and the spectator stand in their original frame.
    palette.update(pool="227bbb", tile="deddd7", stripe="bf9537")
    for o in list(collection.all_objects):
        n=o.name
        if n.startswith("AQUA R1 | dive pool"):
            o.matrix_world=(Matrix.Translation((0,-36.8,0)) @
                            Matrix.Rotation(math.pi/2,4,"Z") @
                            Matrix.Translation((21,0,0)) @ o.matrix_world)
        elif (n.startswith("AQUA R1") and any(k in n for k in
              ("south_end deck","dive lane","dive platform","diving platform",
               "m platform","springboard"))) or "schematic lane starting block" in n:
            bpy.data.objects.remove(o,do_unlink=True)
        elif "linear LED high-bay diffuser 2-1" in n:
            o.location.x+=5.5
    box(-21,0,.19,14,23.8,.10,"tile")
    for x in (-20.94,20.94):
        box(x,-38.125,.19,18.08,26.25,.1,"tile")
    for y,length in [(-27.4,4.8),(-47.525,7.45)]:
        box(0,y,.19,23.8,length,.10,"tile")
    # Tiled overflow lips, dark lane lines, alternating race floats.
    for x in (-11.81,11.81):
        box(x,-36.8,.245,.18,14,.033,"steel")
    for y in (-43.73,-29.87):
        box(0,y,.245,23.62,.14,.033,"steel")
    for k in range(9):
        x=(k-4)*3.0375
        for j in range(50):
            mat="gold" if (j%4<2) else "coal"
            box(x,j-24.5,.255,.108,.966,.092,mat)
        if k==8:
            continue
        x+=1.51875
        for sign in (-1,1):
            y=sign*25.42
            box(x,y,.516,.38,.48,.56,"steel")
            box(x,y,.818,.706,.826,.074,"paper")
            box(x,y,.867,.676,.784,.033,"pool")
            box(x,y+.297*sign,.92,.55,.114,.12,"navy")
            box(x,y-.239*sign,.557,.271,.023,.14,"navy")
    # Tower landings, offset cantilevers, guardrails and rear stair flights.
    for x in (-1.95,1.95):
        box(x,-45.42,5.16,.39,1.64,9.84,"cream")
    base=.24
    for i,(height,x,reach) in enumerate([(1,-1.5,2.65),(3,1.51,3.4),(5,-1.41,4.2),(7.5,1.25,4.7),(10,0,5.37)]):
        z=height+.2
        box(0,-45.535,z-.118,4.6,2.32,.236,"cream")
        box(x,-44.38+reach/2,z-.127,1.62,reach,.254,"cream")
        box(x,-44.38+reach/2,z+.008,1.553,reach,.021,"steel")
        for side in (-1,1):
            for dy in (-46.49,-45.64,-44.63):
                box(side*2.205,dy,z+.49,.05,.05,1,"steel")
            for h in (.28,.56,.79,1):
                box(side*2.205,-45.56,z+h,.052,2.086,.045,"steel")
        steps=round((z-base)/.177)
        for j in range(steps):
            dx=(j+.5)/steps
            u=(-1.77+3.54*dx)*(-1)**i
            v=base+(z-base)*(j+1)/steps
            box(u,-47.26,v-.074,3.55/steps,1.22,.148,"steel")
            if j%2==0:
                box(u,-47.846,v+.498,.041,.041,1,"cream")
        box(0,-47.846,(z+base)/2+1.095,math.hypot(3.54,z-base),.061,.061,
            "cream",tilt=(-1)**(i+1)*math.degrees(math.atan2(z-base,3.54)))
        for side in (-1,1):
            box(2.043*side,-47.257,z-.09,.56,1.266,.18,"cream")
        base=z
    for x,z in [(-7,1.22),(-4.7,3.22),(4.7,3.22),(7,1.22)]:
        box(x,-44.62,.24+(z-.24)/2,.54,.72,z-.24,"steel")
        box(x,-42.91,z,.575,4.39,.094,"teal")
    # Open steel webs below the roof, with longitudinal bracing.
    for y in (-32.801,-16.401,0,16.401,32.801):
        box(0,y,8.15,56,.161,.16,"paper")
        for j in range(28):
            x=-27+2*j
            h=1.04+.087*(27-abs(x))
            box(x,y,8.15+h/2,math.hypot(2,h),.128,.131,"paper",
                tilt=(-1)**j*math.degrees(math.atan2(h,2)))
            if j%2==0:
                box(x-1,y,8.15+h/2,.088,.12,h,"steel")
    for x in (-27,-14,0,14,27):
        box(x,0,8.164,.14,65.71,.161,"paper")
    # North entrance framing, hardware and the previously disconnected canopy.
    for x in (-4.7,4.7):
        box(x,51.61,3.047,.187,.17,.249,"steel")
        box(x,51.61,.3,.29,.24,.154,"steel")
    for x in (-2.35,-.78,.78,2.35):
        box(x,49.962,1.14,1.42,.068,.071,"steel")
        box(x,49.973,.404,1.42,.074,.228,"coal")
        box(x+.483,50.029,1.41,.041,.08,.604,"steel")
    for k in range(13):
        box(-5.1+.85*k,50.61,3.138,.043,2.07,.059,"steel")
    # Acoustic wall lining and the Purdue color bands behind the well.
    for side in (-1,1):
        for j in range(6):
            x=side*(2.15+j*4.29)
            y=-48.23 if side<0 else -47.99
            box(x,y,4.64,4.27,.132,8.8,"tile")
            for z,h,c in [(2.51,.87,"stripe"),(3.08,.27,"coal"),(3.33,.123,"stripe")]:
                box(x,y+.082,z,4.27,.042,h,c)
            box(x+side*2.07,y+.1,4.65,.144,.15,8.82,"paper")
    for k in range(13):
        y=-40.8+k*6.8
        x=-28.06
        box(x,y,4.7,.125,6.78,8.91,"tile")
        box(x+.076,y,2.64,.057,6.78,.882,"stripe")
        box(x+.076,y,3.242,.057,6.78,.276,"coal")
        box(x+.138,y-3.32,4.7,.27,.176,8.91,"paper")
    for side in (-1,1):
        for x,z in [(4.7,3.22),(7,1.22)]:
            u=side*x
            steps=round((z-.24)/.18)
            for j in range(steps):
                box(u+side*(.436+j*.23),-44.71,z-.18-j*(z-.24)/steps,.235,.773,.213,"steel")
            for s in (-1,1):
                for j in range(0,steps,3):
                    box(u+side*(.436+j*.23),-44.71+s*.367,z+.34-j*(z-.24)/steps,.04,.04,.857,"cream")
                box(u+side*(.436+(steps-1)*.115),-44.71+s*.367,
                    z+.77-(z-.24)*(steps-1)/(2*steps),
                    math.hypot(.23,(z-.24)/steps)*steps,.044,.045,"paper",
                    tilt=side*math.degrees(math.atan2((z-.24)/steps,.23)))
    # Glazing stops and perimeter caps on the ribbon windows.
    for o in collection.all_objects:
        if not o.name.startswith("AQUA | facade bay") or "glazing" not in o.name:
            continue
        pts=[o.matrix_world@Vector(p) for p in o.bound_box]
        axis=max((q-pts[0] for q in pts[1:]),key=lambda v:v.xy.length)
        if axis.xy.length<2:
            continue
        center=sum(pts,Vector())/8
        frame(center.x,center.y,math.degrees(math.atan2(axis.y,axis.x)))
        w=axis.xy.length
        for z in (3.55,5.35):
            box(0,0,z,w,.258,.085,"steel")
        for x in (-w*.25,w*.25):
            box(x,0,4.45,.058,.19,1.8,"coal")
    frame()
    # Landing and flanking cheek walls fill the grade change at the entry.
    box(0,51.51,.055,10.66,.884,.49,"tile")
    for j in range(3):
        box(0,52.22+.54*j,.02-.075*j,10.66,.54,.46-.15*j,"tile")
    for side in (-1,1):
        box(side*4.7,51.62,.332,.31,.27,.074,"steel")
        box(side*5.42,52.352,.145,.22,2.74,.72,"cream")
        for k in range(2):
            x=side*(9+7*k)
            box(x,-47.62,6.14,5.78,.169,2.47,"coal")
            for col in range(2):
                for row in range(7):
                    box(x-2.4+col*2.72,-47.528,6.95-row*.269,.128,.018,.139,"gold")
                    for j in range(6):
                        box(x-2.05+col*2.72+.27*j,-47.528,6.95-row*.269,
                            .21,.018,.083,"paper" if j<4 else "gold")
    for j in range(5):
        x=-27.94
        box(x,-15+j*7.2,6.25,.206,5.45,3.35,"cream")
        for k in range(9):
            box(x+.114,-15+j*7.2,5.05+k*.3,.056,5.16,.059,"steel")
    for j in range(6):
        y=-42.5+j*15.5
        box(-28.03,y,4.71,.39,.43,9.0,"paper")
    for y in (-20,20):
        for x in (-13.05,13.05):
            box(x,y,1.65,.081,.081,2.82,"steel")
        box(0,y,3.032,26.1,.028,.029,"coal")
        for k in range(51):
            x=-12.5+k*.5
            for part in range(5):
                box(x,y,2.988-part*.076,.39-.077*part,.021,.077,
                    ("gold","coal")[k%2])
elif rank == "35":
    # Project the review's architectural grid into library coordinates.
    angle=math.degrees(math.atan2(-.770834,.637036))
    frame(-52.833*.637036-19.067*.770834,52.833*.770834-19.067*.637036,angle)
    # CSO photographs 06 and 07. Isolate the plaque from the oak doors.
    wall=collection.all_objects['WANG_IntWall_OakGrain']
    if not wall.data.materials.get('WANG_ProfEd_Oak'):
        oak=bpy.data.materials['WANG_OakGrain'].copy()
        oak.name='WANG_ProfEd_Oak'
        wall.data.materials.append(oak)
        local=pose.inverted() @ wall.matrix_world
        faces=[f for f in wall.data.polygons
               if all(30.78 < p.x < 34.82 and 23.41 < p.y < 23.51 and 4.97 < p.z < 7.48
                      for p in (local @ wall.data.vertices[v].co for v in f.vertices))]
        assert len(faces) in (6,12),len(faces)
        for f in faces:
            f.material_index=len(wall.data.materials)-1
        ramp=next(n for n in oak.node_tree.nodes if n.type=='VALTORGB').color_ramp
        ramp.elements[0].color=(.045,.014,.004,1)
        ramp.elements[1].color=(.235,.106,.027,1)
        next(n for n in oak.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs["Roughness"].default_value=.52
    # Add small staggered tufts while retaining the existing tile grid.
    nt=bpy.data.materials["WANG_Carpet"].node_tree
    if not nt.nodes.get("Wang tuft pattern"):
        tiles=next(n for n in nt.nodes if n.type=='TEX_BRICK')
        tufts=nt.nodes.new('ShaderNodeTexBrick')
        tufts.name="Wang tuft pattern"
        tufts.offset=.34
        for key,value in {'Scale':9.6,'Brick Width':.86,'Row Height':.63,'Mortar Size':.043,
                          'Color1':(.048,.043,.037,1),'Color2':(.35,.325,.29,1),
                          'Mortar':(.086,.078,.067,1)}.items():
            tufts.inputs[key].default_value=value
        nt.links.new(tiles.inputs['Vector'].links[0].from_socket,tufts.inputs['Vector'])
        mix=nt.nodes.new('ShaderNodeMixRGB')
        mix.inputs[0].default_value=.62
        socket=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED').inputs["Base Color"]
        nt.links.new(socket.links[0].from_socket,mix.inputs[1])
        nt.links.new(tufts.outputs['Color'],mix.inputs[2])
        nt.links.new(mix.outputs[0],socket)
    for row in range(4):
        y=4.8+row*2.8
        for j in range(10):
            x=4.4+j*1.4
            box(x,y-.252,5.265,.283,.097,.012,"steel")
            for dx in (-.08,.08):
                box(x+dx,y-.251,5.272,.054,.05,.004,"coal")
            if (j+row)%3==0:
                journal(x+.173,y+.044,5.26,"navy" if row%2 else "rust",8)
            elif (j+2*row)%5==0:
                box(x,y,5.274,.342,.216,.028,"steel")
                box(x,y-.1,5.395,.343,.018,.24,"coal")
                box(x,y-.089,5.395,.314,.007,.215,"navy")
                box(x,y+.014,5.29,.296,.099,.005,"coal")
        for j in range(1,10):
            box(3.7+1.4*j,y,5.261,.011,.657,.004,"steel")
    # Visitor check-in and the canopy edge above the southwest curtain wall.
    for x in (54.55,55.85):
        box(x,13.5,1.28,.344,.223,.04,"coal")
        box(x,13.5,1.44,.056,.052,.29,"steel")
        box(x,13.5,1.623,.547,.054,.31,"coal")
        box(x,13.47,1.623,.508,.009,.274,"navy")
    for j in range(11):
        box(41.5+2.1*j,-.102,4.586,.035,.49,.034,"steel")
elif rank == "89":
    # Find the sloped faces directly. The two ramps point in opposite
    # directions and the ground storey has a different rise.
    ramp=bpy.data.objects["PGG_Int_deck_ramp"]
    for f in ramp.data.polygons:
        if abs(f.normal.z)<.7 or f.area<50:
            continue
        points=sorted([ramp.matrix_world@ramp.data.vertices[j].co for j in f.vertices],
                      key=lambda p:p.z)
        low=(points[0]+points[1])/2
        high=(points[2]+points[3])/2
        run=high-low
        angle=math.degrees(math.atan2(run.y,run.x))
        slope=math.degrees(math.atan2(run.z,run.xy.length))
        frame(low.x,low.y,angle)
        def mark(x,y,w,d,color,h=.012):
            box(x,y,low.z+x*run.z/run.xy.length+.013+h/2,
                w/math.cos(math.radians(slope)),d,h,color,tilt=-slope)
        for side in (-1,1):
            mark(14,side*3.86,27.93,.134,"paper")
            mark(14,side*.107,27.93,.079,"gold")
            for j in range(12):
                mark(1.2+j*2.32,side*3.98,.248,.103,"gold",.029)
            for x in (6,19):
                mark(x,-side*1.97,2.14,.171,"paper")
                verts=[]
                for dx,dy in ((.64,-.58),(1.58,0),(.64,.58)):
                    u=x+side*dx
                    verts.append(bm.verts.new(pose@Vector((u,side*(dy-1.97),
                        low.z+u*run.z/run.xy.length+.024))))
                bm.faces.new(verts).material_index=slots["paper"]
    frame()
    for z in (0,3.6,6.75,9.9,13.05):
        for k in range(18):
            y=-265.175+k*2.85
            box(301.634,y,z+.089,.21,1.76,.135,"steel")
            for dy in (-.62,.62):
                box(301.634,y+dy,z+.161,.204,.208,.011,"gold")
elif rank == "83":
    # Square porch piers, chapter dining tables and the stainless prep island.
    for y in (342.581,344.841,347.161,349.421):
        for z,w in ((.665,.49),(3.39,.477),(3.452,.528)):
            box(-271.122,y,z,w,w,.047,"cream",radius=.006)
    for x,y in ((-282.172,354.201),(-278.172,354.201),
                (-282.172,359.801),(-279.372,359.801)):
        box(x,y,1.342,.187,.274,.103,"walnut",radius=.014)
        for k in range(6):
            box(x-.056+.022*k,y,1.434,.014,.193,.101,"paper",4*k-10)
        for side in (-1,1):
            for j in (-1,0,1):
                box(x+side*.404,y+j*.875+.242,1.285,.186,.084,.01,"moss")
                for k in (-1,1):
                    box(x+side*.404,y+j*.875+.242+k*.023,1.297,.148,.014,.014,"steel")
    for k in range(4):
        y=359.198+k*.436
        box(-288.79,y,.824,.872,.35,.124,"steel",radius=.024)
        box(-288.79,y,.89,.816,.294,.015,"coal")
        for side in (-1,1):
            box(-288.79+side*.421,y,.918,.036,.138,.056,"steel")
    for k in range(5):
        box(-288.824,360.59,1.438+k*.039,.686,.412,.035,"cream",radius=.014)
    for k in range(6):
        box(-285.428,355.864+k*.318,2.37,.155,.136,.22,
            ("rust","cream","teal")[k%3],radius=.014)
        box(-285.428,355.864+k*.318,2.487,.163,.143,.021,"coal")
    journal(-284.722,332.069,.96,"moss",11)
    journal(-284.724,332.069,.99,"gold",-4)
    journal(-277.75,345.895,4.29,"rust",9)
    journal(-278.163,346.194,4.29,"navy",-8)
    y=334.1
    for x in (-286.077,-282.777):
        lamp(x,y,1.11)
elif rank == "116":
    # Colored perimeter lighting below the existing scanner-room ceiling trays.
    palette.update(blue_led="559afe", pad="417db1")
    for x,y in ((-152.065,-686.319),(-142.248,-686.548)):
        frame(x,y,-1.339)
        for side in (-1,1):
            box(side*1.82,0,2.874,.116,5.35,.046,"steel")
            box(side*1.82,0,2.846,.083,5.33,.019,"blue_led")
            box(0,side*2.634,2.874,3.54,.111,.046,"steel")
            box(0,side*2.634,2.846,3.56,.081,.019,"blue_led")
        box(0,-1.705,1.094,.565,1.535,.058,"pad",radius=.026)
        for side in (-1,1):
            box(side*.235,-.528,1.197,.104,.53,.244,"pad",radius=.038)
        for u in (-.97,.97):
            box(u,-4.566,.91,.079,.128,.048,"coal",radius=.016)
    led=mesh.materials[slots["blue_led"]].node_tree.nodes.get("Principled BSDF")
    led.inputs["Emission Color"].default_value=(.018,.234,1,1)
    led.inputs["Emission Strength"].default_value=16
    for obj in collection.all_objects:
        if obj.name.startswith("Refinement Imaging Ceiling inset"):
            light=obj.data.materials[0].copy()
            obj.data.materials[0]=light
            shader=light.node_tree.nodes.get("Principled BSDF")
            if shader:
                shader.inputs["Emission Color"].default_value=(.025,.165,1,1)
                shader.inputs["Emission Strength"].default_value=1.4
                shader.inputs["Base Color"].default_value=(.07,.243,.68,1)
    frame()
    for x,y in ((-155.48,-695.89),(-141.594,-696.214)):
        journal(x-.24,y,.886,"teal",-8)
        journal(x-.218,y,.916,"navy",4)
        journal(x+.293,y+.053,.886,"rust",19)
    frame(-148.454,-699.47,-1.339)
    for x in (-.92,.92):
        box(x,0,1.187,.046,.152,2.374,"steel")
    box(0,0,2.387,2.042,.204,.05,"steel")
elif rank == "39":
    frame(0,0,-70.6)
    # The raised chancel has an open book and paired tall altar candles.
    for side in (-1,1):
        box(8.65,.4+side*.852,8.727,.151,.151,.088,"gold")
        box(8.65,.4+side*.852,8.92,.055,.055,.317,"paper")
        box(8.65,.4+side*.852,9.093,.012,.012,.035,"coal")
        box(8.63,.4+side*.136,8.792,.36,.267,.041,"cream")
        for j in range(13):
            box(8.766-j*.021,.4+side*.136,8.814,.004,.188,.002,"walnut")
    journal(8.15,2.55,8.91,"rust",90)
    for y in (2.19,3.51):
        box(-13.54,y,3.218,.348,.226,.054,"coal")
        box(-13.54,y,3.181,.294,.183,.027,"paper")
    for j in range(3):
        x=-14.83-j*.831
        for u in (-.275,.275):
            box(x+u,4.77,.466,.046,.053,.925,"steel")
        box(x,4.77,.927,.595,.056,.056,"steel")
        box(x,4.77,.022,.769,.178,.042,"coal")
    box(-15.4,4.77,-.048,3.88,1.933,.104,"steel")
    frame()
    for x,y in ((-5.365,6.804),(.195,-7.778),(4.30,-7.391)):
        journal(x-.123,y,.768,"navy",-12)
        box(x+.182,y,.842,.104,.104,.148,"paper",radius=.027)
        box(x+.182,y,.919,.089,.089,.007,"walnut",radius=.003)
elif rank == "214":
    # Podium parking and protected lift approach.
    for x in (-6.8,-1.2,4.4):
        for y in (-14,-8.5,7.2,13):
            for z in (.26,.556):
                box(x,y,z,.492,.492,.11,"gold")
    for y in (-13.5,-10.5,-7.5,7,10,13):
        box(8.87,y,.146,.236,1.776,.17,"steel")
        for dy in (-.54,.54):
            box(8.87,y+dy,.236,.232,.221,.015,"gold")
    for k in range(10):
        box(1.401+3.1*(k%2),-12.8+5.9*(k//2),2.765,1.47,.178,.122,"steel")
        box(1.401+3.1*(k%2),-12.8+5.9*(k//2),2.696,1.414,.143,.026,"paper")
    for x in (-9.43,-7.4):
        for j in range(4):
            box(x+.5*j,-3.87,.337,.486,.482,.522,"walnut")
            box(x+.5*j,-3.61,.34,.413,.056,.359,"cream")
            box(x+.5*j,-3.576,.403,.115,.04,.028,"gold")
        box(x+.75,-3.856,.657,2,.564,.121,"teal",radius=.038)
    for x in (1.14,4.83):
        for y in (2.92,7.24,11.55):
            box(x,y,3.879,.151,.149,.139,"steel",radius=.023)
            for j in range(5):
                a=j*math.tau/5
                box(x+.078*math.cos(a),y+.078*math.sin(a),4.016,.094,.101,.144,
                    ("rust","cream")[j%2],radius=.037)
            for j in range(4):
                a=j*math.pi/2
                box(x+.436*math.cos(a),y+.436*math.sin(a),3.824,.184,.243,.026,
                    "cream",90*j,radius=.012)
    journal(-5.65,15.41,3.44,"teal",-9)
    journal(-5.62,15.42,3.47,"cream",11)
elif rank == "81":
    # Hagle heritage corridor. Add labeled awards between the existing
    # framed pieces. The coordinates below follow the glass shelf tops.
    for k in range(4):
        frame(-425.9715+2.424*k,-32.3965-.0734*k,-1.7336)
        for z in (1.296,1.896):
            for side in (-1,1):
                x=side*.751
                box(x,0,z+.029,.24,.221,.058,"walnut")
                box(x,0,z+.116,.036,.036,.131,"gold")
                for j in range(4):
                    box(x,0,z+.178+j*.034,.069+j*.035,.071+j*.035,.035,"gold")
                box(x,.114,z+.032,.134,.011,.031,"cream")
    def hagle(x,y,angle=0):
        a=math.radians(-1.7336)
        frame(-433.2+x*math.cos(a)-y*math.sin(a),
              -36.2+y*math.cos(a)+x*math.sin(a),angle-1.7336)
    hagle(-4.43,12.964)
    for x in (-1.96,-1.0,0,1.0,1.96):
        box(x,0,4.112,.032,2.73,.035,"steel")
    # Conducting stand on the rostrum, with a folded score.
    hagle(5,-3.4)
    box(0,.223,12.306,.63,.462,.071,"coal")
    box(0,.223,12.803,.073,.076,.93,"steel")
    box(0,.223,13.264,.74,.471,.045,"coal")
    for x in (-.155,.155):
        box(x,.223,13.296,.302,.374,.019,"paper")
        for row in range(5):
            for staff in range(5):
                box(x,.08+.063*row+.007*staff,13.306,.248,.0018,.001,"coal")
    for x,y in ((4.029,8.912),(4.628,8.552)):
        hagle(x,y)
        for j in range(8):
            a=math.tau*j/8
            r=.361 if x<4.5 else .321
            box(r*math.cos(a),r*math.sin(a),12.756,.041,.042,.17,"steel")
elif rank == "174":
    # Fit hutches to the long edge of each single-room desk. The paired
    # chair gives the room-facing side for mirrored and rotated plans.
    from mathutils.kdtree import KDTree
    for o in collection.all_objects:
        if not o.name.endswith("_Furnishings"):
            continue
        chairs=[]; desks=[]
        for f in o.data.polygons:
            if f.normal.z<.99:
                continue
            mat=o.data.materials[f.material_index].name
            if mat=="FSTC_SofaCharcoal" and .209<f.area<.214:
                chairs.append(o.matrix_world@f.center)
            if mat=="FSTC_Oak" and .821<f.area<.899 and len(f.vertices)==4:
                pts=[o.matrix_world@o.data.vertices[j].co for j in f.vertices]
                edge=max((pts[1]-pts[0],pts[2]-pts[1]),key=lambda v:v.length)
                if 1.25<edge.length<1.36:
                    desks.append((o.matrix_world@f.center,edge.normalized()))
        if not chairs:
            continue
        tree=KDTree(len(chairs))
        for j,b in enumerate(chairs):
            tree.insert(b,j)
        tree.balance()
        for j,(p,u) in enumerate(desks):
            b,_,dist=tree.find(p)
            if dist>.91 or abs(p.z-b.z)>1:
                continue
            if u.cross(b-p).z>0:
                u=-u
            frame(p.x,p.y,math.degrees(math.atan2(u.y,u.x)))
            z=p.z
            for side in (-1,1):
                box(side*.581,.152,z+.426,.038,.29,.852,"oak")
            box(0,.275,z+.411,1.131,.036,.808,"walnut")
            for h in (.526,.852):
                box(0,.145,z+h,1.17,.292,.036,"oak")
            for k in range(6):
                box(-.49+.049*k,.123,z+.658,.045,.164,.228,
                    ("cream","teal","rust","navy")[(j+k)%4])
            lamp(.39,-.114,z)
            journal(-.207,-.146,z,"navy",3)
    frame(-958.504041,-289.443527,-.10332)
    for o in collection.all_objects:
        if o.name!="FSTC_ExteriorTrim":
            continue
        for f in o.data.polygons:
            if f.normal.z>.99 and .336<f.area<.402 and len(f.vertices)==4:
                x,y,z=o.matrix_world@f.center
                if y<-289.18 and z>1:
                    frame(x,y,-.10332)
                    box(0,-.088,z+.009,1.76,.086,.026,"steel")
elif rank == "59":
    # OfficeWorks lobby photographs show two-sided study seating and green tile borders.
    frame(-357.204, -414.19, -.596584)
    palette.update(verde="30594e", linen="b4aea0", graphite="36383a")
    for side in (-1, 1):
        for j in range(50):
            for k in range(2):
                box((j-24.5)*.48, side*(2.4+.48*k), 1.203, .473, .473, .006,
                    "verde" if (j+k)%2 else "cream")
        top = 4.34 if side < 0 else 4.58
        box(0, side*3.18, (top+4.103)/2, 24, .23, top-4.103, "cream")
        box(0, side*3.32, 4.1, 24, .055, .17, "paper")
    slots["marble"] = len(mesh.materials)
    mesh.materials.append(bpy.data.materials["LILY_VerdeMarble"])
    for x in (-9.6,-3.2,3.2,9.6):
        box(x, 0, 2.77, .69, .69, 3.14, "marble")
        box(x, 0, 1.26, .72, .72, .12, "coal")
        for side in (-1,1):
            for y in (-.84,.84):
                cx=x+side*1.52
                box(cx,y,1.938,2.1,.74,.054,"cream",radius=.018)
                for dx in (-.86,.86):
                    box(cx+dx,y,1.556,.06,.45,.71,"steel")
                for dx in (-.69,0,.69):
                    sy=y*1.98
                    box(cx+dx,sy,1.629,.65,.58,.112,"graphite",radius=.038)
                    box(cx+dx,sy+y*.31,1.887,.65,.065,.41,"linen",radius=.022)
                    for sx in (-.26,.26):
                        for dy in (-.21,.21):
                            box(cx+dx+sx,sy+dy,1.39,.028,.028,.38,"steel")
                if y*side>0:
                    journal(cx+.39,y,1.965,"navy",7)
                    box(cx-.4,y,1.978,.39,.26,.026,"steel")
                    box(cx-.4,y-.13*(1 if y>0 else -1),2.105,.39,.018,.25,"coal")
    labs=bpy.data.objects["LILY_Int_Furniture_Labs"]
    for face in labs.data.polygons:
        if face.normal.z < .99 or face.area < 8 or labs.data.materials[face.material_index].name != "LILY_EpoxyBlack":
            continue
        x,y,z=labs.matrix_world @ face.center
        frame(x,y,-.596584)
        for s in (-1,1):
            # Optical teaching stations and closed reading material.
            for dx in (-1.62,.64):
                box(dx,s*.44,z+.024,.21,.28,.048,"cream")
                box(dx,s*.35,z+.18,.062,.069,.31,"cream")
                box(dx,s*.45,z+.14,.192,.17,.03,"coal")
                box(dx,s*.42,z+.33,.083,.2,.082,"cream")
                for k in (-1,1):
                    box(dx+k*.026,s*.48,z+.4,.036,.043,.072,"coal")
                box(dx,s*.47,z+.262,.04,.04,.076,"steel")
                journal(dx+.41,s*.44,z,"rust" if s>0 else "teal",5*s)
elif rank == "69":
    def roundware(x, y, z, diameter, height, finish):
        mat = finish_slot(finish)
        verts = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24,
                                      radius1=diameter*.46, radius2=diameter*.5, depth=height,
                                      matrix=Matrix.Translation((x,y,z+height/2)))["verts"]
        for v in verts:
            for f in v.link_faces:
                f.material_index=mat

    # Reading tables, chapter lounge and four dining tables
    journal(-278.4,266.25,1.35,"navy",-8)
    journal(-278.2,266.86,1.35,"teal",4)
    journal(-279.7,260.56,1.02,"navy",-17)
    for x,y in ((-284.45,244.83),(-284.42,248.83),(-280.25,244.8),(-280.22,248.8)):
        box(x,y,1.395,.21,.12,.11,"oak",radius=.01)
        box(x,y,1.451,.156,.062,.062,"paper")
        for dx in (-.17,.17):
            roundware(x+dx,y,1.34,.055,.09,"steel")
    # Service shelves, mixer, saucepan and preparation boards
    for x in (-291.51,-291.12,-290.73,-290.34,-289.95,-289.56,-289.17):
        for h in range(7):
            roundware(x,253.48,2.145+h*.024,.27,.023,"paper")
        roundware(x,253.48,2.565,.22,.148,"cream")
    for x,y,z in ((-288,250.66,1.485),(-291.88,247.19,1.47),(-287.68,252.46,2.185)):
        roundware(x,y,z,.37,.214,"steel")
        roundware(x,y,z+.214,.346,.009,"coal")
        box(x-.28,y,z+.177,.24,.054,.043,"coal")
    for x in (-292.74,-290.87):
        for j in range(4):
            box(x,246.84,.847+.035*j,.66,.47,.034,"steel",radius=.012)
    x,y=-291.28,253.27
    box(x,y,1.477,.355,.43,.054,"coal",radius=.022)
    box(x,y+.13,1.697,.143,.105,.43,"navy",radius=.036)
    box(x,y,1.924,.18,.414,.14,"navy",radius=.05)
    roundware(x,y-.078,1.504,.288,.21,"steel")
    roundware(x,y-.078,1.714,.266,.008,"coal")
    roundware(x,y-.078,1.722,.026,.14,"steel")
elif rank == "169":
    tower = bpy.data.objects["SHRV_Int_Towers_Furniture"]
    desks = []
    for face in tower.data.polygons:
        if face.normal.z < .99 or not .69 < face.area < .70:
            continue
        if tower.data.materials[face.material_index].name == "SHRV_Maple_Wood":
            desks.append(tower.matrix_world @ face.center)
    assert len(desks) == 400
    for j, p in enumerate(desks):
        partner = desks[j ^ 1]
        assert abs(p.x-partner.x) < .02 and 2 < abs(p.y-partner.y) < 2.6
        frame(p.x,p.y,.32 if p.y<partner.y else 180.32)
        z = p.z
        for x in (-.536,.536):
            box(x,-.192,z+.362,.026,.211,.724,"oak")
        for h in (.48,.724):
            box(0,-.192,z+h,1.099,.21,.024,"oak")
        box(0,-.286,z+.354,1.047,.016,.708,"walnut")
        for n,color in enumerate(("navy","gold","teal","rust")):
            h = .165+.018*((n+j)%3)
            box(.16+.048*n,-.187,z+.492+h/2,.046,.15,h,color)
        if j%3:
            journal(.26,.108,z,"navy" if j%2 else "teal",4)
elif rank == "73":
    # Cary East double suites. Match Purdue's 40 x 9 x 26 inch desk organizer.
    for key, material in (("oak","CQE_Oak_Honey"), ("walnut","CQE_Oak_Dark")):
        slots[key]=len(mesh.materials)
        mesh.materials.append(bpy.data.materials[material])
    for level in (2,3):
        suite = bpy.data.objects[f"CQE_Interior_F{level}_Suites"]
        beds = []
        for face in suite.data.polygons:
            if face.normal.z < .99:
                continue
            p = suite.matrix_world @ face.center
            material = suite.data.materials[face.material_index].name
            east = (p.x+277.8764) + .004966*(p.y-551.9038) > 0
            if material == "CQE_Oak_Honey" and .75 < face.area < .78:
                frame(p.x,p.y,.284508+(90 if east else -90))
                for x in (-.496,.496):
                    box(x,-.213,p.z+.33,.024,.228,.66,"oak")
                for h in (.08,.495,.637):
                    box(0,-.315,p.z+h,.968,.022,.046,"oak")
                box(0,-.213,p.z+.49,.968,.228,.024,"oak")
                for k,c in enumerate(("teal","navy","gold","cream")):
                    h=.18+.019*(k%3)
                    box(.17+.043*k,-.214,p.z+.502+h/2,.041,.161,h,c)
                journal(-.18,.158,p.z,"teal",-4)
            elif material == "CQE_Oak_Honey" and 1.83 < face.area < 1.86:
                beds.append((p,east))
            elif material == "CQE_Oak_Dark" and .41 < face.area < .43 and abs(p.z-5.2-(level-2)*3.1)<.01:
                frame(p.x,p.y,.284508+(90 if east else -90))
                box(0,0,p.z+.107,.94,.43,.214,"walnut")
                box(0,.22,p.z+.107,.905,.02,.19,"walnut")
                for dx in (-.245,.245):
                    box(dx,.247,p.z+.107,.104,.032,.024,"gold")
        assert len(beds)==40
        for j,(p,east) in enumerate(beds):
            other=beds[j^1][0]
            assert abs(p.x-other.x)<.03 and 2.4<abs(p.y-other.y)<4
            toward=1 if p.y<other.y else -1
            depth=.61 if toward==1 else .508
            frame(p.x,p.y,.284508)
            x=(-1 if east else 1)*1.5
            y=toward*(depth-.96)/2
            z=p.z-.35
            box(x,y,z+1.035,.649,depth,2.07,"oak")
            for k in (-1,1):
                box(x+k*.155,y+toward*(depth/2+.012),z+1.05,.299,.024,1.94,"walnut")
                box(x+k*.155,y+toward*(depth/2+.026),z+1.05,.272,.014,1.9,"oak")
                box(x+k*.04,y+toward*(depth/2+.052),z+1.02,.021,.038,.185,"steel")
elif rank == "79":
    # Level plates on opposing faces of painted piers. Local +Y follows the garage grid.
    piers = bpy.data.objects["PGU_Columns_Beams_And_Striping"]
    digits = ("bc", "abged", "abgcd", "fgbc", "afgcd")
    for f in piers.data.polygons:
        if f.normal.z < .99 or not .48 < f.area < .51:
            continue
        if piers.data.materials[f.material_index].name != "PGU_Safety_Yellow":
            continue
        p=piers.matrix_world @ f.center
        level=round((p.z-1.22)/3.05)
        for angle in (-1.58,178.42):
            frame(p.x,p.y,angle)
            z=p.z+.532
            box(0,-.351,z,.402,.026,.502,"navy")
            box(0,-.367,z-.211,.4,.009,.04,"gold")
            for seg,x,h in (("a",0,.163),("b",.083,.091),("c",.083,-.053),
                            ("d",0,-.125),("e",-.083,-.053),("f",-.083,.091),("g",0,.019)):
                if seg in digits[level]:
                    box(x,-.37,z+h,.174 if x==0 else .033,.012,.033 if x==0 else .125,"paper")
            for dx in (-.146,.146):
                box(dx,-.361,p.z-.089,.054,.019,.167,"paper")
elif rank == "119":
    # Infill along the gable windows, keeping clear cross aisles at the columns.
    for key, material in (("oak","WDCT_Int_WarmOak"), ("slate","WDCT_Int_TableSlate")):
        slots[key]=len(mesh.materials)
        mesh.materials.append(bpy.data.materials[material])
    for x in (-13,-6.45):
        for y in (13.5,21,-12.6,-19.2):
            frame(x,y)
            box(0,0,.96,1.55,.91,.05,"oak")
            box(0,0,.99,1.46,.83,.012,"slate")
            for dx in (-.6,.6):
                box(dx,0,.58,.07,.64,.71,"oak")
            for dx in (-.38,.38):
                for side in (-1,1):
                    box(dx,.676*side,.674,.449,.443,.046,"oak")
                    for sx in (-.19,.19):
                        box(dx+sx,.492*side,.439,.035,.035,.435,"oak")
                        box(dx+sx,.866*side,.72,.035,.035,.998,"oak")
                    for h in (.88,1.01,1.145):
                        box(dx,.866*side,h,.38,.029,.07,"oak")
            box(0,0,1.08,.18,.11,.168,"coal")
            box(0,0,1.166,.12,.035,.034,"paper")
    # Food pans beneath the counter glazing.
    counters=bpy.data.objects["WDCT_Int_Counters"]
    colors=("rust","gold","moss","cream")
    # Reuse the same low-resolution ellipsoid topology for portions in the trays.
    template=bmesh.new()
    bmesh.ops.create_icosphere(template, subdivisions=2, radius=1)
    template.verts.index_update()
    unit=[v.co.copy() for v in template.verts]
    tris=[[v.index for v in f.verts] for f in template.faces]
    template.free()
    for j,f in enumerate(counters.data.polygons):
        if f.normal.z<.99 or abs(f.area-.2464)>.001:
            continue
        p=counters.matrix_world @ f.center
        if abs(p.z-1.22)>.001:
            continue
        frame(p.x,p.y,90 if abs(p.y)<3 else 0)
        box(0,0,p.z+.003,.515,.39,.006,"coal")
        for row in range(3):
            for k in range(5):
                mat=finish_slot(colors[(j+(k+row)%2)%4])
                size=.044+.003*((k+j)%3)
                verts=[bm.verts.new(pose @ Vector(((k-2)*.098+v.x*size,
                         (row-1)*.12+v.y*.055,p.z+.044+v.z*.03))) for v in unit]
                for tri in tris:
                    face=bm.faces.new([verts[i] for i in tri])
                    face.material_index=mat
                    face.smooth=True
        box(.143,.082,p.z+.083,.075,.078,.026,"steel")
        box(.212,.174,p.z+.103,.026,.232,.022,"steel",-36)
elif rank == "139":
    # Stewart co-op tour. Display the open storage on the wall opposite the machines.
    frame(-105.301473,676.582782,2.587513)
    for row in range(4):
        for column in range(6):
            x,y,z=7.626+.39*column,17.84,-2.135+.39*row
            for item in range(1+(row+column)%2):
                dx=x+(.08 if item else -.072)
                shade=("rust","navy","teal","cream","gold","moss")[(column+3*row+item)%6]
                height=.195+.022*((column+item)%4)
                box(dx,y,z+height/2,.12,.133,height,shade)
                box(dx,y,z+height+.018,.06,.072,.036,"coal" if item else "paper")
                box(dx,y+.068,z+.1,.093,.004,.084,"cream" if item else "sky")
                box(dx,y+.071,z+.114,.063,.003,.014,"navy")
    for x,y in ((2.92,10.62),(2.92,15.57),(7.47,5.87),(10.67,5.87),(7.47,10.27),(10.67,13.32)):
        for k,c in enumerate(("moss","rust","gold","navy","cream")):
            box(x-.733+k*.056,y-.332,5.168,.05,.184,.225,c)
        journal(x-.37,y+.042,4.66,"rust",5)
    for j in range(4):
        box(1.04,7.23,4.475+j*.047,.75,.472,.046,("navy","cream")[j%2])

elif rank == "153":
    frame(-635.9855,-687.8624,7.4)
    # Freestanding courtyard display and the potted planting in the Purdue approach photo.
    palette.update(fern="64952e", lime="92b741", leaf="398038")
    for x,y in ((-7.1,19),(-6.15,18.1),(-5.2,17.2),(-4.25,16.3)):
        box(x,y,.229,.486,.486,.457,"coal",radius=.045)
        box(x,y,.458,.514,.514,.06,"coal",radius=.024)
        for j in range(37):
            t=math.radians(j*137.5)
            height=.67+.055*(j%9)
            spread=.11+.014*(j%6)
            box(x+spread*math.cos(t),y+spread*math.sin(t),height,.33,.112,.053,
                ("fern","lime","leaf")[j%3],j*137.5,tilt=-24-j%43)
            box(x+.047*math.cos(t),y+.047*math.sin(t),(.45+height)/2,.021,.024,height-.43,
                "leaf",j*137.5,tilt=14)
    box(-2,19.5,.084,.88,.88,.15,"steel")
    box(-2,19.425,2.52,.082,.082,4.78,"steel")
    box(-2,19.48,4.9,3.25,.11,.059,"steel")
    for i,c in enumerate(("navy","gold","navy")):
        x=-3.08+i*1.08
        box(x,19.5,3.862,.976,.044,2.08,c)
        for k in range(5):
            box(x,19.53,4.48-k*.095,.72-.066*(k%3),.018,.036,"cream")
        for j in range(7):
            box(x+.23*math.sin(j*.65),19.533,3.92-.14*j,.12,.021,.12,"sky" if i==1 else "gold",tilt=45)
        box(x,19.5,2.82,.998,.06,.044,"steel")
    for x,y in ((-6.484,-14.5),(-7.382,-8.5),(-8.407,-3.5)):
        for dx in (-1.18,-.35,.47,1.27):
            journal(x+dx,y+.389,.774,"teal",8)
            journal(x+dx,y-.389,.774,"navy",-4)
        box(x,y,.799,.32,.185,.05,"coal")
elif rank in ("165","193"):
    # Both residence inventories link Purdue's Brill desk and organizer drawing.
    earhart = rank == "165"
    names = ["ERHT_Interior_WestTower","ERHT_Interior_EastTower"] if earhart else ["HARR_Interior_Architecture"]
    timber = "ERHT_Dorm_Oak_Wood" if earhart else "HARR_OakWood"
    slots["oak"]=len(mesh.materials)
    mesh.materials.append(bpy.data.materials[timber])
    desks=[]
    for key in names:
        o=bpy.data.objects[key]
        for f in o.data.polygons:
            if abs(f.area-(.7068 if earhart else .744))>.001 or f.normal.z<.99:
                continue
            if o.data.materials[f.material_index].name==timber:
                desks.append(o.matrix_world @ f.center)
    assert len(desks)==(198 if earhart else 46), len(desks)
    for j,p in enumerate(desks):
        other=desks[j^1]
        if earhart:
            assert abs(abs(p.y-other.y)-2.16)<.02
            frame(p.x,p.y,(-.103 if p.y<other.y else 179.897))
        else:
            assert abs(abs(p.x-other.x)-3.17)<.02
            frame(p.x,p.y,(-90 if p.x<other.x else 90))
        z=p.z
        for x in (-.496,.496):
            box(x,-.182,z+.33,.024,.247,.66,"oak")
        box(0,-.298,z+.33,.968,.015,.66,"oak")
        box(0,-.185,z+.465,.968,.239,.026,"oak")
        box(0,-.174,z+.445,.698,.067,.015,"cream")
        for k,c in enumerate(("navy","gold","teal","cream")):
            box(.138+k*.046,-.182,z+.568,.044,.144,.18,c)
        journal(-.14,.169,z,"teal" if j%2 else "navy",-6)
    if not earhart:
        # Purdue Harrison closet elevation, with drawers below the mirror.
        cabinets=[o.matrix_world @ f.center for f in o.data.polygons
                  if f.normal.z>.99 and abs(f.area-.4704)<.001
                  and o.data.materials[f.material_index].name=="HARR_DarkWalnut"
                  and abs((o.matrix_world @ f.center).z-7.8)<.001]
        assert len(cabinets)==46
        for j,p in enumerate(cabinets):
            frame(p.x,p.y,-90 if p.x<cabinets[j^1].x else 90)
            box(0,0,7.962,.84,.56,.324,"oak")
            box(-.246,.298,6.94,.302,.036,2.325,"oak")
            box(-.142,.329,6.88,.023,.034,.16,"steel")
            for k in range(3):
                z=5.925+.26*k
                box(.16,.305,z,.488,.058,.244,"oak")
                box(.16,.347,z,.148,.038,.027,"coal")
            box(.16,.346,6.616,.497,.146,.047,"oak")
            box(.16,.302,7.055,.494,.04,.804,"oak")
            box(.16,.328,7.055,.45,.014,.757,"steel")
            box(.16,.312,7.797,.49,.061,.64,"oak")
            box(.16,.36,7.551,.128,.042,.026,"coal")
        # A furnished bunk variant in the next bay. The room number is illustrative.
        frame(3.935,41.55)
        for end in (-1,1):
            for side in (-1,1):
                box(side*.449,end*.983,6.765,.057,.054,2.02,"oak")
            for h in (6.56,6.837,7.114,7.391):
                box(0,end*.983,h,.876,.044,.082,"oak")
        for side in (-1,1):
            box(side*.439,0,7.283,.042,1.92,.085,"coal")
        for k in range(14):
            box(0,-.89+k*.137,7.286,.856,.064,.039,"coal")
        box(0,0,7.397,.872,1.873,.159,"navy",radius=.047)
        box(0,.698,7.537,.631,.328,.12,"teal",radius=.057)
        for y in (-.425,.81):
            box(.453,y,7.475,.031,.031,.45,"coal")
        for h in (7.478,7.593,7.706):
            box(.453,.193,h,.034,1.27,.032,"coal")
        box(.059,-.675,7.503,.932,.451,.052,"sky")
        box(.513,-.675,7.291,.036,.451,.453,"sky")
        box(.536,-.675,7.113,.012,.451,.024,"navy")
        for x in (-4.09,0):
            box(x+1.385,-3.5,8.021,1.34,.3,.265,"oak")
            box(x+1.385,-3.34,8.021,1.04,.03,.212,"cream")
            for k in range(27):
                box(x+.921+.0357*k,-3.317,8.021,.018,.02,.149,"coal")
elif rank == "96":
    # Purdue's triple-room gallery shows a timber ladder and metal upper rail.
    frame(-492.30,-70.20,.3454)
    x,y=-25.93,33.5
    for end in (-1,1):
        for side in (-1,1):
            box(x+side*.417,y+end*.98,5.228,.057,.058,2.126,"oak")
        for z in (4.99,5.287,5.584,5.881):
            box(x,y+end*.98,z,.815,.052,.071,"oak")
    for side in (-1,1):
        box(x+side*.404,y,5.772,.041,1.92,.085,"coal")
    for j in range(15):
        box(x,y-.9+j*.127,5.782,.82,.049,.038,"coal")
    box(x,y,5.898,.83,1.91,.178,"cream",radius=.045)
    box(x,y-.719,6.063,.605,.339,.152,"paper",radius=.058)
    box(x,y+.218,6.01,.843,1.405,.056,"navy",radius=.024)
    for dy in (-.844,.466):
        box(x-.434,y+dy,6,.027,.028,.445,"coal")
    for z in (6.065,6.21):
        box(x-.434,y-.189,z,.028,1.33,.029,"coal")
    for x in (-29.35,-26.05):
        journal(x+.27,36.54,4.93,"rust")
    box(-27.7,36.688,4.591,.979,.609,.853,"oak")
    for j in range(3):
        box(-27.7,36.37,4.341+j*.255,.922,.033,.231,"oak")
        for dx in (-.247,.247):
            box(-27.7+dx,36.339,4.35+j*.255,.124,.035,.024,"steel")

elif rank == "218":
    frame(0,0,math.degrees(math.atan2(.541647798,.840605533)))
    # Formal parlor in the contractor archive, with table lamps and volumes.
    for x,y in ((6.4,2.2),(10.5,1.6)):
        lamp(x,y,3.275)
        journal(x-.39,y-.165,3.275,"navy",-7)
    for j,z in enumerate((3.399,3.764,4.128,4.493)):
        for k in range(5+j%2):
            h=.21+.022*((j+2*k)%4)
            box(13.62,-3.81+.067*k,z+h/2,.182,.061,h,
                ("navy","rust","moss","walnut","cream")[(j+k)%5])
            box(13.525,-3.81+.067*k,z+.062,.009,.057,.012,"gold")
    journal(0,-5.6,3.295,"rust",9)

elif rank == "200":
    frame(-1138.0775,757.0302,math.degrees(math.atan2(-.60574477,.79565902)))
    # Service island, range side shelf and wall counter.
    for y in (26.31,27.36,28.48):
        box(5.11,y,1.002,.584,.733,.044,"oak",radius=.014)
        for h in range(3):
            box(4.87,y,1.714+.061*h,.37,.572,.061,"steel",radius=.02)
    for x in (2.04,2.65,3.25):
        for h in range(5):
            box(x,18.163,1.612+.025*h,.276,.263,.024,"cream",radius=.01)
elif rank == "86":
    frame(-429.3981,-163.1224,.2708)
    slots["timber"]=len(mesh.materials)
    mesh.materials.append(bpy.data.materials["SP_Timber_Espresso"])
    # West Russell elevation. Leave openings and brick gable clear.
    for y in (-6.75,-5.65,-4.55,-3.48,-1.22,-.04,1.12,3.38,4.52,6.78,7.72,9.98,11.01,11.93,14.28,15.36,16.46):
        box(-9.773,y,6.707,.085,.145,5.205,"timber")
    for z in (4.12,6.76,9.3):
        box(-9.784,4.70,z,.084,23.742,.144,"timber")
    for y in (-2.35,2.25,5.65,8.85,13.1):
        for sign in (-1,1):
            box(-9.794,y+sign*.436,4.55,.066,.089,1.246,"timber",angle=90,tilt=sign*47)
    for x in (3.24,5.21):
        for j in range(5):
            box(x,8.617,2.144+j*.027,.316,.318,.026,"cream",radius=.012)

elif rank == "92":
    # Historic long dining tables and the chapter's photographed snack service.
    for x in (-399.5,-394.2,-388.9):
        for y in (48.76,50.04):
            box(x,y,1.38,.376,.741,.04,"walnut")
            for k in range(3):
                for j in range(4):
                    box(x-.109+.109*k,y-.242+.163*j,1.43,.094,.125,.06,
                        ("gold","cream","rust")[(k+j)%3],radius=.014)
    for y in (59.35,60.59):
        box(-399.17,y,1.524,.81,.58,.048,"oak")
        box(-399.18,y,1.554,.39,.374,.012,"cream")
    for x,y in [(-395.22,78.425),(-401,75.75),(-393.35,75.75),(-380.67,78.425),
                (-386.35,75.75),(-394.67,48.975),(-402.35,44.8),(-392.1,58.15),(-392.1,64.85)]:
        journal(x+.093,y+.116,4.85,"teal",-6)
    for dx in (-1,.95):
        journal(-396.8+dx,77.52,1.36,"navy",9)

elif rank == "131":
    # The red gathering room opens through French doors to a much darker blue lounge.
    for mat, rgb in (("LCC_Wall_CoralRed",(.39,.04,.024,1)),("LCC_Wall_CobaltNavy",(.012,.037,.082,1)),
                     ("LCC_Walnut_Hardwood",(.14,.053,.023,1))):
        m=bpy.data.materials[mat]
        m.diffuse_color=rgb
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED' and not n.inputs["Base Color"].is_linked:
                    n.inputs["Base Color"].default_value=rgb
    for x,y,z in [(-337.7,181,1.49),(-332.63,180.52,1.79)]:
        journal(x,y,z,"teal",6)
        journal(x-.048,y-.024,z+.03,"rust",-5)
    # Flower clusters on the garden edge in Purdue's summer garden image.
    palette.update(marigold="f89016",leaf="33843d")
    for cx in (-331.61,-327.39):
        box(cx,183.87,.042,2.62,.718,.084,"walnut")
    for j in range(32):
        x=(-332.79 if j<16 else -328.57)+(j%16)*.157
        y=183.78+math.sin(j*1.7)*.176
        h=.46+.18*math.sin(j*.78)
        box(x,y,h*.5,.019,.022,h,"leaf")
        for k in range(4):
            t=k*math.pi/2
            box(x+.063*math.cos(t),y+.063*math.sin(t),h*.61,.171,.068,.031,"leaf",90*k,tilt=-32)
            box(x+.034*math.cos(t),y+.034*math.sin(t),h,.064,.057,.046,"marigold" if j%3 else "gold",90*k)
        box(x,y,h+.021,.048,.048,.04,"walnut")
elif rank == "106":
    # Workstations on the long upper floor counters, with articulated displays.
    furniture=bpy.data.objects["LSPS_Int_Furn"]
    for f in furniture.data.polygons:
        if f.normal.z<.99 or f.area<7 or furniture.data.materials[f.material_index].name!="LSPS_Lab_Epoxy":
            continue
        x,y,z=furniture.matrix_world @ f.center
        if abs(z-4.71)>.01:
            continue
        frame(x,y,-.773)
        for s in (-1,1):
            dx=1.49*s
            box(dx,-.324,z+.015,.283,.193,.03,"coal")
            box(dx,-.324,z+.162,.042,.048,.306,"steel")
            box(dx,-.371,z+.33,.534,.044,.323,"coal")
            box(dx,-.396,z+.33,.507,.009,.296,"sky")
            box(dx,-.402,z+.33,.33,.004,.22,"paper")
            box(dx,-.573,z+.016,.42,.16,.032,"coal")
            journal(dx+.507,-.469,z,"teal",4)
    slots["fixture"]=len(mesh.materials)
    mesh.materials.append(bpy.data.materials["LSPS_LED_Cool"])
    for x in (18.1,22.4):
        frame(x,-9.13,-.773)
        for y in (-1.65,1.65):
            box(0,y,7.345,1.17,.466,.065,"steel")
            box(0,y,7.301,1.04,.39,.024,"fixture")
    frame(-19.218,-8.592,-.773)
    for dx in (-2.3,1.21):
        box(dx,-.355,.926,.352,.18,.032,"coal")
        box(dx,-.344,1.061,.048,.045,.271,"steel")
        box(dx,-.376,1.262,.52,.046,.322,"coal")
        box(dx,-.403,1.262,.493,.01,.293,"sky")
        box(dx,-.563,.925,.39,.174,.03,"coal")

elif rank == "149":
    desks=bpy.data.objects["OWEN_Wing_Dorm_Furnishings"]
    slots["oak"]=len(mesh.materials)
    mesh.materials.append(bpy.data.materials["OWEN_Warm_Oak"])
    count=0
    for f in desks.data.polygons:
        if f.normal.z<.99 or desks.data.materials[f.material_index].name!="OWEN_Warm_Oak":
            continue
        if min(abs(f.area-.56*w) for w in (.84,1.02))>.0001:
            continue
        p=desks.matrix_world @ f.center
        if min(abs(p.z-z) for z in (-.3,2.4,5.2,8))>.001:
            continue
        count+=1
        frame(p.x,p.y,(-90 if p.x<(-39 if p.x<0 else 34) else 90)-.157)
        w=.81 if p.x>0 else .992
        for side in (-1,1):
            box(side*(w-.025)/2,-.164,p.z+.322,.025,.211,.644,"oak")
        box(0,-.261,p.z+.321,w,.017,.64,"oak")
        box(0,-.159,p.z+.439,w,.221,.026,"oak")
        for k,c in enumerate(("navy","rust","moss","gold")):
            box(.057+.046*k,-.163,p.z+.537,.044,.145,.169,c)
    assert count==720, count
elif rank == "185":
    # Hillenbrand's 49-inch hutch, 40-inch dresser and twin XL loft option.
    frame(-1126.4, -44.93)
    box(0,0,5.415,.028,.26,.326,"oak")
    for i, c in enumerate(("navy","gold","moss","rust","cream","coal","teal")):
        box(-.49+.058*i,0,5.252+.12+.01*(i%3),.053,.205,.24+.02*(i%3),c)
        box(-.49+.058*i,-.104,5.31,.043,.005,.016,"paper")
    journal(.33,-.31,4.696,"rust",-7)
    # Replace the low bed in this double with a loft over storage.
    tower = bpy.data.objects["HILL_Interior_Towers"]
    base = bmesh.new()
    base.from_mesh(tower.data)
    inside = set()
    for v in base.verts:
        x,y,z = tower.matrix_world @ v.co
        if -1129.48 < x < -1127.32 and -49.43 < y < -48.37 and 3.88 < z < 4.96:
            inside.add(v)
    # Delete only complete components to preserve floor and wall surfaces.
    boundary = [v for v in inside if any(e.other_vert(v) not in inside for e in v.link_edges)]
    while boundary:
        v = boundary.pop()
        if v in inside:
            inside.remove(v)
            boundary.extend(e.other_vert(v) for e in v.link_edges)
    print("Replaced bed vertices",len(inside))
    bmesh.ops.delete(base,geom=list(inside),context="VERTS")
    base.to_mesh(tower.data)
    base.free()
    # Open the west tower's solid placeholder core, preserving the slab finishes.
    # Use the existing landing elevations. Stair arrangement is inferred.
    base = bmesh.new()
    base.from_mesh(tower.data)
    world = tower.matrix_world
    inverse = world.inverted()
    removed, slabs = set(), []
    for f in base.faces:
        if f.normal.z < .99 or f.calc_area() < 10:
            continue
        p = [world @ v.co for v in f.verts]
        x,y,z = min(v.x for v in p),min(v.y for v in p),p[0].z
        slab = abs(x+1129.68)<.005 and abs(y+64.85)<.005 and 3.7<z<23
        core = (abs(x+1125.59)<.005 and abs(y+60.045)<.005 or
                abs(x+1126.8)<.005 and abs(y+60.8)<.005)
        if not (core or slab):
            continue
        todo = list(f.verts)
        component = set()
        while todo:
            v = todo.pop()
            if v not in component:
                component.add(v)
                todo.extend(e.other_vert(v) for e in v.link_edges)
        assert len(component)==8
        removed.update(component)
        if slab:
            slabs.append(component)
    print("West stair slabs and core vertices",len(slabs),len(removed))
    assert (len(slabs),len(removed)) in ((14,176),(0,0))
    for comp in slabs:
        for x0,x1,y0,y1 in ((-1129.68,-1125.54,-64.85,-50.84),
                            (-1121.1,-1115.9,-64.85,-50.84),
                            (-1125.54,-1121.1,-64.85,-59.94),
                            (-1125.54,-1121.1,-56.75,-50.84)):
            geom = set(comp)
            for v in comp:
                geom.update(v.link_edges)
                geom.update(v.link_faces)
            copy = bmesh.ops.duplicate(base,geom=list(geom))
            for v in copy["geom"]:
                if isinstance(v,bmesh.types.BMVert):
                    p = world @ v.co
                    v.co = inverse @ Vector((x0 if p.x < -1123 else x1,
                                             y0 if p.y < -58 else y1,p.z))
    # Re-seat both ground-level door pairs on the north face of the new core.
    for v in base.verts:
        p = world @ v.co
        if -1125.7 < p.x < -1121.3 and -58.61 < p.y < -58.42 and .04 < p.z < 2.30:
            p.y += 1.96
            p.x += .27
            v.co = inverse @ p
    bmesh.ops.delete(base,geom=list(removed),context="VERTS")
    base.to_mesh(tower.data)
    base.free()
    frame(-1121.1,-58.345)
    levels = [.044]+[3.89+3.1*k for k in range(7)]
    for side in (-1,1):
        box(-2.22,1.64*side,12.67,4.64,.09,25.26,"cream")
    box(-4.49,0,12.67,.10,3.19,25.26,"cream")
    for floor,(z0,z1) in enumerate(zip(levels,levels[1:])):
        mid = (z0+z1)/2
        box(-3.72,0,mid-.075,1.44,3.19,.15,"steel")
        box(-4.428,0,mid+1.45,.024,1.48,.48,"teal")
        box(-4.41,0,mid+1.45,.025,.95,.14,"paper")
        n = 11 if floor==0 else 9
        rise = (mid-z0)/n
        for side in (-1,1):
            for k in range(n):
                x = -3*(k+.5)/n
                z = z0+(k+1)*rise if side<0 else z1-k*rise
                box(x,side*.84,z-rise/2,3/n,1.50,rise,"cream")
                box(x,side*.84,z-.018,3/n,1.5,.036,"walnut")
                if k%2==0:
                    box(x,side*.11,z+.45,.031,.035,.90,"steel")
            box(-1.5,side*.11,(mid+(z0 if side<0 else z1))/2+.9+rise/2,
                math.hypot(3,mid-z0),.055,.052,"coal",
                tilt=-side*math.degrees(math.atan2(mid-z0,3)))
    frame(-1128.66,-48.9)
    box(0,0,4.30,1.016,.59,.768,"oak")
    for k in range(3):
        z=4.062+.244*k
        box(0,.298,z,1,.028,.233,"oak",radius=.009)
        box(0,.316,z+.039,.154,.018,.032,"walnut",radius=.008)
    journal(-.26,.04,4.684,"navy",12)
    journal(.19,.04,4.684,"teal",-4)
    frame(-1128.4,-48.9)
    for x in (-1.04,1.04):
        for y in (-.44,.44):
            box(x,y,4.828,.07,.07,1.83,"oak")
        for k in range(6):
            box(x,0,4.11+.295*k,.045,.83,.085,"oak")
    for y in (-.42,.42):
        box(0,y,5.425,2.02,.043,.104,"coal")
    for k in range(19):
        box(-.97+.107*k,0,5.46,.065,.805,.032,"steel")
    box(0,0,5.556,2,.89,.16,"cream",radius=.046)
    box(.23,0,5.666,1.52,.92,.06,"teal",radius=.025)
    box(-.754,0,5.704,.43,.69,.14,"paper",radius=.067)
    for x in (-.93,.39):
        box(x,.468,5.68,.028,.032,.43,"steel")
    for z in (5.77,5.89):
        box(-.27,.468,z,1.35,.035,.032,"steel")
    for x,c in ((.46,"navy"),(.52,"gold"),(.58,"navy")):
        box(x,0,5.7,.054,.91,.009,c)
    # Serving spoons, clipped labels and texture across the inset food pans.
    for x,y,step,rotation in ((-1091.16,-58.836,-1.092,0), (-1080.44,-62.036,1.008,180),
                              (-1086.664,-68.76,1.092,90)):
        for i,c in enumerate(("gold","rust","moss","rust")):
            if rotation == 90:
                frame(x+i*step,y,rotation)
            else:
                frame(x,y+i*step,rotation)
            for k in range(20):
                box(-.146+.072*(k%5),-.202+.13*(k//5),1.018,.065,.112,
                    .019+.008*(k%4),c,angle=13*(k%3))
            box(.07,0,1.058,.114,.075,.025,"steel",radius=.012)
            box(.214,0,1.108,.23,.029,.024,"coal",tilt=-23)
            box(.28,.25,1.17,.015,.016,.407,"steel")
            box(.28,.25,1.386,.016,.215,.129,"coal")
            box(.29,.25,1.386,.005,.197,.108,"paper")
            for dz in (0,.028):
                box(.294,.25,1.385+dz,.004,.135,.008,"walnut")
elif rank == "212":
    frame(0,0,24.4188)
    # Delta Iota's current address monument and light masonry behind it.
    brick = bpy.data.materials["Mat_Ext_DarkBrick"]
    brick.diffuse_color = (.79,.68,.60,1)
    shader = brick.node_tree.nodes["Brick Texture"]
    for key, color in zip(("Color1","Color2","Mortar"),
                          ((.78,.66,.58,1),(.68,.57,.5,1),(.58,.48,.42,1))):
        shader.inputs[key].default_value = color
    for key in ("BronzeRib","BronzeSteel"):
        mat = bpy.data.materials["Mat_Ext_"+key]
        ramp = mat.node_tree.nodes["Color Ramp"].color_ramp
        for stop, color in zip(ramp.elements,((.21,.107,.068,1),(.38,.21,.14,1))):
            stop.color = color
        mat.diffuse_color = (.32,.16,.1,1)
    box(6.05,19.92,.175,2.35,.64,.35,"cream",radius=.025)
    box(6.05,19.92,.98,2.25,.46,1.26,"cream",radius=.016)
    box(6.05,19.92,1.63,2.34,.54,.065,"paper",radius=.016)
    box(6.05,20.155,.704,1.78,.012,.009,"walnut")
    for j,(label,z,h) in enumerate((("GAMMA PHI BETA",1.21,.161),("DELTA IOTA CHAPTER",.976,.090),
                                     ("810 DAVID ROSS ROAD",.515,.104))):
        key = "Delta Iota monument "+str(j)
        if key in collection.objects:
            bpy.data.objects.remove(collection.objects[key],do_unlink=True)
        font = bpy.data.curves.new(key,"FONT")
        font.body, font.size, font.align_x, font.extrude = label,h,'CENTER',.006
        font.space_character = 1.15
        finish_slot("coal")
        font.materials.append(bpy.data.materials["Campus finish coal"])
        sign = bpy.data.objects.new(key,font)
        collection.objects.link(sign)
        sign.matrix_world = (pose @ Matrix.Translation((6.05,20.16,z)) @
                             Matrix.Rotation(math.pi,4,'Z') @ Matrix.Rotation(math.pi/2,4,'X'))
    for x in (4.54,7.58,8.33,9.04):
        for k in range(21):
            a = k*2.4
            box(x+.135*math.cos(a),20+.135*math.sin(a),.205,.048,.032,
                .45+.045*(k%4),"gold" if k%3==0 else "moss",math.degrees(a),tilt=24+k%5*7)
    for x in (-6.8,-4.8):
        journal(x,12.48,.86,"navy",7)
        journal(x,13.35,.86,"rust",-14)
    for level in (0,3.48):
        for x in (-8.17,8.17):
            for y in (-15.503,-10.42,-9.58,-5.42,5.42,9.58,10.42,15.507):
                journal(x-.22,y,4.32+level,"teal" if y>0 else "navy",8)
                journal(x-.24,y,4.35+level,"gold",-4)
                box(x+.08,y,4.355+level,.095,.09,.07,"rust",radius=.012)
    # Low returns, dark planting bed and trimmed shrubs flanking the limestone.
    box(6.45,19.93,.033,5.32,1.31,.066,"walnut")
    for x,w in ((4.39,1.08),(8.06,1.68)):
        box(x,19.75,.32,w,.27,.64,"cream")
        box(x,19.75,.66,w+.04,.32,.045,"paper")
    palette.update(leaf="476039",shade="304525",sage="647c4c")
    for x in (4.37,7.64,8.48):
        for k in range(25):
            a = k*2.4
            r = .31*math.sqrt(k/25)
            center = Vector((x+r*math.cos(a),20.26+r*math.sin(a),.24+.29*math.sqrt(1-(r/.31)**2)))
            slot = finish_slot(("leaf","shade","sage")[k%3])
            vertices = bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.17,
                       matrix=pose @ Matrix.Translation(center))["verts"]
            for v in vertices:
                for f in v.link_faces:
                    f.material_index = slot
    for z in (3.57,7.05):
        for x in (-5.22,5.22):
            for y in (-12.96,-7.5,7.5,12.96):
                for k in (-1,1):
                    for offset,width,c in ((.9,.038,"navy"),(.83,.023,"gold")):
                        box(x,y+k*offset,z+.003,3.76,width,.006,c)
                for i in range(-4,5):
                    box(x+i*.38,y,z+.003,.126,.126,.006,"gold",angle=45)
elif rank == "110":
    # Brill 40-inch desktop organizer and 36-inch three-drawer unit.
    for z in (5.43,8.69):
        for left,right in ((-39.92,-35.23),(-33.17,-28.43),(-19.57,-13.88)):
            for x,side in ((left,1),(right,-1)):
                frame(x,-28.65)
                for offset in (-.494,.494):
                    box(offset,-.178,z+.306,.028,.305,.612,"oak")
                for h in (.347,.604):
                    box(0,-.178,z+h,.97,.305,.022,"oak")
                box(0,-.323,z+.306,.98,.018,.612,"walnut")
                for j,c in enumerate(("gold","teal","navy","cream","rust","sky")):
                    u=side*(.42-.051*j)
                    box(u,-.16,z+.466,.046,.19,.217,c)
                    box(u,-.063,z+.403,.039,.006,.013,"paper")
                box(0,.19,z-.074,.52,.38,.026,"walnut")
                box(0,.383,z-.056,.52,.026,.058,"oak")
                if z==5.43 and x in (-35.23,-33.17):
                    continue
                frame(x+side*.59,-26.89)
                box(0,0,z-.39,.914,.61,.762,"oak")
                for k in range(3):
                    box(0,.311,z-.16-.22*k,.866,.022,.208,"oak")
                    box(0,.327,z-.108-.22*k,.23,.018,.019,"walnut")
                journal(.17,0,z-.009,"rust" if side==1 else "teal",9*side)
    # Fill out the existing Third Street tree crowns and planting strip.
    frame()
    palette.update(spring="80954d",leaf="59763b",olive="768444")
    for x in (-31.5,-11):
        for i in range(31):
            a = 2.4*i
            r = 1.72*math.sqrt(i/31)
            p = Vector((x+r*math.cos(a),-36.8+r*math.sin(a),7.62-r*.68+.34*math.sin(a*4)))
            mat = finish_slot(("leaf","spring","olive")[i%3])
            verts = bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.76+.09*(i%4),
                                                matrix=Matrix.Translation(p))["verts"]
            for v in verts:
                for f in v.link_faces:
                    f.material_index=mat
    for x,n in ((-35.97,18),(-15,16)):
        for k in range(n):
            for j in range(6):
                box(x+.52*k+.09*math.cos(j),-35+.12*math.sin(j),.346,.065,.055,
                    .39+.065*(j%3),"spring" if j%2 else "leaf",j*60,tilt=27)
    palette["diffuser"] = "fff3df"
    lighting = mesh.materials[finish_slot("diffuser")].node_tree.nodes["Principled BSDF"]
    lighting.inputs["Emission Color"].default_value = (1,.92,.82,1)
    lighting.inputs["Emission Strength"].default_value = 4
    for z in (7.55,10.81):
        for x in (-39,-35.8,-32.6,-29.4,-26.2,-23,-19.8):
            box(x,-22.17,z,.98,.29,.08,"steel")
            box(x,-22.17,z-.045,.91,.23,.015,"diffuser")
    # A paired semi-suite on level 2. Free the inner bed footprints for
    # the shared bath, retaining four sleeping places on bunk frames.
    for ob in collection.all_objects:
        if not (ob.name=="PKRW_Interior_L2_Space" or ob.name.startswith("Refinement Parker suites")):
            continue
        part = bmesh.new()
        part.from_mesh(ob.data)
        world = ob.matrix_world
        inv = world.inverted()
        removed = set()
        visited = set()
        for v in part.verts:
            if v in visited:
                continue
            p = world @ v.co
            if not (-36<p.x<-32 and -29.5<p.y<-23.46 and 4.61<p.z<7.75):
                continue
            group = set()
            todo = [v]
            while todo:
                u = todo.pop()
                if u not in group:
                    group.add(u)
                    todo.extend(e.other_vert(u) for e in u.link_edges)
            visited.update(group)
            points = [world @ v.co for v in group]
            lo,hi = [Vector(tuple(fn(p[k] for p in points) for k in range(3))) for fn in (min,max)]
            c = (lo+hi)/2
            if abs(c.x+34.2)<.01 and hi.y-lo.y>5 and hi.z-lo.z>2:
                for u in group:
                    p = world @ u.co
                    if p.y>-27:
                        p.y = -26.98
                        u.co = inv @ p
            elif -35.8<c.x<-32.6 and -26.52<c.y<-23.6 and 4.64<c.z<7.5 and hi.x-lo.x<1.4:
                removed.update(group)
        bmesh.ops.delete(part,geom=list(removed),context="VERTS")
        part.to_mesh(ob.data)
        part.free()
    for x,side in ((-40.02,1),(-28.33,-1)):
        frame(x,-25.1)
        for y in (-1.03,1.03):
            for u in (-.46,.46):
                box(u,y,5.72,.062,.065,2.12,"oak")
            for step in range(7):
                box(0,y,4.88+.29*step,.89,.052,.075,"oak")
        box(0,0,6.16,.942,2,.094,"coal")
        box(0,0,6.3,.91,1.984,.184,"paper",radius=.052)
        box(0,-.26,6.424,.924,1.477,.07,"teal",radius=.023)
        box(0,.721,6.46,.69,.373,.14,"cream",radius=.06)
        for y in (-.38,.92):
            box(side*.47,y,6.45,.044,.033,.55,"steel")
        for z in (6.58,6.72):
            box(side*.47,.27,z,.035,1.36,.036,"steel")
    frame(-34.2,-23.48)
    box(0,-1.76,4.68,2.76,3.52,.04,"cream")
    box(0,-3.5,6.15,2.82,.10,3,"cream")
    for side in (-1,1):
        box(side*1.37,-.475,6.15,.10,.95,3,"cream")
        box(side*1.37,-2.73,6.15,.10,1.54,3,"cream")
        box(side*1.37,-1.455,7.215,.10,1.01,.87,"cream")
        for y in (-.95,-1.96):
            box(side*1.37,y,5.74,.16,.055,2.12,"oak")
        x=side*.57
        box(x,-.315,5.093,1.12,.59,.786,"oak")
        box(x,-.316,5.512,1.135,.621,.059,"paper")
        box(x,-.36,5.546,.57,.335,.024,"steel")
        box(x,-.36,5.56,.517,.298,.01,"cream")
        box(x,-.36,5.569,.046,.046,.008,"steel")
        box(x,-.11,5.64,.036,.033,.2,"steel")
        box(x,-.183,5.728,.036,.174,.032,"steel")
        box(x,-.046,6.2,.98,.05,.98,"walnut")
        box(x,-.079,6.2,.92,.023,.92,"steel")
        box(x,-.112,6.77,.895,.072,.07,"diffuser")
        for offset in (-.26,.26):
            box(x+offset,-.62,5.1,.507,.032,.70,"oak")
            box(x+offset,-.647,5.28,.15,.023,.022,"steel")
    box(.68,-2.86,4.75,1.22,1.12,.10,"paper")
    box(.04,-2.8,5.95,.08,1.3,2.5,"cream")
    box(.68,-3.36,6.58,.16,.18,.085,"steel")
    box(.68,-2.21,6.74,1.29,.034,.034,"steel")
    for k in range(10):
        box(.16+.043*k,-2.21+.025*(-1)**k,5.79,.05,.068,1.89,"teal")
    box(-.64,-3.265,5.14,.521,.22,.87,"paper",radius=.045)
    box(-.64,-2.9,4.93,.441,.61,.46,"paper",radius=.085)
    box(-.64,-2.9,5.176,.474,.633,.047,"cream",radius=.022)
    for side in (-1,1):
        # Open sliding panels and tracks on the bedroom sides of the bath.
        box(side*1.466,-1.98,6.832,.075,2.17,.065,"steel")
        box(side*1.466,-2.496,5.74,.048,1.04,2.09,"oak")
        box(side*1.511,-2.09,5.67,.041,.042,.235,"steel")
elif rank == "72":
    frame(353.5739,-150.7012,-1.688)
    # 308 North frontal view: limestone rakes and a small apex vent.
    for s in (-1,1):
        box(17.79+1.86*s,-1.532,10.51,4.88,.175,.151,"cream",tilt=s*39.97)
        box(17.79+3.77*s,-1.535,8.97,.36,.231,.18,"cream")
    box(17.79,-1.53,11.14,.37,.165,.525,"cream")
    for k in range(5):
        box(17.79,-1.622,10.98+.077*k,.245,.024,.051,"walnut")
    # The room photograph shows flush troffers, tile and a carved table.
    for ob in list(collection.all_objects):
        if (ob.name.startswith(("Fitout Detail Felt runner","Fitout Detail Cross runner","Milk glass","Billiard shade","Pendant chain"))
            or ob.name in {f"{part}.{i:03d}" for part in ("Stem","Shade","Rim") for i in (12,13,14)}):
            bpy.data.objects.remove(ob,do_unlink=True)
    palette.update(diffuser="f5f7ff",espresso="40261f",screen="13151d")
    panel = mesh.materials[finish_slot("diffuser")].node_tree.nodes["Principled BSDF"]
    panel.inputs["Emission Color"].default_value=(.96,.97,1,1)
    panel.inputs["Emission Strength"].default_value=4.5
    for x in (15.6,18.04,20.48):
        for y in (1.06,3.5,5.94):
            box(x,y,3.107,.605,.604,.037,"steel")
            box(x,y,3.082,.566,.566,.017,"diffuser")
    for i,x in enumerate((16,19.7)):
        key = "Billiards recessed fill "+str(i)
        if key in collection.objects:
            bpy.data.objects.remove(collection.objects[key],do_unlink=True)
        area=bpy.data.lights.new(key,"AREA")
        area.energy,area.size=145,3.1
        light=bpy.data.objects.new(key,area)
        collection.objects.link(light)
        light.location=pose @ Vector((x,2.93,3.045))
    for name in ("billiards table","pool side rail","pool end rail","billiard leg"):
        for ob in collection.all_objects:
            if ob.name.split('.')[0]==name:
                ob.data.materials[0]=mesh.materials[finish_slot("espresso")]
    for x in (16.8,18.8):
        for y in (3.55,4.45):
            for z,w,h in ((.91,.175,.11),(1.04,.112,.16),(1.17,.16,.12),
                          (1.29,.196,.135),(1.42,.137,.155),(1.525,.21,.067)):
                box(x,y,z,w,w,h,"espresso",angle=9)
            box(x,y,1.54,.219,.219,.019,"oak")
    for side in (-1,1):
        for z in (1.59,1.716):
            box(17.8,4+.657*side,z,2.48,.038,.025,"walnut")
        for k in range(7):
            box(16.86+.313*k,4+.62*side,1.89,.025,.025,.008,"cream",45)
    # When looking toward the street the television is on the east wall.
    box(21.21,3.15,2.465,.17,1.97,1.104,"coal")
    box(21.116,3.15,2.465,.02,1.91,1.05,"screen")
    box(21.163,3.66,1.691,.017,.013,.508,"coal")
    for y in (1.35,3.66,5.72):
        box(21.183,y,1.41,.024,.109,.152,"cream")
        for z in (1.385,1.435):
            box(21.167,y,z,.015,.027,.021,"steel")
    for k in range(8):
        box(17.79,-1.195,1.72+.108*k,3.56,.044,.012,"oak")
    for x in (16.61,17.79,18.97):
        box(x,-1.19,1.845,.034,.056,1.78,"walnut")
    for light in collection.all_objects:
        if light.type=="LIGHT" and 367<light.location.x<375 and -152<light.location.y<-143 and light.location.z<3.4:
            light.visible_camera=False
            light.visible_glossy=False
    for side in (-1,1):
        x=17.79+side*2.72
        box(x,-1.175,2.485,1.648,.066,1.327,"cream")
        box(x,-1.137,1.338,1.648,.11,.999,"oak")
        for h in (.906,1.74,1.835):
            box(x,-1.047,h,1.658,.08,.064,"oak")
        for dx in (-.78,0,.78):
            box(x+dx,-1.054,1.324,.06,.075,.791,"oak")
    for y in (.17,1.13):
        box(21.124,y,2.29,.125,.05,1.41,"walnut")
    for z in (1.88,2.29,2.94):
        box(21.12,.65,z,.13,1.02,.065,"walnut")
    for k in range(5):
        box(21.055,.31+k*.16,2.4,.025,.025,1.15,"oak")
    for k in range(12):
        box(14.55+.6*k,2.63,.824,.006,7.45,.005,"steel")
        box(17.85,-.88+.6*k,.824,6.92,.006,.005,"steel")
    for x in (14.25,21.35):
        box(x,3.0,2.495,.101,7.395,1.323,"cream")
        box(x,-.9,2.495,.101,.45,1.323,"cream")
    for x in (14.64,20.94):
        box(x,-1.103,2.48,.47,.066,1.326,"cream")
        box(x,-1.097,1.335,.47,.111,1.023,"oak")
    # White returns under the rake and a narrow reveal around the arched bay.
    for x in (15.885,19.695):
        box(x,-1.592,1.812,.076,.09,1.739,"cream")
    for i in range(16):
        a,b = -1+i/8,-1+(i+1)/8
        dz = .315*(a*a-b*b)
        box(17.79+.925*(a+b),-1.591,2.978-.1575*(a*a+b*b),
            math.hypot(.23125,dz)+.004,.095,.082,"cream",
            tilt=-math.degrees(math.atan2(dz,.23125)))
    # North dining hall. Retain the shell openings, line the reveals and
    # restore the pale plaster band seen above the oak dado.
    box(17.8,2.65,3.18,7.11,7.59,.042,"cream")
    box(31.2,12.2,3.18,18.91,4.27,.043,"cream")
    box(31.2,14.377,2.862,18.98,.069,.553,"cream")
    last=21.7
    for x,w in ((24.8,1.02),(28.4,2),(32.3,2),(36.2,2),(39.2,1.02)):
        left=x-w/2
        box((last+left)/2,14.368,2.18,left-last,.076,.836,"cream")
        for s in (-1,1):
            box(x+s*w/2,14.312,2.17,.068,.105,.816,"oak")
        box(x,14.301,2.571,w+.116,.11,.089,"oak")
        box(x,14.288,2.3,w,.078,.048,"walnut")
        box(x,14.288,2.166,.054,.078,.802,"walnut")
        last=x+w/2
    box(40.23,14.37,2.18,1.032,.074,.836,"cream")
    box(31.2,14.264,1.781,18.98,.183,.054,"oak")
    for j in range(7):
        box(22.8+2.44*j,12.225,3.11,.575,.575,.019,"diffuser")
    for x in (23.2,27,30.8,34.6,38.4):
        box(x+.31,13,1.77,.229,.17,.21,"walnut")
        box(x+.31,13,1.881,.223,.163,.015,"steel")
        box(x+.31,13,1.922,.103,.026,.082,"paper",tilt=12)
    for i,x in enumerate((24,30,36.5)):
        key = "Dining room ceiling fill "+str(i)
        if key in collection.objects:
            bpy.data.objects.remove(collection.objects[key],do_unlink=True)
        area = bpy.data.lights.new(key,"AREA")
        area.energy,area.size = 205,3.7
        light = bpy.data.objects.new(key,area)
        collection.objects.link(light)
        light.location = pose @ Vector((x,12.2,3.06))
    box(40.839,12.2,2.472,.08,4.18,1.384,"cream")
    box(40.825,12.2,1.298,.094,4.18,.946,"oak")
    for y in (11.28,13.25):
        box(40.76,y,2.43,.061,.847,.668,"walnut")
        box(40.717,y,2.43,.031,.762,.581,"paper")
        box(40.696,y,2.43,.014,.645,.475,"sky")
        box(40.685,y,2.31,.016,.645,.24,"moss")
        box(40.671,y,2.408,.015,.32,.206,"rust")
        for j in range(3):
            box(40.66,y-.115+.115*j,2.42,.01,.057,.106,"cream")
elif rank == "129":
    # Windsor's 48-inch study desks have a divided, open-backed bookcase.
    angle = math.degrees(.0050904)
    frame(-595.416,-134.392,angle)
    journal(-.36,-6.625,1.7,"navy",8)
    journal(-.37,-6.615,1.731,"gold",-6)
    journal(.387,-6.47,1.7,"rust",-13)
    for x in (-.72,.72):
        journal(x,-4.5,5.63,"teal",7)
    # Low plantings flanking the oriel. Keep the central stair clear.
    palette.update(fern="5a7336",privet="364e27",lime="8b9c52")
    for side in (-1,1):
        for k in range(30):
            x=side*(2.42+.127*k)
            p = Vector((x,1.83+.18*math.cos(3*k),.34+.082*math.sin(k)))
            idx = finish_slot(("fern","lime","privet")[k%3])
            verts=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.257,
                                             matrix=pose @ Matrix.Translation(p))["verts"]
            for v in verts:
                for f in v.link_faces:
                    f.material_index=idx
    foyer = pose.copy()
    for side in (-1,1):
        o = foyer @ Vector((side*5.4025,-6.661,0))
        frame(o.x,o.y,angle-side*45)
        # Move each complete desk and chair assembly away from the entry.
        furniture = bpy.data.objects["Shealy_Interior_Furniture"]
        local = pose.inverted() @ furniture.matrix_world
        room = pose.copy()
        for s,destination,direction,start,end in ((5.7,4.91,-1,4.98,6.38),(8.3,9.09,1,7.59,9.04)):
            move = (Matrix.Translation((side*destination,2.84,0)) @
                    Matrix.Rotation(side*direction*math.pi/2,4,'Z') @
                    Matrix.Translation((-side*s,-1.65,0)))
            part = bmesh.new()
            part.from_mesh(furniture.data)
            visited = set()
            for v in part.verts:
                if v in visited:
                    continue
                x,y,z = local @ v.co
                if not (start<side*x<end and 1.24<y<2.43 and 4.83<z<6.4):
                    continue
                todo,group=[v],set()
                while todo:
                    u=todo.pop()
                    if u not in group:
                        group.add(u)
                        todo.extend(e.other_vert(u) for e in u.link_edges)
                visited.update(group)
                if all(start<side*x<end and 1.24<y<2.43 and 4.83<z<6.4
                       for x,y,z in (local @ u.co for u in group)):
                    transform = local.inverted() @ move @ local
                    for u in group:
                        u.co = transform @ u.co
            part.to_mesh(furniture.data)
            part.free()
            pose = room @ move
            x = side*s
            for dx in (-.583,.583):
                box(x+dx,1.49,5.977,.029,.307,.814,"oak")
            for z in (6.034,6.364):
                box(x,1.49,z,1.166,.304,.025,"oak")
            box(x,1.49,6.2,.024,.30,.307,"oak")
            box(x,1.354,6.205,1.15,.021,.31,"walnut")
            for i,c in enumerate(("navy","gold","rust","teal","cream","moss")):
                u=x-.516+i*.062
                h=.212+.021*(i%4)
                box(u,1.491,6.047+h/2,.058,.194,h,c)
                box(u,1.59,6.104,.05,.004,.016,"paper")
        pose = room
        # Rehang the small framed prints over the beds, clear of the bookcases.
        for v in furniture.data.vertices:
            p = local @ v.co
            if 6.1 < p.z < 7.03 and 2.62 < p.y < 3.58 and (
                9.43 < side*p.x < 9.56 or 4.44 < side*p.x < 4.57
            ):
                p.y += 1.29
                v.co = local.inverted() @ p
        for s,c in ((5.98,"gold"),(8.55,"cream")):
            for k in (-1,0,1):
                box(side*(s+.212+.063*k),4.35,5.584,.042,.879,.007,c)
elif rank == "162":
    # WRTV photograph: black two-post wayfinding panel with gold cap and base.
    frame(-830.4545,-51.4028,-1.572394)
    for x in (-1.8,-3.5,-5.2):
        box(x-.71,13.8,.015,1.688,2.25,.03,"cream")
    for j,y in enumerate((10.93,12.13)):
        box(-4.81,y,.415,.094,.094,.83,"coal")
    box(-4.81,11.53,1.17,.128,1.64,1.188,"coal")
    for z,h in ((.585,.076),(1.738,.165)):
        box(-4.81,11.53,z,.143,1.655,h,"gold")
    for z in (.891,1.14):
        box(-4.879,11.53,z,.013,1.516,.013,"paper")
    for i,(msg,h,z) in enumerate((("PURDUE UNIVERSITY",.091,1.71),("SMALLEY",.164,1.473),
                                  ("CENTER",.164,1.238),("University Residences",.116,.975),
                                  ("Dining & Culinary",.114,.724))):
        key = "Smalley approach "+str(i)
        if key in collection.objects:
            bpy.data.objects.remove(collection.objects[key],do_unlink=True)
        data=bpy.data.curves.new(key,"FONT")
        data.body,data.align_x,data.size,data.extrude=msg,"CENTER",h,.003
        data.materials.append(mesh.materials[finish_slot("coal" if i==0 else "paper")])
        ob=bpy.data.objects.new(key,data)
        collection.objects.link(ob)
        ob.matrix_world=(pose @ Matrix.Translation((-4.887,11.53,z)) @
                         Matrix.Rotation(-math.pi/2,4,'Z') @ Matrix.Rotation(math.pi/2,4,'X'))
    # Reception, housing information counter and conference room.
    for y in (15.99,18.10):
        box(7.57,y,1.31,.19,.35,.06,"walnut")
        for j in range(3):
            box(7.57,y+.093*(j-1),1.456,.027,.087,.234,("gold","cream","navy")[j])
            box(7.554,y+.093*(j-1),1.5,.005,.062,.015,"teal")
    for y in (16.75,18.05):
        box(8.28,y,.914,.22,.34,.028,"coal")
        box(8.23,y,1.052,.05,.056,.28,"steel")
        box(8.18,y,1.257,.04,.54,.31,"coal")
        box(8.205,y,1.257,.014,.507,.274,"sky")
    for j in range(5):
        x=3.46+.973*j
        for side in (-1,1):
            journal(x,4.3+side*.596,.94,("teal","gold","navy")[(j+side)%3],side*4)
            box(x+.14,4.3+side*.596,.946,.012,.139,.012,"coal",angle=4*side)
    # Desk at the window overlooking the north approach.
    journal(1.84,23.59,.90,"teal",-8)
    palette.update(turf="627944",hedge="405929",leaf="6d8a40")
    box(-3.42,10.63,.009,6.69,4.046,.018,"turf")
    box(-4.81,11.53,.027,.825,2.07,.021,"walnut")
    for i in range(5):
        for j in range(7):
            p=Vector((-.68+.165*math.sin(j*2.2),8.96+i*.72+.14*math.cos(j),.39+.127*math.sin(j)))
            mat=finish_slot("hedge" if j%2 else "leaf")
            for v in bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.256,
                                                 matrix=pose @ Matrix.Translation(p))["verts"]:
                for f in v.link_faces:
                    f.material_index=mat
    for y in (3.28,4.31,5.33):
        journal(12.79,y,4.60,"navy",6)
        journal(13.51,y,4.60,"teal",-5)
    box(13.15,4.3,4.635,.36,.289,.07,"coal")
    box(13.15,4.3,4.675,.269,.206,.015,"steel")
    for x in (3.49,4.58,5.67,6.76):
        for y in (3.65,4.95):
            journal(x,y,4.62,"navy",3)
elif rank == "176":
    # Delta Delta chapter's overhead and Littleton Street entrance photographs.
    # The FSCL header depicts a different, columned facade.
    frame(861.3872,-278.1862,-math.degrees(math.atan2(13.116,26.7125)))
    for material,colors in (
        ("SC_Brick",((.72,.53,.302),(.61,.423,.218),(.554,.417,.245))),
        ("SC_SlateRoof",((.405,.108,.065),(.286,.064,.039),(.111,.05,.039)))):
        mat=bpy.data.materials[material]
        mat.diffuse_color=(*colors[0],1)
        for key,c in zip(("Color1","Color2","Mortar"),colors):
            mat.node_tree.nodes["Brick Texture"].inputs[key].default_value=(*c,1)
    for name,c in (("SC_Leather",(.187,.021,.019,1)),("SC_SofaNavy",(.23,.028,.024,1))):
        m=bpy.data.materials[name]
        m.diffuse_color=c
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=c
    palette.update(beam="3b271e",tile="8a4233",stone="bc9e73",linen="ffdb99",brick="784235")
    # Lower the street-facing center peak toward the eaves between the paired gables.
    for name in ("Ext_Roof","Ext_Shell","Ext_Trim"):
        obj=bpy.data.objects[name]
        to_local=pose.inverted() @ obj.matrix_world
        world=to_local.inverted()
        for v in obj.data.vertices:
            p=to_local @ v.co
            if -.55<p.x<6.6 and 10.56<p.y<19.21 and 10.27<p.z<14.13:
                p.z -= 2.24*max(0,1-p.x/6.65)*min(1,(p.z-10.27)/3.42)
                if name!="Ext_Roof" and p.x<.5:
                    p.z = min(p.z,11.33-.489*abs(p.y-14.88))
                v.co=world @ p
    # Dark casements and contrasting brick edging around the front openings.
    for y,span in ((3.2,1.92),(7.4,1.92),(10.6,1.22),(19.16,1.22),(22.4,1.92),(26.55,1.92)):
        for z,h,w in ((2.25,1.86,span),(5.8,1.56,span-.15)):
            for s in (-1,1):
                box(-.121,y+s*(w/2+.058),z,.095,.102,h+.21,"beam")
                box(-.124,y,z+s*(h/2+.056),.105,w+.208,.098,"beam")
                for k in range(8):
                    box(-.095,y+s*(w/2+.172),z-h/2+.07+k*h/7.7,.077,.157,.064,"brick")
            for j in (-1,0,1):
                box(-.064,y+j*w/4,z,.055,.036,h,"beam")
            for j in (-1,1):
                box(-.063,y,z+j*h/6,.054,w,.039,"beam")
    # Canopy and upper balcony across the recessed central bay.
    box(-.68,14.88,6.94,1.46,8.08,.166,"beam")
    box(-.71,14.88,7.14,1.55,8.18,.131,"tile",tilt=-12)
    box(-.544,14.88,4.42,1.12,7.14,.15,"beam")
    for y in (11.43,18.33):
        box(-1.04,y,5.639,.14,.14,2.32,"beam")
    for j in range(42):
        box(-1.05,11.48+j*.166,4.944,.043,.039,.899,"beam")
    box(-1.049,14.88,5.422,.125,7.04,.095,"beam")
    for y in (13.02,16.74):
        box(-2.182,y,1.615,.135,.82,2.091,"beam")
        for j in range(5):
            box(-2.258,y-.324+j*.161,1.568,.04,.124,1.739,"walnut")
        for j in (-1,0,1):
            box(-2.17,y+.222*j,3.04,.09,.061,.814,"beam")
    # Great Hall fireplace with stone surround, checker hearth, panels and sconces.
    for x in (3.41,6.99):
        box(x,10.818,2.17,1.272,.109,3.029,"beam")
        for k in range(3):
            box(x-.39+.39*k,10.748,1.626,.351,.061,1.751,"walnut")
        box(x,10.665,2.73,.207,.185,.609,"coal")
        box(x,10.551,2.73,.164,.068,.525,"linen")
        for dz in (-.222,.222):
            box(x,10.51,2.73+dz,.211,.025,.032,"beam")
    for x in (4.31,6.09):
        for k in range(6):
            box(x,10.733,.817+.21*k,.342,.224,.199,"stone")
    for i in range(-6,7):
        u=i*.142
        box(5.2+u,10.723,2.534-.516*abs(u),.154,.222,.295,"stone",
            tilt=26 if i>0 else -26 if i<0 else 0)
    for i in range(16):
        for j in range(3):
            box(3.895+i*.174,10.41+j*.164,.721,.173,.163,.016,
                "coal" if (i+j)%2 else "paper")
    # Timber grid on the dining room end wall, leaving the kitchen passage clear.
    for y0,y1,n in ((23.37,25.27,2),(27.56,30.64,3)):
        for k in range(n+1):
            box(20.917,y0+(y1-y0)*k/n,2.167,.099,.083,3.014,"beam")
        for z in (1.52,2.24,2.96,3.59):
            box(20.915,(y0+y1)/2,z,.102,y1-y0,.082,"beam")
    for y in (23.82,29.42):
        box(20.855,y,3.287,.027,.545,.37,"steel")
        for k in range(7):
            box(20.835,y,3.16+.04*k,.024,.48,.018,"coal")
    # Edge planting and the carved stone at the chapter entrance.
    palette.update(hedge="375239",leaf="66814a",granite="aaa69a")
    for y0 in (4.33,18.64):
        box(-.92,y0+3.17,.048,1.71,7.68,.096,"walnut")
        for k in range(42):
            x=-.86+.34*math.cos(2.4*k)
            y=y0-.32+.171*k
            p=pose @ Matrix.Translation((x,y,.37+.16*math.sin(k)))
            idx=finish_slot("hedge" if k%3 else "leaf")
            for v in bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.37,matrix=p)["verts"]:
                for f in v.link_faces:
                    f.material_index=idx
    box(-2.23,11.46,.54,.57,1.44,1.08,"granite",radius=.082)
    for i,(title,z) in enumerate((("Sigma Chi",.61),("202 LITTLETON ST.",.365))):
        key="Littleton marker "+str(i)
        if key in collection.objects:
            bpy.data.objects.remove(collection.objects[key],do_unlink=True)
        data=bpy.data.curves.new(key,"FONT")
        data.body,data.size,data.align_x,data.extrude=title,(.145,.084)[i],"CENTER",.004
        data.materials.append(mesh.materials[finish_slot("beam")])
        ob=bpy.data.objects.new(key,data)
        collection.objects.link(ob)
        ob.matrix_world=(pose @ Matrix.Translation((-2.521,11.46,z)) @
                         Matrix.Rotation(-math.pi/2,4,'Z') @ Matrix.Rotation(math.pi/2,4,'X'))
    # Keep the plaster ceiling below the new center roof slopes.
    inner=bpy.data.objects["Int_Structure"]
    local=pose.inverted() @ inner.matrix_world
    back=local.inverted()
    for v in inner.data.vertices:
        p=local @ v.co
        if .34<p.x<2.15 and 12.4<p.y<17.36 and 10.53<p.z<10.62:
            p.z-=.394
            v.co=back @ p
elif rank == "71":
    # AAARCC dining photograph: the table really is round. The rectangular
    # mahogany meeting table belongs in the upstairs conference room.
    frame()
    palette.update(coral="de4635",yellow="edc842",leaf="6c9839",cyan="36aeb1",
                   pink="cc467a",umber="88552e")
    for k in range(9):
        x=-2.39+k*.37
        z=2.828+.014*(k-4)**2
        box(x,-2.898,z,.372,.012,.012,"coal",tilt=-math.degrees(math.atan(.028*(k-4)/.37)))
        box(x,-2.891,z-.16,.277,.013,.321,
            ("cyan","yellow","leaf","yellow","coral","cyan","yellow","pink","leaf")[k],tilt=6-k)
        for j in (-1,0,1):
            box(x+j*.048,-2.881,z-.15,.027,.005,.077-.024*abs(j),"navy",tilt=23*j)
        box(x,-2.881,z-.247,.144,.005,.012,"walnut")
    for j in range(6):
        x=-1.58+.266*j
        box(x,-3.248,1.459,.104,.098,.107,"cream",radius=.015)
        for k in range(5):
            box(x+.036*math.cos(k*1.26),-3.248+.036*math.sin(k*1.26),1.555,
                .028,.011,.17+.045*(k%3),"leaf",angle=k*72,tilt=32)
    # White radiator below the meeting-room window, with a low side table.
    for j in range(12):
        box(-2.78,2.04+.069*j,3.806,.126,.052,.565,"cream",radius=.016)
    for z in (3.64,3.99):
        box(-2.78,2.413,z,.064,.873,.052,"steel")
    box(-2.53,3.78,4.102,.187,.171,.16,"cream",radius=.018)
    for k in range(12):
        box(-2.53+.052*math.cos(k),3.78+.049*math.sin(k),4.257,.038,.014,.23,
            "leaf",angle=k*30,tilt=36)
    # Warm floor and deeper table colors in the reference photographs.
    for name,shade in (("AACC_Wood_Mahogany",(.198,.047,.028,1)),
                       ("AACC_Floor_Oak",(.318,.139,.052,1))):
        mat=bpy.data.materials[name]
        mat.diffuse_color=shade
        bsdf=next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
        if not bsdf.inputs["Base Color"].is_linked:
            bsdf.inputs["Base Color"].default_value=shade
elif rank == "95":
    frame(-445.138961,-113.036819,1.651927)
    # Tilt the packed photo prints and their complete frames together.
    centers=[(5.1,-.17,5),(6.07,-.09,-7),(7.03,-.22,8),(8.02,-.11,-3),
             (9.03,-.19,6),(5.435,-.78,-5),(6.42,-.75,9),(7.43,-.8,-6),(8.52,-.76,4)]
    for name in ("Int_Signage","Int_WoodTrim"):
        ob=bpy.data.objects[name]
        local=pose.inverted() @ ob.matrix_world
        inv=local.inverted()
        changed = set()
        for f in ob.data.polygons:
            p=local @ f.center
            if not (4.48<p.x<4.55 and 4.5<p.y<9.6 and -1.14<p.z<.41):
                continue
            y,z,roll=min(centers,key=lambda k: (k[0]-p.y)**2+(k[1]-p.z)**2)
            if math.hypot(y-p.y,z-p.z)>.07:
                continue
            axis=Vector((0,y,z))
            for j in f.vertices:
                v=ob.data.vertices[j]
                if v.index in changed:
                    continue
                v.co=inv @ (axis + Matrix.Rotation(math.radians(roll),3,"X") @ (local @ v.co-axis))
                changed.add(j)
        ob.data.update()
    palette.update(oxblood="592229",merlot="742d30")
    booth=bpy.data.materials["BSF_Booth_Oxblood"]
    booth.diffuse_color=(.105,.016,.022,1)
    shader=next(n for n in booth.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value=booth.diffuse_color
    shader.inputs["Roughness"].default_value=.31
    for x in (6.2,14.8):
        for y in (2.2,5.2,8.2):
            for side in (-1,1):
                for j in range(3):
                    box(x,y+side*.825,-1.174+j*.169,1.124,.13,.157,
                        "oxblood",radius=.034)
                for dx in (-.578,.578):
                    box(x+dx,y+side*.858,-1.259,.038,.119,1.005,"walnut")
                box(x,y+side*.86,-.762,1.192,.129,.044,"walnut")
            journal(x-.27,y+.063,-.98,"navy",7)
    journal(2.92,16.77,1.82,"gold",-6)
    journal(3.34,16.92,1.82,"navy",4)
    # The rear photograph shows bins and dark vertical downpipes.
    for x in (13.23,13.94,14.65):
        box(x,23.46,.52,.558,.593,.925,"coal",radius=.038)
        box(x,23.46,1.012,.634,.649,.083,"coal",radius=.027)
        for dx in (-.247,.247):
            box(x+dx,23.26,.11,.084,.175,.22,"coal",radius=.035)
    for x in (17.3,23.74):
        box(x,23.089,1.928,.106,.105,3.845,"walnut")
        for z in (.46,2.024,3.58):
            box(x,23.088,z,.143,.144,.046,"steel")
elif rank == "62":
    frame(0,0,-math.degrees(math.atan2(.77350129,.63379473)))
    # White balusters against the existing dark rails in the foyer photograph.
    for label in ("F1 Balusters","F2 Gallery spindles"):
        obj=bpy.data.objects[label]
        obj.data.materials[0]=mesh.materials[finish_slot("paper")]
    for k in range(48):
        box(-7.152+.137*k,-3.251,6.122,.027,.03,.985,"paper")
    # Gold chandelier drops and flower cluster on the central pedestal.
    for j in range(10):
        a=j*math.tau/10
        p=pose @ Matrix.Translation((-3.21+.14*math.cos(a),-7.75+.14*math.sin(a),2.421+.054*(j%3)))
        idx=finish_slot("paper" if j%4 else "cream")
        verts=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.108,matrix=p)["verts"]
        for v in verts:
            for f in v.link_faces:
                f.material_index=idx
    for k in range(12):
        a=k*math.pi/6
        x,y=-3.18+.52*math.cos(a),-7.3+.52*math.sin(a)
        box(x,y,5.569,.034,.034,.424,"gold")
        box(x,y,5.358,.069,.069,.125,"paper",radius=.032)
    # Side lamps and white framed panels on either side of the parlor fireplace.
    for x in (3.52,6.28):
        box(x,-3.465,1.392,.086,.086,.724,"gold")
        box(x,-3.465,1.059,.436,.422,.052,"walnut")
        box(x,-3.465,1.794,.496,.49,.056,"cream",radius=.022)
        box(x,-3.465,2.127,.043,.043,.61,"gold")
        box(x,-3.465,2.474,.394,.389,.386,"paper",radius=.063)
    for x in (4.13,5.67):
        box(x,-2.86,3.18,.116,.073,.548,"gold")
        box(x,-2.929,3.26,.15,.104,.293,"cream",radius=.039)
    for j,(x,y,z,power,size) in enumerate(((-3.5,-7.31,7.87,740,4.2),
              (-3.08,-4.76,5.23,385,3.3),(4.54,-7.15,4.96,535,4.4),
              (4.6,-4.04,4.94,274,2.8),(-11.41,-7.2,11.97,300,3.0))):
        key="KD ceiling illumination "+str(j)
        if key in collection.objects:
            bpy.data.objects.remove(collection.objects[key],do_unlink=True)
        area=bpy.data.lights.new(key,"AREA")
        area.energy,area.size=power,size
        ob=bpy.data.objects.new(key,area)
        collection.objects.link(ob)
        ob.location=pose @ Vector((x,y,z))
        ob.visible_camera=False
elif rank == "84":
    # Follow the actual seat geometry around the round tables.
    gallery = bpy.data.objects["BIDC_Interior_F1"]
    for face in gallery.data.polygons:
        p = gallery.matrix_world @ face.center
        if (abs(face.area-.121) > .003
                or abs(p.z-.82)>.01 or p.y > -11 or face.normal.z < .99):
            continue
        x = min((-7.9,1.3,5.9),key=lambda a:abs(p.x-a))
        frame(p.x,p.y,math.degrees(math.atan2(p.y+12.8,p.x-x)))
        box(.205,0,1.035,.065,.426,.49,"cream",radius=.03,tilt=8)
        for k in range(-6,7):
            box(.171,.027*k,1.07,.012,.009,.32,"steel",tilt=8)
        for a in range(0,360,72):
            t = math.radians(a)
            box(.147*math.cos(t),.147*math.sin(t),.146,.30,.032,.03,"steel",a)
            box(.28*math.cos(t),.28*math.sin(t),.103,.06,.04,.08,"coal",a,.016)
    frame()
    for x in (-7.9,1.3,5.9):
        journal(x-.23,-12.96,1.06,"teal",12)
        box(x+.08,-12.65,1.079,.36,.23,.038,"steel",radius=.012)
        box(x+.08,-12.54,1.21,.36,.024,.25,"coal",radius=.008)
        box(x+.08,-12.554,1.21,.33,.005,.21,"sky")
    for j in range(4):
        for s in (-1,1):
            box(-7.9+j*4.6+s,-12.63,3.98,.071,3.27,.054,"paper",s*25)
    for x,y in ((-8.1,-3.2),(-14.2,-6.4),(-5.8,2.2)):
        frame(x,y)
        box(0,0,1.08,.81,.71,.076,"coal",radius=.015)
        box(0,0,1.142,.725,.95,.05,"steel")
        for s in (-1,1):
            box(s*.33,0,1.31,.09,.46,.398,"gold",radius=.02)
            box(s*.33,-.25,1.36,.065,.043,.125,"coal")
        box(0,0,1.49,.77,.52,.158,"gold",radius=.028)
        box(0,-.266,1.49,.45,.018,.062,"coal")
        box(.04,-.06,1.19,.26,.83,.046,"oak")
        for j in range(4):
            box(-.64,.03,1.058+j*.032,.22,.68,.032,"oak" if j%2 else "cream",j*3)
        journal(.69,-.15,1.042,"rust")
elif rank == "61":
    frame(-322,-330,-1.140452486)
    # Recessed entry seen from the gathering space. Hardwood veneer and plaque wall.
    for i in range(6):
        for j in range(3):
            box(-1.813,-7.055+.81*i,.73+j*1.02,.035,.803,1.014,"oak")
    for i in range(4):
        y=-6.32+i*.39
        box(-1.783,y,1.687,.035,.34,.535,"coal",radius=.009)
        for j in range(9):
            box(-1.764,y,1.89-j*.049,.006,.232 if j else .29,.008 if j else .02,"gold")
    box(-1.78,-7.05,1.68,.048,.855,.803,"walnut")
    for j in range(6):
        box(-1.75,-7.316+j%3*.266,1.52+j//3*.32,.014,.234,.281,("cream","sky","paper")[j%3])
    box(-.1,-6.66,.228,2.24,1.49,.014,"walnut")
    # Replace the pair of long vertical vision panels with four square lights per leaf.
    for label in ("Exterior_Cedar_Pergola_And_Doors","Exterior_Glazing"):
        ob=bpy.data.objects["Hillel_"+label]
        edit=bmesh.new()
        edit.from_mesh(ob.data)
        local=pose.inverted() @ ob.matrix_world
        remove=set()
        for f in edit.faces:
            c=local @ f.calc_center_median()
            if abs(c.x+.10)<.955 and abs(c.y+7.64)<.034 and .24<c.z<2.35:
                remove.update(f.verts)
        stack=list(remove)
        while stack:
            v=stack.pop()
            for e in v.link_edges:
                u=e.other_vert(v)
                if u not in remove:
                    remove.add(u)
                    stack.append(u)
        assert all(abs((local @ v.co).x+.1)<1.02 and (local @ v.co).z<2.42 for v in remove)
        bmesh.ops.delete(edit,geom=list(remove),context='VERTS')
        edit.to_mesh(ob.data)
        edit.free()
    slots["window"]=len(mesh.materials)
    mesh.materials.append(bpy.data.materials["Hillel_Glass_Clear"])
    for side in (-1,1):
        x=-.1+side*.4975
        for sx in (-1,1):
            box(x+sx*.3175,-7.64,1.3025,.34,.056,2.145,"oak")
        bottom=.23
        for j in range(4):
            z=.6+j*.484
            box(x,-7.64,(bottom+z-.1475)/2,.295,.056,z-.1475-bottom,"oak")
            box(x,-7.64,z,.295,.008,.295,"window")
            for sign in (-1,1):
                box(x+sign*.144,-7.64,z,.014,.073,.295,"steel")
                box(x,-7.64,z+sign*.144,.295,.073,.014,"steel")
            bottom=z+.1475
        box(x,-7.64,(bottom+2.375)/2,.295,.056,2.375-bottom,"oak")
        box(x-side*.39,-7.57,1.27,.047,.088,.41,"walnut",radius=.02)
        box(x,-7.575,2.31,.334,.093,.085,"steel")
    # Curved planting edge between the lawn sign and the stone window sills.
    palette.update(leaf="657733",shade="334827",hedge="85904a",bark="5c4938")
    for j in range(24):
        x=-13.68+j*.493
        depth=.67+.15*math.sin(j*.65)+.053*max(0,j-14)
        box(x,-10.32-depth/2,.044,.508,depth,.088,"bark",radius=.034)
        for k in range(3):
            height=.18+.12*math.sin(2*j+k)**2+.19*(j in (4,12,22))
            pos=pose @ Matrix.Translation((x+.145*(k-1),-10.36-depth*(.28+.19*k),height+.035))
            result=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1,matrix=pos @ Matrix.Diagonal((.235,.265,height,1)))
            slot=finish_slot(("leaf","shade","hedge","shade")[(j+k)%4])
            for v in result["verts"]:
                for f in v.link_faces:
                    f.material_index=slot
elif rank == "216":
    frame(0,0,-21.8)
    for y, desks in [(-2.23,(-11.62,-5.22,2.18,5.98,12.86)),(2.13,(-11.62,-5.22,5.98,12.86))]:
        for j,x in enumerate(desks):
            lamp(x+.415,y,4.396)
            journal(x-.34,y,4.396,"teal" if j%2 else "navy",7)
            box(x,y,4.411,.323,.216,.03,"steel",radius=.009)
            box(x,y+math.copysign(.10,-y),4.53,.323,.02,.217,"coal",radius=.008)
    for y in (-6.8,-9.4):
        for j,x in enumerate((16.95,18.3,19.65)):
            journal(x-.4,y+.22,1.124,"moss",9)
            journal(x+.42,y-.20,1.124,"rust",-11)
    # Walk from the east steps branches north and south in the oblique photos.
    palette.update(paving="c9bfb0")
    for side in (-1,1):
        for j in range(7):
            box(28.14,2.09+side*(1.695+j*1.19),.036,1.42,1.18,.072,"paving",radius=.01)
        for j in range(3):
            box(27.83-.63*j,2.09+side*(9.56+.88*j),.036,1.43,1.106,.072,"paving",side*35)
elif rank == "99":
    frame(-2.045,-18.373,.86)
    # State Street portico in the Pennington campaign photograph.
    box(0,-1.18,5.98,.026,.026,2.5,"coal")
    box(0,-1.18,4.51,.23,.23,.423,"cream",radius=.019)
    for z in (4.28,4.74):
        box(0,-1.18,z,.296,.296,.044,"coal",radius=.012)
    for side in (-1,1):
        for k in (-1,1):
            box(side*.116,-1.18+k*.116,4.51,.022,.022,.46,"coal")
    for title,z,y,size in (("ΠΒΦ",3.155,-.107,.227),("1012",1.404,-.10,.146)):
        key="State Street entry "+title
        if key in collection.objects:
            bpy.data.objects.remove(collection.objects[key],do_unlink=True)
        data=bpy.data.curves.new(key,"FONT")
        data.body,data.size,data.align_x,data.extrude=title,size,"CENTER",.006
        data.materials.append(mesh.materials[finish_slot("walnut")])
        ob=bpy.data.objects.new(key,data)
        collection.objects.link(ob)
        ob.matrix_world=pose @ Matrix.Translation((0,y,z)) @ Matrix.Rotation(math.pi/2,4,'X')
    palette.update(rose="ce5079",leaf="48682f")
    for x in (-1.21,1.21):
        for z,w,h,mat in ((.25,.347,.2,"oak"),(.41,.42,.135,"oak"),(.498,.455,.053,"walnut")):
            box(x,-3.058,z,w,w,h,mat,radius=.047)
        for j in range(15):
            t=j*2.4
            u=x+.195*math.cos(t)
            v=-3.058+.195*math.sin(t)
            box(u,v,.533,.275,.127,.153,"leaf",math.degrees(t),.052)
            box(u,v,.63+.06*math.sin(3*t),.084,.088,.089,"rose" if j%3 else "cream",radius=.04)
    frame()
    journal(-6.846,-14.294,.92,"rust",6)
    journal(-6.846,-14.294,.952,"navy",-5)
    lamp(-4.04,-12.9,1.25)
    for x,y in ((2.50,-14.2),(3.86,-14.83),(3.15,-14.93)):
        journal(x,y,1.22,"rust",7)
        journal(x,y,1.252,"teal",-8)
elif rank == "155":
    # The four stone beds along the short elevations.
    palette.update(sedge="8b984d",stem="53632f",reed="c6a656")
    beds=bpy.data.objects["VA2_Site_Planters"]
    for f in beds.data.polygons:
        if f.normal.z < .99 or f.area < 1 or beds.data.materials[f.material_index].name!="VA2_Mulch_Dark":
            continue
        p=beds.matrix_world @ f.center
        for i in range(9):
            frame(p.x+.263*(i-4),p.y+.149*(-1)**i,-1.265)
            for j in range(14):
                angle=137.51*j
                h=.26+.165*(1+math.sin(i+2*j))
                lean=12+23*math.cos(j)**2
                r=.5*h*math.sin(math.radians(lean))
                box(r*math.cos(math.radians(angle)),r*math.sin(math.radians(angle)),
                    p.z+.49*h*math.cos(math.radians(lean)),.018,.044,h,
                    ("stem","sedge","sedge","reed")[j%4],angle,tilt=lean)
    frame(0,0,-1.265)
    # Slatted seat above the existing metal frame, with visible end fixings.
    for i in range(5):
        x=-3.725+.088*(i-2)
        box(x,-15.3,.531,.08,2.98,.042,"oak",radius=.007)
        for y in (-16.67,-15.3,-13.93):
            box(x,y,.553,.015,.016,.003,"steel")
    for i in range(5):
        x=-5.32+.62*i
        box(x,-17.437,1.79,.20,.021,.085,"navy",radius=.006)
        for k in range(i+1):
            box(x+(k-i/2)*.031,-17.424,1.79,.014,.008,.048,"cream")
elif rank == "101":
    frame(45.221014,390.860800,37.899494)
    # Match the bright yellow blade and the linear strip above the metal facing.
    for label,rgb in [("MCD_YellowAwning",(.98,.76,.009,1)),("MCD_StoolGray",(.32,.35,.38,1))]:
        mat=bpy.data.materials[label]
        mat.diffuse_color=rgb
        if mat.use_nodes:
            mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=rgb
    box(6.55,-2.81,4.72,4.61,.16,.09,"steel")
    box(6.55,-2.902,4.71,4.52,.031,.052,"paper")
    for x in (1.15,2.03,2.91):
        box(x,-.86,3.052,.182,.182,.023,"paper",radius=.01)
    # Foot rings at each bucket seat, fitted to the tops in the reopened library.
    ob=bpy.data.objects["MCD_InteriorFurnishings"]
    local=pose.inverted() @ ob.matrix_world
    for f in ob.data.polygons:
        if ob.data.materials[f.material_index].name!="MCD_StoolGray":
            continue
        p=local @ f.center
        if abs(p.z-.874)>.002 or f.area<.10:
            continue
        for k in range(20):
            a=k*math.tau/20
            box(p.x+.153*math.cos(a),p.y+.153*math.sin(a),.343,.019,.05,.019,"coal",k*18)
        box(p.x,p.y,.343,.304,.019,.02,"coal")
    # Insert a graphic panel between the text menus, like the counter photograph.
    palette.update(bun="edab54",salad="779c38",panel="1c3345")
    box(9.43,9.8,2.52,.016,1.26,.866,"panel")
    for j,(color,w,h) in enumerate([("bun",.64,.101),("walnut",.71,.091),("gold",.73,.043),
                                    ("rust",.65,.052),("salad",.73,.054),("bun",.69,.164)]):
        if not j:
            z=2.258
        box(9.46,9.8,z+h/2,.045,w,h,color,radius=.02)
        z+=h
    for k in range(9):
        box(9.487,9.55+.06*k,2.70+.025*math.cos(k*4),.01,.031,.012,"cream")
    for x,y in [(5,-1.05),(8.9,-1.05),(14.3,.05),(18.45,4.1)]:
        box(x,y,.859,.41,.29,.03,"rust",radius=.013)
        box(x,y,.876,.383,.261,.006,"paper")
        box(x+.114,y,.974,.082,.082,.19,"cream",radius=.026)
        box(x+.114,y,1.069,.09,.09,.013,"paper",radius=.006)
        box(x+.114,y,1.121,.009,.009,.096,"rust")
        box(x-.058,y,.941,.154,.127,.122,"gold",radius=.025)
elif rank == "107":
    frame(-490,-260,-.4005)
    # Framed chapter colors on the side and end walls of the top landing.
    for j in range(3):
        y=3.32+j*1.68
        box(5.508,y,8.416,.039,1.10,.864,"walnut",radius=.01)
        box(5.482,y,8.416,.015,1.03,.794,"cream")
        for k in range(3):
            z=8.38+.067*math.cos(2*k+j)
            box(5.469,y+(k-1)*.276,z,.014,.24,.376,("rust","navy","moss")[(j+k)%3])
            box(5.459,y+(k-1)*.276,z+.05,.009,.20,.019,"gold")
        box(5.461,y,8.13,.011,.53,.042,"gold")
    for j in range(2):
        x=3.27+1.39*j
        box(x,9.591,8.31,1.14,.049,1.069,"walnut")
        box(x,9.556,8.31,1.056,.032,.984,"cream")
        box(x,9.53,8.31,.948,.026,.874,"rust")
        key="Chapter landing "+str(j)
        if key in collection.objects:
            bpy.data.objects.remove(collection.objects[key],do_unlink=True)
        data=bpy.data.curves.new(key,"FONT")
        data.body,data.size,data.align_x,data.extrude=("ΑΧΡ","PURDUE")[j],(.32,.174)[j],"CENTER",.007
        data.materials.append(mesh.materials[finish_slot("gold")])
        ob=bpy.data.objects.new(key,data)
        collection.objects.link(ob)
        ob.matrix_world=pose @ Matrix.Translation((x,9.504,8.218)) @ Matrix.Rotation(math.pi/2,4,'X')
    for x,y,z in ((-8.88,-.86,1.11),(7.46,6.59,1.11),(7.97,3.57,4.19)):
        journal(x,y,z,"navy",8)
        journal(x,y,z+.031,"rust",-6)
    lamp(-8.98,.374,1.23)
    lamp(7.45,7.6,4.458)
elif rank == "141":
    frame(449.5501,-401.1609,-10.3147)
    palette.update(lettuce="7c963a",bread="d8a063",meat="b26659")
    for j,(x,y) in enumerate(((5.1,2.35),(5.1,6.35),(-1.95,4.95),(1.45,4.95))):
        box(x,y-.14,.844,.44,.266,.006,"cream",6)
        for k,(mat,w,h) in enumerate((("bread",.109,.042),("lettuce",.124,.017),
                                      ("meat",.115,.023),("bread",.106,.053))):
            if k==0:
                z=.848
            box(x,y-.14,z+h/2,.32,w,h,mat,6,.019)
            z+=h
        box(x+.29,y-.115,.935,.108,.11,.19,"rust" if j%2 else "coal",radius=.046)
        box(x+.29,y-.115,1.032,.114,.115,.018,"paper",radius=.008)
        box(x+.29,y-.115,1.089,.011,.011,.109,"rust")
    x=-5.5
    for y in (2.62,4.5,6.35):
        box(x,y,1.218,.15,.217,.156,"steel",radius=.017)
        box(x+.075,y,1.242,.008,.168,.041,"paper")
    for x in (1.2,1.6,2):
        for j in range(3):
            box(x,.88,1.075+j*.06,.32,.239,.057,"cream",radius=.019)
            box(x,.88,1.077+j*.06,.062,.245,.061,"rust")
    # Red laminate and overhead lighting in the State Street dining photos.
    furniture=bpy.data.objects["JJ_Interior_Dining_Booths_Signs"]
    furniture.data.materials.append(mesh.materials[finish_slot("rust")])
    for f in furniture.data.polygons:
        if furniture.data.materials[f.material_index].name=="JJ_White_Laminate" and abs((furniture.matrix_world @ f.center).z-.84)<.045:
            f.material_index=len(furniture.data.materials)-1
    for x in (-1.95,1.45):
        box(x,4.95,3.03,.019,.019,1.93,"coal")
        for k in range(6):
            w=.17+.045*k
            box(x,4.95,2.36-k*.043,w,w,.047,"rust",radius=.02)
        box(x,4.95,2.113,.33,.33,.018,"cream",radius=.008)
    # Dark canopy and red valance at the table to the left of the doors.
    box(2.75,9.55,1.614,.038,.038,1.7,"steel")
    apex=pose @ Vector((2.75,9.55,2.52))
    tip=bm.verts.new(apex)
    edge=[]
    for j in range(8):
        t=j*math.tau/8
        edge.append(bm.verts.new(pose @ Vector((2.75+1.04*math.cos(t),9.55+1.04*math.sin(t),2.163))))
    for j in range(8):
        a,b=edge[j],edge[(j+1)%8]
        bm.faces.new((a,b,tip)).material_index=finish_slot("coal")
        c,d=(bm.verts.new(v.co-Vector((0,0,.093))) for v in (a,b))
        bm.faces.new((b,a,c,d)).material_index=finish_slot("rust")
elif rank == "122":
    # Brill desk organizer: 40 inches across, about 30 inches tall.
    # Retain the wider installed worktop in each of the double rooms.
    for floor in range(3):
        top=bpy.data.objects[f"Fitout {floor} Tabletop Painted warm white"]
        for f in top.data.polygons:
            if f.normal.z<.999 or not .88<f.area<1.03:
                continue
            x,y,z=top.matrix_world @ f.center
            box(x,y-.27,z+.386,1.016,.031,.758,"walnut")
            for s in (-1,1):
                box(x+s*.495,y-.132,z+.385,.026,.27,.76,"oak")
            for h in (.422,.758):
                box(x,y-.13,z+h,.974,.285,.025,"oak")
            for k in range(6):
                h=.186+.017*(k%4)
                box(x-.399+.053*k,y-.12,z+.436+h/2,.047,.18,h,("navy","rust","moss")[k%3])
            journal(x+.221,y-.141,z+.435,"navy")
            box(x+.23,y-.22,z+.216,.19,.037,.075,"cream")
            for k in range(2):
                box(x+.18+.1*k,y-.196,z+.215,.052,.011,.049,"coal")
            # Recessed drawer faces and brass pulls under the worktop.
            box(x-.518,y,z-.386,.351,.54,.64,"walnut")
            for k in range(3):
                box(x-.518,y+.279,z-.194-.193*k,.34,.029,.185,"oak")
                box(x-.518,y+.305,z-.155-.193*k,.119,.026,.019,"gold")
            for s in (-1,1):
                bx=x+1.29*s
                for side in (-1,1):
                    box(bx+side*.473,y+.952,z-.25,.051,.061,.915,"oak")
                for h in (.047,.184):
                    box(bx,y+.952,z+h,.916,.042,.091,"oak")
elif rank == "203":
    frame(-896.7979,891.575,-50.5)
    # The piano room photograph shows patterned cream cushions and a red volume.
    palette.update(piping="796245",cocoa="68361e")
    for y in (3.86,4.24,4.96,5.34):
        box(4.538,y,.694,.165,.351,.407,"cream",radius=.076,tilt=13)
        for k in range(4):
            box(4.445,y+(k%2-.5)*.065,.693+(k//2-.5)*.124,.018,.021,.178,
                "piping",tilt=13,radius=.006)
        for k in range(3):
            box(4.446+.022*(k-1),y,.69+.095*(k-1),.018,.227,.017,"piping",tilt=13)
    journal(2.85,4.33,.49,"rust",9)
    journal(2.85,4.33,.521,"walnut",6)
    # Use the darker glossy finish on the chair backs and long dining tables.
    wood=bpy.data.materials["AGD_Wood_Cherry"]
    wood.diffuse_color=(.163,.048,.021,1)
    if wood.use_nodes:
        shader=wood.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value=wood.diffuse_color
        shader.inputs["Roughness"].default_value=.29
    for x in (26.8,30.2):
        for y in (1.2,5.4,9.6):
            box(x,y,.685,.925,2.24,.102,"cocoa",radius=.018)
    for j in range(5):
        box(23.94,6.9+j*1.08,1.012,.405,.565,.022,"coal",radius=.008)
        box(23.94,6.9+j*1.08,1.017,.362,.522,.019,"steel",radius=.009)
elif rank == "133":
    # Upholstery in the lounge photograph has dense crimson and amber motifs.
    frame(-595.0535,-205.7563,45.2916)
    floral=bpy.data.materials["DUHME_Tex_Floral"]
    floral.use_nodes=True
    tree=floral.node_tree
    shader=next(n for n in tree.nodes if n.type=="BSDF_PRINCIPLED")
    texture=tree.nodes.new("ShaderNodeTexCoord")
    noise=tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value=12
    noise.inputs["Detail"].default_value=1
    color=tree.nodes.new("ShaderNodeValToRGB")
    stops=color.color_ramp
    stops.interpolation="EASE"
    stops.elements[0].position=.44
    stops.elements[0].color=(.31,.008,.006,1)
    stops.elements[1].position=.56
    stops.elements[1].color=(.94,.45,.092,1)
    stops.elements.new(.515).color=(.73,.047,.01,1)
    tree.links.new(texture.outputs["Object"],noise.inputs["Vector"])
    tree.links.new(noise.outputs["Fac"],color.inputs["Fac"])
    tree.links.new(color.outputs["Color"],shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value=.87
    for j,x in enumerate((12.8,14.3)):
        journal(x-.15,-6.2,2.17,"navy",9)
        journal(x-.15,-6.2,2.202,"rust",-3)
        box(x+.17,-6.2,2.182,.272,.19,.024,"steel",radius=.009)
        box(x+.17,-6.11,2.296,.272,.019,.21,"coal",radius=.009)
        box(x+.17,-6.122,2.296,.246,.003,.185,"sky")
elif rank == "126":
    # Furnish the long serving counter, leaving the inset sink clear.
    for x in (-8.43,-7.65):
        box(x,16.135,1.734,.389,.376,.062,"coal",radius=.02)
        box(x,16.247,1.966,.375,.132,.421,"steel",radius=.023)
        box(x,16.122,2.136,.389,.369,.124,"coal",radius=.023)
        box(x,15.93,2.142,.235,.016,.064,"teal")
        box(x,16.03,2.036,.072,.068,.086,"gold")
        box(x,16.014,1.837,.111,.111,.143,"cream",radius=.028)
    for j in range(3):
        for k in range(5):
            box(-6.9+.31*j,16.13,1.714+.024*k,.26,.26,.023,"cream",radius=.011)
    for x,y in ((-1.853,9.713),(-1.894,14.294),(2.884,9.755),(2.842,14.338),
                (-12.308,-2.307),(-7.472,-2.263),(-12.355,2.869),(-7.52,2.913)):
        for i in (-1,1):
            box(x+.52*i,y,1.594,.264,.165,.032,"moss",radius=.015)
            for k in (-1,1):
                box(x+.52*i+.04*k,y,1.668,.056,.056,.116,"paper",radius=.008)
                box(x+.52*i+.04*k,y,1.731,.057,.057,.018,"steel",radius=.008)
    for x,y in ((9.595,-3.494),(9.774,5.705),(-11.451,-11.403)):
        journal(x-.44,y-.12,1.264,"walnut",4)
        journal(x-.44,y-.12,1.296,"gold",-7)
    # Clear the two window openings along the serving wall. Remove complete
    # upper cabinet parts including their doors and hardware, keeping base units.
    for label in ("Cabinet Oak.002","Shaker door Interior walls.001","Pull Brushed brass.002"):
        obj=bpy.data.objects["Refinement 0 "+label]
        work=bmesh.new()
        work.from_mesh(obj.data)
        unseen=set(work.verts)
        remove=[]
        while unseen:
            group={unseen.pop()}
            stack=list(group)
            while stack:
                v=stack.pop()
                for e in v.link_edges:
                    w=e.other_vert(v)
                    if w in unseen:
                        unseen.remove(w)
                        group.add(w)
                        stack.append(w)
            center=sum((obj.matrix_world @ v.co for v in group),Vector())/len(group)
            if center.z > 2 and (-8.82<center.x<-6.49 or center.x>-3.36):
                remove.extend(group)
        bmesh.ops.delete(work,geom=remove,context='VERTS')
        work.to_mesh(obj.data)
        work.free()
elif rank in {"132","163","190","194"}:
    def notebook_pc(x,y,z,side=1):
        box(x,y,z+.011,.335,.23,.022,"steel",radius=.008)
        box(x,y+side*.106,z+.127,.335,.017,.228,"coal",radius=.008)
        box(x,y+side*.095,z+.13,.309,.007,.195,"navy")
        for k in range(4):
            box(x,y+side*.085,z+.167-k*.018,.195-.016*k,.003,.007,"sky")
            box(x,y+side*(.071-.025*k),z+.024,.266,.018,.003,"coal")
    if rank=="132":
        frame(0,0,-1.3916923483)
        for y in (-15.85,-14.25,-12.65):
            notebook_pc(-6.46,y,.94)
            journal(-7.73,y,.94,"navy",8)
            journal(-8.07,y+.05,.94,"teal",-6)
        for y in (-15.2,-11.4,-7.6):
            journal(-16.48,y,.684,"navy",11)
            journal(-16.48,y,.716,"teal",6)
        for j in range(4):
            box(-13.04,-19.72,1.24+j*.014,.21,.295,.014,"paper",j*2)
        box(-13.02,-20.74,1.334,.074,.443,.204,"coal",radius=.008)
        box(-13.062,-20.74,1.334,.011,.42,.18,"sky")
    elif rank=="163":
        frame(-852.545,-279.775,-.1035)
        for x in (7.6,11.6):
            notebook_pc(x-.5,16.45,1.118)
            notebook_pc(x+.5,16.45,1.118,-1)
            journal(x,16.47,1.118,"navy",12)
            journal(x,16.47,1.15,"rust",-4)
        for y in (1.95,4.65):
            box(1.2,y,1.246,.295,.221,.032,"teal")
            box(1.2,y,1.271,.266,.198,.018,"paper")
        journal(8.1,-20.65,.827,"gold",-8)
        journal(8.1,-20.65,.859,"navy",4)
        for j in range(3):
            box(7.73+.12*j,-16.37,1.34,.095,.11,.22,"steel",radius=.025)
            box(7.73+.12*j,-16.37,1.46,.098,.114,.02,"coal")
    elif rank=="190":
        frame(-5.939,-.651,.3264)
        for x,y in ((-20,15),(-20,10.2),(-12,10.2),(-8.6,12.6)):
            notebook_pc(x+.45,y,1.512,-1)
            journal(x-.46,y+.07,1.512,"navy",-11)
            journal(x-.46,y+.07,1.544,"gold",3)
        for x in (-18.2,-12.8):
            y=-2.75 if x==-18.2 else -24.9
            journal(x,y,1.194 if x==-18.2 else 1.205,"rust",7)
        for y in (9.2,13,16.4):
            for j in (-1,1):
                journal(-.2+1.72*j,y,1.502,"gold",3*j)
    else:
        frame(0,0,-4.98)
        for x,y in ((-16.6,-.4),(-16.3,-8.6)):
            journal(x+.34,y,.838,"navy",11)
            journal(x+.34,y,.87,"sky",4)
            box(x-.34,y,.932,.177,.177,.188,"cream",radius=.055)
            for j in range(7):
                a=j*math.tau/7
                box(x-.34+.077*math.sin(a),y+.079*math.cos(a),1.061+.033*math.cos(3*a),.095,.093,.121,"gold" if j%2 else "cream",radius=.04)
        for y in (-1.12,.16,1.45):
            notebook_pc(-25.1,y,1.138)
            journal(-24.7,y,1.138,"sky",-6)
    if rank=="163":
        # Checked throw and oak hutch visible in Purdue's single-room gallery.
        palette.update(check="686e75")
        for side in (-1,1):
            for x in (-21.53,-17.415,-13.3,-9.185):
                y=21.28*side
                for j in range(10):
                    for k in range(8):
                        box(x+(k-3.5)*.114,y-side*(j-2)*.105,4.485,.114,.105,.014,
                            ("paper","check","check","coal")[k%2+2*(j%2)])
                desk=x+3.025
                if x==-9.185:
                    continue
                box(desk+.258,21.052*side,4.962,.026,1.165,.72,"oak")
                for sy in (-1,1):
                    box(desk+.145,21.052*side+.574*sy,4.962,.258,.026,.72,"oak")
                box(desk+.143,21.052*side,5.305,.259,1.166,.033,"oak")
                for j in range(5):
                    box(desk+.132,21.052*side+.065*j-.13,5.433,.183,.054,.223,
                        ("navy","rust","teal","gold","cream")[j])
    if rank=="190":
        # Window curtains, floor rugs, storage bins and throws in the double room.
        palette.update(linen="b6a391",carpet="478299")
        center=-13.65
        box(center,40.423,5.427,1.33,1.85,.027,"carpet",radius=.01)
        for sign in (-1,1):
            for k in range(9):
                box(center+sign*(.56+.059*k),42.36-.044*(k%2),6.87,.069,.056,1.466,"linen",radius=.014)
            x=center+sign*1.368
            box(x,40.88,6.052,.835,.426,.055,"teal",radius=.021)
            for k in range(3):
                box(x,40.719+k*.049,6.082,.832,.022,.005,"paper")
            for k in range(2):
                box(x,39.997+.54*k,5.578,.707,.476,.255,"sky",radius=.03)
                box(x,39.997+.54*k,5.714,.726,.494,.03,"cream",radius=.011)
elif rank in {"182", "223", "224"}:
    def game(x, y, z, size, dark):
        step = size / 8
        box(x,y,z+.01,size+.024,size+.024,.02,"walnut",radius=.006)
        for row in range(8):
            for col in range(8):
                u,v=x+step*(col-3.5),y+step*(row-3.5)
                black=(row+col)%2
                box(u,v,z+.022,step,step,.004,dark if black else "cream")
                if black and row in (0,1,6,7):
                    box(u,v,z+.032,step*.72,step*.72,.016,
                        "rust" if row<2 else "gold",radius=.007)
    if rank=="182":
        frame(875.564,-209.969,-22.0016)
        game(15.1,35.6,1.068,.51,"navy")
        for x,y in ((20.2,23.2),(20.2,30.1),(20.3,17.7)):
            journal(x-.29,y,.8,"rust",8)
            journal(x-.29,y,.832,"navy",-5)
            lamp(x+.36,y+.18,.8)
    elif rank=="223":
        frame(-85,2067,17.875)
        # The music photo shows caramel seating and a drum pendant inside a tray.
        palette.update(caramel="b17043", linen="eadbb7")
        armchair = collection.all_objects["JJ_Interior_F1"]
        old = armchair.data.materials.find("JJ_SofaSage")
        if old >= 0:
            finish_slot("caramel")
            new = armchair.data.materials.find("Campus finish caramel")
            if new < 0:
                new = len(armchair.data.materials)
                armchair.data.materials.append(mesh.materials[slots["caramel"]])
            for poly in armchair.data.polygons:
                if poly.material_index != old:
                    continue
                local = pose.inverted() @ armchair.matrix_world @ poly.center
                if -3.1 < local.x < -1.75:
                    poly.material_index = new
        x,y = -4.35,-4.05
        for side in (-1,1):
            box(x+side*1.86,y,2.844,.23,3.97,.192,"linen")
            box(x,y+side*1.87,2.844,3.49,.23,.192,"linen")
        box(x,y,2.786,.032,.032,.31,"steel")
        for k in range(24):
            ang=math.pi*k/12
            box(x+.262*math.cos(ang),y+.262*math.sin(ang),2.59,
                .012,.07,.185,"linen",k*15)
            if k%4==0:
                box(x+.16*math.cos(ang),y+.16*math.sin(ang),2.49,
                    .068,.068,.095,"paper",radius=.03)
        # Music stand between the hearth and the lounge seating.
        box(-5.96,-3.48,.135,.36,.32,.034,"coal",radius=.015)
        box(-5.96,-3.48,.674,.031,.031,1.055,"coal")
        box(-5.96,-3.48,1.27,.026,.51,.32,"coal",tilt=-14)
        for side in (-1,1):
            box(-5.935,-3.48+side*.118,1.277,.012,.224,.287,"paper",tilt=-14)
        journal(-4.64,-4.27,.57,"teal",-9)
        journal(-4.64,-4.27,.602,"gold",5)
        game(5.4,-6.11,.85,.36,"moss")
        game(7.9,-2.31,.85,.36,"teal")
        for y in (-1.2,2.4):
            for k,color in enumerate(("teal","gold","rust","navy","moss")):
                x=-14.8+.113*k
                box(x,y+.42,.887,.095,.122,.074,color,radius=.012)
                box(x,y+.42,.933,.098,.125,.018,"paper",radius=.006)
    else:
        frame()
        game(7.25,3.75,.68,.35,"sky")
        journal(7,-1.02,.598,"teal",6)
        journal(7,-1.02,.63,"gold",-13)
        box(5.14,2.07,1.17,.314,.246,.02,"navy",radius=.006)
        box(5.14,2.07,1.185,.292,.22,.01,"paper")
        for j in range(6):
            box(5.095+.022*j,2.07,1.191,.005,.168,.002,"sky")
elif rank=="161":
    frame()
    for x,y,z in ((-56.28,-989.65,.78),(-48.82,-982.49,.81),(-60.60,-982.54,.805)):
        journal(x,y,z,"navy",6)
        journal(x,y,z+.032,"gold",-7)
    lamp(-60.53,-980.86,.805)
    for j in range(6):
        box(-58.5+j*.062,-989.54,.921,.054,.222,.282,("teal","navy","rust")[j%3])
        box(-58.5+j*.062,-989.428,.948,.04,.003,.07,"paper")
elif rank == "230":
    frame(-618.6960713,2011.708571,29.959974)
    shell = collection.all_objects["VBS_Exterior_Shell_And_Roof"]
    # Store 24 has a second display strip in front of the insulated room.
    # Split the blank brick bay, keeping its lining and interior backing.
    if not shell.get("northwestern_display"):
        local = pose.inverted() @ shell.matrix_world
        back = local.inverted()
        wall = bmesh.new()
        wall.from_mesh(shell.data)
        wall.faces.ensure_lookup_table()
        block = [wall.faces[i] for i in range(108,114)]
        assert all(shell.data.materials[f.material_index].name == "VBS_Brick_RedBrown" for f in block)
        verts = {v for f in block for v in f.verts}
        assert len(verts) == 8 and all(len(v.link_faces)==3 for v in verts)
        copy = bmesh.ops.duplicate(wall, geom=list(verts)+block+list({e for f in block for e in f.edges}))
        for group,lo,hi in ((verts,17.3,19.12),([v for v in copy["geom"] if isinstance(v,bmesh.types.BMVert)],24.88,26.892)):
            for v in group:
                p=local@v.co
                p.x=lo if p.x<22 else hi
                v.co=back@p
        for v in wall.verts:
            p=local@v.co
            if 12.8<p.x<18.6 and p.y>15.49 and 4.38<p.z<5.6:
                p.z += (p.z-4.38)*.84
                v.co=back@p
        wall.to_mesh(shell.data)
        wall.free()
        shell.data.update()
        assert not shell.data.validate()
        shell["northwestern_display"]=True
    for key in ("Tan_SplitFace_CMU","Brick_Soldier_Sill","Clear_Storefront_Glass","DarkBronze_Aluminum","Brick_RedBrown"):
        slots[key]=len(mesh.materials)
        mesh.materials.append(bpy.data.materials["VBS_"+key])
    box(22,17.446,.67,5.76,.28,1.06,"Tan_SplitFace_CMU")
    box(22,17.453,1.29,5.76,.295,.18,"Brick_Soldier_Sill")
    box(22,17.446,3.585,5.76,.28,.13,"Brick_RedBrown")
    box(22,17.318,2.45,5.76,.02,2.14,"coal")
    for k in range(5):
        box(19.15+1.425*k,17.49,2.45,.06,.106,2.14,"DarkBronze_Aluminum")
    for z in (1.41,2.78,3.49):
        box(22,17.49,z,5.76,.106,.06,"DarkBronze_Aluminum")
    for k in range(4):
        x=19.8625+1.425*k
        for z,h in ((2.095,1.31),(3.135,.65)):
            box(x,17.465,z,1.365,.018,h,"Clear_Storefront_Glass")
        box(x,17.38,2.12,1.03,.03,.58,("navy","rust","teal","navy")[k])
        for j in range(3):
            box(x,17.398,2.21-.09*j,.72-.11*j,.005,.036,"cream")
    # Red vending cabinet on the sidewalk return.
    box(25.54,18.06,1.1,1.01,.88,1.92,"rust",radius=.041)
    box(25.54,18.51,1.05,.79,.038,1.56,"coal")
    for k in range(6):
        box(25.44,18.54,.66+.166*k,.45,.034,.117,("rust","sky","gold")[k%3])
    box(25.54,18.54,1.746,.64,.03,.103,"paper")
elif rank=="24":
    frame()
    # Flush lighting for the ground-floor waiting area and workstation bays.
    palette["opalPSYC"]="fffbef"
    finish_slot("opalPSYC")
    light=mesh.materials[slots["opalPSYC"]].node_tree.nodes.get("Principled BSDF")
    light.inputs["Emission Color"].default_value=(1,.96,.91,1)
    light.inputs["Emission Strength"].default_value=19.0
    for x in (-32,-29,-21,-19,0,9,11,20,27.9,30,32.1):
        box(x,6.6,2.795,1.23,.64,.075,"steel")
        box(x,6.6,2.749,1.17,.58,.022,"opalPSYC")
    for z,row in ((.97,(0,20,27.9,30,32.1)),(4.98,(0,17.9,20,22.1)),(9.15,(0,17.9,20,22.1))):
        for j,x in enumerate(row):
            journal(x-.56,7.39,z,("teal","rust","navy")[j%3],6)
            box(x,7.28,z+.016,.425,.148,.032,"coal",radius=.007)
            for k in range(4):
                box(x,7.236+.03*k,z+.034,.375,.018,.004,"steel")
            box(x+.31,7.29,z+.019,.064,.103,.038,"coal",radius=.017)
    lamp(-21.04,6.4,.96)
    journal(-19.28,6.46,.96,"teal",4)
    journal(-19.28,6.46,.992,"gold",-6)
    # Restore the missing chair frames and monitor supports on all three floors.
    for level,floor in enumerate((.15,4.16,8.33)):
        chairs=collection.all_objects[("PSYC_Waiting_Seat_S0" if not level else f"PSYC_Research_Chair_S{level}")]
        for f in chairs.data.polygons:
            if f.normal.z < .99 or f.area<.22:
                continue
            x,y,z=chairs.matrix_world@f.center
            for dx in (-.23,.23):
                for dy in (-.23,.23):
                    box(x+dx,y+dy,(floor+z-.14)/2,.042,.042,z-.14-floor,"steel")
            if x < -11 and level:
                box(x-.27,y,z+.216,.09,.6,.55,"teal",radius=.035)
            else:
                back=.27 if x<-15 else -.27
                box(x,y+back,z+.216,.6,.09,.55,"teal",radius=.035)
        row = (0,20,27.9,30,32.1) if level == 0 else (0,17.9,20,22.1)
        for x in row:
            y=7.59
            top=floor+.82
            z=top+.41
            box(x,y+.101,top+.016,.32,.204,.032,"coal")
            box(x,y+.101,top+.09,.052,.041,.164,"steel")
            box(x,y-.009,z,.68,.016,.49,"coal")
            box(x,y-.02,z,.63,.007,.44,"navy")
            for k in range(5):
                box(x-.04,y-.026,z+.135-.037*k,.416-.03*k,.004,.013,"sky")
elif rank=="27":
    frame(218.3422,-138.2622,.612)
    # Shared tables around the circular student center and the team rooms.
    for x,y in ((27.55,27.75),(30.05,27.75)):
        journal(x,y,.71,"teal",7)
        journal(x,y,.742,"navy",-5)
    for x,y,z in ((25.2,38.6,.91),(30.2,38.6,.91),(14.5,19,6.31),
                  (29.35,5.6,6.33),(31.2,5.6,6.33),(33.05,5.6,6.33)):
        for side in (-1,1):
            if z<1 and side<0:
                continue
            u=x+side*.39
            v=y-side*(.46 if z>1 else .08)
            box(u,v,z+.012,.355,.235,.024,"steel",radius=.008)
            box(u,v+side*.11,z+.13,.353,.017,.226,"coal")
            box(u,v+side*.10,z+.131,.33,.004,.202,"navy")
            for k in range(5):
                box(u,v+side*(.064-.032*k),z+.026,.301,.019,.004,"coal")
                box(u,v+side*.097,z+.19-k*.023,.21-.021*k,.002,.007,"sky")
            journal(x-side*.117,v,z,"teal" if side>0 else "rust",7*side)
    # East portal in Purdue Archives pbuildings_1115, daylight.
    palette.update(bronze27="54412a",brass27="9a773e")
    glow = bpy.data.materials["GRIS_Lantern_Glow"]
    bsdf = next(n for n in glow.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bsdf.inputs["Emission Strength"].default_value = .16
    bsdf.inputs["Base Color"].default_value = (.63,.61,.5,1)
    x,y=39.08,29.88
    for j in range(6):
        a=math.tau*j/6
        box(x+.18*math.cos(a),y+.18*math.sin(a),7.225,.035,.035,.568,
            "bronze27",60*j,tilt=3.1)
        for z,r,h,c in ((6.954,.153,.065,"bronze27"),(7.48,.176,.055,"brass27"),
                        (7.536,.188,.04,"bronze27"),(9.807,.164,.087,"bronze27")):
            box(x+r*math.cos(a+math.pi/6),y+r*math.sin(a+math.pi/6),z,
                .031,1.157*r,h,c,60*j+30)
    for z,r in ((7.712,.139),(7.85,.057),(8.065,.108),(8.43,.047),(9.68,.075),(9.754,.118)):
        box(x,y,z,2*r,2*r,.068,"bronze27",radius=.021)
    box(x,y,6.789,.078,.078,.098,"brass27",radius=.029)
elif rank=="109":
    frame(-492.66,-319.39,.55)
    palette.update(espressoFH="372321", chestnutFH="754737")
    room=collection.all_objects["FH_Interior_Walkable"]
    if not room.get("dining_layout"):
        local=pose.inverted() @ room.matrix_world
        world=local.inverted()
        finishes=[]
        for color in ("espressoFH","chestnutFH"):
            finish_slot(color)
            finishes.append(len(room.data.materials))
            room.data.materials.append(mesh.materials[slots[color]])
        moves={}
        # Translate each dining set as a unit, preserving the original joinery.
        for poly in room.data.polygons:
            if room.data.materials[poly.material_index].name!="FH_Wood_Walnut":
                continue
            x,y,z=local@poly.center
            cx=min((1.7,5.2,8.7),key=lambda u:abs(u-x))
            cy=min((-1.2,2.6,6.2),key=lambda u:abs(u-y))
            if abs(cx-x)<1.12 and abs(cy-y)<1.03 and .17<z<1.1:
                poly.material_index=finishes[int(abs(cy-y)<.49 and z<.96)]
                for index in poly.vertices:
                    moves[index]=((5.2-cx)*.155,(2.6-cy)*.18)
        assert len(moves)>500
        for index,(dx,dy) in moves.items():
            vertex=room.data.vertices[index]
            vertex.co=world @ (local@vertex.co + Vector((dx,dy,0)))
        room.data.update()
        assert not room.data.validate()
        room["dining_layout"]=True
    # Narrow dark crown under the perimeter of the coffered ceiling.
    for x in (-.73,11.046):
        box(x,2.39,3.231,.088,13.49,.104,"espressoFH")
    box(5.14,9.021,3.231,11.69,.09,.104,"espressoFH")
    box(5.14,-4.295,3.231,11.69,.09,.104,"espressoFH")
    for j in range(3):
        box(-3.325,-15.11+.204*j,1.08,.13,.145,.184,"gold",radius=.021)
elif rank=="29":
    frame(-127.8054,-176.7655,1.2786)
    # The two second-floor team tables and the reception desk in suite 207.
    for x,y,spacing in ((5.4,-20.5,1.06),(-7.2,-22.2,.82)):
        for j in range(4):
            u=x+(j-1.5)*spacing
            side=1 if j%2 else -1
            v=y+side*.447
            journal(u+.21,v,5.232,("teal","rust","navy","gold")[j],-6*side)
            if j in (1,2):
                box(u-.17,v,5.242,.344,.225,.02,"steel",radius=.006)
                box(u-.17,v-side*.105,5.36,.344,.016,.23,"coal")
                box(u-.17,v-side*.094,5.36,.315,.006,.199,"navy")
                for k in range(4):
                    box(u-.17,v+side*(.06-.028*k),5.254,.292,.02,.004,"coal")
                    box(u-.17,v-side*.089,5.42-k*.026,.224-.02*k,.002,.007,"sky")
    journal(4.31,2.025,5.58,"teal",9)
    journal(4.31,2.025,5.612,"gold",4)
    box(6.82,2.26,5.715,.334,.138,.27,"navy",radius=.008)
    for j in range(3):
        box(6.82,2.187,5.785-j*.039,.25-j*.044,.005,.014,"cream")
    for x in (-9.2,-5.2):
        lamp(x+.44,-17.12,5.222)
        journal(x-.23,-17.25,5.222,"rust",12)
    # Current-name east portico photograph: fine glazing joints visible
    # behind the applied lettering. Opposite matching portal inferred.
    palette["schm_divider"]="756c5d"
    for v in (-12.35,12.4):
        for offset in (-.49,0,.49):
            box(9.645,v+offset,3.315,.004,.014,.89,"schm_divider")
        for side in (-1,1):
            mid = v+side*.4925
            box(9.666,mid,1.70,.006,.013,1.94,"schm_divider")
            for z in (1.09,1.52,2.39):
                box(9.672,mid,z,.006,.735,.014,"schm_divider")
            for z in (1.436,1.735):
                box(9.772,v+side*.08,z,.018,.052,.067,"schm_divider",radius=.006)
elif rank=="37":
    # Design Collaborative, dc_interior_05. The campaign pedestal sits to
    # the right of the chairs. Reproduce only the legible headline.
    for font in list(bpy.data.fonts):
        if not font.users and font.filepath in ("C:/Windows/Fonts/arialbd.ttf","C:/Windows/Fonts/timesbd.ttf"):
            bpy.data.fonts.remove(font)
    frame(-3.77,.48,-14)
    palette.update(cloud37="e7ebed",red37="bb294b",ink37="27324d",mist37="d9dee1")
    box(0,0,4.283,.582,.347,1.126,"cloud37",radius=.006)
    box(0,-.175,4.301,.566,.004,1.067,"paper")
    for j in range(3):
        for i in range(4):
            box(-.203+i*.036,-.18,4.76-j*.041,.024,.004,.035,
                ("red37","ink37","steel","teal")[(i+j*3)%4],tilt=8*(i-1))
    for j,w in enumerate((.205,.174,.146)):
        box(.055+w/2,-.18,4.75-j*.022,w,.003,.009,"steel")
    for i,c in enumerate(("teal","navy","sky","steel")):
        box(-.176+.132*(i%2),-.18,3.978-.076*(i//2),.102,.003,.028,c)
    for r in (.093,.141,.186):
        for j in range(36):
            a=j*math.tau/36
            if .155+r*math.cos(a)<.271 and 3.961+r*math.sin(a)>3.78:
                box(.155+r*math.cos(a),-.18,3.961+r*math.sin(a),.006,.002,.164*r,
                    "mist37",tilt=-math.degrees(a))
    for i,line in enumerate(("#HopeStems","from treatment,","not judgment","Learn more at","KnowTheOFacts.org")):
        font=bpy.data.curves.new('Campaign type','FONT')
        font.body=line
        font.size=.064 if i<3 else .034
        font.offset=.00085
        ob=bpy.data.objects.new('Campaign lettering',font)
        collection.objects.link(ob)
        bpy.context.view_layer.update()
        letters=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        letters.transform(pose @ Matrix.Translation((-.246,-.183,(4.558,4.492,4.426,4.26,4.215)[i]))
                          @ Matrix.Rotation(math.pi/2,4,'X'))
        for f in letters.polygons:
            f.material_index=finish_slot("red37" if i in (0,3,4) else "ink37")
        bm.from_mesh(letters)
        bpy.data.meshes.remove(letters)
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.curves.remove(font)
elif rank=="40":
    # South plaza views R5/R6 show bright faces with dark returns.
    # Match extrusion pairs along each chord, including split cap vertices.
    letters=collection.all_objects["YKPAO_South_Lettering"].data
    if not letters.get("plaza_returns"):
        front={}
        for edge in letters.edges:
            a,b=sorted((letters.vertices[i].co for i in edge.vertices),key=lambda p:p.y)
            if .049 < b.y-a.y < .051 and abs(a.z-b.z)<.0001:
                front[tuple(a)]=(a-b).normalized()
        assert len(front)>1800
        for v in letters.vertices:
            direction=front.get(tuple(v.co))
            if direction is not None:
                v.co+=.024*direction
        letters.update()
        side=letters.materials[0].copy()
        side.name="Pao brushed metal returns"
        bs=next(n for n in side.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Base Color'].default_value=(.16,.175,.19,1)
        bs.inputs['Roughness'].default_value=.5
        letters.materials.append(side)
        for f in letters.polygons:
            if abs(f.normal.y)<.45:
                f.material_index=1
        letters['plaza_returns']=True
elif rank=="46":
    # Summer 2026 chapter photo, left side of current_lounge.jpg.
    frame(-300.005787,-232.465361,math.degrees(math.atan2(-.02673146,.99964265)))
    palette.update(iron46="242221",brass46="90704c",fern46="355133",sage46="657347")
    # Recessed firebox, substantial dark cheeks and inset metal door borders.
    for y in (4.832,7.066):
        box(.663,y,2.075,.248,.372,.986,"iron46",radius=.009)
        for offset in (-.124,.124):
            box(.791,y+offset,2.075,.009,.014,.937,"brass46")
    for z in (1.64,2.412):
        box(.657,5.94,z,.049,1.844,.045,"iron46")
    for y in (5.118,5.662,6.238,6.778):
        box(.656,y,2.026,.032,.031,.741,"iron46")
    for y in (5.74,6.16):
        box(.694,y,2.055,.063,.023,.139,"brass46",radius=.009)
    for i in range(6):
        h=(.184,.235,.17,.251,.192,.226)[i]
        box(.686,6.532+i*.056,2.681+h/2,.153,.051,h,
            ("walnut","gold","coal","oak","rust","cream")[i])
    box(.694,4.985,2.762,.174,.254,.164,"coal",radius=.032)
    for i in range(22):
        a=i*2.4
        tr=pose @ Matrix.Translation((.70+.12*math.cos(a),4.98+.208*math.sin(a),
                                      2.85+.068*math.cos(3*a))) @ Matrix.Rotation(a,4,'Z')
        vs=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1,
             matrix=tr @ Matrix.Diagonal((.092,.039,.056,1)))['verts']
        ink=finish_slot("fern46" if i%3 else "sage46")
        for v in vs:
            for f in v.link_faces:
                f.material_index=ink
    box(.62,8.67,1.859,.24,.493,.491,"gold",radius=.084,tilt=-10)
elif rank=="2":
    # Gatewood photo shows dark oak columns with a clock and display-case
    # reflections. Add a framed dial face to the existing atrium clock.
    palette.update(me_clock="c7c2b5",me_bronze="3b2416",me_hand="242329")
    frame(-49.394,-3.26,39.35)
    box(-.06,0,4.97,.036,.73,.074,"me_bronze",radius=.012)
    box(.06,0,4.97,.036,.73,.074,"me_bronze",radius=.012)
    box(0,0,5.006,.14,.66,.036,"me_clock",radius=.01)
    for j in range(12):
        a=j*math.tau/12
        box(0,.245*math.sin(a),5.019+.245*math.cos(a),.022,.025,.036,"me_bronze",radius=.006)
    for a,l in ((.18,.18),(3.55,.13)):
        box(0,l*math.sin(a),5.034+l*math.cos(a),.018,.032,.038,"me_hand",radius=.006,angle=math.degrees(a))
elif rank=="151":
    frame(-750.4582,495.4768,33.0383)
    # Two wheeled equipment trunks beside the rehearsal room piano.
    for y in (1.04,1.93):
        for dx in (-.28,.28):
            for dy in (-.22,.22):
                box(8.78+dx,y+dy,.109,.074,.109,.114,"coal",radius=.026)
        box(8.78,y,.44,.738,.6,.56,"coal",radius=.014)
        for z in (.177,.595,.702):
            box(8.78,y,z,.752,.614,.027,"steel")
        for dx in (-.36,.36):
            for dy in (-.29,.29):
                box(8.78+dx,y+dy,.44,.033,.032,.542,"steel")
        for dy in (-.184,.184):
            box(8.396,y+dy,.589,.026,.063,.106,"steel")
        box(8.405,y,.42,.025,.227,.113,"cream")
        for j in range(3):
            box(8.389,y,.448-j*.026,.007,.158-.021*j,.011,"coal")
    for x,y in ((-2.45,-14.2),(2.45,-9.2)):
        journal(x,y,.82,"navy",4)
        journal(x,y,.852,"gold",-4)
elif rank=="104":
    frame(-425.2839,65.0183,1.4017)
    journal(.62,15.25,1.63,"navy",8)
    journal(.62,15.25,1.662,"gold",-5)
    for x in (-6.45,-3.65):
        journal(x-.53,13.84,1.977,"teal",7)
        journal(x+.41,14.22,1.977,"rust",-4)
    # Pair of cues across the long side and chalk at the corner.
    for j in range(2):
        box(.98,-1.226+j*.046,1.99,1.38,.025,.03,"oak",radius=.01)
        box(.43,-1.226+j*.046,1.99,.283,.029,.031,"navy",radius=.011)
    box(2.16,-1.201,1.995,.04,.04,.04,"sky",radius=.004)
elif rank=="108":
    frame()
    journal(-277.52,411.9,.9,"navy",13)
    journal(-277.52,411.9,.932,"gold",-5)
    lamp(-283.05,404.94,.91)
    # Small service items and a pair of trays on the kitchen worktop.
    for y in (394.52,396.27):
        box(-282.75,y,1.372,.74,.453,.044,"walnut",radius=.012)
        for j in range(4):
            x=-283.02+j*.174
            box(x,y,1.49,.125,.14,.194,"teal" if j%2 else "cream",radius=.027)
            box(x,y,1.594,.135,.148,.018,"steel",radius=.007)
    for j in range(4):
        box(-279.68,392.58+j*.31,1.439,.179,.206,.158,"paper",radius=.025)
        box(-279.68,392.58+j*.31,1.522,.116,.139,.01,"coal",radius=.004)
elif rank=="115":
    frame(-151.99734,-647.596842,-1.3405)
    # Public seminar room and lobby counter.
    for j in range(6):
        x=13.4+j*1.38
        side=1 if j%2 else -1
        y=26.1+side*.61
        journal(x,y,1.03,("navy","teal","rust")[j%3],side*8)
        if j in (1,2,4):
            x+=.457
            box(x,y,1.041,.35,.234,.022,"steel",radius=.008)
            box(x,y-side*.104,1.16,.35,.015,.23,"coal")
            box(x,y-side*.095,1.16,.325,.004,.195,"navy")
            for k in range(4):
                box(x,y+side*(.07-.025*k),1.054,.274,.018,.004,"coal")
                box(x,y-side*.091,1.205-k*.024,.201-.02*k,.002,.009,"sky")
    journal(4.5,17.57,1.02,"navy",8)
    journal(4.5,17.57,1.052,"gold",-4)
elif rank=="44":
    frame()
    # Curved transaction counter and cafe seating near the rehearsal rooms.
    box(-4.53,7.83,1.82,.315,.061,.26,"navy",36,radius=.008)
    box(-4.55,7.858,1.857,.23,.006,.029,"gold",36)
    journal(-3.87,8.21,1.69,"rust",12)
    for x,y in ((-10.41,14.36),(-7.43,17.43)):
        journal(x-.12,y,1.413,"navy",5)
        journal(x-.12,y,1.445,"gold",-5)
    for x,y in ((7.8,3.24),(-6.8,-2.04),(-8.36,-13.04)):
        journal(x+.32,y,1.749,"walnut",8)
        journal(x+.32,y,1.781,"rust",4)
    # P15 shows the exhibits behind framed glass. Existing award cups and
    # shelves project through the two long panes. Leave the south case alone.
    panes=collection.all_objects['Glazed display face']
    if not panes.data.get('history_fronts'):
        inv=panes.matrix_world.inverted()
        for v in panes.data.vertices:
            p=panes.matrix_world @ v.co
            if p.y > -4:
                p.x += .366 if p.x<0 else -.326
                v.co=inv @ p
        panes.data.update()
        panes.data['history_fronts']=True
    palette.update(frame44="392c29",liner44="685448")
    for x,side in ((-2.023,1),(.142,-1)):
        for j in range(6):
            y=-3.35+1.4*j
            box(x+side*.023,y,1.885,.045,.059,1.99,"frame44")
            box(x+side*.048,y,1.885,.008,.019,1.926,"liner44")
            if j<5:
                box(x+side*.058,y+.075,1.091,.026,.092,.086,"steel")
                box(x+side*.074,y+.075,1.091,.008,.014,.034,"coal")
        for z in (.902,2.864):
            box(x+side*.024,.15,z,.048,7.065,.074,"frame44")
        for y in (-3.325,3.625):
            box(x-side*.192,y,1.875,.39,.044,1.96,"frame44")
elif rank=="58":
    frame()
    # Music books, open lectern pages, office and classroom desks.
    for j in range(3):
        journal(-329.03,-275.07,1.72+j*.032,"navy" if j!=1 else "teal",4*j)
    for side in (-1,1):
        box(-325.15+side*.116,-275.93,1.626,.22,.292,.032,"cream")
        for j in range(9):
            box(-325.15+side*.116,-276.04+.026*j,1.643,.156,.005,.002,"walnut")
    for x,y in ((-334.91,-293.4),(-334.765,-299.4),(-334.63,-304.90)):
        journal(x+.53,y,1.137,"teal",-4)
        journal(x+.53,y,1.169,"navy",3)
elif rank=="63":
    frame(-297.172124,-162.42089,-.107668)
    # Reception literature and conference room place settings.
    journal(26.75,8.79,1.13,"navy",90)
    journal(26.75,8.79,1.162,"teal",94)
    for j in range(5):
        x=18.14+j*1.08
        side=1 if j%2 else -1
        journal(x,4.5+side*.51,5.05,("teal","rust","navy")[j%3],side*6)
        box(x+.28,4.5+side*.51,5.123,.085,.09,.146,"steel",radius=.022)
        box(x+.28,4.5+side*.51,5.206,.087,.092,.02,"coal",radius=.006)
elif rank=="76":
    frame()
    # Roller shades inside the west jambs. The old sash looks into brick.
    palette.update(shadeDG="d7c9ae")
    for level in range(2):
        glass=collection.all_objects[f"Fitout {level} Sash Window glass"]
        for f in glass.data.polygons:
            p=glass.matrix_world@f.center
            if p.x>-401.75 or f.area<2 or f.normal.x<.95:
                continue
            x,y,z=p
            box(x+.052,y,z,.025,1.377,1.746,"shadeDG",-.85)
            for j in range(27):
                box(x+.069,y,z-.826+j*.063,.014,1.374,.012,"cream",-.85)
            box(x+.09,y,z+.902,.096,1.536,.085,"cream",-.85)
    # Vary the throws in alternate sleeping bays, keeping the textile edging.
    throws=collection.all_objects["Fitout 1 Throw Slate upholstery"]
    for color in ("teal","rust"):
        finish_slot(color)
        if throws.data.materials.find("Campus finish "+color)<0:
            throws.data.materials.append(mesh.materials[slots[color]])
    for f in throws.data.polygons:
        p=throws.matrix_world@f.center
        if p.x<-390:
            color="teal" if p.y<21 else "rust"
            f.material_index=throws.data.materials.find("Campus finish "+color)
    journal(-396.48,10.3,1.087,"teal",6)
    journal(-396.48,10.3,1.119,"navy",2)
elif rank=="158":
    frame(360.0464,713.0101,-.75)
    for x,y in ((3.2,5.5),(3.2,11.4),(12.3,26.85),(14.9,28.85)):
        journal(x+.44,y,.92,"teal",8)
        journal(x-.44,y,.92,"rust",-7)
    for j in range(3):
        journal(25.28,27.32,.93+j*.032,("navy","gold","teal")[j],j*5)
    for j in range(6):
        box(12.42+.137*j,6.64,.983,.111,.123,.176,("rust","teal","gold")[j%3],radius=.02)
    palette.update(pewOak="ad7340",ribOak="956039",aisle="88293b",seatWine="792739")
    sanctuary=collection.all_objects["Int_Furniture_Sanctuary"]
    if not sanctuary.get("fixed_pews"):
        transform=pose.inverted() @ sanctuary.matrix_world
        chairs=bmesh.new()
        chairs.from_mesh(sanctuary.data)
        # The removable gallery chairs and piano bench remain in their original places.
        remove=[]
        for vertex in chairs.verts:
            x,y,z=transform@vertex.co
            if 7.2<x<24.0 and z<1.55:
                remove.append(vertex)
        assert len(remove)>500
        bmesh.ops.delete(chairs,geom=remove,context='VERTS')
        chairs.to_mesh(sanctuary.data)
        chairs.free()
        sanctuary.data.update()
        assert not sanctuary.data.validate()
        sanctuary["fixed_pews"]=True
    for n in range(14):
        x=8.37+1.12*n
        for side in (-1,1):
            y=36.90+side*3.02
            box(x,y,.554,.524,4.06,.08,"pewOak",radius=.018)
            box(x+.015,y,.619,.464,3.97,.056,"seatWine",radius=.016)
            box(x-.254,y,.85,.061,4.048,.651,"pewOak",tilt=-6)
            box(x-.29,y,1.179,.091,4.056,.05,"pewOak",radius=.017)
            for offset in (-2.024,2.024):
                box(x,y+offset,.676,.586,.078,1.032,"pewOak",radius=.025)
            box(x,y,.346,.358,.078,.356,"pewOak")
            for k in range(3):
                u=y+(k-1)*1.17
                box(x-.365,u,.805,.155,.812,.05,"pewOak")
                box(x-.436,u,.864,.024,.815,.105,"pewOak")
                for j in range(3):
                    box(x-.354,u-.21+j*.078,.931,.108,.066,.209,
                        ("navy","teal","gold")[(j+k+n)%3])
    box(16.31,36.9,.17,18.97,11.91,.019,"aisle")
    box(28.51,36.9,.615,5.433,10.59,.01,"aisle")
    for j in range(3):
        box(25.05+.30*j,36.9,.315+.15*j,.298,5.4,.01,"aisle")
    # Bent timber ribs run just inside the original roof beams.
    for x in (11.4,15,18.6,22.2,25.8,29.4):
        for side in (-1,1):
            points=[]
            for j in range(13):
                t=j/12
                points.append((36.9+side*5.67*(1-t*t),.16+9.25*t))
            for (a,b),(c,e) in zip(points,points[1:]):
                finish_slot("ribOak")
                part=bmesh.ops.create_cube(bm,size=1)["verts"]
                matrix=(pose @ Matrix.Translation((x,(a+c)*.5,(b+e)*.5))
                        @ Matrix.Rotation(-math.atan2(c-a,e-b),4,'X')
                        @ Matrix.Diagonal(Vector((.192,.231,math.hypot(c-a,e-b)+.039,1))))
                for vertex in part:
                    vertex.co=matrix@vertex.co
                for face in {f for v in part for f in v.link_faces}:
                    face.material_index=slots["ribOak"]
    # Gallery photo places the piano on the left, facing the chancel.
    if not sanctuary.get("chancel_orientation"):
        transform=pose.inverted() @ sanctuary.matrix_world
        geom=bmesh.new()
        geom.from_mesh(sanctuary.data)
        region={v for v in geom.verts if (transform@v.co).x>24.65}
        assert all((e.verts[0] in region)==(e.verts[1] in region) for e in geom.edges)
        reflect=transform.inverted() @ Matrix.Translation((0,73.8,0)) @ Matrix.Diagonal(Vector((1,-1,1,1))) @ transform
        bmesh.ops.transform(geom,matrix=reflect,verts=list(region))
        bmesh.ops.reverse_faces(geom,faces=[f for f in geom.faces if f.verts[0] in region])
        geom.to_mesh(sanctuary.data)
        geom.free()
        sanctuary.data.update()
        assert not sanctuary.data.validate()
        sanctuary["chancel_orientation"]=True
    # Paired arch at the Meridian Street entrance and the dark side lights.
    palette.update(archStone="bda78d", facadeGlass="25343e")
    for side in (-1,1):
        y=36.89+side*2.95
        for k in (-1,1):
            box(2.264,y+k*.51,1.357,.052,.968,2.264,"facadeGlass")
        for k in (-1,0,1):
            box(2.225,y+k*1.02,1.357,.085,.055,2.346,"archStone")
        box(2.226,y,2.52,.083,2.098,.069,"archStone")
        for j in range(24):
            def foot(t):
                return Vector((2.116,36.89+side*4.76*(1-t*t),.08+9.44*t))
            start,end=foot(j/24),foot((j+1)/24)
            vector=end-start
            part=bmesh.ops.create_cube(bm,size=1)["verts"]
            matrix=pose @ Matrix.Translation((start+end)/2) @ Matrix.Rotation(
                -math.atan2(vector.y,vector.z),4,"X") @ Matrix.Diagonal(Vector((.313,.248,vector.length+.023,1)))
            for vertex in part:
                vertex.co=matrix@vertex.co
            for face in {f for v in part for f in v.link_faces}:
                face.material_index=slots["archStone"]
    for j,color in enumerate(("rust","gold","moss","teal","navy")):
        box(1.103,36.89,2.807+.122*j,.032,3.7,.122,color)
        box(1.083,36.89,2.807+.122*j,.008,1.35+j*.236,.026,"cream")
elif rank=="184":
    frame(95.6748,-1064.2407,.3147)
    for x in (2.3,5.2):
        journal(x-.24,8.83,.96,"teal",12)
        box(x+.24,9.04,1.035,.104,.11,.15,"steel",radius=.02)
        box(x+.24,9.04,1.121,.11,.115,.022,"navy",radius=.007)
    journal(14.31,9.15,1.32,"teal",90)
    journal(14.31,9.15,1.352,"navy",93)
    for j in range(4):
        box(4.26+.143*j,6.52,1.19,.121,.13,.18,"cream",radius=.017)
        box(4.26+.143*j,6.52,1.295,.125,.134,.03,"teal",radius=.006)
elif rank=="188":
    frame(-990.226,-279.525)
    lounge=collection.all_objects["FSTW_F1_Furnishings"]
    palette.update(loungeFSTW="284468")
    finish_slot("loungeFSTW")
    lounge.data.materials[lounge.data.materials.find("FSTW_Fab_Charcoal")]=mesh.materials[slots["loungeFSTW"]]
    # Checked coverlets and desk hutches in the north wing single rooms.
    palette.update(checkFSTW="42454b",hutchFSTW="ad7147")
    for x,y in ((13.337,20.721),(17.452,20.713),(9.222,20.729)):
        for row in range(7):
            for col in range(10):
                u=x+(col-4.5)*.094
                v=y+(row-3)*.084
                box(u,v,4.481,.094,.084,.006,
                    ("checkFSTW" if col%2 else "paper") if (row+col)%2==0 else "steel")
        dx=x-3.024
        dy=y+.313
        for side in (-1,1):
            box(dx-.151,dy+side*.574,5.028,.273,.032,.852,"hutchFSTW")
        box(dx-.15,dy,5.454,.28,1.18,.037,"hutchFSTW")
        for j in range(5):
            box(dx-.144,dy+.063*j-.31,5.591,.173,.053,.237,
                ("teal","rust","gold","navy","teal")[j])
        journal(dx+.108,dy-.368,4.602,"navy",8)
        lamp(dx+.1,dy+.407,4.602)
    for j in range(4):
        journal(3.344+(-1)**j*.28,9.37+j*.74,4.608,("teal","gold","navy","rust")[j],j*7)
    for y in (2.2,4.66):
        journal(-1.13,y,1.23,"navy",8)
elif rank=="201":
    frame()
    # Two-tone cabinetry, darker counter and cognac upholstery in the model unit.
    palette.update(kitchenW3="534f4b",leatherW3="a05e31",oakW3="946844")
    suite=collection.all_objects["W3_Int_F2_Furn"]
    for src,col in (("W3_QuartzCharcoal","kitchenW3"),("W3_CognacLeather","leatherW3"),
                    ("W3_OakWeathered","oakW3")):
        finish_slot(col)
        slot=suite.data.materials.find(src)
        if slot>=0:
            suite.data.materials[slot]=mesh.materials[slots[col]]
    for z in (4.94,5.94):
        box(-1335.035,-52.2,z+.025,1.05,.927,.05,"cream",radius=.024)
        box(-1335.329,-52.2,z+.068,.38,.925,.036,"navy",radius=.014)
        for k in range(3):
            box(-1335.45+.048*k,-52.2,z+.089,.018,.923,.007,"gold")
    journal(-1333.35,-52.19,4.98,"teal",7)
    journal(-1324.62,-53.39,4.698,"navy",5)
    journal(-1324.62,-53.39,4.73,"rust",-8)
    # Small lobby stands and planters beside the concierge counter.
    for y in (-60.24,-55.09):
        box(-1322.27,y,1.072,.31,.32,.064,"walnut",radius=.014)
        box(-1322.27,y,1.205,.234,.244,.228,"cream",radius=.035)
        for j in range(7):
            a=math.tau*j/7
            box(-1322.27+.066*math.cos(a),y+.066*math.sin(a),1.38,
                .052,.069,.197,"moss",j*51,radius=.021,tilt=24)
elif rank=="189":
    frame(-869.69233,-797.562046,45.292851)
    # Purdue Archives identifies paint and maintenance storage in this facility.
    for j,color in enumerate(("teal","navy","rust","gold","teal")):
        x=-7.64+j*.307
        for z,r,h,mat in ((1.115,.114,.254,"steel"),(1.115,.116,.168,color),
                          (1.246,.122,.012,"coal"),(1.255,.107,.006,"paper")):
            slot=finish_slot(mat)
            verts=bmesh.ops.create_cone(bm,cap_ends=True,segments=28,radius1=r,radius2=r,
                depth=h,matrix=pose @ Matrix.Translation((x,14.375,z)))["verts"]
            for vert in verts:
                for face in vert.link_faces:
                    face.material_index=slot
    for x in (11.95,6.4,-.1):
        journal(x+.61,28.21 if x<10 else 28.42,.834,"teal",-7)
    for j in range(4):
        journal(4.44+j*.92,19.46,.862,("rust","navy","teal","gold")[j],6-j*3)
    for j in range(3):
        journal(10.38,19.35,1.166+j*.032,("teal","rust","navy")[j],j*4)
elif rank=="53":
    frame(346.4,-50.1382,38.5604)
    import random
    rng=random.Random(53)
    palette.update(shade53="20381e",leaf53="37542d",tip53="597435",
                   ribbon53="de9eab",taupe53="b2a494")
    floor=collection.all_objects["SOSH_Interior_Basement_Level"]
    idx=floor.data.materials.find("SOSH_Plaster_DiningTaupe")
    assert idx>=0
    finish_slot("taupe53")
    floor.data.materials[idx]=mesh.materials[slots["taupe53"]]
    # Foundation planting and taller corner shrubs behind the low sign.
    for x,y,w,h in [(-3,14.91,.72,2.45),(-1.68,14.92,.72,.81),(-.33,14.85,.93,.98),
                    (1.04,14.9,.68,.61),(2.16,14.9,.71,.63),(3.4,14.9,.84,.76),
                    (4.9,14.92,.79,.69),(6.48,15.1,.84,.89),(7.9,15.05,1.11,2.2),
                    (8.97,13.08,.89,1.98),(9.11,11.49,.81,1.19)]:
        for k in range(50):
            a=k*2.39996
            t=rng.uniform(-.94,1)
            r=math.sqrt(1-t*t)*rng.uniform(.51,.8)
            p=(x+w*r*math.cos(a),y+w*r*math.sin(a),h*(.48+.37*t))
            mat=finish_slot(rng.choice(("shade53","leaf53","leaf53","tip53")))
            tr=pose @ Matrix.Translation(p) @ Matrix.Diagonal((w*.37,w*.36,h*.189,1))
            for v in bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1,matrix=tr)["verts"]:
                for face in v.link_faces:
                    face.material_index=mat
    # Pink streamers suspended across the dining tables in the event photograph.
    for y in (5.75,9.52,11.57):
        for j in range(40):
            t=(j+.5)/40
            z=.405-.32*math.sin(math.pi*t)
            box(2.03+6.14*t,y,z,.158,.055,.01,"ribbon53",
                tilt=math.degrees(math.atan(.32*math.pi/6.14*math.cos(math.pi*t))))
elif rank=="42":
    frame()
    # Kitchen photograph 27 shows a snack machine and a red drink dispenser.
    palette.update(vendRed="c51c0d",vendSilver="bbb8ad",vendBlack="191922",vendBlue="245196")
    for cy,mat in ((-.595,"vendSilver"),(-1.601,"vendRed")):
        box(3.314,cy,.996,.745,.973,1.802,mat,radius=.028)
        for x in (3.05,3.57):
            for y in (cy-.381,cy+.381):
                box(x,y,.068,.086,.09,.076,"coal")
        box(2.929,cy-.337,1.204,.033,.19,1.146,"vendBlack",radius=.012)
        box(2.904,cy-.337,1.59,.023,.14,.13,"vendBlue")
        for row in range(4):
            for j in range(3):
                box(2.906,cy-.38+j*.045,1.33-.057*row,.018,.032,.032,"paper")
        box(2.92,cy+.101,.421,.055,.565,.196,"vendBlack",radius=.019)
        box(2.886,cy+.101,.436,.018,.49,.092,"steel")
    box(2.928,-.487,1.219,.044,.689,1.223,"vendBlack")
    for row in range(6):
        box(2.874,-.49,.693+.192*row,.094,.669,.019,"steel")
        for j in range(5):
            y=-.749+.13*j
            z=.778+.192*row
            box(2.883,y,z,.057,.111,.141,("navy","rust","gold","teal","vendRed")[(row+j*3)%5],radius=.016)
            box(2.852,y,z,.009,.082,.026,"cream")
    box(2.929,-1.78,1.197,.043,.08,1.374,"paper")
    for j in range(3):
        for row in range(2):
            y=-1.631+j*.18
            z=.97+.34*row
            box(2.92,y,z,.053,.13,.23,"paper",radius=.022)
            box(2.887,y,z,.019,.104,.132,("vendRed","vendBlue","teal")[j],radius=.008)
            box(2.92,y,z-.139,.047,.049,.035,"coal")
    # Counter microwave facing into the kitchen.
    box(3.21,-2.704,1.081,.538,.398,.316,"steel",radius=.016)
    box(3.21,-2.499,1.081,.517,.022,.286,"vendBlack")
    box(3.159,-2.483,1.081,.365,.014,.199,"coal")
    box(3.41,-2.481,1.134,.078,.013,.052,"teal")
    # Dark stained furniture rails and graphic prints inside lounge frames.
    finish_slot("walnut")
    for suffix in ("wood frame","frame post","armrest"):
        obj=collection.all_objects["PGSC lounge "+suffix]
        obj.data.materials[0]=mesh.materials[slots["walnut"]]
    obj=collection.all_objects["PGSC lounge notice board"]
    edges=sorted(set(round((obj.matrix_world @ v.co).y,3) for v in obj.data.vertices))
    for left,right in zip(edges[::2],edges[1::2]):
        if not .48<right-left<1.6:
            continue
        y=(left+right)/2
        box(14.641,y,1.665,.021,right-left,.97,"coal")
        box(14.627,y,1.665,.011,right-left-.084,.88,"paper")
        box(14.618,y,1.704,.008,right-left-.18,.674,"navy")
        for j in range(5):
            box(14.61,y+(j-2)*.061,1.62+.067*math.sin(j),.006,.049,
                .21+.09*j,("gold","teal","sky","rust","gold")[j])
        box(14.61,y,1.308,.006,.29,.024,"walnut")
    # Give the storefront vinyl the heavier strokes visible in the entrance crop.
    for word in ("PURDUE","GRADUATE","STUDENT","CENTER"):
        obj=collection.all_objects["PGSC window graphic lettering "+word]
        offset=Vector((.0031,-.0066,.002))
        verts=[bm.verts.new(obj.matrix_world @ v.co+offset) for v in obj.data.vertices]
        for poly in obj.data.polygons:
            bm.faces.new([verts[k] for k in poly.vertices]).material_index=finish_slot("paper")
    # Graphic interpretation of the Boilermaker Special on the basement study wall.
    palette.update(sky42="8b88a2",iron42="191927",brick42="994f3c")
    def print_panel(layer,y,z,width,height,ink):
        box(-2.108-.002*layer,y,z,.0018,width,height,ink)
    print_panel(0,2.07,-2.142,4.79,2.44,"sky42")
    for j in range(11):
        h=.78+.42*math.sin(j*1.83)
        print_panel(1,.02+j*.413,-2.93+h*.5,.399,h,"brick42")
        for k in range(3):
            print_panel(2,-.11+j*.413+k*.124,-2.93+h*.69,.069,.23,"cream")
    print_panel(2,2.07,-3.115,4.79,.49,"walnut")
    # R16, Purdue OGSPS basement study. Draw in image coordinates on the
    # existing wall, preserving the mural bounds and sightline to the exit.
    palette.update(rim42="cf9753",black42="10101c",shine42="514b62",glass42="bfcfe6")
    def paint(layer,ink,*points):
        verts=[bm.verts.new((-2.11-.0008*layer,4.465-.0114*u,-.922-.00762*v))
               for u,v in points]
        face=bm.faces.new(verts)
        face.normal_update()
        if face.normal.x>0:
            face.normal_flip()
        face.material_index=finish_slot(ink)
    def oval(layer,ink,x,y,w,h):
        paint(layer,ink,*[(x+w*math.cos(j*math.tau/48),y+h*math.sin(j*math.tau/48))
                          for j in range(48)])
    def stroke(layer,ink,a,b,width=1.4):
        x,y=a
        u,v=b
        scale=width*.5/math.hypot(u-x,v-y)
        dx,dy=(v-y)*scale,(x-u)*scale
        paint(layer,ink,(x+dx,y+dy),(u+dx,v+dy),(u-dx,v-dy),(x-dx,y-dy))
    gold,dark,body="rim42","black42","iron42"
    paint(4,dark,(16,169),(109,161),(151,179),(151,274),(20,289))
    paint(5,body,(17,182),(92,178),(92,268),(20,274))
    for v in (179,185,263,269):
        stroke(6,gold,(18,v),(92,v-4))
    paint(6,body,(98,206),(281,176),(364,212),(362,256),(100,278))
    paint(7,gold,(126,105),(273,102),(266,208),(127,214))
    paint(8,body,(131,108),(270,107),(267,200),(131,207))
    paint(9,"glass42",(177,122),(252,128),(253,165),(178,169))
    paint(9,"shine42",(136,122),(160,120),(160,183),(136,186))
    stroke(10,dark,(136,144),(161,143),5)
    oval(10,dark,198,106,88,9)
    stroke(11,gold,(120,108),(217,101))
    for h in (182,187,192):
        stroke(11,gold,(181,h),(267,h-9))
    for x in (128,161):
        oval(9,dark,x,263,19,37)
        oval(10,gold,x,263,12,27)
        oval(11,body,x,263,10,24)
        for i in range(8):
            a=i*math.tau/8
            stroke(12,gold,(x,263),(x+10*math.cos(a),263+25*math.sin(a)),2)
        oval(13,gold,x,263,3,6)
    paint(14,dark,(210,166),(303,145),(310,235),(210,236))
    for i,x in enumerate((260,278,297,312)):
        oval(15+i*2,"shine42",x,190,39,48)
        oval(16+i*2,body,x+2,191,38,47)
    oval(23,dark,316,191,36,44)
    oval(24,gold,318,192,11,13)
    oval(25,body,318,192,9,11)
    stroke(26,gold,(314,187),(322,187),2)
    stroke(27,gold,(322,187),(316,199),2)
    paint(23,dark,(262,61),(327,66),(310,122),(283,121))
    oval(24,gold,295,63,34,7)
    oval(25,body,295,60,33,6)
    for i,(ink,r) in enumerate(((dark,22),(gold,16),("steel",14),("glass42",10))):
        oval(26+i,ink,326,128,r,r*1.15)
    oval(30,"paper",322,123,4,5)
    for x,y,r in ((219,255,21),(365,249,16)):
        oval(25,gold,x,y,r,r+3)
        oval(26,dark,x+1,y,r-2,r+1)
    paint(23,dark,(288,235),(336,234),(361,279),(260,285))
    for i in range(10):
        stroke(24,"shine42",(290+i*5,237),(265+i*10,281-i*.6),2)
    stroke(28,gold,(6,310),(414,285),5)
    # Two colors of seating in 105AB. Keep meeting rooms 108 and 112 dark.
    palette.update(sage42="92ab59",gray42="77796f",brown42="493127")
    for suffix in (() if already_revised else ("chair back","chair cushion")):
        obj=collection.all_objects["PGSC "+suffix]
        start=len(obj.data.materials)
        for mat in ("sage42","gray42","vendBlack"):
            finish_slot(mat)
            obj.data.materials.append(mesh.materials[slots[mat]])
        for poly in obj.data.polygons:
            p=obj.matrix_world @ poly.center
            poly.material_index=start+((int(p.x>2.55)) if -1.31<p.x<7.6 and p.y<-3 else 2)
    for suffix in (() if already_revised else ("basement teal seating","basement black powder coat")):
        obj=collection.all_objects["PGSC "+suffix]
        obj.data.materials[0]=mesh.materials[slots["vendBlack"]]
elif rank=="196":
    frame(-704.9732,2143.6076,-2.98)
    # West fitness room. The operator's photo shows a long two-tier rack against
    # the mirror and adjustable benches facing the glazed treadmill curve.
    palette.update(rubberFW="27272b",orangeFW="b24a25",chocolateFW="532f24",canvasFW="aa3720")
    def disc(x,y,z,r,length,material,axis='X'):
        slot=finish_slot(material)
        tr=pose @ Matrix.Translation((x,y,z)) @ Matrix.Rotation(math.pi/2,4,axis)
        vs=bmesh.ops.create_cone(bm,cap_ends=True,segments=16,radius1=r,radius2=r,depth=length,matrix=tr)["verts"]
        for v in vs:
            for f in v.link_faces:
                f.material_index=slot
    for x in (21.88,24.26,26.64):
        box(x,42.76,1.986,2.375,.052,3.45,"orangeFW")
        box(x,42.716,1.709,2.302,.057,2.155,"steel")
        box(x,42.716,2.82,2.338,.068,.048,"coal")
    for x in (21.58,24.26,26.94):
        box(x,41.91,.755,.078,.115,1.11,"steel")
        box(x,41.91,.237,.104,1.06,.074,"coal")
    for level in (0,1):
        z=.654+.466*level
        y=41.728+.26*level
        for sign in (-1,1):
            box(24.26,y+.153*sign,z,5.54,.109,.061,"steel")
        for j in range(16):
            x=21.785+j*.33
            r=.126-.012*(j//4)-level*.022
            disc(x,y,z+r+.031,.022,.32,"steel")
            for sign in (-1,1):
                disc(x,y+sign*.151,z+r+.031,r,.109,"rubberFW")
                disc(x,y+sign*.21,z+r+.031,.034,.012,"gold")
    for y in (34.16,36.42,38.68):
        for x in (22.74,23.95):
            box(x,y,.246,.117,.672,.092,"steel")
            box(x,y,.423,.085,.107,.355,"steel")
        box(23.345,y,.55,1.39,.095,.108,"steel")
        box(23.903,y,.656,.476,.352,.119,"rubberFW",radius=.031)
        box(23.051,y,.865,1.184,.351,.132,"rubberFW",tilt=22,radius=.036)
        box(22.722,y,.731,.078,.085,.407,"steel")
    # Reading area and furnished apartment.
    journal(32.1,67.86,.63,"teal",8)
    journal(32.1,67.86,.662,"rust",-6)
    lamp(38.416,1.7,4.948)
    journal(39.07,1.66,4.948,"navy",9)
    box(36.66,3.2,4.738,.396,1.255,.046,"navy",radius=.02)
    for i in range(3):
        box(36.54+.05*i,3.2,4.766,.021,1.247,.012,"cream")
    journal(39.82,12.4,4.638,"gold",5)
    patio=collection.all_objects["FW_Patio_And_Playground"]
    slot=patio.data.materials.find("Ext_Umbrella_White")
    assert slot>=0
    patio.data.materials[slot]=mesh.materials[finish_slot("canvasFW")]
    interior=collection.all_objects["FW_Furniture_L1"]
    black=interior.data.materials.find("Int_Leather_Black")
    brown=len(interior.data.materials)
    interior.data.materials.append(mesh.materials[finish_slot("chocolateFW")])
    local=pose.inverted() @ interior.matrix_world
    for f in interior.data.polygons:
        if f.material_index==black and (local @ f.center).y>65:
            f.material_index=brown
    # Mirrors, overhead trim and bike row in the fitness tour.
    palette.update(mirrorFW="eff5fa")
    chrome=mesh.materials[finish_slot("mirrorFW")]
    shader=chrome.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Metallic"].default_value=1
    shader.inputs["Roughness"].default_value=.054
    for x in (21.88,24.26,26.64):
        box(x,42.681,1.709,2.298,.016,2.151,"mirrorFW")
    for y in (32.33,33.58,34.83,36.08,37.33):
        for x in (24.97,25.96):
            box(x,y,.259,.102,.594,.118,"coal",radius=.027)
        box(25.47,y,.331,1.12,.105,.072,"steel")
        disc(25.199,y,.602,.284,.141,"steel")
        disc(25.199,y,.602,.204,.16,"rubberFW")
        box(25.79,y,.761,.087,.089,.884,"steel",tilt=11)
        box(25.87,y,1.225,.337,.246,.09,"rubberFW",radius=.043)
        box(25.036,y,.934,.079,.088,1.219,"steel",tilt=-12)
        box(24.92,y,1.516,.096,.529,.061,"rubberFW",radius=.024)
        box(24.892,y,1.613,.055,.241,.202,"coal",tilt=-17)
        for sign in (-1,1):
            box(25.442,y+sign*.152,.609,.087,.29,.059,"steel")
            box(25.442,y+sign*.287,.612,.146,.117,.075,"rubberFW",radius=.016)
elif rank=="221":
    frame(-975.066,752.75,45.2872)
    palette.update(blueZBT="163b91",wallZBT="07589b",tieZBT="503c31",deckZBT="634438")
    # In the chapter drone view the double A is nearest the rear parking lot.
    roof=collection.all_objects["ZBT_Ext_Roof"].data
    paint=roof.materials.find("ZBT_Mat_tex_roof_paint")
    assert paint>=0
    # The old texture reversed the line order. Lay out the strokes in survey space.
    roof.materials[paint]=roof.materials[roof.materials.find("ZBT_Roof_TPO_White")]
    def stroke(x1,y1,x2,y2):
        box(-6.65-(x1+x2)/2,-10.86-(y1+y2)/2,9.358,
            math.hypot(x2-x1,y2-y1)+.08,.144,.012,"navy",
            math.degrees(math.atan2(y2-y1,x2-x1)))
    for cx in (-2.05,2.05):
        stroke(cx-1.74,.55,cx,4.67)
        stroke(cx,4.67,cx+1.74,.55)
        stroke(cx-.95,2.26,cx+.95,2.26)
    for line in ((-4.9,-.48,-1.83,-.48),(-1.83,-.48,-4.9,-4.64),(-4.9,-4.64,-1.83,-4.64),
                 (-1.03,-.48,-1.03,-4.64),(2.61,-.48,5.87,-.48),(4.24,-.48,4.24,-4.64)):
        stroke(*line)
    for top in (-.48,-2.56):
        path=[(-1.03,top),(.87,top),(1.52,top-.36),(1.74,top-1.04),
              (1.52,top-1.72),(.87,top-2.08),(-1.03,top-2.08)]
        for a,b in zip(path,path[1:]):
            stroke(*a,*b)
    box(-16.8,4.41,.027,7.68,.357,.054,"tieZBT")
    trim=collection.all_objects["ZBT_Ext_Trim"].data
    trim.materials[trim.materials.find("ZBT_Deck_Terracotta")]=mesh.materials[finish_slot("deckZBT")]
    for z in (.439,.731,1.023):
        box(2.6,23.658,z,16.39,.058,.139,"deckZBT")
    # Raised blue lettering on weathered timber in the chapter's gazebo view.
    for j in range(6):
        box(-16.8,4.41,.145+j*.22,7.68,.347,.21,"tieZBT" if j%2 else "deckZBT",radius=.012)
    def chapter_letters(key,body,xyz,size,rz,color):
        data=bpy.data.curves.new(key,"FONT")
        data.body,data.size,data.align_x,data.extrude=body,size,"CENTER",.024
        data.materials.append(mesh.materials[finish_slot(color)])
        ob=bpy.data.objects.new(key,data)
        collection.objects.link(ob)
        ob.matrix_world=pose @ Matrix.Translation(xyz) @ Matrix.Rotation(rz,4,'Z') @ Matrix.Rotation(math.pi/2,4,'X')
    chapter_letters("Garden name","Zeta Beta Tau",(-16.8,4.623,.357),1.009,math.pi,"blueZBT")
    # Award photograph shows an illuminated blue backdrop with silver letters.
    box(5.536,6.99,1.528,.032,4.71,3.01,"wallZBT")
    box(5.493,6.99,3.003,.095,4.71,.067,"cream")
    chapter_letters("Awards wall","Z E T A   B E T A   T A U",(5.51,6.99,2.52),.277,-math.pi/2,"paper")
    journal(2.6,13.883,.83,"navy",6)
    for j,x in enumerate((-3.8,-.60,5.8,9)):
        for y in (12.23,14.94):
            journal(x+.18,y,4.02,("teal","navy","rust","gold")[j],4*j)
elif rank=="199":
    frame(-991.704422,619.254765,17.04739)
    palette.update(timberSN="75523a",railSN="98745a",cedarSN="8a6344",
                   flagSN="55242b",wallSN="35363c",floorSN="624538",tileSN="b6aea2")
    # The chapter's group photograph shows two decks across the recessed south bay.
    for x in (-6.19,-2.83,.63,3.99):
        box(x,-8.04,4.02,.196,.217,8.04,"timberSN")
        box(x,-4.08,3.416,.191,.19,6.832,"timberSN")
    for z in (3.584,6.884):
        for y in (-8.04,-4.08):
            box(-1.1,y,z-.292,10.5,.234,.287,"timberSN")
        for i in range(24):
            box(-6.19+i*10.18/23,-5.99,z-.133,.069,4.179,.175,"cedarSN")
        for i in range(26):
            box(-1.1,-3.936-i*.164,z-.025,10.48,.158,.05,"railSN")
        for h in (.136,1.084):
            box(-1.1,-8.125,z+h,10.44,.124,.094,"timberSN")
        for i in range(74):
            box(-6.268+.1416*i,-8.132,z+.609,.048,.052,.942,"railSN")
        box(-1.1,-8.125,z+1.151,10.55,.153,.04,"railSN")
    # Suspended chapter flag on the lower beam.
    box(-1.1,-8.219,2.764,1.576,.028,1.023,"flagSN")
    data=bpy.data.curves.new("South deck insignia","FONT")
    data.body,data.size,data.align_x,data.extrude="ΣΝ",.754,"CENTER",.009
    data.materials.append(mesh.materials[finish_slot("paper")])
    ob=bpy.data.objects.new(data.name,data)
    collection.objects.link(ob)
    ob.matrix_world=pose @ Matrix.Translation((-1.1,-8.239,2.511)) @ Matrix.Rotation(math.pi/2,4,'X')
    for level,source,finish in (("F1","SN_Charcoal_Wainscot","wallSN"),("F1","SN_LVT_Plank","tileSN"),
                                ("Upper","SN_Walnut_Plank","floorSN"),("Upper","SN_Charcoal_Wainscot","wallSN")):
        obj=collection.all_objects["SN_Int_"+level+"_Arch"]
        idx=obj.data.materials.find(source)
        assert idx>=0
        obj.data.materials[idx]=mesh.materials[finish_slot(finish)]
    # Solid gable fronts with sloping rake caps at the eave.
    palette.update(gableSN="904938")
    for x in (-4.4,-1.1,2.2):
        points=[bm.verts.new(pose @ Vector((x+u,y,z)))
                for y in (-4.28,-3.37) for u,z in ((-1.15,10.08),(1.15,10.08),(0,10.81))]
        for face in ((0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)):
            bm.faces.new([points[k] for k in face]).material_index=finish_slot("gableSN")
        for side in (-1,1):
            box(x+.577*side,-4.315,10.464,1.419,.162,.146,"cream",tilt=side*32)
            box(x+.577*side,-3.817,10.512,1.403,.898,.052,"coal",tilt=side*32)
    # Mottled gray floor in the chapter's 2022 renovation photographs.
    mat=mesh.materials[slots["tileSN"]]
    nodes,links=mat.node_tree.nodes,mat.node_tree.links
    coords=nodes.new("ShaderNodeTexCoord")
    noise=nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value=3.8
    noise.inputs["Detail"].default_value=4
    ramp=nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color=(.192,.171,.158,1)
    ramp.color_ramp.elements[1].color=(.733,.691,.622,1)
    links.new(coords.outputs["Object"],noise.inputs["Vector"])
    links.new(noise.outputs["Fac"],ramp.inputs[0])
    links.new(ramp.outputs[0],nodes.get("Principled BSDF").inputs["Base Color"])
elif rank=="19":
    frame(-170.251278,-332.801721,1.2455)
    # Double pull bars and kick plates at the south portal.
    for side in (-1,1):
        x=36.2+side*.51
        box(x,.153,2.064,.943,.062,.071,"steel",radius=.012)
        box(x,.153,1.262,.97,.061,.216,"steel")
        for dx in (-.372,.372):
            box(x+dx,.102,2.064,.034,.106,.034,"coal")
        box(x,.044,2.064,.79,.033,.035,"steel",radius=.013)
    # Display rack and book stacks near the long reading-room window wall.
    for x in (14.2,23.4):
        journal(x-.53,3.18,1.892,"navy",11)
        journal(x-.53,3.18,1.924,"teal",-4)
        journal(x+.67,2.86,1.892,"rust",-6)
    for x in (16.23,21.78,25.44):
        for j in range(5):
            box(x+j*.063,.61,1.985,.057,.201,.266,
                ("teal","rust","gold","navy","moss")[j])
            box(x+j*.063,.714,1.916,.047,.009,.035,"paper")
    box(27.64,5.6,2.139,.812,.366,.394,"walnut")
    for j in range(3):
        for k in range(4):
            box(27.334+k*.201,5.791+j*.027,2.237-j*.087,.187,.016,.181,
                ("rust","navy","gold","teal")[(j+k)%4])
            box(27.334+k*.201,5.802+j*.027,2.302-j*.087,.133,.006,.023,"paper")
    # PCRC equipment inventory: compact food scales and mixers on stainless islands.
    for y in (29.8,33.6):
        box(31.42,y,2.141,.39,.42,.098,"coal",radius=.02)
        box(31.42,y-.048,2.202,.345,.061,.028,"steel")
        box(31.42,y+.022,2.223,.323,.313,.045,"steel",radius=.012)
        box(31.42,y-.166,2.194,.157,.049,.013,"sky")
        for k in range(3):
            box(31.534+k*.028,y-.166,2.195,.019,.025,.013,"cream")
        box(32.38,y,2.13,.327,.417,.076,"navy",radius=.026)
        box(32.38,y+.139,2.326,.182,.123,.349,"navy",radius=.046)
        box(32.38,y,2.519,.22,.445,.13,"navy",radius=.043)
        box(32.38,y-.072,2.381,.023,.023,.152,"steel")
        slot=finish_slot("steel")
        for vert in bmesh.ops.create_cone(bm,cap_ends=False,segments=36,radius1=.084,radius2=.144,
                    depth=.171,matrix=pose @ Matrix.Translation((32.38,y-.074,2.254)))["verts"]:
            for face in vert.link_faces:
                face.material_index=slot
        journal(34.974,y,2.092,"teal",5)
elif rank=="43":
    frame(-205.407503,330.613891,-50.656995)
    palette.update(hedgePUSH="314f26",tipsPUSH="53813a",darkPUSH="193317",pavingPUSH="c6bda8")
    # Entry planting, paving joints and bent-tube racks from the Purdue plaza view.
    for i in range(7):
        for j in range(3):
            box(14.25+3*i,18.31+2.25*j,.031,2.993,2.243,.062,"pavingPUSH")
    import random
    rng=random.Random(43)
    for x0,n in ((28.98,13),(16.98,3)):
        box(x0+.205*(n-1),15.36,.072,n*.41,1.27,.144,"walnut")
        for i in range(n):
            for k in range(12):
                x=x0+.41*i+rng.uniform(-.21,.21)
                y=15.36+rng.uniform(-.37,.37)
                z=rng.uniform(.285,.622)
                slot=finish_slot(rng.choice(("hedgePUSH","darkPUSH","tipsPUSH")))
                tr=pose @ Matrix.Translation((x,y,z)) @ Matrix.Diagonal((.337,.321,.29,1))
                for v in bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1,matrix=tr)["verts"]:
                    for f in v.link_faces:
                        f.material_index=slot
    for x in (16.26,17.29,18.32,19.35,20.38,27.1,28.13,29.16,30.19,31.22):
        for sign in (-1,1):
            box(x,21.2+.292*sign,.388,.052,.052,.652,"coal",radius=.018)
            box(x,21.2+.292*sign,.075,.13,.135,.026,"coal")
        for j in range(16):
            a=(j+.5)*math.pi/16
            box(x,21.2+.292*math.cos(a),.714+.292*math.sin(a),.052,.052,.061,
                "coal",90,tilt=-math.degrees(a))
    for x in (29.44,31.58):
        box(x,8.935,1.697,.346,.235,.034,"coal",radius=.012)
        box(x,8.935,1.84,.053,.045,.284,"steel")
        box(x,8.935,2.016,.52,.06,.327,"coal",radius=.015)
        box(x,8.902,2.016,.481,.012,.283,"navy")
    journal(28.88,10.52,1.68,"teal",-6)
    for x in (-3.985,5.415):
        box(x+.722,6.57,2.437,.226,.178,.226,"cream",radius=.014)
        box(x+.722,6.57,2.518,.23,.181,.039,"teal")
        for j in range(3):
            box(x-.73+j*.185,6.58,2.381,.161,.239,.114,("navy","teal","sky")[j],radius=.012)
            box(x-.73+j*.185,6.58,2.442,.107,.049,.009,"paper")
    # 2024 staff photo: paired aluminum doors below a broad divided transom.
    palette.update(pullPUSH="858c90")
    for x in (22.068,24.432,23.25):
        box(x,14.047,1.674,.087,.148,2.214,"pullPUSH")
    for z in (.659,2.746):
        box(23.25,14.047,z,2.351,.144,.137,"pullPUSH")
    for side in (-1,1):
        x=23.25+side*.578
        box(x,14.064,1.538,1.056,.077,.069,"pullPUSH")
        box(x,14.115,1.94,.302,.014,.162,"paper")
        box(x,14.124,1.97,.209,.007,.031,"navy")
        box(x,14.124,1.911,.137,.007,.023,"coal")
        for z in (1.357,1.713):
            box(23.25+.133*side,14.156,z,.044,.149,.041,"coal")
        box(23.25+.133*side,14.23,1.535,.041,.046,.397,"coal",radius=.015)
elif rank=="102":
    palette.update(plumWND="6a334e",goldWND="c1a051",blueWND="32517e",mapleWND="955124")
    furn=collection.all_objects["Windsor_Interior_Furniture"]
    mats=furn.data.materials
    ids={m.name:i for i,m in enumerate(mats)}
    new={}
    for col in ("plumWND","goldWND","blueWND","mapleWND"):
        new[col]=len(mats)
        mats.append(mesh.materials[finish_slot(col)])
    frame(-55.7,-24.4,90.29)
    parlor=pose.inverted() @ furn.matrix_world
    frame(-50.923271,-35.595966,135.29)
    wing=pose.inverted() @ furn.matrix_world
    for f in furn.data.polygons:
        if f.material_index==ids["WND_Fabric_Sage"]:
            x,y,z=parlor @ f.center
            if 1.3<z<2.3 and -5.2<x<-.8 and -8<y<-3.6:
                f.material_index=new["plumWND" if x> -2.69 else "goldWND"]
        elif f.material_index in (ids["WND_Fabric_Burgundy"],ids["WND_Fabric_PurdueGold"],
                                  ids["WND_Bedding_White"],ids["WND_QuarterSawn_Oak"]):
            x,y,z=wing @ f.center
            if -8.35<x<-.47 and -11<y<-.47 and 4.63<z<6.85:
                f.material_index=new["mapleWND" if f.material_index==ids["WND_QuarterSawn_Oak"] else "blueWND"]
    for x in (-5.917,-3.017):
        for sign in (-1,1):
            box(x+sign*.554,-.957,5.843,.031,.281,.886,"mapleWND")
        box(x,-.955,6.295,1.144,.286,.033,"mapleWND")
        box(x,-.853,6.064,1.085,.032,.431,"mapleWND")
        box(x,-.955,5.875,1.085,.263,.032,"mapleWND")
    frame(-55.7,-24.4,90.29)
    journal(-3.58,-6.88,1.65,"teal",7)
    journal(-3.58,-6.88,1.682,"navy",-4)
    # Burgundy high-back textile and a pair of loose lounge chairs.
    mat=mesh.materials[finish_slot("plumWND")]
    nodes,links=mat.node_tree.nodes,mat.node_tree.links
    coords=nodes.new("ShaderNodeTexCoord")
    pattern=nodes.new("ShaderNodeTexVoronoi")
    pattern.inputs["Scale"].default_value=15
    pattern.inputs["Randomness"].default_value=.42
    ramp=nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position=.12
    ramp.color_ramp.elements[0].color=(.45,.17,.225,1)
    ramp.color_ramp.elements[1].position=.235
    ramp.color_ramp.elements[1].color=(.102,.019,.054,1)
    links.new(coords.outputs["Object"],pattern.inputs["Vector"])
    links.new(pattern.outputs["Distance"],ramp.inputs[0])
    links.new(ramp.outputs[0],nodes.get("Principled BSDF").inputs["Base Color"])
    for x,col in ((-3.64,"plumWND"),(-2.44,"goldWND")):
        for sign in (-1,1):
            for dy in (-.272,.272):
                box(x+sign*.294,-8.54+dy,1.329,.047,.047,.298,"walnut")
            box(x+sign*.328,-8.54,1.716,.093,.648,.328,col,radius=.046)
        box(x,-8.54,1.546,.718,.708,.203,col,radius=.055)
        box(x,-8.855,1.808,.72,.127,.721,col,radius=.06)
    frame(-50.923271,-35.595966,135.29)
    for x in (-5.917,-3.017):
        box(x,-.965,6.082,.026,.247,.386,"mapleWND")
    for x,side in ((-6.517,-1),(-2.417,1)):
        for y in (-3.565,-2.175):
            box(x+side*.421,y,5.239,.027,.027,.268,"coal")
        box(x+side*.421,-2.87,5.376,.028,1.424,.028,"coal")
elif rank=="103":
    frame()
    palette.update(walnutFP="53362e",counterFP="635951",navyFP="1b375f",orangeFP="d6451c",rugFP="213447")
    for n,color in (("FPH_Res_F4_wood_oak","walnutFP"),("FPH_Res_F4_wood_walnut","walnutFP"),
                    ("FPH_Res_F4_stone_counter","counterFP"),("FPH_Res_F4_bed_gold","navyFP"),
                    ("FPH_F1_Lobby_carpet_dark","rugFP")):
        obj=collection.all_objects[n]
        obj.data.materials[0]=mesh.materials[finish_slot(color)]
    for j in range(1,7):
        fabric="orange" if j in (4,5) else "navy"
        obj=collection.all_objects[f"FPH_F1_LobCh{j}_{fabric}_fabric"]
        obj.data.materials[0]=mesh.materials[finish_slot(fabric+"FP")]
    # Replace the uniform color of the lobby rug with a mottled blue weave.
    mat=mesh.materials[slots["rugFP"]]
    nodes,links=mat.node_tree.nodes,mat.node_tree.links
    coords=nodes.new("ShaderNodeTexCoord")
    noise=nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value=32
    ramp=nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color=(.013,.024,.047,1)
    ramp.color_ramp.elements[1].color=(.111,.194,.279,1)
    links.new(coords.outputs["Object"],noise.inputs["Vector"])
    links.new(noise.outputs["Fac"],ramp.inputs[0])
    links.new(ramp.outputs[0],nodes.get("Principled BSDF").inputs["Base Color"])
    # Dark timber end frames in the housing gallery.
    for y in (14.91,18.51):
        for x in (17.78,19.759):
            for sign in (-1,1):
                box(x,y+.482*sign,11.927,.063,.061,1.05,"walnutFP",radius=.007)
            box(x,y,12.336,.056,.934,.102,"walnutFP",radius=.008)
    journal(18.305,17.33,12.16,"teal",5)
    journal(18.305,17.33,12.192,"rust",-9)
    for y in (40.4,41.4,42.4,43.4,45.4,46.4,47.4):
        box(4.487,y,.53,.044,.621,.598,"cream",radius=.014)
        for x,rad,mat in ((4.518,.285,"coal"),(4.543,.269,"steel"),(4.567,.216,"navy"),(4.584,.188,"coal")):
            slot=finish_slot(mat)
            tr=Matrix.Translation((x,y,.531)) @ Matrix.Rotation(math.pi/2,4,"Y")
            for v in bmesh.ops.create_cone(bm,cap_ends=True,segments=40,radius1=rad,
                        radius2=rad,depth=.026,matrix=tr)["verts"]:
                for f in v.link_faces:
                    f.material_index=slot
        box(4.477,y,.945,.063,.75,.162,"steel",radius=.015)
        box(4.514,y-.196,.949,.023,.227,.092,"coal")
        box(4.531,y-.196,.949,.014,.127,.041,"sky")
        for j in range(4):
            box(4.525,y+.085+j*.06,.96,.032,.031,.028,"coal")
        box(4.551,y+.243,.536,.067,.055,.172,"cream",radius=.018)
elif rank=="47":
    frame()
    palette.update(leatherST="672b23",oakST="885832",leafST="659142")
    # Recessed north steps. Low flower tubs flank the rails in the WBAA view.
    for x in (-3.12,1.94):
        box(x,31.927,.216,.653,.626,.432,"coal",radius=.067)
        box(x,31.927,.438,.709,.685,.09,"steel",radius=.033)
        for k in range(12):
            a=math.tau*k/12
            u,v=x+.261*math.cos(a),31.927+.261*math.sin(a)
            box(u,v,.575,.213,.091,.312,("moss","leafST")[k%2],30*k,radius=.042,tilt=32)
            box(u,v,.736+.034*math.sin(3*a),.09,.091,.083,("gold","rust","cream")[k%3],30*k,radius=.04)
    # Racks and hymnals fixed to the backs of the two banks of oak pews.
    for x in [10.2-1.1*j for j in range(11)]+[-4.5-1.12*j for j in range(5)]:
        for y in (7.95,14.75):
            for side in (-1,1):
                v=y+.938*side
                box(x-.312,v,.756,.15,1.362,.038,"oakST")
                box(x-.38,v,.816,.026,1.362,.097,"oakST")
                for j in range(4):
                    u=v-.496+j*.326
                    box(x-.291,u,.892,.065,.185,.235,"leatherST",radius=.008)
                    box(x-.291,u,1.011,.051,.17,.007,"paper")
                    box(x-.326,u,.947,.005,.074,.013,"gold")
elif rank=="51":
    frame()
    palette.update(damask="68243a", fold="481e2b", mahogany="4c3028", sandstone="d3c2a3")
    # Three west bays. Keep the center of each leaded light clear.
    for y in (82.2,84.35,86.5):
        box(316.03,y,3.59,.048,1.97,.048,"gold")
        for side in (-1,1):
            for j in range(7):
                box(316.04+.04*(j%2),y+side*(.56+.063*j),2.155,.072,.071,2.85,
                    "damask" if j%2 else "fold")
            box(316.11,y+side*.75,1.74,.035,.455,.058,"gold")
    for side in (-1,1):
        y=83.4+side*.91
        box(325.12,y,1.32,.1,.24,1.2,"sandstone")
        for j in (-1,0,1):
            box(325.055,y+j*.072,1.34,.038,.041,.97,"cream")
        for z in (.82,1.89):
            box(325.066,y,z,.205,.31,.095,"cream")
    box(325.08,83.4,2.032,.19,2.4,.14,"sandstone")
    for j in range(-11,12):
        box(324.97,83.4+j*.098,2.03,.05,.047,.085,"cream")
    # Library stile and rail panels stop at both study entrances.
    for y,length in ((89.4,2.22),(92.6,2.24)):
        box(326.68,y,2.19,.048,length,3.14,"mahogany")
        for z in (.74,1.53,3.49):
            box(326.64,y,z,.06,length,.083,"walnut")
        for j in range(5):
            box(326.64,y+(j-2)*.535,2.16,.054,.06,3.06,"walnut")
    for x,w in ((321.665,3.33),(325.99,1.36)):
        box(x,88.305,2.18,w,.044,3.1,"mahogany")
        for z in (.75,1.55,3.49):
            box(x,88.34,z,w,.044,.08,"walnut")
    # Freestanding radio cabinet with grille, tuning scale and hinged lid.
    box(326.385,92.48,1.25,.51,1.08,1.02,"walnut")
    for z in (.705,1.775):
        box(326.38,92.48,z,.575,1.15,.12,"mahogany")
    box(326.12,92.48,1.195,.036,.92,.68,"coal")
    for j in range(-5,6):
        box(326.09,92.48+j*.078,1.195,.035,.032,.66,"oak")
    box(326.105,92.48,1.625,.047,.49,.094,"gold")
elif rank=="98":
    # Follow the slight rotation of the original foyer and stair.
    frame(-1.443,-3.558,.88)
    palette.update(cherry="512127", cherry_light="783d35", amber="ffda84")
    box(1.90,0,3.407,5.1,.116,.108,"cherry",tilt=-40.37)
    for j in range(14):
        z=1.081+j*3/13
        x=j*.2715
        box(x+.14,-.036,z+.009,.297,.085,.036,"cherry_light")
        for dx in (0,.136):
            h=.69+.85*dx
            box(x+dx,0,z+h/2,.049,.049,h,"cherry")
            for u,w in ((.16,.076),(.27,.066),(.47,.081),(.77,.069)):
                box(x+dx,0,z+u*h,w,w,.058,"cherry_light",angle=45)
    for x,z in ((0,1.081),(3.8,4.08)):
        box(x,0,z+.42,.155,.155,1.31,"cherry")
        for dz,w,h in ((.07,.2,.13),(.94,.205,.082),(1.03,.173,.08),(1.103,.113,.076)):
            box(x,0,z+dz,w,w,h,"cherry_light")
    # Pier-mounted porch sconces, with an inset warm lens and dark cap.
    frame(-6.464,-5.463,.88)
    for side in (-1,1):
        y=2.55*side
        box(-.057,y,2.715,.135,.15,.245,"amber")
        for z in (2.582,2.85):
            box(-.057,y,z,.177,.195,.038,"coal")
        for s in (-1,1):
            box(-.124,y+.072*s,2.715,.021,.019,.258,"coal")
elif rank=="117":
    frame(-508.848457,162.412921,1.421044)
    # The anniversary photographs show a stained stair and wood foyer floor.
    for part in ("SK_InteriorFurnishings","SK_InteriorStructure"):
        obj=bpy.data.objects[part]
        to_local=pose.inverted() @ obj.matrix_world
        wood=obj.data.materials.find("SK_WalnutWood")
        assert wood>=0
        for poly in obj.data.polygons:
            finish=obj.data.materials[poly.material_index].name
            if finish=="SK_FoyerMarble":
                poly.material_index=wood
            elif finish=="SK_WhiteTrim":
                x,y,z=to_local @ poly.center
                if 14.95<x<18.6 and 18.35<y<23.1 and .74<z<5:
                    poly.material_index=wood
    # Cased openings and panels flank the hall, with the full stair run clear.
    for y,x,width in ((14.04,15.89,5.04),(14.04,22.28,3.33),(23.82,16.36,5.62),(23.82,23.18,1.53)):
        box(x,y,1.27,width,.048,1.01,"walnut")
        for z in (.84,1.8):
            box(x,y,z,width,.098,.073,"oak")
        count=round(width/.64)
        for j in range(count+1):
            box(x+(width-.08)*(j/count-.5),y,1.325,.058,.068,.87,"oak")
    for x in (19.196,22.405):
        box(x,23.825,2.04,.128,.18,2.56,"walnut")
    box(20.8,23.824,3.296,3.38,.182,.139,"walnut")
    for x in (3.55,7.2):
        for y in (27.6,32.8):
            for dx in (-.71,0,.71):
                for side in (-1,1):
                    box(x+dx,y+.29*side,1.533,.45,.31,.018,"moss")
                    box(x+dx,y+.29*side,1.558,.234,.234,.032,"paper",radius=.014)
                    box(x+dx+.16,y+.29*side,1.55,.02,.175,.01,"steel")
    for x in (16.52,19.88):
        for y in (28,32.6):
            box(x,y,1.043,.17,.17,.59,"walnut")
            box(x,y,1.362,.61,.59,.063,"oak")
            lamp(x,y,1.394)
    for j,color in enumerate(("teal","rust","navy")):
        journal(15.68+.49*j,7.23,1.524,color,8*j-9)
    palette["claret"]="784039"
    box(13.55,20.028,2.336,.041,7.64,3.144,"claret")
    for y in (16.19,14.01):
        box(13.605,y,1.901,.157,.134,2.29,"walnut")
    box(13.607,15.1,3.03,.162,2.32,.147,"walnut")
    box(13.61,20.045,.841,.095,7.64,.146,"walnut")
    for x in (18.396,20.604):
        box(x,14.025,1.996,.144,.175,2.469,"walnut")
    box(19.5,14.025,3.215,2.35,.189,.163,"walnut")
    for side in (-1,1):
        y=18.52+side*1.925
        for j in range(5):
            x=26.47+.34*j
            box(x,y,1.193-.15*j,.06,.06,.901,"paper")
            if j<4:
                box(x+.17,y,1.134-.15*j,.034,.034,.765,"paper")
        box(27.15,y,1.347,1.65,.078,.069,"paper",tilt=23.8)
        box(25.43,18.52+side*4.30,1.656,2.417,.08,.078,"paper")
        for j in range(13):
            box(24.33+.187*j,18.52+side*4.30,1.196,.041,.041,.9,"paper")
elif rank=="118":
    frame()
    # Stack the existing two beds in one double, retaining both mattresses.
    for label in ("Bed frame Walnut","Duvet Ivory linen","Headboard Slate upholstery",
                  "Pillow Painted warm white","Throw Slate upholstery"):
        obj=bpy.data.objects["Fitout 1 "+label]
        inv=obj.matrix_world.inverted()
        for v in obj.data.vertices:
            p=obj.matrix_world @ v.co
            if -2.81<p.x<-1.38 and -.9<p.y<1.55:
                p.x-=2.58
                if label.startswith("Bed frame"):
                    p.z=max(p.z,4.29)
                if label.startswith("Headboard"):
                    p.z=max(p.z,4.3)
                p.z+=1.30
                v.co=inv @ p
        obj.data.update()
    palette.update(maple="cc9960", cherry_sauce="9b3921", peas="758348")
    for obj in collection.all_objects:
        if not obj.name.startswith(("Fitout Detail Back cushion","Fitout Detail Inlay","Fitout Detail Stitch")):
            continue
        inv=obj.matrix_world.inverted()
        for v in obj.data.vertices:
            p=obj.matrix_world @ v.co
            if -2.81<p.x<-1.38 and -.9<p.y<1.55 and 4.6<p.z<5.2:
                p.x-=2.58
                p.z+=1.30
                v.co=inv @ p
        obj.data.update()
    for x in (-5.33,-4.025):
        for y in (-.785,1.38):
            box(x,y,5.116,.098,.098,2.312,"maple")
        for z in (4.39,5.68,6.16):
            box(x,-.08 if z==6.16 else .295,z,.071,1.41 if z==6.16 else 2.16,.134,"maple")
    for y in (.67,1.21):
        box(-3.946,y,5.027,.07,.067,2.134,"maple")
    for j in range(6):
        box(-3.94,.94,4.18+j*.295,.092,.52,.05,"maple")
    # The original serving-line photograph shows one full well and three pans.
    box(0,16,1.51,2.8,1.24,.207,"steel")
    for x,y,w,d,food in ((-.45,16,.74,1.03,"gold"),(.45,15.65,.8,.3,"peas"),
                         (.45,16,.8,.3,"cherry_sauce"),(.45,16.35,.8,.3,"moss")):
        box(x,y,1.623,w,d,.05,"coal")
        box(x,y,1.65,w-.024,d-.024,.041,"steel")
        box(x,y,1.674,w-.08,d-.08,.017,food)
        for j in range(5):
            for k in range(3):
                box(x+(j-2)*w*.153,y+(k-1)*d*.21,1.693,.078,.047,.028,food,17*j-11*k)
    for x in (-1.32,1.32):
        box(x,16.49,1.958,.047,.047,.732,"steel")
        box(x,16.17,2.299,.054,.68,.062,"steel")
    box(0,16.16,2.348,2.75,.79,.066,"steel")
    box(0,15.80,2.307,2.44,.039,.054,"cream")
    for x in (-1.17,-1.04,1.075,1.195):
        box(x,15.78,1.638,.044,.59,.035,"coal",7)
        box(x-.039,16.078,1.64,.088,.131,.029,"steel",7)
    # The formal-room photo shows a raised lid, brown leather and pale chairs.
    lid=bpy.data.objects["Piano.001"]
    pivot=Matrix.Translation((-9.97,-10.4,1.603))
    if lid.matrix_world.translation.z < 1.7 and abs(lid.matrix_world.to_euler().y)<.01:
        lid.matrix_world=pivot @ Matrix.Rotation(math.radians(-27),4,'Y') @ pivot.inverted() @ lid.matrix_world
    box(-8.79,-11.04,1.875,.032,.039,.659,"walnut")
    palette["leather"]="633b34"
    for label,color in (("Velvet fern","leather"),("Slate upholstery","cream")):
        seat=bpy.data.objects["Fitout 0 Upholstery "+label]
        material=mesh.materials[finish_slot(color)]
        if material.name not in seat.data.materials:
            seat.data.materials.append(material)
        for face in seat.data.polygons:
            face.material_index=len(seat.data.materials)-1
    for x in (-6.95,-3.09):
        box(x,-5.07,.885,.118,.118,.59,"walnut")
        box(x,-5.07,1.202,.59,.535,.061,"walnut")
        lamp(x,-5.07,1.233)
    # South entry and low stoop at the central bay, aligned to the masonry.
    frame(-.52,-15.99,.778)
    box(0,0,1.89,1.81,.24,2.67,"cream")
    box(0,-.135,1.656,1.13,.068,2.142,"walnut")
    for x in (-.26,.26):
        for z in (1.14,2.066):
            box(x,-.18,z,.404,.048,.793,"coal")
    for j in range(4):
        box((j-1.5)*.27,-.137,2.93,.225,.037,.276,"coal")
    box(.406,-.23,1.62,.065,.092,.23,"gold")
    for side in (-1,1):
        x=.733*side
        box(x,-.15,1.874,.245,.188,2.57,"paper")
        for z in (.7,3.05):
            box(x,-.185,z,.31,.224,.16,"cream")
        box(side*1.088,.095,2.58,.097,.413,.069,"coal")
        box(side*1.088,-.133,2.411,.173,.164,.287,"gold")
        for z in (2.24,2.576):
            box(side*1.088,-.133,z,.238,.224,.055,"coal")
    box(0,-.132,3.246,2.055,.389,.152,"paper")
    for j in range(4):
        h=.59-.1475*j
        box(0,-.54-.343*j-(.27 if j else 0),h/2,2.42,.923 if not j else .375,h,"cream")
    for x in (-3.167,3.167):
        box(x,.047,2.285,1.902,.18,1.897,"paper")
        box(x,-.055,2.325,1.709,.062,1.642,"coal")
        for j in range(-3,4):
            box(x+j*.279,-.103,2.325,.048 if j%3 else .08,.068,1.678,"paper")
        for j in range(-2,3):
            box(x,-.103,2.325+.403*j,1.728,.063,.039,"paper")
        box(x,-.068,1.435,2.061,.217,.107,"cream")
    # Narrow the center flower bed so the landing and door are unobstructed.
    for obj in collection.all_objects:
        if not obj.name.startswith(("Fitout Detail Botanical","Fitout Detail Bed ","Fitout Detail Coping")):
            continue
        if not any(-2.5<(obj.matrix_world @ v.co).x<0 and (obj.matrix_world @ v.co).y<-15.9 for v in obj.data.vertices):
            continue
        inv=obj.matrix_world.inverted()
        for v in obj.data.vertices:
            p=obj.matrix_world @ v.co
            if -2.5<p.x<2.5 and p.y<-15.9 and p.z<1.18:
                p.x=1.72+.327*p.x
                v.co=inv @ p
        obj.data.update()
elif rank=="142":
    frame(-2.45,7.968,-1.787628)
    # Room 112. Extend the brick facing around the framed teaching board.
    palette.update(clay="995c49",burnt="824b40",grout="bda79b")
    for y in (2.735,8.185):
        box(2.266,y,3.58,.081,1.14,2.29,"grout")
        for row in range(26):
            for j in range(6):
                lo=max(-.57,-.57+j*.228-.114*(row%2))
                hi=min(.57,-.57+(j+1)*.228-.114*(row%2))
                if hi-lo>.02:
                    box(2.314,y+(lo+hi)/2,2.48+row*.088,.02,hi-lo-.009,.078,
                        "burnt" if (row+j)%4==0 else "clay")
        box(2.339,y,3.055,.075,.726,.77,"coal")
        for j in range(9):
            box(2.382,y,2.744+j*.078,.026,.686,.026,"walnut")
    for y in (3.312,7.598):
        box(2.32,y,3.273,.094,.129,1.76,"cream")
    box(2.26,5.455,2.462,.16,4.36,.171,"cream")
    for y in (3.64,4.79,6.03,7.28):
        box(2.347,y,2.454,.018,.105,.058,"steel")
    # Portable presentation stand on the lectern.
    box(3.894,3.61,2.467,.326,.217,.014,"coal")
    box(3.874,3.61,2.641,.029,.029,.344,"coal")
    box(3.892,3.706,2.816,.064,.231,.052,"coal")
    box(3.89,3.806,2.783,.047,.042,.027,"steel")
    for y in (5.39,6.51):
        box(3.85,y,1.71,.072,.077,.715,"coal")
        box(3.85,y,1.389,.666,.083,.06,"coal")
    for x in (3.53,4.54,5.55,6.56):
        for side in (-1,1):
            journal(x,-5.45+side*.475,2.135,"navy" if side==1 else "walnut",side*90)
    journal(-5.99,4.13,1.824,"teal",13)
    box(-4.78,5.9,2.396,.388,.28,.047,"coal")
    box(-4.78,5.9,2.544,.055,.05,.284,"steel")
    box(-4.78,5.9,2.75,.676,.06,.39,"coal")
    box(-4.78,5.934,2.75,.627,.011,.338,"navy")
    # Paired handrails along the existing north stair.
    for x in (-1.434,1.034):
        for j in (0,3,6):
            box(x,10.594+.3*j,1.694-.193*j,.045,.045,.91,"coal")
        box(x,11.493,1.579,2.34,.054,.056,"coal",angle=90,tilt=32.76)
elif rank=="145":
    frame(392.0808,-579.3571,.5828)
    palette.update(espresso="52342d",cedar="aa744b",poppy="d43931",midnight="18323c")
    # The upgraded study lounge has a deep teal ceiling and walnut portals.
    room=bpy.data.objects["CE_Int_L4_Clubhouse"]
    for old,new in (("CE_Clubhouse_TealCeil","midnight"),("CE_Sofa_VelvetBrown","espresso"),
                    ("CE_Chair_Cognac","walnut"),("CE_Wood_Walnut","walnut")):
        idx=room.data.materials.find(old)
        if idx>=0:
            room.data.materials[idx]=mesh.materials[finish_slot(new)]
    for y in (49.8,53.8,57.8,61.8):
        for side in (-1,1):
            box(32.08,y+side*1.302,11.277,.09,.065,2.414,"steel")
            box(32.10,y+side*1.638,11.273,.04,.59,2.407,"walnut")
        box(32.046,y,12.465,.115,2.679,.077,"steel")
        box(32.019,y,12.779,.053,3.995,.513,"walnut")
        for z in (12.81,12.928):
            box(31.987,y,z,.021,3.998,.018,"gold")
        for dx in (-.685,.685):
            journal(36.3+dx,y,10.821,"navy",11)
            box(36.3+dx,y-.28,10.841,.39,.24,.041,"steel")
            box(36.3+dx,y-.155,10.976,.39,.025,.253,"coal")
    # Slatted screens along the outdoor seating and the grill.
    for j in range(20):
        box(6.32,28.82,10.271+.095*j,5.33,.045,.044,"cedar")
    for x in (3.69,6.32,8.95):
        box(x,28.87,11.155,.062,.053,2.12,"coal")
    for x in (4.11,9.43):
        box(x,27.75,11.69,.067,.068,3.181,"coal")
        for j in range(10):
            a=(j+.5)*math.pi/10
            box(x+.3-.3*math.cos(a),27.75,13.28+.3*math.sin(a),
                .104,.041,.041,"coal",tilt=math.degrees(a)-90)
        for j in range(4):
            box(x+.6,27.75,13.27-j*.034,.079+.077*j,.079+.077*j,.037,"coal")
        box(x+.6,27.75,13.134,.225,.225,.033,"gold")
    # Corner apartment bedding and desk, based on the operator gallery.
    box(8.347,2.998,14.202,1.506,1.338,.051,"poppy")
    for x in (7.608,9.086):
        box(x,2.998,14.024,.035,1.338,.35,"poppy")
    for x in (7.874,8.347,8.82):
        for y in (2.561,3.018,3.475):
            box(x,y,14.232,.311,.103,.012,"paper")
            box(x,y,14.234,.103,.309,.013,"paper")
    for j in range(3):
        box(8.01+j*.333,2.189,14.348,.314,.173,.339,
            ("sky","rust","navy")[j],j*7-6,radius=.044)
    journal(7.959,4.157,14.311,"rust",7)
    lamp(8.763,4.214,14.312)
    for j in range(3):
        journal(3.36,3.81,13.981+j*.032,("rust","navy","teal")[j],j*8)
    # Towel shelving and vanity accessories in the photographed unit type.
    for z in (14.86,15.19,15.52):
        box(10.19,4.789,z,.477,.343,.031,"oak")
        for j in range(3):
            box(10.20,4.79,z+.055+j*.067,.363,.249,.069,
                ("cream","rust","paper")[j],radius=.021)
    for x in (9.961,10.427):
        box(x,4.794,15.195,.029,.338,.717,"walnut")
    for x,col,h in ((8.797,"sky",.154),(8.95,"cream",.125),(9.699,"navy",.175)):
        box(x,4.882,14.453+h/2,.077,.079,h,col,radius=.012)
        box(x,4.882,14.468+h,.039,.038,.032,"steel")
    for j in range(4):
        box(9.437,5.893,13.592+j*.002,1.1-j*.104,.58-j*.104,.003,
            "teal" if j%2==0 else "cream")
    for x in (2.507,3.433):
        box(x,5.412,14.481,.482,.335,.019,"walnut")
        box(x,5.412,14.508,.267,.263,.036,"paper",radius=.017)
        box(x+.184,5.401,14.494,.018,.215,.009,"steel")
    box(4.379,6.94,14.608,.18,.176,.245,"coal",radius=.021)
    for j in range(4):
        box(4.326+.034*j,6.94,14.817,.018,.021,.266,"oak",tilt=j*9-13)
    for x in (26.0,27.43):
        journal(x,56.55,10.506,"navy",15)
    for x in (29.28,31.19):
        box(x,64.211,11.737,1.719,.084,2.789,"walnut")
        box(x,64.143,11.74,1.475,.067,2.518,"steel")
        box(x,64.074,12.88,1.403,.178,.137,"espresso")
        for j in range(13):
            h=.198+.21*math.cos(j*.86)**2
            box(x+.098*(j-6),64.045,12.812-h/2,.092,.067,h,"moss",tilt=j%4*4-6)
elif rank=="186":
    frame(984.009338,51.890934,-17.683779335)
    palette.update(port="782a36",ebony="292027",transom="222c36",violet="492856")
    # The chapter film shows white divided leaves, sidelights and a radial fanlight.
    box(2.718,30.018,1.578,.088,2.494,2.286,"cream")
    for side in (-1,1):
        for offset,width in ((.424,.616),(1.062,.231)):
            y=30.018+side*offset
            box(2.668,y,1.603,.033,width,1.774,"transom")
            for j in range(-2,3):
                box(2.643,y,1.603+j*.298,.025,width,.031 if j else .134,"cream")
            if width>.5:
                for dy in (-.105,.105):
                    box(2.642,y+dy,1.603,.026,.024,1.775,"cream")
        box(2.606,30.018+side*.078,1.559,.085,.033,.252,"gold")
    for j in range(-24,25):
        y=j*.049
        h=.813*math.sqrt(1-(y/1.221)**2)
        box(2.627,30.018+y,2.71+h/2,.045,.05,h,"transom")
    for j in range(1,6):
        a=j*math.pi/6
        length=1/math.hypot(math.cos(a)/1.22,math.sin(a)/.81)
        box(2.593,30.018+math.cos(a)*length/2,2.71+math.sin(a)*length/2,
            length,.021,.023,"cream",angle=90,tilt=-j*30)
    box(2.61,30.018,2.695,.08,2.467,.067,"cream")
    # Dark seating, burgundy feature wall and chapter banners seen in the hall.
    seats=bpy.data.objects["Int_Furnishings"]
    index=seats.data.materials.find("Int_Leather_Cognac")
    if index>=0:
        seats.data.materials[index]=mesh.materials[finish_slot("ebony")]
    for y,w in ((27.746,5.292),(33.958,3.884)):
        box(8.484,y,1.957,.026,w,3.064,"port")
    for y in (26.12,27.33,34.49):
        box(8.51,y,2.315,.027,.805,1.32,"violet")
        for z in (1.74,2.856):
            box(8.529,y,z,.018,.799,.035,"gold")
        for j,w in enumerate((.53,.469,.568,.348)):
            box(8.53,y,2.376-.135*j,.025,w,.029,"paper")
        box(8.529,y,2.62,.029,.192,.192,"gold",angle=90,tilt=45)
    # Film shows the timber billiard table in a separate recreation room.
    for x in (10.43,11.49):
        for y in (37.94,40.08):
            box(x,y,.762,.137,.144,.684,"walnut")
            box(x,y,.473,.155,.159,.095,"coal")
    box(10.96,39.01,1.051,1.479,2.635,.214,"walnut")
    box(10.96,39.01,1.172,1.301,2.45,.034,"moss")
    for side in (-1,1):
        box(10.96+side*.695,39.01,1.212,.096,2.635,.124,"oak")
        box(10.96,39.01+side*1.27,1.212,1.32,.094,.128,"oak")
        for y in (37.793,39.01,40.227):
            box(10.96+side*.644,y,1.28,.101,.103,.022,"coal",radius=.009)
    for j in range(6):
        box(10.93+.048*math.sin(j*2.1),39.6+.052*math.cos(j*2.1),1.214,
            .049,.049,.049,("paper","gold","navy","rust","coal","teal")[j],radius=.022)
elif rank=="21":
    frame(-105.105555492,139.662375981,40.106509196)
    # Follow each actual riser. The photographed upholstery wraps over the nose.
    palette.update(plum="643c83",lagoon="007579",lapis="154b91",graphite="363037",birch="bc874f")
    for i,colors in enumerate((("lagoon","plum"),("lapis","graphite"),("plum","lagoon"),
                                ("graphite","lapis"),("lagoon","plum"))):
        y,z=18.6+1.05*i,.9+.45*i
        for j,x in enumerate((16.65+.3*i,19.55+.3*i)):
            color=colors[j]
            box(x,y+.266,z+.113,1.641,.607,.053,color,radius=.022)
            box(x,y+.006,z+.003,1.642,.128,.247,color,radius=.03)
        start=15.2+.3*i
        for j in range(1,4):
            box((start+22.35)/2,y-.003,z-.109*j,22.35-start,.007,.008,"birch")
        for j in range(4):
            box((start+22.35)/2,y+.604+.12*j,z+.002,22.35-start,.009,.005,"birch")
        # Short return seats at the aisle end of the lower tiers.
        if i<3:
            box(21.774,y+.314,z+.07,.957,.57,.138,("graphite","plum","lapis")[i],-6,radius=.04)
    for j in range(13):
        box(23.25,18.614+.446*j,.624+.173*j,1.689,.026,.012,"birch")
    for x in (19.25,20.13,21.02,21.91,22.8):
        box(x,24.191,11.147,.849,.42,.777,"oak")
        box(x,23.972,11.146,.79,.035,.735,"birch")
        box(x,23.949,10.869,.206,.019,.022,"steel")
    box(21,23.994,10.746,4.387,.102,.029,"cream")
    for x in (19.41,19.63,19.85):
        box(x,24.32,10.186,.166,.178,.247,"paper",radius=.026)
        box(x,24.32,10.329,.177,.183,.044,"walnut",radius=.012)
    for x in (20.25,22.44):
        journal(x,22.163,10.161,"navy",8)
    # Project the left ends of the five seat rows towards the lobby, keeping
    # the aisle edge fixed. Move the fabric and nosing with each tread.
    def seating_point(p):
        x,y,z=p
        if 15.1<x<22.35 and 18.4<y<23.9 and z<2.96:
            p.y-=max(0,22.35-x)*.169
        return p
    for obj in collection.all_objects:
        if already_revised or not obj.name.startswith("DSAI_IntAtrium_") or obj.name.split("_")[-1] not in (
                "Oak","PurpleFabric","TealFabric","CharcoalFabric","RoyalBlue"):
            continue
        local=pose.inverted() @ obj.matrix_world
        undo=local.inverted()
        for v in obj.data.vertices:
            p=local @ v.co
            if 15.1<p.x<22.35 and 18.4<p.y<23.9 and p.z<2.96:
                v.co=undo @ seating_point(p)
        obj.data.update()
    for v in bm.verts:
        v.co=pose @ seating_point(pose.inverted() @ v.co)
    # Fine joints in the limestone piers on the long street elevation.
    palette["mortar_joint"]="92887a"
    for y in (.38,7.82,30.58,38.04):
        for j in range(1,20):
            z=.48+.568*j
            if 8.31<z<9.4:
                continue
            box(-.382,y,z,.012,.87,.018,"mortar_joint")
            for side in (-1,1):
                box(-.19,y+side*.441,z,.38,.01,.018,"mortar_joint")
    # R2/R9 show a cloudy blue and rose field behind small points of light.
    # Replace the atrium print only, leaving the separate stair finish intact.
    import numpy as np
    wall = bpy.data.objects["DSAI_IntAtrium_NeuralWall"]
    mat = wall.data.materials[0]
    if mat.name != "DSAI_Atrium_Print":
        mat = mat.copy()
        mat.name = "DSAI_Atrium_Print"
        wall.data.materials[0] = mat
    tex = next(n for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE')
    w, h = 1024, 512
    art = bpy.data.images.get("Atrium star field") or bpy.data.images.new("Atrium star field", w, h)
    rng = np.random.default_rng(21)
    y, x = np.mgrid[:h,:w]
    cloud = np.zeros((h,w))
    for step in (128,64,32,16,8,4,2):
        noise = rng.normal(size=(h//step+1,w//step+1))
        i,j = y//step,x//step
        a,b = (y%step)/step,(x%step)/step
        cloud += (step/128)**.31 * ((1-a)*((1-b)*noise[i,j]+b*noise[i,j+1])
                                    + a*((1-b)*noise[i+1,j]+b*noise[i+1,j+1]))
    rgba = np.ones((h,w,4),dtype=np.float32)
    rgb = rgba[:,:,:3]
    rgb[:] = [.32,.36,.54] + cloud[:,:,None]*[.088,.054,.05]
    rgb += np.exp(-((y-270-100*np.sin(x*.009))/102)**2)[:,:,None]*[.23,.067,.029]
    for u,v in rng.integers([20,20],[w-20,h-20],(640,2)):
        r = rng.random()**6*2.6+.36
        dist = np.arange(-19,20)**2
        d = (dist[:,None]+dist)/(r*r)
        rgb[v-19:v+20,u-19:u+20] += (np.exp(-d)+.32*np.exp(-d/25))[:,:,None]*[.97,.84,.71]
    # Thin light trails link some of the larger nodes in the landing photo.
    points = rng.integers([0,0],[w,h],(50,2))
    for u,v in points:
        for ix in np.argsort(((points-[u,v])**2).sum(axis=1))[1:4]:
            pu,pv = points[ix]
            t = np.linspace(0,1,400)
            xx,yy = np.rint(u+t*(pu-u)).astype(int),np.rint(v+t*(pv-v)).astype(int)
            rgb[yy,xx] += [.115,.155,.18]
    art.pixels.foreach_set(rgba.clip(0,1).ravel())
    art.update()
    art.pack()
    tex.image = art
elif rank=="23":
    frame(0,0,.49207)
    # BRWN 3154 is the shared instrumentation center. Remove the third-floor
    # magnet displays and their stanchions, retaining desks, floor and lighting.
    if not already_revised:
        obj=bpy.data.objects["BRWN_Interior_Rooms"]
        local=pose.inverted() @ obj.matrix_world
        edit=bmesh.new()
        edit.from_mesh(obj.data)
        remove=[]
        for v in edit.verts:
            x,y,z=local @ v.co
            if 9.82<x<19.36 and 9.82<y<12.58 and 7.716<z<10.28:
                remove.append(v)
        selected=set(remove)
        assert remove and all(all(w in selected for w in edge.verts)
                              for v in remove for edge in v.link_edges)
        bmesh.ops.delete(edit,geom=remove,context="VERTS")
        edit.to_mesh(obj.data)
        edit.free()
        assert not obj.data.validate()
    palette.update(white_case="e6e9eb",anodized="424950",counter="ded6ca")
    for j,x in enumerate((11.2,14.6,18.0)):
        box(x,11.2,8.568,2.66,1.018,.087,"counter")
        for side in (-1,1):
            box(x+side*.991,11.2,8.127,.631,.946,.825,"steel")
            for k in range(3):
                box(x+side*.991,10.713,7.86+k*.259,.592,.043,.236,"white_case")
                box(x+side*.991,10.683,7.932+k*.259,.196,.03,.019,"coal")
        box(x-.795,11.38,8.636,.324,.222,.045,"coal")
        box(x-.795,11.38,8.825,.063,.057,.363,"coal")
        box(x-.795,11.342,9.027,.593,.054,.38,"coal")
        box(x-.795,11.311,9.027,.559,.011,.337,"navy")
        box(x-.795,10.922,8.627,.473,.168,.029,"anodized")
        for k in range(4):
            box(x-.795,10.866+k*.036,8.645,.437,.021,.008,"coal")
        journal(x+.991,10.959,8.612,"navy",5)
    # Display silhouettes from Purdue's three instrument portraits.
    box(11.42,11.16,8.65,.314,.508,.076,"white_case")
    box(11.42,11.34,8.867,.236,.152,.429,"white_case")
    box(11.42,11.08,8.842,.329,.27,.038,"coal")
    box(11.42,11.16,9.088,.225,.354,.131,"white_case")
    box(11.42,11.03,8.982,.109,.093,.108,"anodized")
    for dx in (-.046,.046):
        box(11.42+dx,11.021,9.2,.064,.108,.166,"coal",tilt=-19)
    box(11.42,11.235,9.267,.084,.084,.226,"coal")
    box(11.42,11.235,9.4,.132,.132,.082,"anodized")
    box(11.684,11.28,9.079,.304,.161,.156,"coal")
    box(14.831,11.198,8.804,1.025,.695,.381,"white_case",radius=.045)
    box(14.998,11.184,8.821,.212,.727,.411,"anodized",radius=.028)
    box(14.611,11.165,9.004,.378,.314,.029,"steel")
    box(14.49,10.845,8.695,.082,.035,.035,"coal")
    box(18.132,11.25,8.991,.437,.731,.755,"white_case",radius=.045)
    box(18.132,10.928,9.285,.379,.196,.313,"white_case",radius=.048)
    box(18.132,10.823,9.293,.205,.046,.174,"navy",radius=.018)
    box(18.13,10.873,8.858,.239,.047,.229,"anodized")
    box(18.13,10.844,8.904,.189,.028,.098,"paper")
    for x in (-.14,1.96,4.06,6.16):
        box(x,18.513,2.06,.197,.101,.735,"steel")
        box(x,18.572,2.061,.153,.042,.632,"paper")
    box(11.42,11.213,8.841,.193,.118,.057,"coal")
    box(11.42,11.079,9.038,.136,.137,.083,"coal")
    box(11.42,11.127,9.182,.195,.169,.115,"anodized")
    for i in range(4):
        box(11.647+.034*i,11.308,9.08,.015,.177,.174,"anodized")
    for x in (11.2,14.6,18):
        for j in range(7):
            box(x-1.007,11.303,9.132-.034*j,.036,.008,.019,"sky")
            box(x-.798,11.303,9.132-.034*j,.23+.107*math.sin(j),.008,.01,"steel")
    for x in (.31,5.76):
        box(x,19.092,.514,.418,.463,.93,"coal")
        box(x,19.092,1.002,.449,.483,.062,"steel")
        box(x,19.092,1.037,.291,.28,.019,"coal")
        for j in range(6):
            box(x-.175+j*.07,19.329,.553,.017,.024,.792,"steel")
    # R11 shows a cream controller beside the display and a black unit
    # linked to the camera by a high loop. Bench coordinates are estimated.
    box(10.988,11.39,8.745,.293,.324,.267,"anodized",radius=.012)
    box(11.009,11.327,8.739,.248,.259,.179,"cream",radius=.009)
    for j in range(6):
        box(10.981+.025*j,11.194,8.782,.009,.009,.045,"steel")
    for x in (10.87,10.912):
        box(x,11.217,8.729,.018,.026,.019,"moss")
    box(12.098,11.384,8.76,.194,.283,.296,"coal",radius=.013)
    box(12.098,11.239,8.763,.164,.012,.244,"anodized")
    for z in (8.689,8.782):
        box(12.099,11.225,z,.068,.021,.039,"steel",radius=.009)
    box(12.046,11.225,8.844,.015,.019,.014,"moss")
    path = [Vector((11.744+.352*t,11.28+.096*t,9.155-.25*t+1.025*t*(1-t)))
            for t in (j/32 for j in range(33))]
    for a,b in zip(path,path[1:]):
        link = Matrix.Translation((a+b)/2) @ (b-a).to_track_quat('Z','Y').to_matrix().to_4x4()
        cable = bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=8,
                                     radius1=.008,radius2=.008,depth=(b-a).length+.002,
                                     matrix=pose @ link)
        for vert in cable["verts"]:
            for face in vert.link_faces:
                face.material_index = slots["coal"]
elif rank=="38":
    frame()
    # Public-facing reception desks for AGAD 121 and the dean's suite.
    for x,y,z in ((-30.14,8.68,3.66),(18.085,8.47,3.68)):
        box(x,y,z+.019,.331,.201,.038,"coal")
        box(x,y,z+.145,.045,.054,.262,"steel")
        box(x,y,z+.35,.57,.049,.346,"coal")
        box(x,y-.027,z+.35,.53,.008,.309,"navy")
        box(x,y-.255,z+.015,.401,.146,.027,"coal")
        for j in range(3):
            journal(x-.819,y+.064,z+j*.032,("gold","navy","teal")[j],4*j)
        box(x+1.12,y+.21,z+.097,.483,.178,.193,"walnut")
        for j in range(3):
            box(x+.973+.147*j,y+.216,z+.251,.125,.023,.222,"paper")
            box(x+.973+.147*j,y+.232,z+.299,.118,.012,.065,("gold","teal","moss")[j])
    # A dark fascia carries the department name. Convert the type to local mesh.
    box(-30.14,9.265,3.123,3.45,.047,.434,"coal")
    font=bpy.data.curves.new("AGAD reception lettering","FONT")
    font.body="OFFICE OF ACADEMIC PROGRAMS"
    font.align_x="CENTER"
    font.align_y="CENTER"
    font.size=.163
    font.extrude=.002
    text_obj=bpy.data.objects.new("AGAD reception lettering",font)
    collection.objects.link(text_obj)
    bpy.context.view_layer.update()
    temp=bpy.data.meshes.new_from_object(text_obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    transform=Matrix.Translation((-30.14,9.295,3.123)) @ Matrix.Rotation(math.pi,4,"Z") @ Matrix.Rotation(math.pi/2,4,"X")
    glyphs=[bm.verts.new(transform @ v.co) for v in temp.vertices]
    for poly in temp.polygons:
        bm.faces.new([glyphs[k] for k in poly.vertices]).material_index=finish_slot("gold")
    bpy.data.meshes.remove(temp)
    bpy.data.objects.remove(text_obj,do_unlink=True)
    bpy.data.curves.remove(font)
    for x in (20.35,21.625):
        for side in (-1,1):
            journal(x,11.9+side*.309,3.289,"teal" if side>0 else "navy",side*4)
    for x,y in ((24.6,11.63),(26.46,13.72)):
        lamp(x+.531,y+.122,3.288)
        box(x-.136,y,3.31,.393,.257,.043,"steel")
        box(x-.136,y+.124,3.441,.394,.023,.251,"coal")
    for x in (-5.606,.331):
        for y in (5.43,7.09,8.73,10.39):
            box(x,y,3.762,.092,.346,.096,"gold")
            box(x,y,3.761,.096,.274,.024,"walnut")
elif rank=="55":
    frame(90.2,-403,.8)
    # Chapter accounts identify a collection of historic newspapers.
    palette.update(newsprint="eadcbc",ink="413834",archive="805c36")
    for j,(x,y) in enumerate(((2.412,4.191),(4.194,3.606))):
        box(x,y,1.358,.508,.609,.028,"archive")
        box(x,y,1.377,.485,.584,.012,"newsprint")
        for dy in (.221,.132,-.236):
            box(x,y+dy,1.385,.44,.007,.003,"ink")
        for k in range(9):
            box(x-.184+.046*k,y+.176,1.386,.027,.053,.005,"ink")
        for col in range(3):
            for line in range(18):
                if col==j and line<9:
                    continue
                box(x+(col-1)*.147,y+.109-.019*line,1.386,
                    .122-.011*((line+2*col)%4),.004,.003,"ink")
        box(x+(j-1)*.147,y+.033,1.386,.127,.161,.004,"steel")
        box(x+(j-1)*.147,y+.033,1.39,.093,.096,.005,"coal",19)
    for j,col in enumerate(("navy","rust","moss")):
        journal(3.27,4.27,1.345+j*.032,col,4*j-3)
    # Paneled sides and low brass rails around the foyer case.
    for side in (-1,1):
        box(13.29,4.025+side*.663,1.93,.049,.046,.909,"gold")
        box(13.258,4.025+side*.363,1.041,.038,.583,.611,"walnut")
    box(13.27,4.025,1.495,.055,1.385,.054,"gold")
    box(13.211,4.025,1.263,.051,.537,.145,"gold")
    box(13.182,4.025,1.263,.016,.477,.087,"navy")
    for side in (-1,1):
        x=10.3+side*2.065
        box(x,10.903,.839,.385,.38,.238,"coal")
        box(x,10.903,.973,.418,.405,.058,"cream")
        for k in range(8):
            a=math.pi*k/4
            box(x+.104*math.cos(a),10.903+.104*math.sin(a),1.101+.03*(k%3),
                .19,.206,.29,"moss",k*17,radius=.061)
elif rank=="78":
    frame()
    # The suite is below the basement. Leave the survey origin at grade.
    if not already_revised:
        obj=bpy.data.objects["WSLR_Int_L1_Furn"]
        inv=obj.matrix_world.inverted()
        for v in obj.data.vertices:
            p=obj.matrix_world @ v.co
            if -6<p.x<9 and -20<p.y<-12 and p.z<3.85:
                p.z-=8
                v.co=inv @ p
        obj.data.update()
    palette.update(tile="b8b6a9",block="d8d1bb",diffuser="fffee4",sage="6f9257")
    box(1.6,-16.8,-8.046,15.26,12.0,.16,"tile")
    box(1.6,-16.8,-4.25,15.26,12.0,.16,"cream")
    box(1.6,-15.495,-6.15,.14,9.33,3.64,"block")
    for x in (-5.95,9.15):
        box(x,-16.8,-6.15,.14,11.95,3.64,"block")
    for y in (-10.88,-22.72):
        box(1.6,y,-6.15,15.18,.15,3.64,"block")
    for x in (-2.18,5.38):
        for side in (-1,1):
            box(x+side*2.23,-20.11,-6.15,3.09,.139,3.64,"block")
            box(x+side*.701,-20.11,-6.84,.064,.196,2.25,"walnut")
        box(x,-20.11,-5.036,1.45,.14,1.414,"block")
        box(x,-20.11,-5.693,1.46,.199,.11,"walnut")
        for y in (-13.5,-16.67,-19.1,-21.48):
            box(x,y,-4.369,1.29,.605,.086,"steel")
            box(x,y,-4.419,1.2,.543,.029,"diffuser")
        for j in range(16):
            box(x,-10.967,-7.78+.21*j,7.38,.011,.009,"tile")
    # A second chair, adjacent console and overhead cable runs in each bay.
    for x in (-3.4,6.6):
        box(x-.898,-18.326,-7.453,.502,.451,.108,"walnut",radius=.045)
        box(x-.898,-18.546,-7.189,.511,.076,.417,"walnut",radius=.033)
        box(x-.898,-18.326,-7.723,.067,.067,.444,"steel")
        for j in range(5):
            a=math.tau*j/5
            box(x-.898+.135*math.cos(a),-18.326+.135*math.sin(a),-7.896,
                .323,.051,.055,"coal",j*72)
        for dx in (-.508,.508):
            box(x+dx,-17.465,-7.213,.447,.171,.027,"coal")
            for j in range(4):
                box(x+dx,-17.518+.034*j,-7.194,.411,.013,.009,"steel")
        for dx in (-.69,-.54,.837):
            box(x+dx,-11.005,-6.061,.047,.049,3.469,"steel")
            box(x+dx,-12.68,-4.672,.049,3.37,.051,"steel")
        box(x+.84,-11.046,-6.087,.438,.16,.76,"steel")
        box(x+.84,-11.135,-5.968,.341,.039,.221,"coal")
    # Slotted steel rack frames, parallel light strips and trays in the
    # first-floor growth room. The archival plan does not fix each rack.
    for x in (-5.66,-2.38,1.05,4.48,7.91,11.34):
        for y in (-19.06,-13.43):
            for dx in (-.611,.611):
                for dy in (-2.211,0,2.211):
                    box(x+dx,y+dy,1.417,.057,.055,2.764,"steel")
            for level in range(5):
                z=.274+.612*level
                box(x,y,z,1.283,4.47,.077,"steel")
                for dx in (-.413,0,.413):
                    box(x+dx,y,z-.062,.097,4.351,.046,"diffuser")
                if level<4:
                    for j in range(5):
                        box(x,y-1.72+j*.86,z+.097,1.149,.786,.114,"tile")
                        box(x,y-1.72+j*.86,z+.155,1.056,.71,.01,"coal")
    for j in range(7):
        x=-18.06
        y=37.929+.648*j
        box(x,y,.394,.817,.86,.76,"moss",j*11,radius=.158)
    light_material=mesh.materials[slots["diffuser"]]
    shader=light_material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Emission Color"].default_value=(1,.968,.842,1)
    shader.inputs["Emission Strength"].default_value=4.8
    # Enclosed lift with paired landings, indicating the vertical connection
    # without exposing a void through either floor.
    box(5.38,-23.93,-2.598,2.4,2.402,10.8,"block")
    for z in (-7.965,.034):
        for side in (-1,1):
            box(5.38+side*.368,-22.621,z+1.102,.721,.077,2.197,"steel")
            box(5.38+side*.771,-22.609,z+1.135,.07,.13,2.27,"coal")
        box(5.38,-22.609,z+2.247,1.605,.13,.091,"coal")
        box(6.316,-22.624,z+1.126,.123,.07,.281,"steel")
        box(6.316,-22.578,z+1.149,.04,.034,.04,"gold")
    for x in (-3.4,6.6):
        box(x,-16.067,-6.858,2.1,.248,.361,"steel")
        for j in range(10):
            box(x-.87+.194*j,-16.201,-6.861,.106,.047,.188,"coal")
        for dx in (-.51,.51):
            box(x+dx,-16.915,-6.95,.451,.168,.564,"steel")
            box(x+dx,-17.008,-6.9,.408,.045,.114,"navy")
            for k in range(4):
                box(x+dx-.149+k*.09,-17.04,-7.024,.056,.042,.059,"coal")
    for x in (-2.18,5.38):
        box(x+1.03,-20.192,-6.44,.427,.042,.218,"navy")
        for z in (-6.486,-6.428):
            box(x+1.03,-20.218,z,.278,.023,.018,"paper")
    # Set the bronze door assembly behind the outer brick plane.
    if not already_revised:
        for key,count in (("WSLR_Ext_Trim",112),("WSLR_Ext_Glazing",32)):
            obj=bpy.data.objects[key]
            inv=obj.matrix_world.inverted()
            parts=[]
            for v in obj.data.vertices:
                p=obj.matrix_world@v.co
                if -15.6<p.x<-15 and 28.18<p.y<32.63 and p.z<3:
                    parts.append((v,p))
            assert len(parts)==count
            for v,p in parts:
                p.x+=1.82
                v.co=inv@p
            obj.data.update()
    slots["reveal"]=len(mesh.materials)
    mesh.materials.append(bpy.data.materials["WSLR_Brick_Russet"])
    for y in (28.12,32.68):
        box(-14.14,y,1.516,1.819,.16,2.99,"reveal")
    box(-14.14,30.4,3.034,1.819,4.406,.168,"reveal")
    box(-14.446,30.4,.042,1.875,4.394,.036,"tile")
    for y in (29.36,31.44):
        box(-14.44,y,2.941,.231,.231,.025,"diffuser")
elif rank=="85":
    frame(-390,-95,.559019)
    palette.update(rose="a9546c",porcelain="ece8df",linen="e4c8bd",ivy="374b36")
    # Waldron frontage, with paired iron rails on the low cheek walls.
    for side in (-1,1):
        y=-8.233+side*1.32
        for j in range(11):
            box(10.93+j*.24,y,.775,.031,.031,.59,"coal")
        for z in (.582,1.078):
            box(12.13,y,z,2.467,.052,.038,"coal")
        for x in (10.93,13.33):
            box(x,y,.804,.067,.067,.653,"coal")
            box(x,y,1.134,.086,.086,.064,"coal",radius=.022)
        for j in range(5):
            box(10.99+.565*j,y+.62*side,.38,.746,.847,.716,"ivy",j*9,radius=.226)
        for y0 in (-1.8,.5,2.8):
            y=y0+side*.853
            box(5.132,y,1.84,.069,.39,1.72,"coal")
            for j in range(16):
                box(5.173,y,1.09+.099*j,.029,.334,.032,"ivy")
        box(5.26,-8.235+side*1.146,2.123,.214,.151,.344,"coal")
        box(5.303,-8.235+side*1.146,2.123,.157,.16,.271,"porcelain")
    # Soft treatments flanking the south parlor openings.
    for x in (-5.475,2.875):
        box(x,-20.105,2.854,1.983,.059,.049,"gold")
        for side in (-1,1):
            for k in range(5):
                box(x+side*(.663+.062*k),-20.098+.039*(k%2),1.677,.078,.069,2.287,"linen",radius=.022)
    for x in (-1.84,.94):
        box(x,-19.916,2.172,.161,.11,.062,"gold")
        box(x,-19.916,2.352,.199,.164,.296,"cream",radius=.041)
    journal(-.46,-16.9,.78,"rose",12)
    journal(-.453,-16.9,.812,"navy",-5)
    for y in (-2.6,1.2):
        for x in (.02,1.95):
            journal(x,y,1.12,"teal" if x<1 else "rose",x*8)
            box(x+.24,y,1.178,.079,.079,.116,"cream",radius=.014)
    # Framed chapter composites flanking the rostrum.
    for x in (-7.15,2.91):
        box(x,19.553,1.956,1.535,.054,1.066,"walnut")
        box(x,19.519,1.956,1.453,.019,.983,"cream")
        box(x,19.501,2.348,.791,.016,.038,"gold")
        for j in range(8):
            for k in range(4):
                u=x-.598+j*.171
                z=1.632+.177*k
                box(u,19.497,z,.118,.013,.142,"navy")
                box(u,19.488,z+.012,.072,.012,.082,"linen",radius=.005)
    for x in (-3.159,-.55):
        box(x,19.521,1.912,.86,.096,2.61,"rose")
        for z in (.728,.81,3.115):
            box(x,19.461,z,.853,.033,.038,"gold")
    for x in (-3.26,-.47):
        box(x,18.009,.803,.365,.365,.601,"cream",radius=.047)
        for j in range(6):
            box(x+.155*math.cos(j),18.009+.155*math.sin(j),1.217+.048*j,.155,.132,.449,"ivy",j*35,radius=.056,tilt=24)
    journal(8.91,15.22,1.12,"rose",8)
    journal(8.94,15.24,1.151,"walnut",-4)
elif rank=="112":
    frame()
    palette.update(wood="5b3725",honey="805037",mahogany="452c23",pearl="fff4d9",
                   roof="a44c32",shadow="463732",hedge="38572c",clay="914b31")
    # Two clipped gable ends on Waldron. Keep the four original windows open.
    def ridge(x0,x1,profile,color):
        slot=finish_slot(color)
        n=len(profile)
        vv=[bm.verts.new((x,y,z)) for x in (x0,x1) for y,z in profile]
        for ids in [list(reversed(range(n))),list(range(n,2*n))]+[
                [j,(j+1)%n,(j+1)%n+n,j+n] for j in range(n)]:
            bm.faces.new([vv[j] for j in ids]).material_index=slot
    for key,x,y in (("NWBay",-330.62,412.45),("CWBay",-330.54,396.05)):
        obj=bpy.data.objects.get("Ext_Roof_"+key)
        if obj:bpy.data.objects.remove(obj,do_unlink=True)
        ridge(x-.04,-327.21,[(y-3.07,10.62),(y+3.07,10.62),(y+2.05,11.86),(y-2.05,11.86)],"wood")
        for s in (-1,1):
            yz=[(y+s*4.716,8.598),(y+s*2.125,11.848),(y+s*2.125,12.069),(y+s*4.716,8.819)]
            if s==1:yz.reverse()
            ridge(x-.521,-327.15,yz,"roof")
            ridge(x-.553,x-.522,[(a,b-.087) for a,b in yz],"shadow")
            box(x-.064,y+s*2.507,9.712,.135,.121,1.812,"shadow")
            for j in range(6):
                box(x-.084,y+s*2.511,8.994+j*.28,.259,.182,.076,"honey")
        box(x-.097,y,10.609,.206,5.907,.192,"shadow")
        box(x+1.392,y,11.956,3.875,4.273,.224,"roof")
        box(x-.027,y,8.872,.228,7.074,.139,"wood")
        for dy in (-1.875,-.625,.625,1.875):
            box(x-.042,y+dy,9.726,.066,.041,1.132,"honey")
            box(x-.045,y+dy,9.981,.067,1.121,.048,"honey")
    for j in range(14):
        box(-333.044,405.954+.696*j,.418,.938,.886,.816,"hedge",j*4,radius=.158)
    # The chapter gallery shows timber ceiling bands, bowl pendants, a
    # dark mantel, sconces and patterned chairs in the Great Hall.
    for y in (408.845,412.41,416.12):
        box(-323.014,y,3.677,14.423,.198,.131,"wood")
        box(-323.014,y,3.592,14.423,.137,.051,"mahogany")
    for x in (-330.133,-326.918,-321.63,-315.901):
        box(x,412.439,3.672,.179,7.622,.151,"wood")
    for x in (-324.27,-318.83):
        for y in (410.577,414.33):
            box(x,y,3.456,.032,.032,.594,"mahogany")
            for z,r,h,c in ((3.716,.179,.061,"wood"),(3.18,.64,.069,"mahogany"),(3.091,.571,.142,"pearl"),(3.009,.337,.061,"pearl"),(2.96,.096,.057,"gold")):
                box(x,y,z,r,r,h,c,radius=min(h*.43,r*.32))
    for side in (-1,1):
        x=-321.6+side*1.016
        box(x,415.738,1.247,.627,.115,1.574,"wood")
        for dx in (-.238,.238):
            box(x+dx,415.659,1.245,.094,.072,1.557,"honey")
        box(x,416.193,2.697,.213,.103,.496,"mahogany")
        box(x,416.091,2.737,.153,.153,.292,"pearl",radius=.032)
        for z in (2.576,2.898):box(x,416.091,z,.18,.18,.039,"gold")
    box(-321.6,415.711,1.895,2.72,.145,.289,"wood")
    box(-321.6,415.619,2.053,2.935,.083,.094,"honey")
    for x,y in ((-323.15,410.548),(-319.915,412.567)):
        box(x,y,.639,.439,.437,.539,"wood")
        box(x,y,.94,.625,.625,.063,"honey")
        lamp(x,y,.973)
    for x in (-322.193,-321.01):
        box(x,410.39,1.026,.378,.226,.382,"navy",10,radius=.078,tilt=9)
        box(x,410.504,1.018,.166,.027,.055,"gold",10)
    journal(-321.242,412.15,.826,"rust",-9)
    journal(-321.248,412.15,.858,"walnut",4)
    # Frame the paired windows above the piano.
    for y in (410.60,414.2):
        for side in (-1,1):
            box(-330.193,y+side*1.106,2.151,.101,.105,2.249,"wood")
        for z in (1.044,3.225):
            box(-330.193,y,z,.124,2.351,.119,"wood")
        box(-330.209,y,2.122,.077,.05,2.105,"wood")
        box(-330.209,y,2.401,.077,2.11,.054,"wood")
    for y in (410.9,413.986):
        box(-315.848,y,3.208,.147,2.101,.134,"wood")
    if not already_revised:
        for obj in collection.all_objects:
            if not obj.name.startswith('Refinement Waldron Clay tile courses'):continue
            tiles=bmesh.new()
            tiles.from_mesh(obj.data)
            gone={v for v in tiles.verts if (obj.matrix_world@v.co).x < -327.26}
            stack=list(gone)
            while stack:
                v=stack.pop()
                for edge in v.link_edges:
                    u=edge.other_vert(v)
                    if u not in gone:
                        gone.add(u)
                        stack.append(u)
            bmesh.ops.delete(tiles,geom=list(gone),context="VERTS")
            tiles.to_mesh(obj.data)
            tiles.free()
    for x,y in ((-330.62,412.45),(-330.54,396.05)):
        for j in range(23):
            u=x-.48+j*.166
            for s in (-1,1):
                yz=[(y+s*4.716,8.813),(y+s*2.125,12.063),(y+s*2.125,12.128),(y+s*4.716,8.878)]
                if s==1:yz.reverse()
                ridge(u,u+.067,yz,"clay" if j%3 else "roof")
        for j in range(24):
            box(x+1.4,y-2.02+j*.176,12.084,3.88,.068,.061,"clay")
    # Dark wood around both openings, with a shallow segmented arch.
    for x,w in ((-324.7,2.6),(-318.9,1.8)):
        for side in (-1,1):
            box(x+side*(w/2-.032),416.243,1.58,.124,.18,2.46,"wood")
        for j in range(21):
            t=(j-10)/10
            h=.138+.259*t*t
            box(x+(j-10)*w/21,416.243,3.043-h/2,w/21+.001,.18,h,"wood")
    for x in (-323.508,):
        for y in (412.94,414.407):
            box(x,y,.604,.756,.786,.434,"honey",radius=.067)
            box(x,y,.859,.732,.728,.137,"cream",radius=.046)
            side=-1 if x<-321 else 1
            box(x+side*.322,y,1.076,.144,.774,.549,"honey",radius=.054)
            for a in (-1,1):
                box(x,y+a*.362,.917,.698,.095,.326,"honey",radius=.042)
elif rank=="114":
    frame()
    palette.update(cherry="613422",ivory="efe7d2",brick="884c36",opal="fff9e9",hedge114="476137",bronze="403528")
    if not already_revised:
        # Remove the classroom furniture and north partition within the hall.
        for ob in list(collection.all_objects):
            if ob.type!="MESH" or not ob.name.startswith(("Fitout 0 ","Fitout 1 ","Refinement Recognition Study")):continue
            if "Finished floor" in ob.name:continue
            edit=bmesh.new()
            edit.from_mesh(ob.data)
            gone=[]
            pool=set(edit.verts)
            while pool:
                v=pool.pop()
                part=[v]
                for u in part:
                    for edge in u.link_edges:
                        a=edge.other_vert(u)
                        if a in pool:
                            pool.remove(a)
                            part.append(a)
                center=ob.matrix_world@(sum((a.co for a in part),Vector())/len(part))
                if 5.52<center.x<14.96 and 2.04<center.y<13.9:
                    gone.extend(part)
            if gone:
                bmesh.ops.delete(edit,geom=gone,context="VERTS")
                if len(edit.verts):edit.to_mesh(ob.data)
                else:bpy.data.objects.remove(ob,do_unlink=True)
            edit.free()
        bpy.ops.mesh.primitive_cube_add(location=(11.516,7.89,4.64))
        cutter=bpy.context.object
        cutter.dimensions=(6.89,11.98,1.3)
        bpy.context.view_layer.update()
        for key in ("Dauch slab.001","Fitout 1 Finished floor Porcelain","Fitout 1 Finished floor Oak"):
            ob=bpy.data.objects[key]
            edit=bmesh.new()
            edit.from_mesh(ob.data)
            bmesh.ops.recalc_face_normals(edit,faces=list(edit.faces))
            edit.to_mesh(ob.data)
            edit.free()
            mod=ob.modifiers.new("Spurgeon Hall opening","BOOLEAN")
            mod.operation="DIFFERENCE"
            mod.solver="EXACT" if key.startswith("Dauch") else "FLOAT"
            mod.object=cutter
            bpy.context.view_layer.objects.active=ob
            bpy.ops.object.modifier_apply(modifier=mod.name)
            assert len(ob.data.polygons)>6,(key,len(ob.data.polygons))
        bpy.data.objects.remove(cutter,do_unlink=True)
    # Overlook guard and lower cornice.
    for z in (4.493,4.777,5.854):
        box(8.034,7.89,z,.117,12.088,.102,"cherry")
        for y in (1.948,13.823):
            box(11.507,y,z,6.967,.105,.102,"cherry")
    for j in range(81):
        box(8.028,1.93+j*.149,5.313,.029,.038,1.07,"bronze")
    for j in range(47):
        for y in (1.948,13.823):
            box(8.067+.149*j,y,5.313,.029,.038,1.07,"bronze")
    # Recessed exhibit bays along the east wall. Each arch is a continuous
    # radial section with a dark wood spring line and a framed upper window.
    for i in range(3):
        y=3.307+i*2.823
        box(14.837,y,4.633,.23,2.829,8.159,"ivory")
        box(14.662,y,1.934,.183,2.784,2.739,"cherry")
        box(14.548,y,2.006,.056,2.118,2.237,"bronze")
        box(14.506,y,2.033,.053,1.953,2.071,"navy")
        for side in (-1,1):
            box(14.381,y+side*1.164,1.772,.32,.208,2.439,"cherry")
            box(14.598,y+side*.489,6.249,.119,.087,1.781,"bronze")
        box(14.631,y,6.249,.136,.96,1.681,"coal")
        for z in (5.38,6.729,7.116):
            box(14.55,y,z,.122,1.096,.078,"bronze")
        for j in range(28):
            a=(j+.5)*math.pi/28
            matrix=Matrix.Translation((14.374,y+1.164*math.cos(a),2.98+1.164*math.sin(a)))@Matrix.Rotation(a,4,"X")
            block=bmesh.ops.create_cube(bm,size=1,matrix=matrix@Matrix.Diagonal((.323,.217,.15,1)))
            for v in block['verts']:
                for f in v.link_faces:f.material_index=finish_slot("cherry")
        for j in range(6):
            box(14.458,y,2.551-j*.104,.027,1.374-j*.112,.024,"cream" if j else "gold")
        box(14.041,y,1.209,.88,1.864,1.32,"walnut")
        box(14.005,y,1.883,.988,1.952,.077,"gold")
        for j in range(i+1):
            box(14.006,y-.37*i+j*.74,2.128,.294,.224,.394,"oak",radius=.041)
    box(14.529,6.149,4.49,.269,8.557,.143,"cherry")
    box(14.546,6.149,4.726,.135,8.557,.05,"gold")
    box(14.103,11.618,4.625,1.734,2.769,8.152,"brick")
    for j in range(69):
        box(13.224,11.618,.612+.117*j,.021,2.757,.009,"walnut")
    for line,z in (("HAIL",7.321),("PURDUE!",6.738)):
        font=bpy.data.curves.new("Spurgeon lettering","FONT")
        font.body=line
        font.align_x=font.align_y="CENTER"
        font.size=.502
        font.extrude=.009
        label=bpy.data.objects.new("Spurgeon lettering",font)
        collection.objects.link(label)
        bpy.context.view_layer.update()
        temp=bpy.data.meshes.new_from_object(label.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        transform=Matrix.Translation((13.194,11.618,z))@Matrix.Rotation(-math.pi/2,4,"Z")@Matrix.Rotation(math.pi/2,4,"X")
        glyphs=[bm.verts.new(transform@v.co) for v in temp.vertices]
        for poly in temp.polygons:
            bm.faces.new([glyphs[k] for k in poly.vertices]).material_index=finish_slot("gold")
        bpy.data.meshes.remove(temp)
        bpy.data.objects.remove(label,do_unlink=True)
        bpy.data.curves.remove(font)
    for j in range(12):
        box(13.19,11.62,6.011-j*.244,.042,1.992-(j%4)*.174,.043,"cream")
    for j,y in enumerate((3.29,6.296,9.324,12.216)):
        z=6.87-.723*j
        box(9.02,y,(8.723+z)/2,.023,.023,8.723-z,"bronze")
        globe=bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=1)["verts"]
        for v in globe:
            u=v.co.z
            v.co.x*=.276*(1-.36*u)
            v.co.y*=.276*(1-.36*u)
            v.co.z*=.399
            v.co+=Vector((9.02,y,z))
            for face in v.link_faces:
                face.material_index=finish_slot("opal")
                face.smooth=True
    glow=mesh.materials[slots["opal"]].node_tree.nodes.get("Principled BSDF")
    glow.inputs["Emission Color"].default_value=(1,.964,.879,1)
    glow.inputs["Emission Strength"].default_value=3.5
    # Inner mullions and door hardware face the hall.
    for k in range(5):
        x=8.19+k*1.244
        box(x,13.845,6.039,.069,.103,5.298,"steel")
    for z in (3.54,4.762,5.984,7.206,8.428):
        box(10.688,13.845,z,5.034,.101,.076,"steel")
    for k in range(5):
        box(6.736+k*1.24,15.552,1.981,.088,.127,2.821,"steel")
    for z in (.642,2.862,3.309):
        box(9.181,15.544,z,5.101,.119,.089,"steel")
    for x in (8.951,9.404):
        box(x,15.423,1.721,.05,.096,.731,"gold")
    for j in range(7):
        box(9.486,13.698+.286*j,.507,4.038,.29,.086,"ivory")
    # Gold star and circular bands visible above the exhibit floor.
    for j in range(48):
        a=2*math.pi*j/48
        box(11.33+.953*math.cos(a),4.229+.953*math.sin(a),5.41,.137,.068,.09,"gold",90+math.degrees(a))
    box(11.33,4.229,6.659,.038,.038,4.13,"gold")
    for j in range(5):
        a=2*math.pi*j/5
        box(11.33+.164*math.sin(a),4.229,5.923+.164*math.cos(a),.18,.116,.434,"gold",tilt=math.degrees(a))
    for k in range(3):
        a=2*math.pi*k/3
        for j in range(21):
            r=.948*(1-j/22)
            box(11.33+r*math.cos(a),4.229+r*math.sin(a),5.409+j*.016,.084,.084,.052,"gold")
    for x,y in ((3.85,17.8),(14.69,16.394),(17.054,15.738)):
        box(x,y,1.461,.126,.126,2.887,"walnut")
        for j in range(12):
            a=j*2.4
            r=1.024-.053*j
            box(x+r*math.cos(a),y+r*math.sin(a),2.291+.171*j,1.32,1.206,1.566,
                "moss" if j%3 else "hedge114",j*24,radius=.492)
    # Reception casework, register and visitor literature.
    for x in (16.15,18.626,21.1):
        for j in range(3):
            journal(x,-12.892,1.59+j*.031,("navy","gold","coal")[j],j*4)
    # Multi-panel history display against the south wall.
    for i in range(4):
        x=8.239+i*1.767
        y=1.928-(x-8.239)*.03046
        box(x,y,1.983,1.603,.113,2.497,"walnut",-1.745)
        box(x,y+.067,1.983,1.504,.041,2.393,"ivory",-1.745)
        box(x,y+.103,2.479,1.388,.027,.976,"navy",-1.745)
        for j in range(8):
            u=x-.55+j*.154
            h=.174+.067*((i*5+j*7)%9)
            box(u,y+.126-(u-x)*.03046,2.088+h*.5,.132,.022,h,"gold" if j%3 else "oak",-1.745)
        for j in range(7):
            box(x,y+.113,1.742-.108*j,1.248-.116*(j%3),.021,.032,"coal",-1.745)
        box(x,y+.198,3.336,1.067,.442,.06,"bronze",-1.745)
        box(x,y+.236,3.289,.849,.149,.031,"opal",-1.745)
elif rank=="150":
    frame()
    palette.update(slate="3b4351",denim="394965",linen="e0d7c1",leaf="365336",trim="f3f2ed")
    # East and south porch frieze, with the narrow upright slots seen in
    # the 2008-09 photograph. Leave the stair and house sign unobstructed.
    for j in range(56):
        box(10.227,-7.479+j*.159,3.098,.054,.058,.342,"trim")
    for j in range(44):
        box(3.021+j*.161,-7.737,3.098,.061,.063,.342,"trim")
    for j in range(14):
        box(7.859+j*.161,1.469,3.098,.059,.076,.342,"trim")
    for x,y in ((10.14,1.4),(10.14,-1.75),(10.14,-4.25),(10.14,-7.65)):
        for z in (1.46,2.858):
            box(x,y,z,.252,.251,.087,"trim")
    for j in range(6):
        box(7.09-.749*j,2.783,.416,.947,.882,.814,"leaf",j*19,radius=.272)
    for j in range(5):
        box(10.834,-7.149+j*.53,.371,.817,.731,.739,"leaf",j*8,radius=.211)
    # Chapter table in the 2014 image, with open notebooks and pens.
    for j in range(3):
        for s in (-1,1):
            x=-.561+j*.991+.041*s
            y=-4.851+s*.277
            box(x,y,1.496,.405,.273,.011,"paper",s*4)
            for k in range(5):
                box(x+.092,y-.087+.038*k,1.503,.14,.005,.002,"sky",s*4)
            box(x-.217,y,1.509,.014,.176,.014,"navy",12*s)
            box(x,y+s*.05,1.504,.006,.157,.002,"slate")
    journal(.025,-4.839,1.493,"rust",-12)
    journal(.039,-4.836,1.524,"navy",1)
    box(-1.51,-5.863,3.248,.496,.472,.071,"coal")
    box(-1.519,-5.905,3.438,.237,.24,.329,"coal",radius=.022)
    journal(5.193,-.061,1.19,"rust",-3)
    journal(5.226,-.052,1.222,"cream",11)
    for x in (4.781,6.063):
        box(x,1.259,1.336,.328,.202,.333,"linen",radius=.061,tilt=-10)
    # The upper east photograph shows dark drapes, a desk below a loft,
    # a compact refrigerator, small posters and a sofa facing the screen.
    for y in (-3.15,-.05):
        box(7.328,y,6.175,.059,1.697,.046,"walnut")
        for side in (-1,1):
            for j in range(7):
                box(7.338+.032*(j%2),y+side*(.322+j*.075),5.289,.057,.092,1.728,"slate",radius=.014)
            box(7.282,y+side*.538,5.101,.035,.451,.062,"coal")
    for x in (3.462,4.312):
        box(x,1.784,5.831,.781,.054,1.096,"coal")
        box(x,1.744,5.831,.727,.031,1.036,"rust" if x>4 else "denim")
        for j in range(6):
            box(x-.277+j*.111,1.72,5.686+j*.058,.083,.018,.4,"gold" if j%2 else "paper")
    for x in (3.97,4.81):
        journal(x,-4.335,4.74,"teal",11)
    for x in (6.126,6.321):
        for j in range(3):
            box(x,1.266,4.261+j*.141,.128,.023,.09,("rust","navy","gold")[j],tilt=j*7)
    for x in (5.512,6.812):
        box(x,-2.303,4.609,.353,.217,.347,"denim",radius=.062,tilt=8)
    for y in (-4.62,-4.132):
        box(5.104,y,4.787,.045,.048,1.591,"oak")
    for j in range(5):
        box(5.113,-4.376,4.203+.287*j,.055,.49,.044,"oak")
elif rank=="178":
    frame(808.0693,-414.8311,-19.3596)
    palette.update(railing="432a23",honey="985629",plaster="e3c798",bronze="493629",satin="faf2d2")
    # Replace the enclosed room over the front half of the great room with
    # an open gallery. Preserve the two rooms behind it and the stair hall.
    if not already_revised:
        for key in ("Int_Structure","Int_Furnishings"):
            ob=bpy.data.objects[key]
            edit=bmesh.new()
            edit.from_mesh(ob.data)
            inv=pose.inverted()@ob.matrix_world
            gone=[]
            pool=set(edit.verts)
            while pool:
                part=[pool.pop()]
                for u in part:
                    for edge in u.link_edges:
                        a=edge.other_vert(u)
                        if a in pool:
                            pool.remove(a)
                            part.append(a)
                pts=[inv@v.co for v in part]
                x,y,z=sum(pts,Vector())/len(pts)
                lo=min(p.y for p in pts)
                hi=max(p.y for p in pts)
                if key=="Int_Structure":
                    remove=(3.419<z<3.721 and lo<1 and hi>9) or (3.72<z<6.48 and 4.66<y<4.83)
                else:
                    remove=(.1<x<7.82 and 0<y<4.855 and 3.713<z<6.48)
                    remove|=0<x<8 and 0<y<4.17 and 3.25<z<3.42
                    remove|=3.31<x<4.6 and 2.36<y<3.54 and 2.63<z<3.42
                    remove|=.44<x<6.15 and 13.25<y<22.66 and .436<z<2.38
                    if .46<z<1.28 and 3.51<y<6.18:
                        dx=-.692 if 1.99<x<3.053 else (-.615 if 3.99<x<5.462 else 0)
                        if dx:
                            shift=inv.inverted().to_3x3()@Vector((dx,0,0))
                            for v in part:v.co+=shift
                if remove:gone.extend(part)
            bmesh.ops.delete(edit,geom=gone,context="VERTS")
            edit.to_mesh(ob.data)
            edit.free()
    # Gallery floor, three plaster arcade openings and turned rail.
    box(4.067,7.846,3.57,7.281,6.308,.3,"cream")
    box(4.067,4.434,3.57,7.281,.517,.3,"oak")
    for j in range(4):
        x=.527+2.35*j
        if j<3:
            box(x,4.586,1.932,.311,.444,2.976,"plaster")
            box(x,4.586,.596,.393,.499,.305,"railing")
        else:
            box(x,4.586,3.071,.311,.444,.698,"plaster")
        box(x,4.586,2.791,.403,.509,.142,"cream")
        box(x,4.62,5.1,.272,.357,2.76,"plaster")
    for j in range(3):
        x=1.702+j*2.35
        for k in range(43):
            t=(k-21)/21
            h=.127+.517*(1-math.sqrt(max(0,1-t*t)))
            for z in (3.424,6.479):
                box(x+t*1.027,4.587,z-h/2,.05,.407,h,"plaster")
        for k in range(10):
            xx=x-.989+.219*k
            box(xx,4.213,4.177,.043,.051,.879,"railing")
            for z in (3.957,4.382):
                box(xx,4.213,z,.082,.081,.121,"honey",radius=.023)
    for z in (3.426,3.717,4.648):
        box(4.06,4.213,z,7.308,.134,.092,"railing")
    for j in range(4):
        box(.527+j*2.35,4.213,4.222,.135,.134,1.036,"railing")
    # Panelled ceiling, pendant fixtures and warm plaster above the hearth.
    for j in range(5):
        box(.837+j*1.597,2.485,6.429,.083,4.061,.094,"cream")
    for y in (.821,2.413,4.024):
        box(4.056,y,6.429,7.161,.079,.094,"cream")
    for x in (2.084,5.931):
        box(x,2.397,5.693,.039,.039,1.597,"bronze")
        box(x,2.397,4.9,.195,.195,.394,"gold",radius=.073)
        for j in range(8):
            a=math.pi*j/4
            u,v=math.cos(a),math.sin(a)
            box(x+.24*u,2.397+.24*v,4.856,.505,.044,.048,"bronze",j*45)
            box(x+.462*u,2.397+.462*v,4.951,.065,.065,.219,"gold")
            box(x+.462*u,2.397+.462*v,5.117,.099,.099,.183,"satin",radius=.049)
    wax=mesh.materials[slots["satin"]].node_tree.nodes.get("Principled BSDF")
    wax.inputs["Emission Color"].default_value=(1,.681,.348,1)
    wax.inputs["Emission Strength"].default_value=6.3
    # Narrow oak planks and pairs of iron straps in the stone entry.
    for j in range(14):
        y=9.713+j*.128
        box(.235+(y-10.54)*.0127,y,1.283,.016,.124,1.681,"honey")
    for side in (-1,1):
        for z in (.89,1.834):
            box(.21,10.544+side*.517,z,.042,.708,.064,"bronze")
            for j in range(5):
                box(.181,10.544+side*(.238+.14*j),z,.029,.031,.031,"gold")
        box(.172,10.544+side*.102,1.394,.046,.039,.265,"bronze")
        for z in (1.284,1.504):
            box(.207,10.544+side*.102,z,.071,.037,.037,"bronze")
    # Round tables, dark stacking chairs and a checkerboard tile border.
    for i in range(12):
        for j in range(18):
            box(.574+i*.493,13.624+j*.493,.443,.491,.491,.012,
                "bronze" if (i+j)%2 and (i in (0,11) or j in (0,17)) else "cream")
    for x in (1.813,4.786):
        for y in (14.934,17.811,20.688):
            for z,r,h,c in ((1.18,.792,.077,"oak"),(1.123,.794,.041,"coal"),(.784,.068,.669,"coal"),(.471,.347,.044,"coal")):
                verts=bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=36,radius1=r,radius2=r,depth=h,matrix=pose@Matrix.Translation((x,y,z)))['verts']
                for v in verts:
                    for f in v.link_faces:f.material_index=finish_slot(c)
            for k in range(6):
                a=k*60
                u,v=math.cos(math.radians(a)),math.sin(math.radians(a))
                box(x+u,y+v,.902,.449,.474,.078,"coal",a,radius=.033)
                box(x+1.211*u,y+1.211*v,1.176,.066,.465,.393,"coal",a,radius=.031)
                for side in (-1,1):
                    for r in (.828,1.181):
                        box(x+r*u-side*.18*v,y+r*v+side*.18*u,.664,.031,.031,.438,"steel",a)
                    box(x+1.201*u-side*.18*v,y+1.201*v+side*.18*u,.962,.036,.034,.173,"steel",a)
    # The pale stair bay has narrow outer lights staggered either side
    # of the center openings. Keep the existing center glazing clear.
    palette.update(lead="404342",putty="e7ddc4",leaf="42593a")
    for side in (-1,1):
        y=16.10+side*1.048
        for base in (1.51,4.082,6.654):
            box(-5.473,y,base+1.07,.057,.519,2.14,"lead")
            for s in (-1,1):
                box(-5.532,y+s*.292,base+1.07,.107,.068,2.268,"putty")
            for j in range(7):
                box(-5.517,y,base+.357*j,.048,.534,.035,"putty")
            box(-5.518,y,base+1.07,.045,.024,2.139,"putty")
        box(-5.574,y,1.421,.274,.737,.131,"plaster")
    for base,h in ((1.11,2.011),(4.41,1.873),(7.411,1.71)):
        for side in (-1,1):
            box(-5.405,16.1+side*.196,base+h*.424,.042,.041,h*.848,"putty")
    for j in range(8):
        box(-6.052,14.758+j*.381,.524,.802,.513,1.026,"leaf",4*j,radius=.165)
    for y,x in ((19.441,-8.124),(21.787,-7.987)):
        for z,h in ((2.02,1.506),(5.25,1.35),(8.18,1.192)):
            if z<3 and y>21:continue
            for dy in (-.424,-.215,.215,.424):
                box(x,y+dy,z,.042,.025,h,"putty")
elif rank=="191":
    frame()
    palette.update(bronze="473730",limestone="d9c7a3",mortar="998175",burgundy="63433b",
                   clay="714f44",tile="ece7df",quartz="443937",black="15141a")
    # October occupancy photograph: recessed punched openings between
    # horizontally rusticated piers and thin continuous stone courses.
    slots["brickSH"]=len(mesh.materials)
    mesh.materials.append(bpy.data.materials["SH_Brick_Russet"])
    for j in range(1,16):
        x=4.14+2.72972*j
        y=-53.778-.00178*x
        width=1.338
        box(x,y,2.104,width,.245,3.946,"brickSH",-.102)
        for k in range(12):
            box(x,y-.133,.312+k*.316,width+.022,.066,.049,"burgundy",-.102)
        box(x,y-.113,.169,width+.054,.154,.321,"bronze")
    box(25.978,-53.879,4.14,44.288,.324,.306,"limestone",-.102)
    box(22.57,-53.821,19.282,37.248,.265,.131,"limestone",-.102)
    # Freestanding campus sign and brick bond beyond the walk.
    x,y=44.56,-57.57
    box(x,y,.343,1.871,.574,.686,"mortar")
    for j in range(8):
        for k in range(9):
            w=.204 if j%2==0 else (.099 if k==0 else .204)
            dx=(k-4)*.209 if not j%2 else (-.887 if k==0 else -.941+k*.209)
            box(x+dx,y-.001,.043+.085*j,w,.586,.079,"burgundy" if (j+k)%3 else "clay")
        if j%2:box(x+.887,y,.043+.085*j,.099,.586,.079,"clay")
    for z,w,d,h,c in ((.726,1.968,.638,.099,"limestone"),(.835,1.692,.299,.119,"gold"),(1.359,1.681,.27,.94,"black"),(1.909,1.787,.326,.172,"gold"),(2.021,1.851,.389,.063,"bronze")):
        box(x,y,z,w,d,h,c)
    for line,z,size,depth,c in (("SOUTH HALL",1.348,.19,.143,"paper"),("PURDUE UNIVERSITY",1.912,.071,.169,"bronze")):
        font=bpy.data.curves.new("South Hall monument","FONT")
        font.body=line
        font.size=size
        font.align_x=font.align_y="CENTER"
        font.extrude=.003
        label=bpy.data.objects.new("South Hall letters",font)
        collection.objects.link(label)
        bpy.context.view_layer.update()
        temp=bpy.data.meshes.new_from_object(label.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        for sign in (-1,1):
            m=Matrix.Translation((x,y+sign*depth,z))@Matrix.Rotation(math.pi if sign==1 else 0,4,"Z")@Matrix.Rotation(math.pi/2,4,"X")
            verts=[bm.verts.new(m@v.co) for v in temp.vertices]
            for poly in temp.polygons:
                bm.faces.new([verts[k] for k in poly.vertices]).material_index=finish_slot(c)
        bpy.data.meshes.remove(temp)
        bpy.data.objects.remove(label,do_unlink=True)
        bpy.data.curves.remove(font)
    # Reception waterfall counter, inset ceiling grid and visitor seating.
    box(35.185,-45.713,1.001,1.715,1.156,.151,"quartz")
    box(36.042,-45.713,.708,.139,1.156,.739,"quartz")
    box(36.05,-43.505,1.02,.128,3.27,.123,"quartz")
    for y in (-44.601,-42.85):
        box(33.715,y,.486,.56,.525,.106,"coal",radius=.043)
        box(33.452,y,.806,.09,.547,.671,"coal",radius=.044)
        box(33.718,y,.238,.069,.069,.466,"steel")
        for a in (0,60,120):box(33.718,y,.061,.651,.057,.069,"coal",a)
        box(34.685,y,1.073,.161,.483,.019,"coal")
        box(35.602,y,1.418,.037,.538,.34,"black")
        box(35.578,y,1.417,.016,.492,.295,"navy")
        box(35.616,y,1.153,.04,.047,.188,"steel")
    for j in range(7):
        for k in range(14):
            box(37.916+j*1.21,-48.34+k*.608,3.746,1.192,.594,.065,"tile")
    for x in (37.21,45.971):
        box(x,-44.371,3.591,.221,8.749,.372,"cream")
    for y in (-47.12,-41.651):
        box(41.543,y,3.701,4.773,.146,.048,"paper")
    for x in (21.586,23.532):
        journal(x,-52.264,5.035,"navy" if x<22 else "rust",7)
        for j in range(3):
            box(x-.317+j*.048,-52.42,5.179,.041,.18,.281,"teal" if j==1 else "oak")
    for x in (21.55,23.675):
        box(x,-50.062,5.051,.845,.412,.063,"cream",radius=.026)
        box(x,-50.062,5.087,.845,.091,.014,"gold")
    box(35.19,-46.281,.71,1.826,.101,.736,"quartz")
    box(34.315,-45.713,.949,.128,1.158,.251,"quartz")
    for y in (-44.601,-42.85):
        box(35.584,y,1.079,.223,.302,.032,"steel")
elif rank=="205":
    frame(-831.5804,801.981,-12.2)
    palette.update(ash="75685d",cherry="8f4f32",crimson="a42d43",glasswhite="fff6dd",siding="d0bfa1")
    # Continue the ledgestone through the sign band seen in gallery view 09.
    for y,length in ((-1.221,3.677),(4.917,4.475)):
        x=31.654+(y+1.221)*.029
        for j in range(24):
            box(x+.044,y,9.589+.193*j,.039,length,.023,"siding",-1.648)
    # Separate the raised letters from the face of the return.
    if not already_revised:
        ob=bpy.data.objects["CW_Exterior_Shell"]
        m=pose.inverted()@ob.matrix_world
        for poly in ob.data.polygons:
            pt=m@poly.center
            if (ob.data.materials[poly.material_index].name=="CW_Siding_Tan"
                    and pt.x>31.5 and -3.1<pt.y<7.18 and 6.35<pt.z<9.68):
                poly.material_index=ob.data.materials.find("CW_Ledgestone")
            if ob.data.materials[poly.material_index].name=="CW_Sign_LogoAlpha":
                for idx in poly.vertices:
                    v=ob.data.vertices[idx]
                    p=m@v.co
                    p.x=31.886+(p.y-4.917)*.029
                    v.co=m.inverted()@p
        ob.data.update()
    for x,y in ((34.747,-3.64),(34.747,6.41)):
        box(x,y,.27,.409,.409,.408,"cream")
        box(x,y,3.481,.128,.128,6.19,"coal")
        box(x-.262,y,6.552,.662,.251,.121,"coal")
        box(x-.433,y,6.461,.299,.167,.061,"glasswhite")
    # Stainless inset and lower reveals on the bowed reception counter.
    for j in range(7):
        a=math.radians(-30+j*10)
        x=20.647-2.731*math.cos(a)
        y=5.2+2.731*math.sin(a)
        for z,h,col in ((.783,.125,"steel"),(.471,.016,"walnut"),(1.082,.039,"walnut")):
            box(x,y,z,.044,.479,h,col,-math.degrees(a))
    for y in (4.423,5.873):
        journal(18.415,y,1.2,"crimson" if y<5 else "navy",12)
    # Dark hearth surround, tall painted chimney and two drum pendants.
    box(26.55,1.524,4.565,2.793,.393,3.119,"teal")
    for x in (25.187,27.918):
        box(x,1.287,1.631,.14,.166,2.886,"cherry")
    for z in (1.671,3.019,4.136):
        box(26.55,1.261,z,2.849,.193,.112,"cherry")
    for y in (-2.465,-5.823):
        box(24.557,y,5.717,.031,.031,.962,"steel")
        for z,r,h,col in ((5.176,.478,.222,"cream"),(5.036,.453,.062,"glasswhite"),(5.289,.484,.028,"ash")):
            verts=bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=40,radius1=r,radius2=r,depth=h,matrix=pose@Matrix.Translation((24.557,y,z)))["verts"]
            for v in verts:
                for face in v.link_faces:face.material_index=finish_slot(col)
    bulb=mesh.materials[slots["glasswhite"]].node_tree.nodes.get("Principled BSDF")
    bulb.inputs["Emission Color"].default_value=(1,.884,.694,1)
    bulb.inputs["Emission Strength"].default_value=3.1
    for x,y in ((19.141,-5.361),(20.819,-5.969)):
        verts=bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=28,radius1=.091,radius2=.091,depth=.014,matrix=pose@Matrix.Translation((x,y,.922)))["verts"]
        for v in verts:
            for face in v.link_faces:face.material_index=finish_slot("crimson")
        box(x+.119,y,.921,.133,.036,.021,"oak")
    for x in (7.719,8.537):
        journal(x,-4.25,.61,"crimson",10)
elif rank=="209":
    frame(0,0,48.75)
    palette.update(iron="18191b",sand="c7ab80",buff="e4ceab",slate="9d896b",milk="fffdf5",ash="5e5652")
    # The drone view opens on a vertical ΑΣΦ at the driveway end.
    for letter,z in zip("ΑΣΦ",(7.925,6.32,4.715)):
        font=bpy.data.curves.new("Alpha Pi facade","FONT")
        font.body=letter
        font.align_x=font.align_y='CENTER'
        font.size=1.78
        font.extrude=.047
        obj=bpy.data.objects.new("Greek letter",font)
        collection.objects.link(obj)
        bpy.context.view_layer.update()
        temp=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        transform=pose@Matrix.Translation((-20.775,-8.142,z))@Matrix.Rotation(-math.pi/2,4,"Z")@Matrix.Rotation(math.pi/2,4,"X")
        vs=[bm.verts.new(transform@v.co) for v in temp.vertices]
        for f in temp.polygons:
            bm.faces.new([vs[k] for k in f.vertices]).material_index=finish_slot("iron")
        bpy.data.meshes.remove(temp)
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.curves.remove(font)
    # Red slatted bench in front of the terrace display.
    for j in range(4):
        box(-11.8,-12.641-.126*j,.487,2.944,.113,.071,"rust")
    for x in (-13.041,-11.8,-10.559):
        box(x,-12.825,.414,.086,.525,.085,"coal")
        for y in (-12.622,-13.01):
            box(x,y,.188,.073,.075,.408,"coal")
    # 00:42 limestone facing and dark inset around the parlor firebox.
    for j in range(13):
        for k in range(6):
            if j<5 and k in (2,3):continue
            x=-14.202+.292*k
            z=.253+j*.216
            box(x,.533,z,.287,.143,.21,("sand","slate","buff","sand","buff")[(k*7+j*j)%5],radius=.013)
    box(-13.4,.441,1.363,1.224,.085,.292,"iron")
    for x in (-13.759,-13.041):
        box(x,.446,.677,.083,.118,1.066,"iron")
    box(-13.4,.433,.196,.785,.119,.072,"iron")
    # Preserve the chapter crest from the original framed artwork.
    if not already_revised:
        ob=bpy.data.objects["ASP_Int_L1_FoyerParlorRec"]
        inv=pose.inverted()@ob.matrix_world
        for v in ob.data.vertices:
            p=inv@v.co
            if -14.21<p.x<-12.59 and 1.20<p.y<1.301 and 1.65<p.z<2.81:
                p.y-=.854
                v.co=inv.inverted()@p
        ob.data.update()
        ob=bpy.data.objects["ASP_Int_L1_DiningKitchen"]
        inv=pose.inverted()@ob.matrix_world
        edit=bmesh.new()
        edit.from_mesh(ob.data)
        dark=len(ob.data.materials)
        ob.data.materials.append(mesh.materials[finish_slot("iron")])
        ob.data.materials.append(mesh.materials[finish_slot("paper")])
        gone=[]
        pool=set(edit.verts)
        while pool:
            part=[pool.pop()]
            for u in part:
                for edge in u.link_edges:
                    v=edge.other_vert(u)
                    if v in pool:
                        pool.remove(v)
                        part.append(v)
            x,y,z=inv@(sum((v.co for v in part),Vector())/len(part))
            if 1.53<x<11 and -9.35<y<1.85:
                if z>2.18 or .79<z<.95 and any(abs(y-c)<.61 for c in (-7.2,-3.2,.2)):
                    gone.extend(part)
                else:
                    for v in part:
                        for f in v.link_faces:
                            if f.material_index>=dark:continue
                            mat=ob.data.materials[f.material_index].name
                            if mat in ("ASP_Fabric_Cardinal","ASP_Wood_Walnut"):
                                f.material_index=dark+int(mat=="ASP_Wood_Walnut" and .74<z<.79)
        bmesh.ops.delete(edit,geom=gone,context="VERTS")
        edit.to_mesh(ob.data)
        edit.free()
    # Ceiling grid and flush luminaires in the tour's dining room.
    for j in range(18):
        box(1.234+.613*j,-4.369,2.969,.019,12.84,.019,"steel")
    for j in range(21):
        box(6.47,-10.611+j*.61,2.968,10.94,.019,.018,"steel")
    for x in (2.153,4.605,7.057,9.509):
        for y in (-8.476,-5.426,-2.376,.674):
            box(x,y,2.944,.626,.624,.043,"steel")
            box(x,y,2.917,.588,.587,.024,"milk")
    lampmat=mesh.materials[slots["milk"]].node_tree.nodes.get("Principled BSDF")
    lampmat.inputs["Emission Color"].default_value=(1,.978,.94,1)
    lampmat.inputs["Emission Strength"].default_value=4
    for x,y in ((3.2,-7.2),(9.337,-3.2),(3.7,.2)):
        box(x,y,.954,.172,.177,.321,"paper",radius=.022)
        box(x,y,1.135,.07,.071,.047,"navy")
        for j in range(3):
            box(x+.37+j*.113,y,.849,.081,.087,.114,"steel",radius=.009)
    # Servery and drink cooler from the dining-room walkthrough.
    for x in (5.408,6.288,7.168,8.048):
        box(x,1.842,.473,.874,.564,.901,"ash")
        box(x,1.548,.521,.811,.046,.791,"steel")
        box(x,1.505,.856,.343,.039,.041,"iron")
    box(6.729,1.787,.959,3.558,.68,.081,"paper")
    box(6.719,2.094,1.569,3.521,.076,1.103,"steel")
    for x in (5.572,6.408,7.244):
        box(x,1.908,1.311,.589,.365,.621,"iron")
        box(x,1.71,1.296,.457,.036,.354,"ash")
        box(x,1.68,1.446,.063,.066,.091,"steel")
        box(x,1.662,1.091,.471,.19,.041,"steel")
    box(9.484,1.746,1.072,.923,.738,2.101,"navy")
    box(9.484,1.364,1.116,.784,.046,1.699,"coal")
    for j in range(5):
        box(9.484,1.255,.326+j*.303,.756,.212,.035,"paper")
        for k in range(6):
            box(9.198+.115*k,1.266,.448+j*.303,.081,.084,.207,("rust","sky","teal","gold","cream")[j],radius=.019)
    box(9.484,1.341,1.99,.888,.042,.135,"milk")
    for x in (5.011,8.44):
        box(x,1.997,1.598,.117,.231,1.347,"coal")
    for x in (3.68,8.863):
        for y in (-6.95,-3.085,.177):
            journal(x-.541,y,.791,"navy",4)
elif rank=="211":
    frame(-904.1904,833.3462,-31.5926)
    palette.update(fescue="a38b54",reed="b9aa73",cypress="43583c",slate="454952",linen="ecdebd")
    # Main entry and west wing in the Exponent's 2017 photograph.
    for y in (-14.974,-13.892,-12.821):
        for j in range(29):
            a=j*137.5
            r=.113+.012*(j%8)
            h=.54+.067*(j%9)
            box(-19.78+r*math.cos(math.radians(a)),y+r*math.sin(math.radians(a)),
                h*.469,.039,.031,h,"reed" if j%3 else "fescue",a,tilt=23)
    for y in (-8.65,-9.626):
        box(-18.765,y,1.048,.078,.884,.036,"steel")
        box(-18.765,y,4.46,.078,.884,.036,"steel")
    for y in (-7.22,-6.665,-.688,.094,.872,1.543):
        box(-17.324,y,.314,.867,.716,.625,"cypress",y*22,radius=.221)
    for y in (-4.514,-1.785):
        box(-16.78,y,2.692,.629,.257,.049,"steel")
        box(-16.78,y,2.657,.563,.219,.032,"paper")
    for x in (-22.804,-21.163,-19.52,-17.881,-16.237):
        box(x,-3.15,.019,.017,3.581,.005,"slate")
    # Family-style buffet on the kitchen wall, leaving the serving aisle clear.
    for x in (-6.6,-5.2,-3.8,-2.6):
        box(x,14.62,1.043,.52,.412,.127,"steel",radius=.023)
        box(x,14.62,1.123,.538,.429,.036,"steel",radius=.017)
        box(x,14.62,1.174,.144,.034,.064,"coal",radius=.012)
        box(x,14.941,.987,.226,.047,.072,"navy")
        box(x,14.968,.991,.163,.01,.022,"paper")
    for x in (-7.228,-5.94,-4.481,-3.215,-2.019):
        for n in range(6):
            verts=bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=24,
                radius1=.108,radius2=.141,depth=.025,
                matrix=pose@Matrix.Translation((x,14.62,.964+.025*n)))["verts"]
            for v in verts:
                for f in v.link_faces:f.material_index=finish_slot("cream")
    for x in (-15.127,-12.38):
        box(x,13.884,1.698,.179,.074,.44,"walnut")
        box(x,13.769,1.727,.151,.168,.31,"linen",radius=.041)
        for z in (1.564,1.89):
            box(x,13.757,z,.189,.185,.031,"gold")
    for x in (-5.4,-.8,2.8):
        journal(x,-13.053,.763,"navy",-6)
        journal(x,-12.54,.763,"teal",9)
    for j in range(2):
        x=.061+j*3.208
        box(x,-8.571,1.642,1.25,.089,1.138,"walnut")
        box(x,-8.626,1.642,1.165,.033,1.047,"teal" if j%2 else "navy")
        for k in range(3):
            for n in range(2):
                box(x-.343+.342*k,-8.659,1.43+.422*n,.265,.019,.337,"paper",tilt=4*k-5)
                for l in range(4):
                    box(x-.343+.342*k,-8.673,1.492+.422*n-l*.043,.196-l*.012,.01,.014,"rust" if l==0 else "steel")
elif rank=="215":
    # The March 2023 chapter portrait places the marker west of the risers.
    palette.update(du="193488",yellow="eabe32",amber="95521f",bed="654634",leaf="4e6537")
    if not already_revised:
        site=bpy.data.objects["DU_Ext_Site"].data
        for v in site.vertices:
            x,y,z=v.co
            if -2.1<x<4.99 and -13.9<y<-11.05 and z<2.24:
                v.co.x-=10.1
                v.co.y+=2
        site.update()
    frame()
    box(0,-7.4,.006,49.28,14.4,.012,"leaf")
    box(-8.6,-10.35,.033,4.5,1.76,.067,"bed",radius=.03)
    for j in range(14):
        box(-10.61+.31*j,-10.991,.163,.35,.354,.266+.027*(j%4),"leaf",j*32,radius=.112)
    frame(2.6363,-5.9539,math.degrees(math.atan2(.4685,3.9759)))
    for j in range(6):
        box(2,-2.55-1.38*j,.086,2.356,.021,.006,"coal")
    frame(5.897,-1.5432,math.degrees(math.atan2(-6.5438,13.6041)))
    # Scholarship dinner photographs show slatted oak chairs and flush rectangular lights.
    if not already_revised:
        furn=bpy.data.objects["DU_Int_F1_Furn"].data
        edit=bmesh.new()
        edit.from_mesh(furn)
        inv=pose.inverted()
        remove=[]
        for v in edit.verts:
            x,y,z=inv@v.co
            if 2.9<x<11.1 and 1.52<y<9.39 and .575<z<.987 and any(abs(abs(y-t)-.985)<.03 for t in (2.55,5.45,8.35)):
                remove.append(v)
            elif 2.74<z<3.45 and abs(y-5.45)<.48 and any(abs(x-s)<.48 for s in (3.6,7.2,10.8)):
                remove.append(v)
        bmesh.ops.delete(edit,geom=remove,context='VERTS')
        edit.to_mesh(furn)
        edit.free()
        furn.update()
    for y in (2.55,5.45,8.35):
        for x in (3.6,7.2,10.8):
            box(x,y,3.405,1.26,.658,.076,"steel")
            box(x,y,3.362,1.19,.592,.017,"paper")
        for j in range(6):
            x=3.25+j*1.46
            for side in (-1,1):
                back=y+side*.985
                box(x,back,.974,.46,.052,.083,"oak")
                for k in range(-2,3):
                    box(x+.092*k,back,.757,.036,.039,.369,"oak")
                box(x+.236*side,y+side*.334,.864,.118,.237,.007,"paper")
                box(x+.236*side,y+side*.334,.871,.023,.186,.007,"steel")
                for dx,dy,z,a,b,h,color in [(0,.333,.876,.109,.137,.032,"cream"),(-.209,.208,.928,.031,.043,.136,"amber")]:
                    vs=bmesh.ops.create_cone(bm,segments=24,cap_ends=True,cap_tris=False,
                        radius1=a,radius2=b,depth=h,matrix=pose@Matrix.Translation((x+dx*side,y+dy*side,z)))["verts"]
                    for v in vs:
                        for f in v.link_faces:f.material_index=finish_slot(color)
    # Oak-backed chapter display at the west end of the center table.
    box(.542,5.1,1.76,.165,2.33,3.36,"oak")
    box(.64,5.1,.574,.041,2.27,.965,"navy")
    box(.65,5.1,2.046,.065,2.219,1.568,"cream")
    box(.69,5.1,2.046,.029,2.087,1.423,"du")
    box(.709,5.1,2.046,.014,.714,1.423,"yellow")
    for k in (-1,1):
        box(.722,5.1+.118*k,2.049,.016,.047,.595,"du",tilt=0)
        for j in range(24):
            a=j*math.pi/12
            box(.728,5.1+.119*k+.108*math.cos(a),2.245+.127*math.sin(a),.025,.058,.056,"du")
    box(.727,5.1,1.789,.027,.409,.053,"du")
elif rank=="48":
    frame()
    palette.update(sage="93b299",claret="aa4643",leather="472d24",grass="73874c",path="bdb8ae",amber="c39942",plum="773667",saffron="dfa948")
    # Fifth Street plaque border and approach, tour at 00:18.
    for x in (3.69,4.73):
        box(x,4.772,2.315,.026,.027,.836,"amber")
    for z in (1.91,2.72):
        box(4.21,4.772,z,1.051,.027,.025,"amber")
    box(-2.245,9.02,.018,2.042,2.01,.035,"path")
    box(-.1,10.85,.018,24,1.67,.035,"path")
    for x in range(-11,12,2):
        box(x,10.85,.037,.014,1.668,.005,"steel")
    box(-.1,6.35,.004,24,7.33,.008,"grass")
    # Both cases originally crossed room 206. Face them inward along the side walls.
    if not already_revised:
        for obj in collection.all_objects:
            if obj.name.startswith("204 computer"):
                obj.matrix_world=Matrix.Translation((-5.77,-7.36,0))@Matrix.Rotation(math.pi,4,'Z')@obj.matrix_world
            if obj.name.startswith("206 Library"):
                west="west" in obj.name
                origin=(-3.14,2.87,0) if west else (-2.95,3.99,0)
                dest=(-4.31,2.84,0) if west else (-1.75,2.624,0)
                obj.matrix_world=Matrix.Translation(dest)@Matrix.Rotation(math.pi/2 if west else -math.pi/2,4,'Z')@Matrix.Translation(-Vector(origin))@obj.matrix_world
            if obj.name.startswith("206 library reading chair"):
                obj.matrix_world=Matrix.Translation((-2.58,2.81,0))@Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Translation((3.86,-3.47,0))@obj.matrix_world
            if obj.name in ("Kitchen overhead white cupboard","Kitchen light painted base cabinets",
                            "Kitchen recessed drawer fronts","Kitchen simple cabinet pulls","Kitchen charcoal worktop"):
                # End the cabinet run on the kitchen side of the bathroom partition.
                geom=bmesh.new()
                geom.from_mesh(obj.data)
                inv=obj.matrix_world.inverted()
                delete=[]
                for v in geom.verts:
                    pt=obj.matrix_world@v.co
                    if pt.x>.8 and obj.name!="Kitchen charcoal worktop":
                        delete.append(v)
                    elif pt.x>.574:
                        pt.x=.574
                        v.co=inv@pt
                bmesh.ops.delete(geom,geom=delete,context='VERTS')
                geom.to_mesh(obj.data)
                geom.free()
                obj.data.update()
            if obj.name in ("Welcome room soft blue chair","204 computer lab task chairs","210 rounded upper conference table"):
                col={"Welcome room soft blue chair":"leather","204 computer lab task chairs":"claret","210 rounded upper conference table":"walnut"}[obj.name]
                finish_slot(col)
                obj.data=obj.data.copy()
                obj.data.materials.clear()
                obj.data.materials.append(mesh.materials[slots[col]])
    # Library loveseat and study desk in the 01:09 pan.
    box(-3.05,4.005,3.79,1.431,.697,.348,"claret",radius=.067)
    for x in (-3.698,-2.402):
        box(x,4.005,3.985,.149,.703,.481,"claret",radius=.056)
    for x in (-3.334,-2.766):
        box(x,3.959,3.997,.553,.584,.129,"claret",radius=.046)
        box(x,4.241,4.227,.561,.166,.565,"claret",radius=.064)
    box(-3.184,2.755,4.34,.579,1.113,.061,"cream")
    for x in (-3.406,-2.962):
        for y in (2.286,3.224):
            box(x,y,3.961,.037,.037,.707,"coal")
    journal(-3.18,2.726,4.372,"teal",13)
    # Layered throw on the leather couch, as seen at 00:22.
    for j in range(23):
        color=("navy","plum","claret","saffron","sky","navy","teal","cream")[j%8]
        box(.698,3.886,1.405+j*.0136,1.79,.048,.014,color)
        box(.698,3.894+j*.011,1.716,1.79,.0114,.024,color)
    for j in range(30):
        box(-.174+j*.06,3.868,1.362,.012,.022,.076,"cream")
    # Kitchen microwave, refrigerator notes, computer room pinboard and keyboards.
    for x in (-1.82,-.81,.168):
        box(x,-4.039,2.51,.019,.05,.759,"steel")
        for side in (-1,1):
            box(x+side*.061,-4.002,2.267,.022,.114,.134,"coal")
    box(-1.642,-4.195,1.862,.632,.452,.34,"coal",radius=.021)
    box(-1.705,-3.961,1.861,.451,.024,.255,"steel")
    box(-1.705,-3.945,1.861,.402,.015,.202,"navy")
    for j in range(4):
        box(-1.394,-3.957,1.772+.055*j,.069,.032,.026,"cream")
    for j in range(3):
        x=-2.323+.217*j
        box(x,-1.19,2.235+.062*j,.159,.027,.232,"paper")
        box(x,-1.167,2.312+.062*j,.053,.022,.041,("teal","claret","gold")[j])
    box(-1.79,-2.381,5.006,.044,1.37,.905,"oak")
    for j in range(5):
        for k in range(2):
            y=-2.89+.249*j
            box(-1.826,y,4.814+.357*k,.028,.211,.301,"paper" if (j+k)%3 else "sky")
            box(-1.844,y,4.936+.357*k,.023,.025,.027,"claret")
    for x in (-3.82,-3.1,-2.21):
        box(x,-4.095,4.41,.083,.064,.071,"coal")
        box(x,-3.812,4.394,.404,.151,.034,"coal")
        for j in range(4):
            box(x,-3.869+.035*j,4.414,.367,.018,.008,"steel")
    # Purdue tour 00:25. Recess the existing flat iron face and grate
    # behind a shallow projecting, warm-metal insert with a slotted base.
    for obj in collection.all_objects:
        if obj.name.startswith(("Refinement Welcome Fireplace insert",
                                "Refinement Welcome Grate","Refinement Welcome Ironwork")):
            if not obj.get('hearth_recess'):
                obj.matrix_world=Matrix.Translation((0,-.122,0)) @ obj.matrix_world
                obj['hearth_recess']=True
    palette.update(cast48="555253",slate48="77726e",brass48="c2a177",soot48="332e29")
    for x in (-.145,.435):
        box(x,1.112,.928,.045,.146,.201,"cast48")
        box(x,1.118,.842,.082,.16,.029,"slate48")
    box(.145,1.119,1.032,.684,.157,.13,"cast48",radius=.014)
    for k in range(14):
        box(-.122+k*.041,1.201,1.036,.024,.009,.068,"soot48")
    box(.145,1.121,1.113,.708,.183,.036,"slate48",radius=.008)
    box(.145,1.115,1.213,.614,.133,.169,"soot48",radius=.015)
    box(.145,1.19,1.211,.477,.024,.148,"brass48",radius=.011)
    for z in (1.158,1.259):
        box(.145,1.206,z,.452,.01,.009,"cream")
    for x in (-.143,.433):
        box(x,1.192,1.187,.036,.032,.047,"steel",radius=.01)
    for i,x in enumerate((-.51,-.29,-.045,.216,.513,.724)):
        box(x,1.112,2.161,.165,.11,.042,("cream","paper","oak","cream","coal","cream")[i],radius=.013)
elif rank=="56":
    frame()
    palette.update(fowler="e9a721",honey="cc976a",carpet="596275",wine="87372a")
    # Fowler Avenue archived and group views show yellow painted stair rails.
    for obj in collection.all_objects:
        if obj.name.startswith("South porch stair"):
            finish_slot("fowler")
            obj.data=obj.data.copy()
            obj.data.materials.clear()
            obj.data.materials.append(mesh.materials[slots["fowler"]])
    box(-2.85,-9.861,.014,2.218,1.844,.027,"steel")
    box(0,-11.53,.014,11.4,1.531,.027,"steel")
    for x in (-3.9,-1.8):
        box(x,-7.707,1.511,.114,.109,.906,"fowler")
        box(x,-7.707,1.988,.149,.146,.053,"fowler")
    box(-.343,-7.852,1.929,.387,.026,.06,"coal")
    box(-.343,-7.866,1.917,.281,.016,.012,"steel")
    if not already_revised:
        for obj in collection.all_objects:
            if obj.type=="FONT" and "united" in obj.data.body.lower():
                obj.location.z+=.188
    # Pantry from IN6, with an aisle to the adjacent room.
    box(.022,5.514,1.532,1.517,.526,.9,"honey")
    box(.022,5.498,2.008,1.551,.564,.054,"cream")
    for j in range(3):
        x=-.47+j*.494
        box(x,5.238,1.529,.469,.044,.817,"oak")
        box(x,5.207,1.529,.4,.031,.734,"honey")
        box(x+.137,5.172,1.77,.036,.066,.099,"steel")
    for x in (-.729,.777):
        box(x,5.609,2.668,.046,.343,1.266,"cream")
    for n,z in enumerate((2.035,2.442,2.833)):
        if n:
            box(.022,5.603,z-.02,1.485,.356,.04,"paper")
        for k in range(8):
            x=-.585+.171*k
            h=.195+.032*((k*3+n)%5)
            if n==0:
                box(x,5.468,z+h/2,.149,.216,h,("rust","fowler","sky","wine","teal")[k%5])
                box(x,5.352,z+.121,.125,.018,.081,"paper")
                box(x,5.341,z+.126,.103,.007,.018,"navy")
            else:
                for m in range(6+n*2):
                    box(x,5.57,z+.009+m*.018,.161,.203,.018,"paper" if m%2 else "cream",radius=.007)
    # Coffee hutch, microwave and wall menu.
    box(-3.338,3.204,2.268,.048,.295,.476,"oak")
    box(-2.352,3.204,2.268,.048,.295,.476,"oak")
    box(-2.842,3.15,2.523,1.049,.416,.046,"oak")
    box(-2.953,3.15,2.714,.593,.382,.336,"coal",radius=.017)
    box(-3.014,2.953,2.716,.431,.028,.27,"steel")
    box(-3.014,2.934,2.716,.379,.012,.228,"navy")
    for j in range(5):
        box(-2.731,2.945,2.622+.044*j,.082,.034,.021,"cream")
    box(-2.5,3.325,2.741,.279,.055,.506,"walnut")
    box(-2.5,3.291,2.741,.237,.022,.468,"coal")
    for j in range(6):
        box(-2.5,3.275,2.872-.05*j,.168,.009,.012,"cream")
    # IN11 shows blue carpet and books alongside the staff room chimney.
    box(-2.539,-2.88,1.084,2.724,5.409,.009,"carpet")
    for x in (-3.172,-2.556):
        box(x,-.431,1.853,.028,.399,1.546,"oak")
    for j in range(4):
        for n in range(9):
            h=.214+.019*((n+j)%5)
            box(-3.117+n*.061,-.489,1.25+j*.33+h/2,.054,.232,h,("teal","navy","wine","cream")[n%4])
    box(-2.876,-2.836,1.886,.284,.21,.051,"coal")
    box(-2.876,-2.836,2.018,.056,.045,.222,"steel")
    box(-2.876,-2.836,2.212,.557,.052,.347,"coal")
    box(-2.876,-2.803,2.212,.513,.016,.304,"navy")
    for j in range(4):
        y=-1.163+j*.257
        for n in range(2):
            z=2.417+n*.328
            box(3.842,y,z,.019,.196,.257,"cream" if (j+n)%3 else "fowler")
            box(3.83,y,z+.101,.012,.029,.028,"wine")
            for k in range(3):
                box(3.83,y,z+.046-k*.032,.014,.124,.01,"steel")
elif rank=="74":
    frame()
    palette.update(stone="c3b59d",kelly="315a46",ash="524b46",joint="928678",turf="677444")
    # In the winter cover the transom and side doors share a continuous lobby.
    # Remove the three isolated risers and bridge both abrupt drops to the landing.
    if not already_revised:
        for obj in list(collection.all_objects):
            if obj.name.startswith("foyer marble riser"):
                bpy.data.objects.remove(obj,do_unlink=True)
    box(-385.925,137.95,1.464,4.15,2.7,.632,"stone")
    for j in range(6):
        box(-387.97+j*.689,137.95,1.781,.009,2.699,.004,"joint")
    for y in (137.278,137.95,138.624):
        box(-385.925,y,1.781,4.147,.01,.004,"joint")
    for y in (136.952,138.947):
        box(-384.101,y,3.12,.054,.152,2.67,"cream")
        for z in (1.927,4.367):
            box(-384.138,y,z,.044,.198,.131,"cream")
    for z in (3.918,4.448):
        box(-384.111,137.95,z,.06,2.129,.079,"cream")
    for y in (137.512,138.39):
        box(-384.099,y,2.846,.044,.079,2.132,"cream")
    # Hearth, recessed surround and projecting wood shelf, facing the parlor.
    box(-386.409,147,1.082,1.122,2.001,.064,"ash")
    for y in (146.29,147.71):
        box(-386.272,y,1.749,.37,.316,1.278,"walnut")
        for z in (1.205,2.23):
            box(-386.299,y,z,.397,.353,.117,"oak")
        for j in range(3):
            box(-386.469,y-.087+j*.087,1.696,.043,.048,.878,"oak")
    box(-386.271,147,2.238,.372,1.121,.274,"walnut")
    box(-386.297,147,2.412,.531,1.899,.108,"oak")
    for j in range(12):
        box(-386.459,146.519+j*.0868,1.351,.039,.022,.475,"coal")
    box(-386.464,147,1.588,.065,1.068,.038,"coal")
    # P1 shows a peaked stone panel and a green and gold device over the letters.
    box(-377.9,140.95,.061,.568,1.821,.122,"joint")
    vs=[bm.verts.new((x,y,z)) for x in (-378.119,-377.688)
        for y,z in ((140.081,1.909),(141.819,1.909),(140.95,2.164))]
    for face in ((0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)):
        bm.faces.new([vs[j] for j in face]).material_index=finish_slot("stone")
    for j in range(8):
        w=.142+.029*min(j,5)
        box(-377.669,140.95,1.684+j*.04,.05,w,.042,"kelly")
    for y,z in ((140.891,1.9),(141.009,1.9),(140.95,1.784)):
        box(-377.633,y,z,.033,.077,.071,"cream",radius=.012)
    for j in range(5):
        box(-377.636,140.85+j*.05,1.98,.023,.036,.035,"gold")
    box(-374.41,138,.014,6.312,3.683,.026,"stone")
    for j in range(5):
        box(-377.42+j*1.395,138,.028,.021,3.68,.006,"joint")
    box(-377.53,150.35,.005,12.55,38.11,.01,"turf")
    for j in range(7):
        box(-379.492+j*.32,138,1.782-j*1.78/7,.038,3.649,.007,"joint")
elif rank=="88":
    frame(0,0,.625)
    palette.update(terrazzo="47474a",maple="bb743e",umber="834825",brass="ae8654",paver="b4aa99")
    # State Street terrace, August 2025. The dark railing has a patterned upper strip.
    for j in range(22):
        for k in range(10):
            box(-19.89+j*2.45+k*.195,23.701,.836,.043,.018,.147,"coal",tilt=32 if k%2 else -32)
    for x in (14.5,19.5,24.5):
        for side in (-1,1):
            u=x+.742*side
            box(u,22.79,.471,.396,.402,.056,"coal",radius=.025)
            for y in (22.641,22.939):
                box(u+.156*side,y,.41,.029,.03,.816,"coal")
                box(u-.156*side,y,.227,.029,.03,.45,"coal")
            for z in (.651,.73,.809):
                box(u+.16*side,22.79,z,.028,.361,.043,"coal")
    for x,y in ((-26,19.74),(-28.67,12.08),(-20.77,22.8)):
        box(x,y,.096,.44,.44,.188,"coal",radius=.068)
        box(x,y,.554,.234,.234,.871,"coal",radius=.062)
        box(x,y,2.493,.116,.116,3.222,"coal")
        box(x,y,4.132,.576,.576,.135,"coal")
        box(x,y,4.448,.394,.394,.523,"cream")
        box(x,y,4.752,.576,.576,.09,"coal")
        for a in (-.2,.2):
            for b in (-.2,.2):
                box(x+a,y+b,4.45,.029,.029,.55,"coal")
    for j in range(5):
        box(-31.21+j*2.12,15.91,.002,.024,8.324,.005,"steel")
    # The Scholer photograph shows the north gallery turning into the east return.
    if not already_revised:
        glass=bpy.data.objects["Int_AtriumRail_L2_N_Glass0"].data.materials[0]
        glass.name="Rawls atrium balustrade glass"
        for obj in list(collection.all_objects):
            if obj.name.startswith("Int_AtriumRail_") and ("_N_" in obj.name or "_E_" in obj.name):
                bpy.data.objects.remove(obj,do_unlink=True)
            elif obj.name.startswith(("Int_AtriumCol_","Int_Slab_L1_Atrium","Int_AtriumGrandStair_")):
                col="maple" if obj.name.startswith("Int_AtriumCol_") else "terrazzo"
                if "Stair" in obj.name and "Tread" not in obj.name:
                    continue
                obj.data=obj.data.copy()
                obj.data.materials.clear()
                obj.data.materials.append(mesh.materials[finish_slot(col)])
    slots["guardglass"]=len(mesh.materials)
    mesh.materials.append(bpy.data.materials["Rawls atrium balustrade glass"])
    for level in (5.45,10.45,15.45):
        arc=[(5.68+7*math.sin(j*math.pi/32),2.68+7*math.cos(j*math.pi/32)) for j in range(17)]
        # Close the curved deck to the existing slab edges with a continuous soffit.
        edge=arc+[(12.68,9.68)]
        rings=[[bm.verts.new(pose@Vector((x,y,z))) for x,y in edge] for z in (level-.268,level-.003)]
        bm.faces.new(rings[0][::-1]).material_index=finish_slot("cream")
        bm.faces.new(rings[1]).material_index=finish_slot("terrazzo")
        for j in range(len(edge)):
            k=(j+1)%len(edge)
            bm.faces.new((rings[0][j],rings[0][k],rings[1][k],rings[1][j])).material_index=finish_slot("cream")
        path=[(-19.45+25.13*j/14,9.68) for j in range(14)]+arc+[(12.68,2.68-1.016*j) for j in range(1,6)]
        for (x,y),(u,v) in zip(path,path[1:]):
            angle=math.degrees(math.atan2(v-y,u-x))
            span=math.hypot(v-y,u-x)
            for z,h,d,color,extra in ((-.174,.326,.36,"cream",.029),(-.279,.044,.381,"gold",.026),
                                       (.048,.093,.074,"steel",.005),(.535,.877,.021,"guardglass",-.046),
                                       (1.012,.081,.117,"umber",.016)):
                box((x+u)/2,(y+v)/2,level+z,span+extra,d,h,color,angle)
            box(x,y,level+.517,.044,.054,.96,"steel",angle)
        box(12.68,-2.4,level+.517,.044,.054,.96,"steel")
    # Dark steps, continuous risers and wood-paneled landings.
    for a,b,bottom,top in ((-17.8,-10.82,.08,5.45),(3.62,10.2,5.45,10.45),(-17.38,-10.82,10.45,15.45)):
        rise=(top-bottom)/18
        for j in range(18):
            x=a+j*(b-a)/18
            z=bottom+(j+1)*rise
            box(x+.019,-1.175,z-rise/2-.025,.032,1.969,rise-.05,"terrazzo")
            box(x+.025,-1.175,z+.003,.046,1.966,.008,"steel")
        u=b+(.8 if b>0 else .9)
        for j in range(10):
            box(u-.765+j*.17,-.041,(bottom+top)/2,.167,.081,top-bottom-.018,"maple" if j%3 else "oak")
        box(u,-.041,top-.069,1.719,.109,.137,"umber")
    # Glazing subdivisions visible below the projecting upper shades in the dusk view.
    for z in (5.54,6.87,8.28,9.76,10.58,11.88,13.23,14.79):
        box(-29.416,7.68,z,.073,8.355,.081,"coal")
        box(-25.332,11.932,z,8.215,.073,.081,"coal")
    for z in (1.54,2.48,3.54,4.59,5.41):
        box(-25.304,11.91,z,8.222,.038,.046,"steel")
    for y in (-3.621,-.281):
        for z,h in ((15.513,.426),(19.91,1.29)):
            box(-38.692,y,z,18.667,.124,h,"coal")
        for j in range(6):
            x=-46.476+3.113*j
            box(x,y,17.5,.104,.076,4.571,"coal",tilt=41 if j%2 else -41)
elif rank=="90":
    frame(-287.2305,289.8108,-1.4275)
    palette.update(cypress="38582c",turf="58783d",bed="5e3e28",linen="ebdfc6",slate="49515b")
    # The front elevation in the University Street series has a lawn behind the wall.
    box(11.284,.615,.004,7.594,22.936,.009,"turf")
    box(7.783,1.875,.027,.177,1.55,.055,"steel")
    for x in (8.92,10.49,12.06,13.63,15.2):
        box(x,1.875,.062,.023,1.54,.006,"slate")
    box(11.172,-5.166,.021,1.306,9.527,.036,"bed")
    for y in (-8.8,-5.2,-1.6):
        # Densify the core of each of the sparse leaf-card trees.
        for n in range(10):
            w=.838-.065*n
            box(11.15,y,.359+.302*n,w,w,.665,"cypress",n*31,radius=.086)
    for y in (3.574,9.586):
        for j in range(4):
            box(7.251,y+.432*j,.335,.593,.529,.683,"cypress",j*11,radius=.143)
    # A semicircular opening below the east gable ridge and a framed porch lantern.
    for j in range(21):
        a=math.pi*j/20
        box(10.594,-5.18+.444*math.cos(a),8.215+.447*math.sin(a),.057,.087,.094,"walnut")
    for z in (3.092,3.408):
        box(4.919,1.7,z,.263,.264,.054,"coal")
    for x in (4.84,4.995):
        for y in (1.612,1.788):
            box(x,y,3.25,.018,.022,.279,"coal")
    # Winter 2024 shows pale living-room upholstery alongside dark seating.
    furn=bpy.data.objects["BSP_Int_L1_Furn"].data
    idx=finish_slot("linen")
    if not already_revised:
        inv=pose.inverted()@bpy.data.objects["BSP_Int_L1_Furn"].matrix_world
        furn.materials.append(mesh.materials[idx])
        for poly in furn.polygons:
            x,y,z=inv@poly.center
            if 3.78<x<6.31 and -8.4<y<-1.88 and "fabric_navy" in furn.materials[poly.material_index].name.lower():
                poly.material_index=len(furn.materials)-1
    for y in (-7.2,-3.5):
        for x in (-6.9,-5.5,-4.1,-2.7):
            for side in (-1,1):
                box(x+side*.224,y+.342*side,1.246,.118,.222,.01,"cream")
                box(x+side*.224,y+.342*side,1.257,.023,.181,.012,"steel")
                vs=bmesh.ops.create_cone(bm,segments=18,cap_ends=True,cap_tris=False,
                    radius1=.031,radius2=.044,depth=.127,
                    matrix=pose@Matrix.Translation((x-side*.203,y+.231*side,1.304)))["verts"]
                for v in vs:
                    for f in v.link_faces:f.material_index=finish_slot("rust")
    # Portable study materials and dry-erase rail, based on the renovation photographs.
    for x,y in ((5.115,-4.181),(6.745,-6.269),(5.12,-5.222),(6.739,-5.21)):
        journal(x,y,4.102,"navy" if x<6 else "rust",8 if y<-5 else -12)
    box(5.94,-.804,4.515,2.59,.123,.036,"steel")
    for j,color in enumerate(("teal","coal","rust","navy")):
        box(5.038+.18*j,-.809,4.548,.148,.031,.03,color)
    # Framed composites between the south windows and on the dining wall.
    for x in (-5.42,-3.61,-1.8,.01,5.4):
        box(x,-9.638,2.052,1.433,.093,.887,"walnut")
        box(x,-9.581,2.052,1.337,.024,.794,"linen")
        box(x,-9.565,2.351,.834,.01,.046,"rust")
        for n in range(9):
            for j in range(3):
                u=x-.544+n*.136
                z=1.801+j*.174
                box(u,-9.564,z,.096,.011,.121,"slate")
                box(u,-9.555,z+.018,.044,.009,.056,"cream",radius=.004)
    # Media center between the study windows, clear of the west doorway.
    pose=pose@Matrix.Translation((5.4,-9.7,0))@Matrix.Rotation(math.pi/2,4,"Z")@Matrix.Translation((-1.4,3.592,0))
    box(1.692,-3.592,3.653,.531,1.597,.617,"coal")
    for y in (-4.088,-3.592,-3.096):
        box(1.972,y,3.662,.033,.455,.492,"walnut")
        box(1.997,y,3.821,.043,.107,.021,"steel")
    box(1.536,-3.592,4.784,.113,1.521,.929,"coal")
    box(1.603,-3.592,4.784,.024,1.443,.846,"navy")
    box(1.43,-3.592,4.784,.104,.693,.425,"steel")
elif rank=="105":
    frame(0,0,-1.29708)
    palette.update(indigo="505870",sienna="974a2e",bed="684935",sage="748940",spruce="37543f",lime="a4b74f",mulch="594635",path="bbbaa9")
    # North walk and planted border in the Purdue Events entrance view.
    box(.15,24.116,.018,3.657,8.46,.035,"path")
    for j in range(5):
        box(.15,20.89+j*1.645,.038,3.647,.017,.006,"steel")
    for side in (-1,1):
        box(.15+side*6.31,19.957,.066,8.64,2.12,.13,"bed")
        for j in range(19):
            x=.15+side*(2.289+.445*j)
            box(x,19.587,.386,.589,.986,.472+.092*(j%4),"spruce" if j%3 else "sage",j*9,radius=.198)
            for n in range(6):
                a=math.radians(n*60+j*31)
                box(x+.117*math.cos(a),20.636+.123*math.sin(a),.276,.074,.119,.397,
                    "lime" if n%3 else "sage",math.degrees(a),tilt=37)
    # Centennial photos show dark nosings on the terrazzo and framed botanical prints.
    # Preserve both stairwell footprints. Raise the first turn clear of the exterior
    # doors and split the 3.85 m rise over 22 steps instead of 20.
    for obj in list(collection.all_objects):
        if obj.name.startswith("HORT_IntStair_"):
            bpy.data.objects.remove(obj,do_unlink=True)
    palette.update(aggregate="c7bca6",edge="52483d")
    for side,y0,length in ((-1,2.8,3.88),(1,5.2,3.96)):
        start=25.75
        for z0,z1,n1 in ((.2,4.05,14),(4.05,7.85,11)):
            rise=(z1-z0)/22
            turn=z0+n1*rise
            box(side*(start+length+.804),y0,turn-.079,1.608,4.491,.158,"aggregate")
            for leg,n,base,dx in ((-1,n1,z0,side),(1,22-n1,z1,-side)):
                run=length/n
                slope=math.atan2(rise,run)
                # Walk from the corridor toward the turn on the lower flight.
                for j in range(n):
                    x=side*(start+(j+.5)*run)
                    y=y0+leg*1.122
                    z=base+rise*(j+1) if leg<0 else base-rise*j
                    box(x,y,z-rise/2-.039,run,2.231,rise+.078,"aggregate")
                    for d in (.026,.059):
                        box(x+dx*(d-run/2),y,z+.002,.012,2.18,.005,"edge")
                    for k in range(2):
                        xx=x+side*(k-.5)*run/2
                        h=.92+(.25+.5*k)*rise-rise if leg<0 else .92-(.25+.5*k)*rise
                        box(xx,y0+leg*.082,z+h/2,.031,.035,h,"walnut")
                zmid=(base+turn)/2
                box(side*(start+length/2),y0+leg*.082,zmid+.92,
                    math.hypot(length,n*rise)+.04,.092,.078,"oak",tilt=-dx*math.degrees(slope))
                box(side*(start+length/2),y0+leg*1.122,zmid-.145,
                    math.hypot(length,n*rise),2.236,.113,"cream",tilt=-dx*math.degrees(slope))
                for u,z in ((start,base),(start+length,turn)):
                    box(side*u,y0+leg*.082,z+.49,.109,.107,.98,"walnut")
                    box(side*u,y0+leg*.082,z+1.01,.142,.144,.061,"oak")
            box(side*(start+length),y0,turn+.93,.104,.248,.076,"oak")
    for side in (-1,1):
        u=.15+side*2.225
        box(u,18.145,1.775,1.94,.055,3.127,"indigo")
        for j in range(3):
            x=u+(j-1)*.571
            box(x,18.087,1.918,.447,.077,.636,"coal")
            box(x,18.038,1.918,.399,.026,.586,"paper")
            box(x,18.019,1.914,.011,.013,.428,"spruce")
            for n in range(5):
                for h in (-1,1):
                    box(x+.062*h,18.006,1.794+.058*n,.107,.009,.032,
                        ("sage","spruce","lime")[(j+n)%3],tilt=-24*h)
            box(x,18.011,1.674,.229,.016,.012,"coal")
    # Freestanding archive display with albums and a plan facsimile.
    for x in (-3.188,3.488):
        box(x,16.735,.988,2.004,.817,.077,"coal")
        for dx in (-.875,.875):
            for dy in (-.298,.298):
                box(x+dx,16.735+dy,.577,.046,.046,.75,"coal")
        box(x,17.115,.675,1.962,.029,.593,"coal")
        for j in range(3):
            u=x-.677+j*.35
            box(u,16.73,1.068,.321,.481,.081,"walnut" if j%2 else "navy")
            box(u,16.73,1.111,.152,.076,.007,"gold")
        box(x+.478,16.746,1.031,.85,.57,.008,"cream")
        for n in range(4):
            box(x+.474,16.53+.137*n,1.037,.719,.007,.005,"navy")
        for n in range(9):
            box(x+.118+.089*n,16.736,1.037,.005,.414,.005,"navy")
elif rank=="127":
    frame(-442.7198,397.6231,.6431)
    palette.update(claret="781d29",velvet="9a3540",gilt="b98c47",ivory="fff0c8",ivy="3c5833",lawn="708653",slate="5c5a59")
    # The chapter gallery shows the original white fanlight and dark entry walk.
    # Sweep the fanlight trim in the vertical plane.
    for segment in range(48):
        angle = math.pi * (segment + .5) / 48
        center = Vector((-.103, 12.75 + .936*math.cos(angle), 2.141 + .936*math.sin(angle)))
        transform = pose @ Matrix.Translation(center) @ Matrix.Rotation(angle, 4, 'X')
        scale = Matrix.Diagonal((.091, .079, .065, 1))
        vertices = bmesh.ops.create_cube(bm, size=1, matrix=transform @ scale)["verts"]
        for vertex in vertices:
            for face in vertex.link_faces:
                face.material_index = finish_slot("cream")
    box(-.093,12.75,2.155,.073,1.892,.086,"cream")
    for y in (11.817,13.683):
        box(-.091,y,1.093,.071,.08,2.125,"cream")
    box(-6.465,12.75,-.08,2.737,3.011,.056,"slate")
    for y in (1.32,20.92):
        box(-6.131,y,-.058,3.386,13.21 if y>12 else 19.63,.039,"lawn")
    for y in (10.59,14.86):
        for j in range(4):
            box(-4.89-.732*j,y,.308,.837,.823,.844+.14*(j%2),"ivy",j*23,radius=.268)
    # Full length red draperies, brass sconces and small framed works flank
    # the arched windows in the alumni gallery's living-room photograph.
    def dress_window(x,y,width):
        box(x,y,2.419,width+.762,.079,.066,"walnut")
        for s in (-1,1):
            for j in range(7):
                u=x+s*(width/2-.118+.061*j)
                box(u,y-.031*(j%2),1.263,.083,.099,2.259,
                    "claret" if j%2 else "velvet",radius=.023)
            box(x+s*(width/2+.068),y-.063,1.019,.391,.085,.054,"gilt")
    def sconce(x,y):
        box(x,y,2.052,.086,.093,.314,"gilt")
        box(x,y-.076,1.997,.29,.194,.046,"gilt")
        for d in (-.125,.125):
            box(x+d,y-.146,2.128,.032,.042,.267,"gilt")
            box(x+d,y-.146,2.293,.113,.119,.192,"ivory",radius=.032)
    for x in (3.2,6.8,10.4):
        dress_window(x,25.221,1.21)
    for x in (1.625,4.99,8.58,11.708):
        sconce(x,25.329)
    pose=pose@Matrix.Rotation(math.pi/2,4,'Z')
    dress_window(20.6,-.443,1.683)
    for x in (19.092,22.109):
        box(x,-.337,1.862,.481,.096,.664,"walnut")
        box(x,-.399,1.862,.421,.037,.601,"cream")
        box(x,-.427,1.862,.359,.025,.526,"oak")
    frame(-442.7198,397.6231,.6431)
    # Replace the rectangular coffee table with the photographed round top.
    if not already_revised:
        obj=bpy.data.objects["FIJI_F1_Liv_wood_walnut"]
        edit=bmesh.new()
        edit.from_mesh(obj.data)
        inv=pose.inverted()@obj.matrix_world
        old=[]
        for v in edit.verts:
            x,y,z=inv@v.co
            if abs(x-8)<.73 and abs(y-20.6)<.62 and z<.48:
                old.append(v)
        bmesh.ops.delete(edit,geom=old,context='VERTS')
        edit.to_mesh(obj.data)
        edit.free()
    for z,h,r,color in ((.066,.078,.401,"walnut"),(.239,.274,.115,"oak"),(.405,.063,.574,"walnut"),(.462,.06,.767,"oak")):
        vs=bmesh.ops.create_cone(bm,segments=48,cap_ends=True,cap_tris=False,radius1=r,radius2=r,
            depth=h,matrix=pose@Matrix.Translation((8,20.6,z)))["verts"]
        for v in vs:
            for f in v.link_faces:f.material_index=finish_slot(color)
elif rank == "175":
    frame(angle=math.degrees(-.027625))
    palette.update(zinc="758797", graphite="343841", seam="b6bec1", amber="faca23")
    # Ribbed liner panels, exhaust registers and suspended tracks in the barn bays.
    for x,y,w,d in [(-26,0,8,37),(0,-2,23.6,12),(-1.8,7.55,12.5,2.4)]:
        for j in range(int(w/.32)):
            box(x-w/2+.16+j*.32,y,4.34,.019,d,.022,"seam")
        for j in range(int(d/5)):
            v=y-d/2+2.1+j*5
            box(x+1.3,v,4.32,.57,.48,.045,"zinc")
            for k in range(9):
                box(x+1.3,v-.19+k*.047,4.292,.49,.022,.014,"graphite")
    # Pinch gates, black upper frame, hanging service lines and control boxes.
    for y in (-2.26,-.94):
        for x in (-3.87,-3.22,-2.55,-1.88,-1.19):
            box(x,y,1.61,.081,.084,1.57,"graphite")
            box(x,y,.87,.13,.12,.096,"zinc")
        for z in (.34,.81,2.23):
            box(-2.4,y,z,3.21,.11,.073,"zinc")
        for x in (-3.79,-1.03):
            box(x,y,2.57,.18,.21,.19,"graphite")
            box(x,y,2.86,.046,.05,.48,"steel")
            box(x,y,3.11,.18,.16,.09,"graphite")
        box(-2.41,y,3.17,3.03,.095,.09,"graphite")
    for x in (-3.79,-1.03,3.75,7.45):
        y=-1.95 if x>0 else -1.6
        z=3.28 if x>0 else 3.15
        box(x,y,(4.35+z)/2,.043,.043,4.35-z,"graphite")
        box(x,y,4.285,.32,.29,.11,"zinc")
        box(x,y,z,.104,1.46 if x<0 else .38,.085,"graphite")
        for k in range(2):
            box(x+.075*k,y-.09,3.74,.024,.026,1.14,"coal")
        if x>0:
            box(x,y-.09,2.65,.024,.026,1.12,"coal")
            box(x,y-.09,2.05,.093,.09,.2,"amber",radius=.018)
            box(x,y-.14,2.08,.042,.018,.048,"coal")
            for sign in (-1,1):
                for h in (.38,.85,1.28,1.69):
                    box(x+sign*.18,-1.823,h,.07,.045,.07,"steel")
    # Dense welded mesh, hinge blocks and gate labels on the small-stock pens.
    for j in range(6):
        x=-7.16+j*2.15
        for k in range(22):
            box(x-.83+k*.079,6.45,.993,.009,.014,.84,"zinc")
        for k in range(10):
            box(x,6.459,.60+k*.084,1.76,.014,.01,"zinc")
        for h in (.39,1.21):
            box(x-.87,6.465,h,.097,.073,.16,"graphite")
        box(x+.58,6.483,1.29,.32,.032,.18,"navy")
        box(x+.58,6.503,1.29,.22,.013,.087,"paper")
    # Loading aisle sliding-gate tracks and roller carriages.
    for x in (-22.2,-20.4):
        for z,w,h in [(2.54,.1,.08),(2.62,.055,.1),(2.68,.13,.035)]:
            box(x,-1.55,z,w,30.6,h,"zinc")
        for j in range(9):
            y=-16.8+j*3.4
            box(x,y,3.52,.047,.047,1.66,"steel")
            for v in (y+.08,y+3.19):
                box(x,v,2.16,.052,.052,.81,"zinc")
                box(x,v,2.47,.14,.22,.12,"graphite")
                box(x,v,1.75,.118,.118,.19,"steel")
    for j in range(6):
        box(-1.125,20.531,.172+.157*j,2.84,.022,.149,("oak","walnut","oak","oak","walnut","oak")[j])
    journal(-3.24,20.9,.88,"navy",.12)
    # Accessible drop-off beside the striped access aisle in the arrival photo.
    palette.update(marking="63acdb")
    for x in (-15.82,-19.57):
        box(x,25.83,.008,.055,2.81,.007,"marking")
    box(-14.99,25.82,.008,1.39,1.4,.009,"marking")
    for j in range(16):
        a=math.radians(65+16*j)
        box(-15.08+.354*math.cos(a),25.69+.354*math.sin(a),.016,.108,.068,.005,"paper",a+math.pi/2)
    for x,y,w,h,a in [(-15.13,25.99,.084,.53,.19),(-14.96,25.81,.41,.084,0),
                      (-14.73,25.64,.083,.421,.42),(-14.59,25.46,.177,.076,.25)]:
        box(x,y,.019,w,h,.005,"paper",a)
    box(-15.2,26.31,.018,.196,.196,.007,"paper",math.pi/4)
    box(-10.65,26.194,.052,6.99,.105,.098,"cream",radius=.016)
elif rank == "144":
    frame(1.262766,-.074881,.4838)
    base = pose.copy()
    palette.update(tire="1c1c22",rubber="323840",paint="963934",silver="b1b5bc",
                   glass="304256",slate="424e62",blue="274475",silverblue="6d8b9f",
                   lampred="dc3531",hedge="406333",lime="829552",leaf="57743b")
    # S08. Place each parked car in the inclined coordinate system of its
    # own slab. Only the straight part of the lower western incline is used.
    def loft(rings, color):
        rows=[[bm.verts.new(pose @ Vector(p)) for p in ring] for ring in rings]
        n=len(rows[0])
        def face(v):
            bm.faces.new(v).material_index=finish_slot(color)
        face(rows[0][::-1])
        for a,b in zip(rows,rows[1:]):
            for j in range(n):face([a[j-1],a[j],b[j],b[j-1]])
        face(rows[-1])
    def car_ring(x0,x1,y,z):
        return [(x0+.15,-y,z),(x1-.19,-y,z),(x1,-y+.19,z),(x1,y-.19,z),
                (x1-.19,y,z),(x0+.15,y,z),(x0,y-.16,z),(x0,-y+.16,z)]
    def car(x,y,k,c,heading,tall):
        global pose
        slope=1.524/(45-3.6576)
        h=.912+3.048*k+(y+45)*slope
        pose=(base @ Matrix.Translation((x,y,h)) @ Matrix.Rotation(math.atan(slope),4,'X')
              @ Matrix.Rotation(math.radians(heading),4,'Z'))
        loft([car_ring(-2.04,2.04,.802,.226),car_ring(-2.12,2.14,.883,.46),
              car_ring(-2.1,2.12,.873,.747),car_ring(-1.93,1.91,.81,.886)],c)
        top=1.52 if tall else 1.377
        rear=-1.77 if tall else -1.18
        loft([car_ring(-1.91 if tall else -1.68,1.18,.796,.884),
              car_ring(rear,.54,.676,top)],'glass')
        loft([car_ring(rear-.013,.55,.689,top-.01),car_ring(rear+.1,.45,.614,top+.065)],c)
        for s in (-1,1):
            for xw in (-1.338,1.329):
                for offset,r,depth,mat in [(.804,.303,.228,'tire'),(.923,.197,.02,'silver'),(.938,.098,.022,'steel')]:
                    rings=[[(xw+r*math.sin(j*math.pi/10),s*offset+v,.303+r*math.cos(j*math.pi/10))
                            for j in range(20)] for v in (-depth/2,depth/2)]
                    loft(rings,mat)
                box(xw*.58,s*.879,.749,.166,.021,.027,'silver')
            # Side pillars follow the taper of the cabin.
            bp=pose.copy()
            pose=bp @ Matrix.Translation((-.31,s*.735,(top+.884)/2)) @ Matrix.Rotation(s*math.atan(.12/(top-.884)),4,'X')
            box(0,0,0,.104,.028,math.hypot(.12,top-.884),'rubber')
            pose=bp
            box(.77,s*.86,.931,.224,.207,.103,c)
            box(2.12,s*.534,.667,.039,.418,.115,'paper')
            box(-2.111,s*.555,.67,.047,.403,.126,'lampred')
            box(-.336,s*.81,.827,2.27,.024,.035,'steel')
        box(2.137,0,.52,.025,.902,.202,'rubber')
        for j in range(4):box(2.155,0,.455+j*.046,.018,.854,.014,'steel')
        for end in (-2.13,2.17):box(end,0,.487,.022,.353,.145,'cream')
    for j,(row,bay) in enumerate([(0,-13),(1,-12),(0,-10),(0,-9),(1,-9),(1,-8),
                                  (0,-7),(1,-6),(0,-6),(0,-5)]):
        car(-14.48 if not row else -2.82,3.05*(bay+.5),1,
            ('slate','paint','silver','blue','cream','silverblue','paint','silver','slate','blue')[j],
            (25 if not row else -25)+(180 if j%3 else 0),j%3==0)
    pose=base
    # The archived garage photographs show a warm cast under the concrete beams.
    for ob in collection.all_objects:
        if ob.type=='LIGHT' and ob.name.startswith('PGW_Lt_D'):
            ob.data.color=(1,.64,.34)
    # S01, S04. Sidewalk bays, planting strips and curb along Grant Street.
    box(-23.15,0,.003,4.56,120,.006,'steel')
    for j in range(40):
        y=-58.5+j*3
        box(-22.36,y,.054,2.79,2.978,.102,'cream')
        drive=j in (16,17,18,36,37,38)
        box(-25.31,y,.056 if drive else .078,.203,2.986,.103 if drive else .145,'silver')
        end=-20.72 if j in (19,20,21) else -17.88
        box((-20.965+end)/2,y,.053,end+20.965,2.986,.103,'silver' if drive else 'cream')
        box(-24.48,y,.055 if drive else .065,1.401,2.978,.098 if drive else .118,'cream' if drive or j in (0,1,19,20,36,37,38,39) else 'hedge')
    for j,y in enumerate((-49,-34,-19,17,32,44)):
        x=-24.51
        box(x,y,1.2,.186,.189,2.29,'walnut')
        for m in range(7):
            a=m*2.4+j
            mat=('leaf','hedge','lime')[m%3]
            v=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1,
              matrix=pose @ Matrix.Translation((x+.45*math.cos(a),y+.5*math.sin(a),2.56+.32*m))
                     @ Matrix.Diagonal((.853,.927,1.19,1)))['verts']
            for vert in v:
                for f in vert.link_faces:f.material_index=finish_slot(mat)
else:
    raise ValueError(rank)
bm.to_mesh(mesh)
bm.free()
mesh.update()
assert not mesh.validate()
if mesh.vertices:
    collection.objects.link(bpy.data.objects.new(name, mesh))
else:
    bpy.data.meshes.remove(mesh)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(output).resolve()), compress=True)
