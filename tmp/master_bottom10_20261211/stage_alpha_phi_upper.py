"""Stage a narrower Alpha Phi height correction while retaining the approved source."""
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Matrix

WORK=Path(__file__).parent
ROOT=WORK.parents[1]
BASELINE=ROOT/"purdue_campus_master.blend"
BASE_SHA="aee8445996f09f945210c3148e39f4960f0d59aee6d6b15a06d18dd95987ca5e"
LOWER_LIMIT=5.5
UPPER_LIMIT=13.28
UPPER_DROP=1.8

def digest(file):
    with file.open("rb") as source:
        return hashlib.file_digest(source,"sha256").hexdigest()

assert Path(bpy.data.filepath).samefile(BASELINE) and digest(BASELINE)==BASE_SHA
baseline=json.loads((WORK.parent/"master_10of10_20261211/graded-verified.json").read_text())
record=baseline["buildings"]["200"]
scene=bpy.context.scene
original=bpy.data.collections[record["collection"]]
source=Path(bpy.path.abspath(original.library.filepath)).resolve()
assert digest(source)==record["sha256"]
parents=[p for p in [scene.collection,*scene.collection.children_recursive] if original.name in p.children]
assert len(parents)==1 and parents[0].library is None
original_objects=list(original.all_objects)
assert sum(obj.type=="MESH" for obj in original_objects)==16
depsgraph=bpy.context.evaluated_depsgraph_get()
candidate=bpy.data.collections.new("MasterOverride_Alpha_Phi_Upper_Height")
candidate["approved_source_file"]=bpy.path.relpath(str(source))
candidate["approved_source_sha256"]=record["sha256"]
candidate["original_collection"]=original.name
candidate["locus"]="Z-only on linked source coordinates. Preserve all geometry through 5.5 m, including site, patio, canopy, stair approaches, and the lowest 5.5 m of walls and interior. Taper upper structural heights to a 1.8 m roof translation. No independent upper-window heights are asserted."
counts={}
for obj in original_objects:
    if obj.type!="MESH":
        candidate.objects.link(obj)
        continue
    if max((obj.matrix_world @ corner.co).z for corner in obj.data.vertices)<=LOWER_LIMIT+1e-5:
        candidate.objects.link(obj)
        counts[obj.name]=0
        continue
    evaluated=obj.evaluated_get(depsgraph)
    mesh=bpy.data.meshes.new_from_object(evaluated,preserve_all_data_layers=True,depsgraph=depsgraph)
    clone=bpy.data.objects.new(obj.name,mesh)
    clone.hide_render=obj.hide_render
    clone.color=obj.color
    clone.name=f"Alpha_Phi_Upper__{obj.name}"
    clone["source_component"]=obj.name
    world=obj.matrix_world.copy()
    inv=world.inverted()
    count=0
    for vertex in clone.data.vertices:
        xyz=world @ vertex.co
        weight=min(1.0,max(0.0,(xyz.z-LOWER_LIMIT)/(UPPER_LIMIT-LOWER_LIMIT)))
        if weight>0:
            xyz.z-=UPPER_DROP*weight
            vertex.co=inv @ xyz
            count+=1
    clone.matrix_world=world
    candidate.objects.link(clone)
    counts[obj.name]=count
parent=parents[0]
parent.children.link(candidate)
parent.children.unlink(original)
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
out=ROOT/"purdue_campus_master_bottom10_alpha_phi_upper_stage.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
(WORK/"alpha-phi-upper-stage-plan.json").write_text(json.dumps({
    "baseline_sha256":BASE_SHA,"candidate_sha256":digest(out),
    "approved_asset_sha256":record["sha256"],"lower_limit_m":LOWER_LIMIT,
    "roof_drop_m":UPPER_DROP,"roof_drop_reaches_full_m":UPPER_LIMIT,
    "changed_vertices_by_component":counts,
},indent=2)+"\n")
