"""Check saved pavement, local building translation, and parcel seam."""
import hashlib
import json
from pathlib import Path

import numpy as np
from shapely import points, polygons, union_all
from shapely.geometry import LineString
from shapely.strtree import STRtree

WORK=Path(__file__).parent
PREFIX="faith-connector-r2"
ROAD="Road_Asphalt_Northwestern_Faith_West_Extension"
PARCEL="SiteGround_196_Faith_West_Parcel"

def verify_hash():
    saved=WORK.parents[1]/"purdue_campus_master_bottom10_faith_connector_r2_stage.blend"
    with saved.open("rb") as file:
        return hashlib.file_digest(file,"sha256").hexdigest()

def mesh_data(prefix,kind):
    stub=WORK/f"{prefix}-{kind}_triangles"
    data=json.loads(stub.with_name(stub.name+"_index.json").read_text())
    with np.load(stub.with_suffix(".npz")) as arrays:
        return data["master_sha256"],{
            (row["category"],row["building"],row["name"]):arrays[row["id"]]
            for row in data["objects"]
        }

def pavement(triangles):
    t=triangles.astype(float)
    cut=t[:,1:,:2]-t[:,:1,:2]
    use=np.abs(np.linalg.det(cut))>1e-7
    t=t[use]
    slope=np.linalg.solve(cut[use],(t[:,1:,2]-t[:,:1,2])[:,:,None]).squeeze(-1)
    intercept=t[:,0,2]-(slope*t[:,0,:2]).sum(axis=1)
    geom=polygons(t[:,:,:2])
    return slope,intercept,geom,STRtree(geom)

def z_at(mesh,xy,tol=.0002):
    slope,offset,shape,idx=mesh
    best=None
    p=points(xy)
    for candidate in idx.query(p.buffer(tol),predicate="intersects"):
        if shape[candidate].distance(p)>tol:
            continue
        z=float(slope[candidate]@xy+offset[candidate])
        best=z if best is None else max(z,best)
    return best

def area_of(triangles):
    return union_all(pavement(triangles)[2])

def segments(g):
    if g.geom_type=="LineString":
        return [g]
    return [part for part in getattr(g,"geoms",[]) if part.geom_type=="LineString"]

def parcel_check(road,parcel,asphalt):
    r_area=area_of(road)
    p_area=area_of(parcel)
    a_area=area_of(asphalt)
    r_height=pavement(road)
    p_height=pavement(parcel)
    # Compare common XY points on the exact exported parcel edge. The narrow
    # buffer accounts for the float32 world-triangle export's rounding.
    abut=p_area.exterior.intersection(r_area.buffer(.0002))
    near_pavement=abut.intersection(a_area.buffer(.01))
    diffs=[]
    for segment in segments(near_pavement):
        if segment.length<.001:
            continue
        for s in np.linspace(0,segment.length,max(2,round(segment.length/.15))):
            xy=np.array(segment.interpolate(s).coords[0])
            zr=z_at(r_height,xy,.0005)
            zp=z_at(p_height,xy,.0005)
            if zp is not None and zr is not None:
                diffs.append(abs(zr-zp))
    assert diffs
    return {
        "candidate_road_footprint_components":len(getattr(r_area,"geoms",[r_area])),
        "plan_overlap_road_and_parcel_m2":r_area.intersection(p_area).area,
        "road_to_parcel_asphalt_contact_length_m":near_pavement.length,
        "common_edge_matched_sample_count":len(diffs),
        "edge_height_delta_max_m":max(diffs),"edge_height_delta_p95_m":float(np.percentile(diffs,95)),
    }

sha=verify_hash()
status=json.loads((WORK/f"{PREFIX}-verified.json").read_text())
base=json.loads((WORK/"faith-site-r2-verified.json").read_text())
assert status["status"]=="PASS" and status["master_sha256"]==sha
assert all(status["buildings"][k]==record for k,record in base["buildings"].items() if k!="196")
assert status["buildings"]["196"]["sha256"]==base["buildings"]["196"]["sha256"]
world_sha,world=mesh_data(PREFIX,"world")
_,base_world=mesh_data("faith-site-r2","world")
site_sha,site=mesh_data(PREFIX,"site")
_,base_site=mesh_data("faith-site-r2","site")
assert world_sha==site_sha==sha and world.keys()==base_world.keys()
assert set(site)-set(base_site)=={("site","Site_04_Off_Campus_Ground",ROAD)}
for key,old in base_world.items():
    assert np.array_equal((old-(0,0,1)).astype(old.dtype),world[key]) if key[:2]==("target","196") else np.array_equal(old,world[key]),key
for key,old in base_site.items():
    assert np.array_equal((old-(0,0,1)).astype(old.dtype),site[key]) if key[-1]==PARCEL else np.array_equal(old,site[key]),key
road=next(t for key,t in site.items() if key[-1]==ROAD)
parcel=next(t for key,t in site.items() if key[-1]==PARCEL)
proposal=json.loads((WORK/"faith-site-r2-proposal.json").read_text())
asphalt=parcel[np.array(proposal["materials"])==1]
site_metrics=parcel_check(road,parcel,asphalt)

with np.load(WORK/"offcampus_site_control/northwestern-end-triangles.npz") as original:
    old_road=original["Road_Asphalt_Arterial"]
anchor=json.loads((WORK/"faith-connector-r2-proposal.json").read_text())["verification_inputs"]["existing_seam_vertices"]
existing_profile=np.array(anchor)
old_height=pavement(old_road)
new_height=pavement(road)
heights=[]
for point in np.linspace(existing_profile[0],existing_profile[-1],35):
    before=z_at(old_height,point[:2],.0005)
    after=z_at(new_height,point[:2],.0005)
    assert before is not None and after is not None,point
    heights.append(abs(before-after))
seam_overlap=area_of(old_road).intersection(area_of(road)).area
report={
    "master_sha256":sha,"approved_count":status["approved_count"],"missing_libraries":status["missing_libraries"],
    "old_to_new_road_max_height_difference_m":max(heights),
    "old_road_to_new_road_plan_overlap_m2":seam_overlap,
    "old_road_to_new_road_seam_width_m":LineString(existing_profile[:,:2]).length,
    "site_metrics":site_metrics,
    "exact_source_building_geometry_change":"Rank 196 and parcel translated together by -1 m; source hashes match.",
}
(WORK/f"{PREFIX}-geometry.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,indent=2))
