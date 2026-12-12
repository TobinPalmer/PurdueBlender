"""Verify the saved Lawson r04 asset, Commons opening and stair route in a fresh process."""
import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

asset=Path(bpy.data.filepath)
scene=bpy.context.scene
coll=bpy.data.collections["Asset_lawson_hall"]
root=coll.all_objects["AssetRoot_lawson_hall"]
deps=bpy.context.evaluated_depsgraph_get()
meshes=[obj for obj in coll.all_objects if obj.type=="MESH" and not obj.hide_render]
points=[obj.matrix_world @ vertex.co for obj in meshes for vertex in obj.data.vertices]
bounds=[[round(min(point[i] for point in points),4),round(max(point[i] for point in points),4)] for i in range(3)]

def ray(x,y,z):
    hit,location,normal,index,obj,transform=scene.ray_cast(deps,Vector((x,y,z)),Vector((0,0,-1)),distance=12)
    return {"x":x,"y":y,"start_z":z,"object":obj.name if hit else None,"z":round(location.z,4) if hit else None}

opening=[ray(x,y,6.85) for x in (6.2,9.,12.8) for y in (-15.0,-10.0,-4.0)]
stairs=[]
for side,x in (("lower",2.50),("upper",4.60)):
    for index in range(12):
        y=-20.10+(index+.5)*3.20/12
        expected=.90+(index+1)*.1875 if side=="lower" else 5.40-index*.1875
        row=ray(x,y,expected+.075)
        assert abs(row["z"]-expected)<.012, (side,index,row)
        stairs.append(row)

landings={
  "entry":[ray(2.50,y,1.10) for y in (-20.50,-20.30,-20.15)],
  "semicircle":[ray(x,-16.72,3.30) for x in (1.75,2.5,3.55,4.60,5.38)],
  "arrival":[ray(4.60,y,5.57) for y in (-20.13,-20.30,-20.55)],
  "gallery":[ray(.70,y,5.59) for y in (-15.5,-10.0,-4.0)],
}
for key,target in (("entry",.90),("semicircle",3.15),("arrival",5.40),("gallery",5.4)):
    assert all(row["z"] is not None and abs(row["z"]-target)<.08 for row in landings[key]), (key,landings[key])
assert all(row["z"] is not None and .9<=row["z"]<=3.8 for row in opening), opening
data={
  "asset_sha256":hashlib.sha256(asset.read_bytes()).hexdigest(), "blender":bpy.app.version_string,
  "scene":scene.name, "collection":coll.name, "root_is_identity":root.matrix_world==Matrix.Identity(4),
  "active_meshes":len(meshes), "world_bounds":bounds, "linked_libraries":[lib.filepath for lib in bpy.data.libraries],
  "external_images":[image.filepath for image in bpy.data.images if image.source=="FILE" and not image.packed_file],
  "unassigned_active_meshes":[mesh.name for mesh in meshes if not mesh.data.materials],
  "commons_opening_clear_below_5_4_m":opening,"commons_stair":stairs, "commons_portal_and_landings":landings,
}
assert data["root_is_identity"]
assert not any(data[key] for key in ("linked_libraries","external_images","unassigned_active_meshes"))
assert bounds==[[-26,22],[-55,52],[0,19.25]],bounds
Path(sys.argv[sys.argv.index("--")+1]).write_text(json.dumps(data,indent=2)+"\n")
print("LAWSON_R04_REOPEN_OK", data["asset_sha256"],len(stairs),len(opening))
