"""Identify the approved Fairway eave material and connected trim mesh components."""
import bpy
from pathlib import Path
import json

obj=bpy.data.objects["FCH_Exterior_Trim_Porches"]
mesh=obj.data
parents=list(range(len(mesh.vertices)))
def root(i):
    while parents[i]!=i:
        parents[i]=parents[parents[i]]
        i=parents[i]
    return i
for edge in mesh.edges:
    a,b=edge.vertices
    parents[root(a)]=root(b)
groups={}
for face in mesh.polygons:
    item=groups.setdefault(root(face.vertices[0]),{"faces":[],"materials":set(),"pts":[]})
    item["faces"].append(face.index)
    item["materials"].add(mesh.materials[face.material_index].name)
    item["pts"].extend(obj.matrix_world @ mesh.vertices[v].co for v in face.vertices)
out=[]
for item in groups.values():
    pts=item["pts"]
    bounds=[[min(x[n] for x in pts),max(x[n] for x in pts)] for n in range(3)]
    if bounds[2][1]>=8.9:
        out.append({"face_indices":item["faces"],"materials":sorted(item["materials"]),"bounds":bounds,"vertices":[list(v) for v in pts]})
p=Path(__file__).parent/"fairway-trim-components.json"
p.write_text(json.dumps(out,indent=2))
print("Upper trim components",len(out))
