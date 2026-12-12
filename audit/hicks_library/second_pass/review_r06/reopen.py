"""Independently reopen Hicks and sample active topology at documented datums."""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

asset=Path(bpy.data.filepath)
out=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index("--")+1:]
digest=hashlib.sha256(asset.read_bytes()).hexdigest()
assert digest==args[0], digest
scene=bpy.context.scene
coll=bpy.data.collections["Asset_hicks_library"]
root=coll.all_objects["AssetRoot_hicks_library"]
assert scene.name=="Building_hicks_library"
assert root.matrix_world==Matrix.Identity(4)
links=[library.filepath for library in bpy.data.libraries]
outside_images=[image.filepath for image in bpy.data.images if image.source=="FILE" and not image.packed_file]
active=[obj for obj in coll.all_objects if obj.type=="MESH" and obj.visible_get() and not obj.hide_render]
no_mats=[obj.name for obj in active if not obj.data.materials]
assert not links and not outside_images and not no_mats,(links,outside_images,no_mats)
deps=bpy.context.evaluated_depsgraph_get()
points=[obj.matrix_world@vertex.co for obj in active for vertex in obj.data.vertices]
ranges=[[round(min(p[i] for p in points),3),round(max(p[i] for p in points),3)] for i in range(3)]
active_names={o.name for o in active}
theta=math.radians(.38)

def ray(x,y,z,direction=(0,0,-1),distance=25):
    origin=Vector((.025+(x-.025)*math.cos(theta)-(y+.60)*math.sin(theta),
                   -.60+(x-.025)*math.sin(theta)+(y+.60)*math.cos(theta),z))
    direction=Vector(direction)
    for _ in range(100):
        hit,p,_,face,obj,transform=scene.ray_cast(deps,origin,direction,distance=distance)
        if not hit:
            return {"x":x,"y":y,"z":None,"object":None}
        if obj.name in active_names:
            material=None
            if face>=0 and face<len(obj.data.polygons):
                index=obj.data.polygons[face].material_index
                if index<len(obj.data.materials) and obj.data.materials[index]:
                    material=obj.data.materials[index].name
            return {"x":x,"y":y,"z":round(p.z,4),"object":obj.name,"material":material}
        distance-=(p-origin).length+.002
        if distance<=0:
            return {"x":x,"y":y,"z":None,"object":None}
        origin=p+direction*.002
    raise RuntimeError("too many inactive surfaces")

floor_points={
    "pavilion_bridge":[(x,y,.35) for x in (-1.65,0.,1.62) for y in (.72,2.8,5.14)],
    "pavilion_south_path":[(x,y,.33) for x,y in ((-12.1,-1.25),(-9.3,-1.25),(-6.3,-1.25),(-3.0,-1.25),(0.0,-6.3),(0.0,-4.2),(0.,-1.25),(4.0,-1.25),(9.3,-1.25),(12.1,-1.25))],
    "stair_wells":[(x,y,-.16) for x in (-7.2,-5.8,-4.3,-2.7,2.7,4.3,5.8,7.2) for y in (1.90,4.45)],
    "public_ground":[(x,y,-4.99) for x,y in ((-56.5,-6.2),(-38,-8),(-18,-12),(-8,-12),(0,-14),(16,-12),(36,-6),(-4,2),(29,8))],
    "lower_vestibule_shoulder":[(x,y,-5.05) for x in (-3.16,-2.85,-2.55,2.55,2.85,3.16) for y in (-1.38,-.75,.05,.65)],
    "basement":[(x,y,-9.11) for x,y in ((-52,-9),(-28,-11),(-10,-8),(8,-15),(24,-12),(38,-10),(42,5))],
}
samples={key:[ray(*p) for p in coords] for key,coords in floor_points.items()}
facade={}
for name,x,y,d,u in (("east",16,0,(-1,0,0),1),("west",-16,0,(1,0,0),1),
                      ("north",0,10,(0,-1,0),0),("south",0,-11,(0,1,0),0)):
    rays=[]
    for offset in (-3.1,-2.1,-1.1,0,.45,1.05,2.05,3.05):
        xx,yy=(x,y+offset) if u else (x+offset,y)
        for z in (1.36,2.55,2.61):
            hit=ray(xx,yy,z,d,8)
            hit["height"]=z
            rays.append(hit)
    facade[name]=rays

flight_detail={}
landings={}
for side,inner,turn in (("west",-2.10,-6.79),("east",2.05,6.72)):
    for tier, x0, x1, yy, low, high in (
        ("lower",inner,turn,(2.18,2.99),-5.304,-2.637),
        ("upper",turn,inner,(4.08,4.99),-2.637,.03),
    ):
        points=[]
        for step in range(14):
            x=x0+(x1-x0)*(step+.48)/14
            expect=low+(high-low)*(step+1)/15
            for y in yy:
                found=ray(x,y,expect+.113,distance=.19)
                clear=ray(x,y,expect+.10,(0,0,1),distance=1.95)
                assert found["object"]=="HIKS_R04_Four_Switchback_Flights" and abs(found["z"]-expect)<.009, found
                assert clear["object"] is None,clear
                points.append(found)
        flight_detail[side+"_"+tier]=points
    for y in (2.05,3.52,4.98):
        x=turn+math.copysign(.86,turn)
        found=ray(x,y,-2.45,distance=.27)
        assert found["object"]=="HIKS_R04_Four_Switchback_Flights" and abs(found["z"]+2.637)<.006,found
        landings[f"{side}_{y}"]=found
def local_name_coordinates(name):
    obj = coll.all_objects[name]
    offset = Vector((.025, -.60, 0))
    inverse_rotation = Matrix.Rotation(-theta, 3, "Z")
    return [inverse_rotation @ (obj.matrix_world @ vertex.co - offset) + offset
            for vertex in obj.data.vertices]


storefront_frame = local_name_coordinates("HIKS_SP_Storefront_Frames")
east_fixed_frame = [v for v in storefront_frame
                    if 12.28 < v.x < 12.50 and .03 < v.y < 4.72]
east_sill_edge_z = sorted({round(v.z, 3) for v in east_fixed_frame if v.z < .80})
assert east_sill_edge_z[0] == .66, east_sill_edge_z
east_mullion_y = sorted({round(v.y, 4) for v in east_fixed_frame})
column_vertices = local_name_coordinates("HIKS_Subterranean_Concrete_Columns")
stair_column_intrusions = [list(v) for v in column_vertices
                           if -8.42 < v.x < 8.35 and 1.55 < v.y < 5.50 and v.z > -5.304]
assert not stair_column_intrusions, stair_column_intrusions
shoulders = samples["lower_vestibule_shoulder"]
assert all(hit["z"] == -5.304 for hit in shoulders), shoulders
roof = coll.all_objects["HIKS_SP_Roof_Membrane"]
roof_vertices = sorted(tuple(round(c, 6) for c in roof.matrix_world @ vertex.co)
                       for vertex in roof.data.vertices)
roof_digest = hashlib.sha256(repr(roof_vertices).encode()).hexdigest()
above_grade = {}
for obj in active:
    evaluated = obj.evaluated_get(deps)
    mesh = evaluated.to_mesh()
    try:
        coords = [tuple(round(v, 6) for v in evaluated.matrix_world @ vertex.co)
                  for vertex in mesh.vertices]
        if not coords or max(v[2] for v in coords) < -.014:
            continue
        faces = [(tuple(face.vertices), face.material_index) for face in mesh.polygons]
        materials = [slot.material.name if slot.material else None for slot in evaluated.material_slots]
        fingerprint = repr((coords, faces, materials)).encode()
        above_grade[obj.name] = hashlib.sha256(fingerprint).hexdigest()
    finally:
        evaluated.to_mesh_clear()
summary={
    "above_grade_fingerprints":above_grade,
    "asset_sha256":digest,"blender":bpy.app.version_string,"scene":scene.name,"collection":coll.name,
    "root_is_identity":True,"active_mesh_count":len(active),"all_objects_in_asset":len(coll.all_objects),
    "active_vertex_bounds_m":ranges,"roof_world_vertex_digest":roof_digest,
    "roof_world_vertex_count":len(roof_vertices),"east_fixed_frame_low_edges_m":east_sill_edge_z,
    "east_fixed_frame_y_edges_m":east_mullion_y,"stair_column_intrusions":stair_column_intrusions,"links":links,"external_images":outside_images,"materialless":no_mats,
    "floor_probes":samples,"storefront_probes":facade,
    "independent_stair_tread_and_headroom_probes":flight_detail,"intermediate_turn_probes":landings,
    "all_asset_collections":[collection.name for collection in coll.children],
    "stair_geometry":[obj.name for obj in active if "stair" in obj.name.lower() or "landing" in obj.name.lower()],
}
(out/args[1]).write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
