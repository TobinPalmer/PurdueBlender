"""Verify the revised Fairway mesh export against its prior saved candidate."""
from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np
from shapely import polygons, union_all
from shapely.geometry import Polygon

W=Path(__file__).parent
def read(prefix):
    path=W/f"{prefix}-world_triangles"
    j=json.loads(path.with_name(path.name+"_index.json").read_text())
    with np.load(path.with_suffix(".npz")) as a:
        return j["master_sha256"],{(r["category"],r["building"],r["name"]):a[r["id"]] for r in j["objects"]}

base_sha,base=read("fairway-junction")
sha,now=read("fairway-fascia")
with (W.parents[1]/"purdue_campus_master_bottom10_fairway_fascia_stage.blend").open("rb") as f:
    assert hashlib.file_digest(f,"sha256").hexdigest()==sha
assert now.keys()==base.keys()
trim=("target","206","FCH_Exterior_Trim_Porches")
def triangles(vertices):
    return Counter(tuple(sorted(tuple(p) for p in t)) for t in vertices)
assert all(np.array_equal(base[k],now[k]) for k in base if k!=trim)
b,a=triangles(base[trim]),triangles(now[trim])
removed=b-a
added=a-b
assert removed and added
all_changes=np.array([*removed,*added])
assert all_changes[:,:,2].min()>9.29
assert all_changes[:,:,2].max()<10.02
wing=Polygon(json.loads((W/"fairway-junction-proposal.json").read_text())["wall_outlines_m"])
def trim_overlap(t):
    xy=t[:,:,:2]
    intersects=np.abs(np.linalg.det(xy[:,1:]-xy[:,:1]))>1e-6
    elevation=(t[:,:,2].min(axis=1)>9.29)&(t[:,:,2].max(axis=1)<10.02)
    return wing.intersection(union_all(polygons(xy[intersects&elevation]))).area
old_overlap=trim_overlap(base[trim])
new_overlap=trim_overlap(now[trim])
print("Trim plan overlap before and after",old_overlap,new_overlap)
assert new_overlap<.05 and old_overlap>8
doc={"master_sha256":sha,"prior_candidate_sha256":base_sha,"identical_exported_mesh_arrays":len(base)-1,
     "trim_removed_triangles":sum(removed.values()),"trim_added_triangles":sum(added.values()),
     "old_to_new_upper_trim_xy_overlap_m2":[old_overlap,new_overlap],
     "roof_triangles_byte_identical":True}
(W/"fairway-fascia-geometry.json").write_text(json.dumps(doc,indent=2)+"\n")
print(json.dumps(doc,indent=2))
