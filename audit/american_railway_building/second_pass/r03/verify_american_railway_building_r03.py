"""Read-only verification of the r03 Railway library in a new Blender session."""
from pathlib import Path
import hashlib
import json
import math
import sys

import bpy
from mathutils import Matrix, Vector

s=Path(bpy.data.filepath)
target=Path(sys.argv[sys.argv.index("--")+1])
c=bpy.data.collections["Asset_american_railway_building"]
root=c.objects["AssetRoot"]
obs=[o for o in c.objects if o.type=="MESH"]
verts=[o.matrix_world@v.co for o in obs for v in o.data.vertices]
minimum=[round(min(p[i] for p in verts),4) for i in range(3)]
maximum=[round(max(p[i] for p in verts),4) for i in range(3)]
o=Vector((-.478138,-.657878,0))
a=math.radians(39.37)
u=Vector((math.cos(a),math.sin(a),0))
v=Vector((-math.sin(a),math.cos(a),0))
def pt(x,y,z):
    return o+(x-15.855/2)*u+(y-8.282/2)*v+Vector((0,0,z))
sc=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
def probe(x,y,start_z,depth):
    hit,loc,_,_,obj,_=sc.ray_cast(dg,pt(x,y,start_z),Vector((0,0,-1)),distance=depth)
    return dict(x=x,y=y,start_z=start_z,distance=depth,hit=obj.name if hit else None,z=round(loc.z,4) if hit else None)
plates=[probe(x,y,3.13,.60) for x,y in ((2.12,3.82),(8.2,3.92),(12.3,5.91))]
floor1=[probe(x,y,.44,.42) for x,y in ((2.12,3.82),(8.2,3.92),(12.3,5.91))]
treads=[]
for i in range(8):
    x=3.55-(i+.5)*2.10/8
    z=.08+(i+1)*.1725
    treads.append(probe(x,5.89,z+.14,.18))
for i in range(8):
    x=1.45+(i+.5)*2.30/8
    z=1.46+(i+1)*.1725
    treads.append(probe(x,7.20,z+.14,.18))
archive=c.children["RAIL_r02_archived_illustrative_interior"]
result={
    "asset_path":"modular/buildings/american_railway_building.blend",
    "asset_sha256":hashlib.sha256(s.read_bytes()).hexdigest(),"blender":bpy.app.version_string,
    "scene":sc.name,"collection":c.name,"root_is_identity":root.matrix_world==Matrix.Identity(4),
    "active_meshes":len(obs),"all_meshes":sum(o.type=="MESH" for o in c.all_objects),
    "archive_hidden":archive.hide_viewport and archive.hide_render and all(o.hide_render for o in archive.all_objects),
    "archived_objects":len(archive.all_objects),
    "linked_libraries":[l.filepath for l in bpy.data.libraries],
    "external_images":[img.filepath for img in bpy.data.images if img.source=="FILE" and not img.packed_file],
    "active_bounds":[minimum,maximum],
    "first_floor_samples":floor1,"second_floor_samples":plates,"stair_tread_samples":treads,
}
assert result["root_is_identity"] and result["archive_hidden"]
assert minimum[2]>=0 and maximum[2]==9.66
assert not result["linked_libraries"] and not result["external_images"]
assert all(row["z"] and 2.837 <= row["z"] <= 2.843 for row in plates)
assert all(row["z"] and .078 <= row["z"] <= .085 for row in floor1)
assert all(row["hit"] and row["hit"].startswith("RAIL3_Corner_D_stair") for row in treads)
assert all(a["z"]<b["z"] for a,b in zip(treads,treads[1:]))
target.write_text(json.dumps(result,indent=2)+"\n")
print("Verified",result["asset_sha256"],"bounds",result["active_bounds"],"with",len(treads),"ascending tread probes")
