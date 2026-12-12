"""Compare roofs and junction surfaces for the Fairway trial."""
from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np
from shapely import points, polygons, union_all
from shapely.geometry import LineString
from shapely.strtree import STRtree

W=Path(__file__).parent
P="fairway-planar-roof"
def load(prefix):
    f=W/f"{prefix}-world_triangles"
    j=json.loads(f.with_name(f.name+"_index.json").read_text())
    with np.load(f.with_suffix(".npz")) as a:
        return j["master_sha256"],{(r["category"],r["building"],r["name"]):a[r["id"]] for r in j["objects"]}

def projector(t):
    t=t.astype(float)
    e=t[:,1:,:2]-t[:,:1,:2]
    valid=np.abs(np.linalg.det(e))>1e-6
    t=t[valid]
    slopes=np.linalg.solve(e[valid],(t[:,1:,2]-t[:,:1,2])[:,:,None]).squeeze(-1)
    offset=t[:,0,2]-(t[:,0,:2]*slopes).sum(axis=1)
    g=polygons(t[:,:,:2])
    return slopes,offset,g,STRtree(g)

def height(proj,p):
    slope,offset,geom,tree=proj
    point=points(p)
    ids=tree.query(point.buffer(.0005))
    return max((slope[i]@p+offset[i] for i in ids if geom[i].distance(point)<.0005),default=None)

base_hash,base=load("fairway-fascia")
sha,final=load(P)
with (W.parents[1]/"purdue_campus_master_bottom10_fairway_planar_roof_stage.blend").open("rb") as f:
    assert hashlib.file_digest(f,"sha256").hexdigest()==sha
target=("addition","206","Fairway_Addition_Trial_Hipped_Roof")
assert final.keys()==base.keys()
assert all(np.array_equal(v,final[k]) for k,v in base.items() if k!=target)
roof0=projector(base["target","206","FCH_Roof_Dormers_RTUs"])
roof1=projector(final["addition","206","Fairway_Addition_Trial_Hipped_Roof"])
ext0=union_all(roof0[2])
ext1=union_all(roof1[2])
p=json.loads((W/f"{P}-proposal.json").read_text())
diff=[]
for row in p["roof_seam_xy_m"]:
    line=LineString(row)
    if line.length<.005:
        continue
    for s in np.linspace(0,line.length,max(2,int(line.length/.2))):
        q=np.array(line.interpolate(s).coords[0])
        z0,z1=height(roof0,q),height(roof1,q)
        if z0 is not None and z1 is not None:
            diff.append(abs(z0-z1))
assert len(diff)>55
assert max(diff)<.06
raw=final[target]
vertices,face_ids=np.unique(raw.reshape(-1,3),axis=0,return_inverse=True)
faces=face_ids.reshape(-1,3)
edges=Counter(tuple(sorted((int(i),int(j)))) for row in faces for i,j in zip(row,np.roll(row,-1)))
assert max(edges.values())==2
boundary_tol=.0003
unmatched=[(i,j) for (i,j),count in edges.items()
           if count==1 and ext1.boundary.distance(LineString(vertices[[i,j],:2]).interpolate(.5,normalized=True))>boundary_tol]
assert not unmatched
junction=json.loads((W/"fairway-junction-proposal.json").read_text())
attach=LineString([entry["target_xy_m"] for entry in junction["retained_shell_join"]])
shell=final["addition","206","Fairway_Addition_Trial_Exterior_Shell"]
xy=shell[:,:,:2]
vertical=np.abs(np.linalg.det(xy[:,1:]-xy[:,:1]))<1e-6
same=[t for t in xy[vertical] if all(attach.distance(point)<.00015 for point in points(t))]
assert not same
j={"master_sha256":sha,"old_master_sha256":base_hash,"preserved_world_arrays":len(base)-1,"old_to_new_roof_triangle_count":[len(base[target]),len(final[target])],"core_projected_area_m2":p["core_projected_area_m2"],
   "new_shared_wall_triangles":len(same),"unmatched_internal_roof_edges":len(unmatched),"roof_plan_overlap_m2":ext0.intersection(ext1).area,
   "seam_samples":len(diff),"seam_vertical_gap_max_m":max(diff),"seam_vertical_gap_p95_m":float(np.percentile(diff,95)),
   "limits":"Shared wall opening is unresolved. Roof planes follow the design concept; source pitch, breaks and exact heights are provisional. Small mesh distances establish numerical fit at the matching edge."}
(W/f"{P}-geometry.json").write_text(json.dumps(j,indent=2)+"\n")
print(json.dumps(j,indent=2))
