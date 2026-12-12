"""Restore the open bifold doorway from the exact Union Club Hotel r05."""
from pathlib import Path
from hashlib import sha256

import bpy
from mathutils import Vector

source=Path(bpy.data.filepath)
expected="376b89ab85b0fecd1f83e31ec336fa5be1afcf0de1abe992617a9492bed8d6ca"
assert sha256(source.read_bytes()).hexdigest()==expected
output=Path(__file__).resolve().parent/source.name
offset=Vector((235.802,-284.826,0))
panel=bpy.data.objects["West atrium paneled north wall"]
base=bpy.data.objects["West atrium low charcoal base"]
material=panel.data.materials[0]
collection=panel.users_collection[0]
parent=panel.parent

def trim(name,x0,x1,y0,y1,z0,z1):
    ring=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    data=bpy.data.meshes.new(name)
    data.from_pydata([offset+Vector((x,y,z)) for z in (z0,z1) for x,y in ring],[],
                    [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    data.materials.append(material)
    obj=bpy.data.objects.new(name,data)
    collection.objects.link(obj)
    obj.parent=parent

bpy.data.objects.remove(panel,do_unlink=True)
bpy.data.objects.remove(base,do_unlink=True)
trim("West atrium short north return",5.52,6.44,19.87,19.98,.056,6.39)
trim("West atrium north header",6.44,9.81,19.87,19.98,2.985,6.39)
trim("West atrium short charcoal base",5.54,6.44,19.824,19.91,.052,.22)
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
print("Union r06",sha256(output.read_bytes()).hexdigest())
