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
else:
    raise ValueError(rank)
bm.to_mesh(mesh)
bm.free()
mesh.update()
assert not mesh.validate()
collection.objects.link(bpy.data.objects.new(name, mesh))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(output).resolve()), compress=True)
