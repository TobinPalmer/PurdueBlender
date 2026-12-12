"""Compare saved exterior geometry between the reviewed r02 and r03 files."""
import hashlib
import json
from pathlib import Path
import bpy

candidate = Path(bpy.data.filepath)
before_path = candidate.parents[3]/"math02/modular/buildings/math_sciences.blend"
out = candidate.parents[2]/"review_r03/shell_comparison.json"
def exterior(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    col = bpy.data.collections["Asset_math_sciences"]
    records = {}
    for obj in col.all_objects:
        if obj.type != "MESH" or obj.hide_render or not obj.name.startswith("MATH_SP_"):
            continue
        if any(k in obj.name for k in ("VerticalCirculation","GraduateOffices","Lecture175")):
            continue
        mesh=obj.data
        v=[[round(c,6) for c in obj.matrix_world@q.co] for q in mesh.vertices]
        p=[list(q.vertices) for q in mesh.polygons]
        m=[mat.name for mat in mesh.materials]
        records[obj.name]=hashlib.sha256(json.dumps((v,p,m)).encode()).hexdigest()
    return records
before=exterior(before_path)
after=exterior(candidate)
common=before.keys()&after.keys()
record={"r02_sha256":hashlib.sha256(before_path.read_bytes()).hexdigest(),
        "r03_sha256":hashlib.sha256(candidate.read_bytes()).hexdigest(),
        "unchanged":sorted(k for k in common if before[k]==after[k]),
        "changed":sorted(k for k in common if before[k]!=after[k]),
        "added":sorted(after.keys()-before.keys()),"removed":sorted(before.keys()-after.keys())}
out.write_text(json.dumps(record,indent=2)+"\n")
