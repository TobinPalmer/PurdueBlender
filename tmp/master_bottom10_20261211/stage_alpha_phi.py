"""Test the lidar-supported Alpha Phi height correction in a master copy."""
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Matrix

WORK=Path(__file__).parent
ROOT=WORK.parents[1]
BASELINE=ROOT/"purdue_campus_master.blend"
PLAN=WORK/"alpha-phi-stage-plan.json"
BASE_SHA="aee8445996f09f945210c3148e39f4960f0d59aee6d6b15a06d18dd95987ca5e"
assert Path(bpy.data.filepath).samefile(BASELINE)
assert hashlib.file_digest(BASELINE.open("rb"),"sha256").hexdigest()==BASE_SHA
baseline=json.loads((WORK.parent/"master_10of10_20261211/graded-verified.json").read_text())
record=baseline["buildings"]["200"]
scene=bpy.context.scene
collection=bpy.data.collections[record["collection"]]
assert collection.library and not collection.is_missing
assert collection in scene.collection.children_recursive[:]
source=Path(bpy.path.abspath(collection.library.filepath)).resolve()
assert source.name=="house_301841331_735e92f.blend"
assert hashlib.file_digest(source.open("rb"),"sha256").hexdigest()==record["sha256"]
parents=[owner for owner in [scene.collection,*scene.collection.children_recursive] if collection.name in owner.children]
assert len(parents)==1 and parents[0].library is None
parent=parents[0]
assert not any(obj.instance_collection==collection for obj in scene.objects)
old_roof_m=13.6
trial_roof_m=11.8
scale=trial_roof_m/old_roof_m
transform=Matrix.Diagonal((1,1,scale,1))
offset=Matrix.Translation(collection.instance_offset)
marker=bpy.data.objects.new("Placement_Alpha_Phi_Height_Candidate",None)
marker.instance_type="COLLECTION"
marker.instance_collection=collection
marker.matrix_world=transform @ offset
marker["source"]="2018 USGS 3DEP plane residual, independently reproduced across three flight IDs"
marker["status"]="Provisional height-only placement correction for independent review"
marker["baseline_roof_z_m"]=old_roof_m
marker["trial_roof_z_m"]=trial_roof_m
parent.objects.link(marker)
parent.children.unlink(collection)
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
out=ROOT/"purdue_campus_master_bottom10_alpha_phi_stage.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
PLAN.write_text(json.dumps({
    "source_master_sha256":BASE_SHA,
    "asset_sha256":record["sha256"],
    "baseline_dominant_roof_m":old_roof_m,
    "candidate_dominant_roof_m":trial_roof_m,
    "scale_z":scale,
    "applied_matrix":[list(row) for row in transform],
    "method":"Master-level linked collection instance. XY, yaw, base Z and approved source file are unchanged. Vertical scale is provisional and applies to all parts of the model, including interiors.",
    "evidence":"lidar_regrade_c/measurements.json and July 2025 USDA NAIP roof comparison.",
},indent=2))
