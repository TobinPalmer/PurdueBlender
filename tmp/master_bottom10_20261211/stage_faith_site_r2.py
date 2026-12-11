"""Add a parcel-bounded ground candidate for Faith West to a master copy."""
import hashlib
import json
from pathlib import Path

import bpy

WORK=Path(__file__).parent
ROOT=WORK.parents[1]
data=json.loads((WORK/"faith-site-r2-proposal.json").read_text())
with Path(bpy.data.filepath).open("rb") as source:
    assert hashlib.file_digest(source,"sha256").hexdigest()==data["master_sha256"]
scene=bpy.context.scene
group=bpy.data.collections.new("Site_04_Off_Campus_Ground")
scene.collection.children.link(group)
mesh=bpy.data.meshes.new("SiteGround_196_Faith_West_Parcel")
mesh.from_pydata(data["vertices"],[],data["faces"])
grass=scene.objects["SiteModule_terrain_campus_wabash"].instance_collection.objects["Campus_Terrain_Subgrade_Graded"].data.materials[0]
asphalt=bpy.data.materials["Mat_Asphalt_Road_Weathered"]
walk=bpy.data.materials["Mat_Concrete_Sidewalk_Sawcut_5ft"]
for material in (grass,asphalt,walk):
    mesh.materials.append(material)
mesh.polygons.foreach_set("material_index",data["materials"])
mesh.update()
obj=bpy.data.objects.new(mesh.name,mesh)
obj["linked_building_rank"]=196
obj["source_parcel_id"]=data["parcel_id"]
obj["relative_datum_elevation_m"]=data["z_datum_local_elevation_m"]
obj["grading_source"]="2018 USGS ground-class points, West patio tie, 2023 Indiana Ortho paved edge trace."
group.objects.link(obj)
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
out=ROOT/"purdue_campus_master_bottom10_faith_site_r2_stage.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
