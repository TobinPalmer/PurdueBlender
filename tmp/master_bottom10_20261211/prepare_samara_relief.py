"""Build a local relative-elevation trial tied to matched roadway and roof returns."""
from pathlib import Path
import json

import numpy as np
from scipy.spatial import cKDTree
from shapely import distance, points, polygons, union_all
from shapely.geometry import box

from samara_road_clearance import ROAD_NAMES, selected_triangles

WORK=Path(__file__).parent
OFFSET=204.555  # Median lidar roof Z minus current model roof Z, validated as a narrow cluster.
origin=json.loads((WORK.parents[1]/"modular/manifest.json").read_text())["origin"]
cloud=np.load(WORK/"lidar/192-usgs-2018.npz")["points"]
cloud=cloud[cloud[:,3]==2]
cloud_xy=np.column_stack(((cloud[:,0]-origin["lon"])*origin["longitude_to_meters"],
                          (cloud[:,1]-origin["lat"])*origin["latitude_to_meters"]))
tree=cKDTree(cloud_xy)

def smooth(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)

def stable_ground(xy):
    _,ix=tree.query(xy,k=10)
    return np.median(cloud[ix,2],axis=1)

master_sha, site, data=selected_triangles("graded")
road, road_poly=data["Road_Asphalt_Arterial"]
road_region=union_all(road_poly)
axis_start=np.array([-279.69,1241.38])
axis_stop=np.array([-271.91,1228.49])
axis_picks=np.linspace(axis_start,axis_stop,18)
road_matches=road_region.buffer(-0.75)
axis_picks=axis_picks[[road_matches.covers(g) for g in points(axis_picks)]]
assert len(axis_picks)>=7, len(axis_picks)
road_heights=stable_ground(axis_picks)
road_z=float(np.median(road_heights))
# The road module is at campus grade 0. Its strip of actual grade and
# direct roof returns independently imply this relative placement delta.
shift=round(OFFSET-road_z,3)
assert -3.2<shift<-1.3,shift

site_core=box(-276,1206,-211,1263)
outer=site_core.buffer(21,join_style="mitre")
xx=np.linspace(outer.bounds[0],outer.bounds[2],int(outer.bounds[2]-outer.bounds[0])+1)
yy=np.linspace(outer.bounds[1],outer.bounds[3],int(outer.bounds[3]-outer.bounds[1])+1)
x,y=np.meshgrid(xx,yy)
grid_xy=np.column_stack((x.ravel(),y.ravel()))
grid_pts=points(grid_xy)
ground_z=stable_ground(grid_xy)-road_z

guard=union_all([g for name in ROAD_NAMES if name in data for g in data[name][1]])
d_to_road=distance(grid_pts,guard)
road_weight=1-smooth((d_to_road-3.5)/3)
road_repair_support=1-smooth((distance(grid_pts,site_core)-18)/3)

# Preserve modeled subgrade beneath the linked slab and pavers at their trial datum.
rows=json.loads((WORK/"192-by-material.json").read_text())
parts=[]
with np.load(WORK/"192-by-material.npz") as materials:
    for row in rows:
        if row["object"]!="Samara_Foundations_Slabs_Terraces" or row["material"] not in {
            "Samara_Cherokee_Concrete","Samara_Driveway_Brick_Paver",
        }:
            continue
        t=materials[row["id"]]
        t=t[t[:,:,2].max(axis=1)<.175,:,:2]
        det=np.abs(np.linalg.det(t[:,1:]-t[:,:1]))
        parts.extend(polygons(t[det>.001]))
contact=union_all(parts)
d_contact=distance(grid_pts,contact)
# Two meters protect every crossing terrain triangle (up to 1.96 m)
# through grid interpolation. Bare-earth points are sparse below the slab.
weight=smooth((d_contact-2.7)/3.7)
ground_z=(shift-.02)*(1-weight)+ground_z*weight

# The two unrelated buildings to the north retain their existing support.
neighbors=[box(-284.04,1268.63,-263.50,1283.63),box(-244.77,1266.18,-225.76,1284.29)]
neighbor_weight=smooth((distance(grid_pts,union_all(neighbors))-.9)/6.0)
terrain_weight=(1-smooth(distance(grid_pts,site_core)/21))*neighbor_weight
d,ix=tree.query(grid_xy)
terrain_weight*=1-smooth((d-1.8)/4.2)
terrain_weight=np.maximum(terrain_weight,1-weight)
z=np.reshape(ground_z,x.shape)
site_data={
    "master_sha256":master_sha,
    "site":{"xy_bounds_m":list(outer.bounds),"x_m":xx.tolist(),"y_m":yy.tolist(),
            "elev_m":z.tolist(),"modeled_contact_plane_m":0},
    "terrain_weight":terrain_weight.reshape(x.shape).tolist(),
    "road_weight":(road_weight*road_repair_support).reshape(x.shape).tolist(),
    "road_cap_m":-.02,
    "road_control_xy_m":axis_picks.tolist(),"road_control_medians_elev_m":road_heights.tolist(),
    "observed_road_local_datum_m":road_z,"observed_roof_implied_model_origin_m":OFFSET,
    "trial_placement_z_m":shift,
    "assumption":"Tie model Z=0 to the median matched asphalt strip. Building shift uses the independent 2018 roof-plane delta; later imagery supports roof continuity but no surveyed absolute site datum is implied.",
}
(WORK/"samara-relief-r2-proposal.json").write_text(json.dumps(site_data,separators=(",",":")))
print("Road controls",len(axis_picks),"elevation range",road_heights.min(),road_heights.max(),
      "datum",road_z,"candidate shift",shift, "grid",x.shape)
