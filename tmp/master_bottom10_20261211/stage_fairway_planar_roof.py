"""Replace the trial roof with explicit planar faces and hard roof breaks."""
import hashlib
import json
from pathlib import Path

import bpy

W=Path(__file__).parent
plan=json.loads((W/"fairway-planar-roof-proposal.json").read_text())
with open(bpy.data.filepath,"rb") as f:
    assert hashlib.file_digest(f,"sha256").hexdigest()==plan["input_sha256"]
roof=bpy.context.scene.objects["Fairway_Addition_Trial_Hipped_Roof"]
assert roof.library is None and roof.matrix_world.is_identity
material=roof.data.materials[0]
mesh=bpy.data.meshes.new("Fairway Addition Planar Hipped Roof")
mesh.from_pydata(plan["vertices"],[],plan["faces"])
mesh.materials.append(material)
mesh.update()
assert not mesh.validate(verbose=True)
roof.data=mesh
roof["reference_limit"]=plan["source_limits"]
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
out=W.parents[1]/"purdue_campus_master_bottom10_fairway_planar_roof_stage.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
