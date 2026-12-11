"""Compare roofs and junction surfaces for the Fairway trial."""
import hashlib
import json
from pathlib import Path

import numpy as np
from shapely import points, polygons, union_all
from shapely.geometry import LineString
from shapely.strtree import STRtree

W=Path(__file__).parent
P="fairway-junction"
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

base_hash,base=load("graded")
sha,final=load(P)
with (W.parents[1]/"purdue_campus_master_bottom10_fairway_junction_stage.blend").open("rb") as f:
    assert hashlib.file_digest(f,"sha256").hexdigest()==sha
assert all(np.array_equal(v,final[k]) for k,v in base.items())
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
attach=LineString([entry["target_xy_m"] for entry in p["retained_shell_join"]])
shell=final["addition","206","Fairway_Addition_Trial_Exterior_Shell"]
xy=shell[:,:,:2]
vertical=np.abs(np.linalg.det(xy[:,1:]-xy[:,:1]))<1e-6
same=[t for t in xy[vertical] if all(attach.distance(point)<.00015 for point in points(t))]
assert not same
j={"master_sha256":sha,"old_master_sha256":base_hash,"preserved_world_arrays":len(base),
   "new_shared_wall_triangles":len(same),"roof_plan_overlap_m2":ext0.intersection(ext1).area,
   "seam_samples":len(diff),"seam_vertical_gap_max_m":max(diff),"seam_vertical_gap_p95_m":float(np.percentile(diff,95)),
   "limits":"Shared wall opening is unresolved. Old fascia and trim were preserved and still need rendered junction inspection. Small mesh distances establish numerical fit at the matching edge."}
(W/f"{P}-geometry.json").write_text(json.dumps(j,indent=2)+"\n")
print(json.dumps(j,indent=2))
