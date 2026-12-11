"""Add the missing road in a Faith West candidate, inheriting the verified parcel mesh."""
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Matrix

WORK=Path(__file__).parent
ROOT=WORK.parents[1]
data=json.loads((WORK/"faith-connector-r2-proposal.json").read_text())
with Path(bpy.data.filepath).open("rb") as source:
    assert hashlib.file_digest(source,"sha256").hexdigest()==data["source_candidate_sha256"]
scene=bpy.context.scene
site=scene.collection.children["Site_04_Off_Campus_Ground"]
parcel=site.objects["SiteGround_196_Faith_West_Parcel"]
base=json.loads((WORK/"faith-site-r2-verified.json").read_text())["buildings"]["196"]
target=bpy.data.collections[base["collection"]]
assert target.library and not target.is_missing
assert scene.objects["SiteModule_roads_stadium_northwestern"].matrix_world.is_identity
parents=[c for c in [scene.collection,*scene.collection.children_recursive] if target.name in c.children]
assert len(parents)==1 and parents[0].library is None
assert not any(obj.instance_collection==target for obj in scene.objects)
delta=data["local_vertical_delta_m"]
placement=bpy.data.objects.new("Placement_Faith_West_Connector_Candidate",None)
placement.instance_type="COLLECTION"
placement.instance_collection=target
placement.matrix_world=Matrix.Translation((0,0,delta)) @ Matrix.Translation(target.instance_offset)
placement["relative_datum_elevation_m"]=data["tie_elev_m"]
placement["status"]="Local road-seam and patio elevation tie for independent review"
parents[0].objects.link(placement)
parents[0].children.unlink(target)
parcel.location.z+=delta
parcel["relative_datum_elevation_m"]=data["tie_elev_m"]

road=data["road_geometry"]
mesh=bpy.data.meshes.new("Road_Asphalt_Northwestern_Faith_West_Extension")
mesh.from_pydata(road["vertices"],[],road["faces"])
mesh.materials.append(bpy.data.materials["Mat_Asphalt_Road_Weathered"])
mesh.update()
obj=bpy.data.objects.new(mesh.name,mesh)
obj["source"]="Tippecanoe County true ortho, OSM connected routes, USGS 2018 class 2 and approved road module seam"
obj["status"]="Candidate for independent road and entrance review"
site.objects.link(obj)
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
out=ROOT/"purdue_campus_master_bottom10_faith_connector_r2_stage.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
