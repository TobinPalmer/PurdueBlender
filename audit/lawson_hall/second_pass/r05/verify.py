"""Verify the saved Lawson r05 asset, Commons opening and stair route in a fresh process."""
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
cores={
    "northeast":((8.62,35.87),(1,0),(0,1),5.98,4.31,4.73),
    "southwest":((-15.02,-27.63),(0,1),(1,0),7.78,4.11,6.05),
}
enclosed={}
for name,(origin,u,v,depth,width,run) in cores.items():
    def point(s,t):
        return tuple(origin[i]+s*u[i]+t*v[i] for i in range(2))
    treads,turns,entries,horizontal=[],[],[],[]
    for level,top in ((.90,5.40),(5.40,10.0)):
        middle=(level+top)/2
        rise=(top-level)/24
        for i in range(12):
            s=(i+.5)*run/12
            for t,expect in ((width*.25,level+(i+1)*rise),(width*.75,top-i*rise)):
                result=ray(*point(s,t),expect+.075)
                assert result["object"]=="LWSN_R05_stair" and abs(result["z"]-expect)<.012,(name,result,expect)
                treads.append(result)
        for t in (width*.25,width*.50,width*.75):
            result=ray(*point((run+depth)/2,t),middle+.075)
            assert result["object"]=="LWSN_R05_stair" and abs(result["z"]-middle)<.012,(name,result,middle)
            turns.append(result)
        for t,z in ((width*.25,level),(width*.75,top)):
            for s in (-.21,-.09,-.02):
                result=ray(*point(s,t),z+.075)
                assert result["z"] is not None and abs(result["z"]-z)<.018,(name,result,z)
                entries.append(result)
            x,y=point(-.26,t)
            hit,where,_,_,ob,_=scene.ray_cast(deps,Vector((x,y,z+1.12)),Vector((*u,0)),distance=.62)
            assert not hit,(name,point(-.26,t),z,where[:],ob.name)
            horizontal.append({"point":(x,y),"floor_z":z,"tested_distance":.62})
    enclosed[name]={"treads":treads,"intermediate_landings":turns,"doorside_plate":entries,"approach_clearance":horizontal}
furniture_supports=[]
for x,y in ((6.5,-3.0),(6.85,-7.0),(6.95,-12.0),(8.25,-16.15),(11.77,-4.85),(12.90,-9.28)):
    foot=ray(x,y,1.20)
    assert foot["object"]=="LWSN_R05_structure",foot
    surface=ray(x+.44,y,1.11)
    assert surface["z"] is not None and abs(surface["z"]-.924)<.027,surface
    furniture_supports.append({"pedestal":foot,"adjacent_floor":surface})
data={
  "asset_sha256":hashlib.sha256(asset.read_bytes()).hexdigest(), "blender":bpy.app.version_string,
  "scene":scene.name, "collection":coll.name, "root_is_identity":root.matrix_world==Matrix.Identity(4),
  "active_meshes":len(meshes), "world_bounds":bounds, "linked_libraries":[lib.filepath for lib in bpy.data.libraries],
  "external_images":[image.filepath for image in bpy.data.images if image.source=="FILE" and not image.packed_file],
  "unassigned_active_meshes":[mesh.name for mesh in meshes if not mesh.data.materials],
  "commons_opening_clear_below_5_4_m":opening,"commons_stair":stairs, "commons_portal_and_landings":landings,
  "enclosed_stair_probes":enclosed, "commons_furniture_supports":furniture_supports,
}
assert data["root_is_identity"]
assert not any(data[key] for key in ("linked_libraries","external_images","unassigned_active_meshes"))
assert bounds==[[-26,22],[-55,52],[0,19.25]],bounds
Path(sys.argv[sys.argv.index("--")+1]).write_text(json.dumps(data,indent=2)+"\n")
print("LAWSON_R05_REOPEN_OK", data["asset_sha256"],len(stairs),len(opening))
