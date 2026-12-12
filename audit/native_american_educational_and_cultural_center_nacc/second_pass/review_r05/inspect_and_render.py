"""Inspect the exact saved NACC asset and render temporary review views."""
import hashlib
import json
import math
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector

folder=Path(__file__).resolve().parent
source=Path(bpy.data.filepath)
scene=bpy.context.scene
asset=bpy.data.collections["Asset_native_american_educational_and_cultural_center_nacc"]
deps=bpy.context.evaluated_depsgraph_get()
objects=[o.evaluated_get(deps) for o in asset.all_objects if o.type=="MESH"]
bounds=[o.matrix_world@Vector(p) for o in objects if o.data.polygons for p in o.bound_box]

ring=[(-4.56909,-2.22498),(-8.31169,-2.21793),(-8.30361,2.07831),(-4.56101,2.07126),
      (-4.55621,4.61841),(-3.49617,4.61642),(-3.49360,5.98200),(-.99729,5.97729),
      (-.99986,4.61172),(5.01396,4.60039),(5.00969,2.33145),(7.90302,2.32600),
      (7.89369,-2.62842),(5.00037,-2.62297),(4.99638,-4.73947),(.49401,-4.73098),
      (.49239,-5.59363),(-1.60551,-5.58968),(-1.60389,-4.72703),(-4.57378,-4.72144)]
foundation=bpy.data.objects["NACC exact FID927 foundation perimeter"]
at_bottom=[p.co for p in foundation.data.vertices if abs(p.co.z-.013)<.001]
ring_distance=max(min(math.hypot(x-v.x,y-v.y) for v in at_bottom) for x,y in ring)

def ray(name,p,q):
    ob=bpy.data.objects[name].evaluated_get(deps)
    inv=ob.matrix_world.inverted()
    origin=inv@Vector(p)
    delta=inv@Vector(q)-origin
    hit,point,_,_=ob.ray_cast(origin,delta.normalized(),distance=delta.length)
    return {"hit":bool(hit),"local_hit":list(ob.matrix_world@point) if hit else None}

r={
    "Fifth Street arched portal clearance":ray("NACC Fifth Street gabled entry wall",(-2.245,6.28,3.065),(-2.245,5.72,3.065)),
    "Fifth Street wall above arch present":ray("NACC Fifth Street gabled entry wall",(-2.245,6.26,3.177),(-2.245,5.77,3.177)),
    "Fifth Street to living room rough opening":ray("NACC Fifth Street main north wall",(-2.245,4.99,1.71),(-2.245,4.24,1.71)),
    "Photographic north sash bank openings":[ray("NACC Fifth Street main north wall",(x,4.99,1.83),(x,4.24,1.83)) for x in (.06,1.02,1.97,2.93)],
    "Photographic north upper sash openings":[ray("NACC Fifth Street main north wall",(x,4.99,5.12),(x,4.24,5.12)) for x in (-2.28,.32,2.91)],
    "Parking door external aperture":ray("Parking accessible north-bound door wall",(-.58,-5.88,1.70),(-.58,-5.29,1.70)),
    "Parking door inner aperture":ray("NACC parking side south wall",(-.58,-5.02,1.70),(-.58,-4.39,1.70)),
    "West alley kitchen aperture":ray("NACC West alley wall",(-4.86,-3.68,1.69),(-4.28,-3.68,1.69)),
    "Upper east projected conference opening":ray("NACC East University wall",(4.65,.17,4.97),(5.40,.17,4.97)),
    "Feed the east projection floor present":ray("NACC second occupied floor",(6.43,.04,4.03),(6.43,.04,3.28)),
    "Basement stair rough opening clearance":ray("NACC first occupied floor",(-3.64,-2.12,.85),(-3.64,-2.12,.43)),
    "Upper stair rough opening clearance":ray("NACC second occupied floor",(-.94,-1.31,3.70),(-.94,-1.31,3.23)),
    "Ramp low point present":ray("Parking access sloped ramp",(7.97,-6.17,.90),(7.97,-6.17,.011)),
    "Ramp high point present":ray("Parking access sloped ramp",(.56,-6.17,.95),(.56,-6.17,.42)),
    "Arched side passage lower clear":ray("Living-room arched side passage",(1.712,1.12,2.24),(1.712,.66,2.24)),
    "Arched side passage fill present":ray("Living-room arched side passage",(2.19,1.12,2.75),(2.19,.66,2.75)),
    "University Street tall conference sash east rough opening":ray("NACC East University wall",(5.16,3.39,5.04),(4.72,3.39,5.04)),
    "University Street white gable present":ray("University Street white siding gable end",(5.33,1.09,7.30),(4.84,1.09,7.30)),
    "Dark firebox backing present":ray("Black firebox rear shroud",(.18,1.51,1.29),(.18,.89,1.29)),
    "Open firebox mouth clearance":ray("Living-room fireplace masonry breast",(.18,1.52,1.29),(.18,.947,1.29)),
    "Visible monitor face over mantel present":ray("Living room black display over mantel",(.04,1.32,2.62),(.04,.97,2.62)),
    "West back porch threshold present":ray("Room 110 rear alley porch deck",(-4.95,-3.68,.92),(-4.95,-3.68,.45)),
}
main_shells = [
    "NACC exact FID927 foundation perimeter",
    "NACC Fifth Street main north wall",
    "NACC parking side south wall",
    "NACC West alley wall",
    "NACC East University wall",
    "NACC Fifth Street gabled entry wall",
    "University Street white siding gable end",
    "Broad long-ridge dark roof",
    "Living-room arched side passage",
]
shell_topology = {}
for name in main_shells:
    mesh = bpy.data.objects[name].evaluated_get(deps).data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    shell_topology[name] = {
        "faces": len(bm.faces),
        "nonmanifold_edges": sum(not edge.is_manifold for edge in bm.edges),
    }
    bm.free()
collection_reachable = asset in list(scene.collection.children_recursive)

info={
 "asset":source.name,"sha256":hashlib.sha256(source.read_bytes()).hexdigest(),"revision":asset.get("NACC revision"),
 "blender":bpy.app.version_string,"collection":asset.name,"geometry_count":len(objects),
 "collection_reachable":collection_reachable,"main_shell_topology":shell_topology,
 "local_origin":list(bpy.data.objects["AssetRoot"].matrix_world.translation),
 "bounds":[[min(v[i] for v in bounds) for i in range(3)],[max(v[i] for v in bounds) for i in range(3)]],
 "empty_geometry":[ob.name for ob in objects if not ob.data.polygons],
 "external_links":[lib.filepath for lib in bpy.data.libraries],
 "unpacked_images":[im.filepath for im in bpy.data.images if im.source=="FILE" and not im.packed_file],
 "footprint_baseline_ring_count":len(ring),"footprint_max_nearest_vertex_m":ring_distance,
 "interior_zones":{c.name:len(c.all_objects) for c in asset.children},
 "room_and_threshold_probes":r,
}
(folder/"reopen_report.json").write_text(json.dumps(info,indent=2)+"\n")
assert collection_reachable and ring_distance<.00002 and not info["empty_geometry"] and not info["external_links"] and not info["unpacked_images"]
for name,checks in r.items():
    checks=checks if isinstance(checks,list) else [checks]
    assert all(a["hit"]==(" present" in name) for a in checks),name
opts=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
if opts==["verify"]:
    raise SystemExit
mode=opts[0] if opts else "all"
scene.render.engine="CYCLES"
scene.cycles.samples=14
scene.cycles.use_denoising=True
scene.cycles.transparent_max_bounces=12
scene.cycles.transmission_bounces=9
scene.cycles.max_bounces=8
scene.render.image_settings.file_format="JPEG"
scene.render.image_settings.quality=93
scene.render.threads_mode="FIXED"
scene.render.threads=6
scene.view_settings.view_transform="AgX"
world=bpy.data.worlds.new("NACC review sky")
world.use_nodes=True
world.node_tree.nodes.get("Background").inputs[0].default_value=(.65,.75,.94,1)
world.node_tree.nodes.get("Background").inputs[1].default_value=.58
scene.world=world
for obj in list(scene.objects):
    if obj.name not in asset.all_objects and obj.type in {"MESH","LIGHT"}:
        obj.hide_render=True
bpy.ops.mesh.primitive_plane_add(size=410,location=(0,0,-.023))
ground=bpy.context.object
mat=bpy.data.materials.new("NACC review lawn")
mat.use_nodes=True
mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.146,.17,.105,1)
ground.data.materials.append(mat)
light=bpy.data.lights.new("NACC review sun","SUN")
light.energy=2.5
light.angle=.18
sun=bpy.data.objects.new(light.name,light)
scene.collection.objects.link(sun)
sun.rotation_euler=(math.radians(32),math.radians(-27),math.radians(154))
cam_data=bpy.data.cameras.new("NACC exact view")
cam=bpy.data.objects.new(cam_data.name,cam_data)
scene.collection.objects.link(cam)
scene.camera=cam
renders=folder/"renders"
renders.mkdir(exist_ok=True)
outside={
    "review_east_tour_match":((17.6,11.3,1.65),(4.18,1.15,3.28),31,None,850,680),
    "01_fifth_street_match":((.45,26.20,2.19),(-.15,4.9,4.03),46,None,950,730),
    "02_fifth_university_hero":((19.4,24.6,12.3),(.1,0.71,3.5),42,None,920,710),
    "03_north_entry_903":((-1.07,10.5,1.47),(-2.20,5.99,2.21),35,None,690,760),
    "04_west_alley_and_back_porch":((-18,5.0,7.4),(-3.66,-1.23,2.72),34,None,850,660),
    "05_south_parking_and_ramp":((9.29,-19.16,8.27),(0.1,-3.31,2.48),33,None,850,650),
    "06_roof_airphoto":((.3,0.8,43),(0.3,0.8,0),None,22,830,700),
}
inside={
    "review_fireplace_tour_match":((.44,4.01,2.36),(.46,.95,1.96),16,None,920,680),
    "07_welcome_living_room":((-1.33,2.32,2.36),(1.63,3.68,2.20),22,None,860,640),
    "07a_welcome_fireplace":((.61,3.71,2.20),(.61,.94,1.97),20,None,850,660),
    "08_map_room":((5.48,-1.75,2.27),(6.82,.60,2.20),20,None,850,650),
    "09_kitchen_rear":((-2.61,-1.63,2.18),(-.47,-4.10,2.03),21,None,820,640),
    "10_upper_library":((-3.99,2.15,5.09),(-2.48,3.53,5.05),19,None,820,645),
    "10a_east_conference":((2.17,1.91,5.04),(3.86,3.99,5.075),21,None,835,645),
    "11_upper_floor_cutaway":((11.6,10.40,15.92),(.27,.2,4.8),33,None,900,750),
}
for key,(pos,aim,lens,scale,px,py) in (outside|inside).items():
    if mode=="ext" and key not in outside or mode=="int" and key not in inside:
        continue
    if mode not in ("all","ext","int") and key not in opts:
        continue
    if key=="11_upper_floor_cutaway":
        for ob in list(asset.all_objects):
            if ob and ob.type=="MESH" and (
                any(tag in ob.name.lower() for tag in ("roof","fascia","gable","chimney","sash","ceiling","door wall"))
                or ob.name in ("NACC Fifth Street main north wall","NACC East University wall")
            ):
                ob.hide_render=True
    cam.location=pos
    cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam_data.type="PERSP" if lens else "ORTHO"
    if lens:
        cam_data.lens=lens
    else:
        cam_data.ortho_scale=scale
    scene.render.resolution_x=px
    scene.render.resolution_y=py
    scene.render.filepath=str(renders/(key+".jpg"))
    bpy.ops.render.render(write_still=True)
