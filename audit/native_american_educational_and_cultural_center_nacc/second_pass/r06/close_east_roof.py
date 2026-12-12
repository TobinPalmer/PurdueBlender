"""Close the revised NAECC east roof and gable without changing their profile."""
import hashlib
import json
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector

src,dst=map(Path,sys.argv[sys.argv.index("--")+1:])
prior="47869e33eeb142ebd6085cc45397634ba6acce8ef3824766e379cb58b9ed1304"
assert hashlib.sha256(src.read_bytes()).hexdigest()==prior
bpy.ops.wm.open_mainfile(filepath=str(src))
roof=bpy.data.objects["Broad long-ridge dark roof"]
gable=bpy.data.objects["University Street white siding gable end"]
bm=bmesh.new()
bm.from_mesh(roof.data)
boundary=[edge for edge in bm.edges if edge.is_boundary]
assert len(boundary)==6
bm.verts.ensure_lookup_table()
end_fascia=next(face for face in bm.faces if {v.index for v in face.verts}=={1,2,7,8})
bm.faces.remove(end_fascia)
for edge in list(bm.edges):
    if edge.is_wire:
        bm.edges.remove(edge)
# Join only the outer and inner slope edges. This preserves the
# recessed gable field and avoids two coincident triangular end caps.
for indices in ((1,5,11,7),(5,2,8,11)):
    bm.faces.new([bm.verts[i] for i in indices])
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
assert all(edge.is_manifold for edge in bm.edges)
bm.to_mesh(roof.data)
bm.free()

# Give the clapboard return real thickness to the inside.
points=[Vector(v.co) for v in gable.data.vertices]
new_verts=points+[p-Vector((.094,0,0)) for p in points]
new_faces=[(0,1,2),(5,4,3),(1,0,3,4),(2,1,4,5),(0,2,5,3)]
old=gable.data
mesh=bpy.data.meshes.new(old.name+" closed")
mesh.from_pydata(new_verts,[],new_faces)
mesh.update()
for mat in old.materials:
    mesh.materials.append(mat)
bm=bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
assert all(edge.is_manifold for edge in bm.edges)
bm.to_mesh(mesh)
bm.free()
gable.data=mesh
bpy.data.meshes.remove(old)
asset=next(col for col in bpy.data.collections if col.get("NACC revision")=="R05")
asset["NACC revision"]="R06"
asset["R05 input SHA256"]=prior
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
def count_nonmanifold_edges(obj):
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    count=sum(not edge.is_manifold for edge in bm.edges)
    bm.free()
    return count
report={obj.name:count_nonmanifold_edges(obj) for obj in (roof,gable)}
assert not any(report.values())
(dst.parent/"roof_closure.json").write_text(json.dumps({
    "source_sha256":prior,"asset_sha256":hashlib.sha256(dst.read_bytes()).hexdigest(),
    "open_edges_before":[6,3],"nonmanifold_edges_after":report,
},indent=2)+"\n")
