"""Build a test mesh for the missing Northwestern Avenue link and Faith West curb cuts."""
from pathlib import Path
import json

import numpy as np
from scipy.spatial import cKDTree
from shapely import box, constrained_delaunay_triangles, points, polygons, union_all
from shapely.geometry import LineString, Polygon
from shapely.strtree import STRtree

WORK=Path(__file__).parent
SITE=WORK/"offcampus_site_control"
route=json.loads((SITE/"faith-northwestern-connector-ways.json").read_text())
controls=json.loads((SITE/"faith-northwestern-connector-grade.json").read_text())
origin=json.loads((WORK.parents[1]/"modular/manifest.json").read_text())["origin"]
extent=json.loads((SITE/"northwestern-connector-ortho.json").read_text())["extent"]
parcel=json.loads((WORK/"faith-site-r2-proposal.json").read_text())
seam=np.array(controls["approved_pavement_seam_profile"]["cross_section_world_vertices_m"])

def project_geo(lon,lat):
    return np.stack(((lon-origin["lon"])*origin["longitude_to_meters"],
                     (lat-origin["lat"])*origin["latitude_to_meters"]),axis=-1)

def from_pixels(uv):
    x,y=(np.asarray(uv,dtype=float)/[767,980]).T
    return project_geo(extent["xmin"]+x*(extent["xmax"]-extent["xmin"]),
                       extent["ymax"]-y*(extent["ymax"]-extent["ymin"]))

def way(identifier):
    return np.array(route["ways"][identifier]["xy_m"])

def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)

center=seam[2,:2]
tangent=np.array(way("896718885")[1]-center)
tangent/=np.linalg.norm(tangent)
normal=np.array([-tangent[1],tangent[0]])
# Follow the 4-lane centerline until the split. Force the approved seam
# vertices to be the new pavement's first edge, including its small skew.
trunk=LineString(np.vstack((center,way("896718885")[1:],way("860931179")[1:])))
trunk_poly=trunk.buffer(7,cap_style="flat",join_style="round")
clip_axis=seam[4,:2]-seam[0,:2]
clip_axis/=np.linalg.norm(clip_axis)
a=seam[0,:2]-clip_axis*20
b=seam[4,:2]+clip_axis*20
Q=Polygon([a,b,b-tangent*30,a-tangent*30])
start_slice=Polygon([*seam[:,:2],seam[4,:2]+tangent*1.2,seam[0,:2]+tangent*1.2])
trunk_poly=trunk_poly.union(start_slice).difference(Q)
join_start=way("860931179")[-1]
join_end=way("860272943")[1]
trunk_poly=trunk_poly.union(LineString([join_start,join_end]).buffer(5,cap_style="round"))
# The two carriageways follow mapped ways with an open median. Their widths
# are approximate from the county image; split limits and turn markings still need review.
north=LineString(np.vstack((way("860272943"),way("860273655")[1:],way("860273656")[1:])))
south=LineString(np.vstack((way("860273657")[::-1],way("376095195")[-2::-1])))
crop=box(*Polygon(from_pixels([(1,35),(200,35),(200,307),(1,307)])).bounds)
branches=north.buffer(5.0,cap_style="flat",join_style="round").union(
    south.buffer(4.0,cap_style="flat",join_style="round")
).intersection(crop)
# Digitized curb-cut extents. The cut into the parcel is clipped to its own
# mesh so existing on-site asphalt and new road asphalt do not double up.
drives=[
    Polygon(from_pixels([(71,74),(100,75),(118,88),(99,108),(74,109),(62,95)])),
    Polygon(from_pixels([(172,211),(181,201),(215,222),(230,235),(213,250),(189,239)])),
]
parcel_polygon=Polygon(json.loads((SITE/"parcel_boundaries_campus_xy.geojson").read_text())["features"][0]["geometry"]["coordinates"][0])
outline=union_all([trunk_poly,branches,*drives]).difference(parcel_polygon)
# Use a grid to keep triangles short through road bends and vertical curves.
xmin,ymin,xmax,ymax=outline.bounds
step=1.6
x,y=np.meshgrid(np.arange(xmin,xmax,step),np.arange(ymin,ymax,step))
cells=box(x.ravel(),y.ravel(),x.ravel()+step,y.ravel()+step)
cell_tree=STRtree(cells)
points_xy=[]
key_to_index={}
faces=[]
for index in cell_tree.query(outline,predicate="intersects"):
    cut=outline.intersection(cells[index])
    if cut.area<=1e-9:
        continue
    for f in constrained_delaunay_triangles(cut).geoms:
        v=np.array(f.exterior.coords[:-1])
        if np.linalg.det(v[1:]-v[:1])<0:
            v=v[::-1]
        indices=[]
        for xy in v:
            key=tuple(np.round(xy,6))
            if key not in key_to_index:
                key_to_index[key]=len(points_xy)
                points_xy.append(key)
            indices.append(key_to_index[key])
        if len(set(indices))==3:
            faces.append(indices)

xy=np.array(points_xy)
cloud=np.load(WORK/"lidar/196-usgs-2018-connector.npz")["points"]
cloud=cloud[cloud[:,3]==2]
ground_tree=cKDTree(project_geo(cloud[:,0],cloud[:,1]))
distance,indices=ground_tree.query(xy,k=12)
surface_z=np.median(cloud[indices,2],axis=1)-218.78
# Blend continuously from the actual crown/crossfall at the approved end.
long=(xy-center)@tangent
across=(xy-center)@normal
sample_t=(seam[:,:2]-center)@normal
exact_z=np.interp(across,sample_t,seam[:,2])
weight=smooth(long/20)
surface_z=surface_z*weight+exact_z*(1-weight)
# Use the parcel mesh itself at the shared access edge. Heights are
# interpolated within the Faith parcel triangles rather than resampled.
p_xyz=np.array(parcel["vertices"])
setbacks=np.array([parcel_polygon.boundary.distance(g) for g in points(xy)])
close=(setbacks<2.5)&(xy[:,1]>2080)
p_tri=p_xyz[np.array(parcel["faces"])]
valid=np.abs(np.linalg.det(p_tri[:,1:,:2]-p_tri[:,:1,:2]))>1e-7
p_tri=p_tri[valid]
p_planes=np.linalg.solve(p_tri[:,1:,:2]-p_tri[:,:1,:2],(p_tri[:,1:,2]-p_tri[:,:1,2])[:,:,None]).squeeze(-1)
p_constant=p_tri[:,0,2]-(p_planes*p_tri[:,0,:2]).sum(axis=1)
p_faces=STRtree(polygons(p_tri[:,:,:2]))
boundary=parcel_polygon.boundary
closest=points([tuple(boundary.interpolate(boundary.project(pt)).coords[0]) for pt in points(xy[close])])
near=p_faces.nearest(closest)
edge_points=np.array([tuple(pt.coords[0]) for pt in closest])
edge_z=(p_planes[near]*edge_points).sum(axis=1)+p_constant[near]-1
edge_weight=1-smooth(setbacks[close]/2.5)
surface_z[close]=edge_z*edge_weight+surface_z[close]*(1-edge_weight)
output={
    "source_candidate_sha256":"f8b9779f74ca730e3ecae53dd2cc9ff023934fbd8ea8d6fee6d0a224cd920a70",
    "local_vertical_delta_m":-1.0,"tie_elev_m":218.78,
    "road_geometry":{"vertices":np.column_stack((xy,surface_z)).tolist(),"faces":faces},
    "verification_inputs":{"existing_seam_vertices":seam.tolist(),"curb_cut_boundaries_campus_xy_m":[list(g.exterior.coords) for g in drives],
         "nearest_lidar_12th_percentiles_m":np.percentile(distance[:,-1],[50,95,100]).tolist(),
         "road_area_m2":outline.area,"built_road_centerline_m":trunk.length},
    "limits":"Trial asphalt mesh. No surveyed height, decorative road markings or curb reconstruction is claimed. Median widths and curb-cut edge traces are approximate. The 1 m trial shift uses local LiDAR seam and independent patio ties.",
}
(WORK/"faith-connector-r2-proposal.json").write_text(json.dumps(output,separators=(",",":")))
print(len(xy),len(faces),output["verification_inputs"])
