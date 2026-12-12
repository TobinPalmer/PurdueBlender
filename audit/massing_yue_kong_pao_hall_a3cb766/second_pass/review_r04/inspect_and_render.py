"""Fresh-open structural inspection and reproducible review views for Pao Hall."""
from collections import Counter
import ast
import hashlib
import json
import math
import bmesh
from pathlib import Path
import sys

import bpy
from mathutils import Vector

outdir = Path(sys.argv[sys.argv.index("--") + 1])
views = sys.argv[sys.argv.index("--") + 2:]
outdir.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
asset = bpy.data.collections["Asset_massing_yue_kong_pao_hall_a3cb766"]
root = bpy.data.objects["AssetRoot"]
meshes = [o for o in asset.all_objects if o.type == "MESH"]
asset_bounds = [o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
sha = hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
report = {
    "sha256": sha,
    "scene_name": scene.name,
    "collection_name": asset.name,
    "collection_reachable": asset in scene.collection.children_recursive,
    "blender_version": bpy.app.version_string,
    "objects": len(asset.all_objects),
    "types": dict(Counter(o.type for o in asset.all_objects)),
    "bounds_min": [round(min(p[i] for p in asset_bounds), 4) for i in range(3)],
    "bounds_max": [round(max(p[i] for p in asset_bounds), 4) for i in range(3)],
    "root_identity": all(abs(root.matrix_world[i][j] - float(i == j)) < 1e-6 for i in range(4) for j in range(4)),
    "orphaned_members": [o.name for o in asset.all_objects if o != root and o.parent != root],
    "unmaterialled_meshes": [o.name for o in meshes if not o.data.materials or not all(o.data.materials)],
    "external_libraries": [lib.filepath for lib in bpy.data.libraries],
    "external_images": [i.filepath for i in bpy.data.images if i.filepath and i.source == "FILE" and not i.packed_file],
    "hidden_members": [o.name for o in asset.all_objects if o.hide_render or o.hide_viewport],
}
structural={}
for name in ("SouthWing","MainBand","NWBlock","NEBlock","Dock"):
    ob=bpy.data.objects[f"YKPAO_{name}_Walls"]
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    structural[name]={"faces":len(bm.faces),"nonmanifold_edges":sum(not e.is_manifold for e in bm.edges)}
    bm.free()
report["masonry_shells"]=structural
# Reconstruct the surveyed grid outlines from the frozen builder constants without
# executing a second build. Check the entire interior mesh, including small fixtures.
variant=Path(bpy.data.filepath).parent
revision = "r04" if variant.name == "r04" else "r03"
builder = next(variant.glob(f"*_second_pass_{revision}.py"))
tree = ast.parse(builder.read_text(encoding="utf-8"))
names = {"CEN","RAD","BREAKS","ARC","SOUTH","MAIN","NW","NE","DOCK","TOWER_W","TOWER_E"}
constants = []
for node in tree.body:
    if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in names for t in node.targets):
        constants.append(node)
    elif isinstance(node,ast.FunctionDef) and node.name=="v_arc":
        constants.append(node)
scope={"math":math}
exec(compile(ast.Module(body=constants,type_ignores=[]),builder.name,"exec"),scope)
envelope=[scope[key] for key in ("SOUTH","MAIN","NW","NE","DOCK","TOWER_W","TOWER_E")]

def polygon_contains(point,polygon):
    x,y=point
    inside=False
    for a,b in zip(polygon,polygon[1:]+polygon[:1]):
        if (a[1]>y)!=(b[1]>y):
            cross=a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1])
            if x<cross:
                inside=not inside
    return inside

position = Vector((14,-570,0))
rotation = math.radians(-1.968)
cs,sn=math.cos(rotation),math.sin(rotation)

def distance_to_outline(u,v):
    nearest=1e9
    for polygon in envelope:
        for a,b in zip(polygon,polygon[1:]+polygon[:1]):
            dx,dy=b[0]-a[0],b[1]-a[1]
            q=min(1,max(0,((u-a[0])*dx+(v-a[1])*dy)/(dx*dx+dy*dy)))
            nearest=min(nearest,math.hypot(u-a[0]-q*dx,v-a[1]-q*dy))
    return nearest

outline_errors={}
for obj in bpy.data.collections["Interior_Pao_Hall"].all_objects:
    if obj.type!="MESH":
        continue
    outside=[]
    for vert in obj.data.vertices:
        d=(obj.matrix_world@vert.co)-position
        u,v=cs*d.x+sn*d.y,-sn*d.x+cs*d.y
        if not any(polygon_contains((u,v),p) for p in envelope):
            err=distance_to_outline(u,v)
            if err>.075:
                outside.append((err,u,v,d.z))
    if outside:
        outline_errors[obj.name]={"vertices":len(outside),"worst_distance_and_local_point":[round(x,3) for x in max(outside)]}
report["interior_xy_outliers_outside_envelope_75mm"]=outline_errors
def grid(u,v,z):
    return Vector((14+cs*u-sn*v,-570+sn*u+cs*v,z))
for key,u in (("Mallett",58.7),("scene_shop",86.8)):
    lengths={}
    for z in (2.10,7.45):
        start=grid(u,49.5,z)
        direction=Vector((-sn,cs,0))
        for name in ("MainBand","NEBlock"):
            shell=bpy.data.objects[f"YKPAO_{name}_Walls"]
            hit,pos,_,_=shell.ray_cast(start,direction,distance=3.0)
            lengths[f"{name} at {z:.2f}m"]=round((pos-start).length,5) if hit else None
    report.setdefault("shared_wing_room_seam_hits",{})[key]=lengths
def count_seat_pans(prefix):
    obj = next(obj for obj in meshes if obj.name.startswith(prefix) and obj.name.endswith(" | seat"))
    adjacency = [[] for _ in obj.data.vertices]
    for edge in obj.data.edges:
        first, second = edge.vertices
        adjacency[first].append(second)
        adjacency[second].append(first)
    seen = set()
    components = Counter()
    for start in range(len(adjacency)):
        if start in seen:
            continue
        reached = [start]
        seen.add(start)
        for point in reached:
            for other in adjacency[point]:
                if other not in seen:
                    seen.add(other)
                    reached.append(other)
        zs = [(obj.matrix_world @ obj.data.vertices[index].co).z for index in reached]
        components[round(max(zs)-min(zs),3)] += 1
    return {"pans": components[.082], "backs": components[.486]}
report["theatre_seats_verified"] = {
    "Hansen": count_seat_pans("Hansen theatre -"),
    "Mallett": count_seat_pans("Mallett blue drum"),
}
assert report["theatre_seats_verified"] == {"Hansen": {"pans": 287, "backs": 287},
                                           "Mallett": {"pans": 120, "backs": 120}}
assert report["root_identity"]
assert report["bounds_min"][2] >= -0.001
for key in ("orphaned_members", "unmaterialled_meshes", "external_libraries", "external_images", "hidden_members"):
    assert not report[key], {key: report[key]}
(outdir / "fresh_open.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
if not views:
    raise SystemExit

for o in scene.objects:
    if o.name not in asset.all_objects:
        o.hide_render = True
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 7
scene.render.resolution_x = 780
scene.render.resolution_y = 520
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 94
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = .20
scene.render.film_transparent = False

world = bpy.data.worlds.new("Pao QA daylight")
world.use_nodes = True
world.node_tree.nodes.get("Background").inputs[0].default_value = (.57, .66, .82, 1)
world.node_tree.nodes.get("Background").inputs[1].default_value = .47
scene.world = world
sun_data = bpy.data.lights.new("QA sunlight", "SUN")
sun_data.energy = 2.35
sun_data.angle = .10
sun = bpy.data.objects.new("QA sunlight", sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler = (.57, -.41, -.78)
cam = bpy.data.objects.new("QA camera", bpy.data.cameras.new("QA camera"))
scene.collection.objects.link(cam)
cam.data.clip_start = .02
scene.camera = cam
bpy.ops.mesh.primitive_plane_add(size=800, location=(60, -540, -.013))
ground = bpy.context.object
ground.name = "QA temporary neutral grade"
ground_mat = bpy.data.materials.new("QA grey grade")
ground_mat.diffuse_color = (.236, .272, .26, 1)
ground.data.materials.append(ground_mat)
theta=math.radians(-1.968)
x_basis=Vector((math.cos(theta),math.sin(theta),0))
y_basis=Vector((-math.sin(theta),math.cos(theta),0))
origin=Vector((14,-570,0))
def campus(p):
    return origin+x_basis*p[0]+y_basis*p[1]+Vector((0,0,p[2]))
outer=[o for o in asset.objects if o!=root]
levels={n:bpy.data.collections[f"Pao F{n}"] for n in (1,2,3)}
theatre_objects=list(bpy.data.collections["Pao theatres"].all_objects)
camera_views={
    "south": ((74,-102,39),(45,27,8),119,None),
    "southwest": ((-39,-61,30),(42,29,7),111,None),
    "plaza_eye": ((23,-18,2.1),(57,6.3,4.3),23,None),
    "northeast": ((117,105,37),(44,34,7),109,None),
    "roof": ((45,39,139),(45,38,0),117,None),
    "south_concourse": ((48.8,7.13,1.67),(44.37,11.5,2.6),17,None),
    "concourse_glazing": ((46,12.7,4.32),(44.7,5.9,4.6),18,None),
    "rueff_west": ((36.0,11.35,1.78),(39.65,17.71,2.0),25,None),
    "mennen": ((63.0,7.2,1.67),(74.2,10.05,1.95),25,None),
    "hansen_from_stage": ((74.15,24.19,1.89),(74.2,15.4,2.99),18,None),
    "hansen_stage": ((74.2,12.8,4.38),(74.2,28.3,4.08),19,None),
    "mallett_drum": ((58.58,35.41,1.72),(58.58,40.55,1.86),24,None),
    "mallett": ((52.72,57.38,5.54),(60.4,49.92,1.38),20,None),
    "dance": ((34.0,49.32,1.76),(37.1,42.23,2.40),22,None),
    "floor_1": ((45,32.1,90),(45,32,0),106,1),
    "floor_2": ((45,32.1,90),(45,32,0),106,2),
    "floor_3": ((45,35.1,90),(45,35,0),106,3),
}
indoors={k for k in camera_views if k not in {"south","southwest","northeast","roof","plaza_eye"} and not k.startswith("floor_")}
for name in views:
    pos,target,lens,cut=camera_views[name]
    cam.location=campus(pos)
    cam.rotation_euler=(campus(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.type="PERSP" if name in indoors or name=="plaza_eye" else "ORTHO"
    cam.data.lens=lens
    cam.data.ortho_scale=lens
    for o in outer:
        o.hide_render=bool(cut)
    for n, col in levels.items():
        for o in list(col.all_objects):
            o.hide_render=bool(cut and (n!=cut or "ceiling" in o.name.lower()))
    for o in theatre_objects:
        o.hide_render=bool(cut and cut!=1)
    ground.hide_render=bool(cut) or name in indoors
    sun.hide_render=name in {"hansen_from_stage","hansen_stage","mallett","mallett_drum"}
    scene.render.filepath=str(outdir / (name+".jpg"))
    bpy.ops.render.render(write_still=True)
