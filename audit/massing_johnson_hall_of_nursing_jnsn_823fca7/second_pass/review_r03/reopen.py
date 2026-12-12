"""Verify the frozen legacy Johnson Hall export and independent walking-path samples."""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

expected, source_ring, output=sys.argv[sys.argv.index("--")+1:]
asset_id="massing_johnson_hall_of_nursing_jnsn_823fca7"
digest=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert digest==expected and bpy.app.version[:2]==(5,3)
scene=bpy.context.scene
asset=bpy.data.collections["Asset_"+asset_id]
root=asset.all_objects["AssetRoot_"+asset_id]
assert scene.name=="Building_"+asset_id and root.matrix_world==Matrix.Identity(4)
active=[obj for obj in asset.all_objects if obj.type=="MESH" and obj.visible_get() and not obj.hide_render]
active_names={obj.name for obj in active}
deps=bpy.context.evaluated_depsgraph_get()
points,missing,empty=[],[],[]
for obj in active:
    ev=obj.evaluated_get(deps)
    mesh=ev.to_mesh()
    try:
        points.extend(ev.matrix_world@v.co for v in mesh.vertices)
        if not mesh.polygons:
            empty.append(obj.name)
        if not ev.material_slots or any(s.material is None for s in ev.material_slots):
            missing.append(obj.name)
    finally:
        ev.to_mesh_clear()
bounds=[[round(min(p[i] for p in points),6),round(max(p[i] for p in points),6)] for i in range(3)]
images=[image.filepath for image in bpy.data.images if image.source=="FILE" and not image.packed_file]
libs=[library.filepath for library in bpy.data.libraries]
assert not any((missing,empty,images,libs))
feature=json.loads(Path(source_ring).read_text(encoding="utf-8-sig"))["feature"]
assert feature["attributes"]["FID"]==218 and feature["attributes"]["BLDG_ABBR"]=="JNSN"
axis=111412.84*math.cos(math.radians(40.4274))
source=[]
for lon,lat in feature["geometry"]["rings"][0]:
    p=((lon+86.9137)*axis,(lat-40.4274)*111040.0)
    if not source or math.dist(p,source[-1])>.01:
        source.append(p)
if math.dist(source[0],source[-1])<=.01:
    source.pop()
slab=asset.all_objects["JNSN Ground slab"]
model=[(p.x,p.y) for v in slab.data.vertices if abs((p:=slab.matrix_world@v.co).z)<.00001]
deviation=max(max(min(math.dist(p,q) for q in model) for p in source),
              max(min(math.dist(p,q) for p in source) for q in model))
assert len(source)==len(model)==12 and deviation<.005

origin=Vector((-176.384,226.407))
ua=Vector((.632104,-.774883))
va=Vector((.774883,.632104))
def uv(u,v,z):
    p=origin+ua*u+va*v
    return (p.x,p.y,z)
def ray(start,direction,max_dist,filter_names=None):
    start=Vector(start)
    direction=Vector(direction).normalized()
    for _ in range(80):
        ok,p,_,_,obj,_=scene.ray_cast(deps,start,direction,distance=max_dist)
        if not ok:
            return None
        if obj.name in active_names and (filter_names is None or obj.name in filter_names):
            return {"object":obj.name,"hit_m":[round(c,5) for c in p]}
        max_dist-=(p-start).length+.0004
        if max_dist<=0:
            return None
        start=p+.0004*direction
    raise RuntimeError("Sample did not converge")
def path(a,b,filters=None):
    a,b=Vector(uv(*a)),Vector(uv(*b))
    return ray(a,b-a,(b-a).length,filters)

stairs={}
for label,(a,b,c,d) in (("northwest",(-2.24,8.31,2.78,11.35)),("southeast",(28.90,16.79,34.82,20.19))):
    middle=(b+d)*.5
    start,far=a+1.05,c-.94
    levels=((.02,1.735),(1.735,3.45))
    for leg,(z0,z1) in enumerate(levels):
        samples=[]
        x0,x1=(start,far) if leg==0 else (far,start)
        vv=(b+middle)*.5 if leg==0 else (middle+d)*.5
        for j in range(9):
            uu=x0+(x1-x0)*(j+.53)/9
            z=z0+(z1-z0)*(j+1)/9
            samples.append({"nominal_z":z,"uv":[uu,vv],
                            "tread":ray(uv(uu,vv,z+.079),(0,0,-1),.14),
                            "overhead":ray(uv(uu,vv,z+.104),(0,0,1),1.82)})
        stairs[label+"_"+str(leg+1)]=samples

regions={}
for z,label in ((.02,"ground"),(3.45,"upper")):
    names={k for k in active_names if k in {"JNSN Ground slab","JNSN L2 slab"}}
    points_uv=[(1.50,16.0),(3.15,23.45),(7.75,4.8),(12.8,24.25),(21.10,10.2),(25.9,23.52),(31.2,18.45)]
    regions[label]=[{"uv":(u,v),"slab":ray(uv(u,v,z+.095),(0,0,-1),.22,names)} for u,v in points_uv]
paths={
    "sim_one_door":((3.96,25.16,1.56),(3.96,24.06,1.56)),
    "sim_two_door":((3.44,18.62,1.56),(3.44,17.58,1.56)),
    "northwest_upper_floor_transition":((-1.74,8.99,5.02),(-2.55,8.99,5.02)),
    "southeast_upper_floor_transition":((29.35,19.62,5.02),(28.53,19.62,5.02)),
}
path_hits={key:{"start_uvz":a,"end_uvz":b,"hit":path(a,b)} for key,(a,b) in paths.items()}

# These furniture probes use the structural footprint, without assuming that a
# closed corridor door is meant to be traversable in a static presentation.
report={"asset_sha256":digest,"blender":bpy.app.version_string,"scene":scene.name,"collection":asset.name,
        "root_identity":True,"active_meshes":len(active),"bounds_m":bounds,"gis_fid218":{
          "vertices":len(source),"max_symmetric_xy_offset_m":deviation},"empty":empty,"missing_materials":missing,
        "external_images":images,"linked_libraries":libs,"stair_stations":stairs,"floor_spots":regions,
        "route_spots":path_hits}
Path(output).write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(digest,len(active),bounds,deviation)
