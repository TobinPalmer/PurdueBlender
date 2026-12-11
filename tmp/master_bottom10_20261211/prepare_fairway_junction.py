"""Register and prepare the public Fairway plan's addition for a master-only trial."""
import json
from pathlib import Path

import numpy as np
from shapely import box, constrained_delaunay_triangles, distance, points, polygons, union_all
from shapely.geometry import Point, Polygon
from shapely.ops import nearest_points
from shapely.strtree import STRtree

WORK=Path(__file__).parent
plan=json.loads((WORK/"fairway_county/project-page/plan-registration.json").read_text())
outline=np.array(plan["proposed_outline_campus_xy_m"])
index=json.loads((WORK/"graded-world_triangles_index.json").read_text())
assert index["master_sha256"]=="aee8445996f09f945210c3148e39f4960f0d59aee6d6b15a06d18dd95987ca5e"
id=next(r["id"] for r in index["objects"] if r["building"]=="206" and r["name"]=="FCH_Exterior_Masonry")
with np.load(WORK/"graded-world_triangles.npz") as arrays:
    xy=arrays[id][:,:,:2]
    roof_id=next(r["id"] for r in index["objects"] if r["building"]=="206" and r["name"]=="FCH_Roof_Dormers_RTUs")
    old_roof=arrays[roof_id].astype(float)
keep=np.abs(np.linalg.det(xy[:,1:]-xy[:,:1]))>1e-6
masonry=union_all(polygons(xy[keep]))

# Reconcile the plan's shared wall with the saved masonry instead of
# leaving a visible gap where schematic site-plan and eave controls differ.
snaps=[]
for i in (0,len(outline)-1):
    a=Point(outline[i])
    b=nearest_points(a,masonry)[1]
    assert a.distance(b)<.8
    snaps.append({"vertex_index":i,"delta_m":a.distance(b),"target_xy_m":list(b.coords[0])})
    outline[i]=np.array(b.coords[0])
footprint=Polygon(outline)
assert footprint.is_valid and footprint.area>380
roof_outline=footprint.buffer(.34,join_style="mitre")
edges=old_roof[:,1:,:2]-old_roof[:,:1,:2]
up=np.linalg.det(edges)>1e-7
old_roof=old_roof[up]
old_shapes=polygons(old_roof[:,:,:2])
old_index=STRtree(old_shapes)
old_surface=union_all(old_shapes)
roof_seam=old_surface.boundary.intersection(roof_outline)
assert roof_seam.length>10
trimmed=roof_outline.difference(old_surface)
if trimmed.geom_type=="MultiPolygon":
    trimmed=max(trimmed.geoms,key=lambda p:p.area)
assert trimmed.geom_type=="Polygon"
slopes=np.linalg.solve(edges[up],(old_roof[:,1:,2]-old_roof[:,:1,2])[:,:,None]).squeeze(-1)
xmin,ymin,xmax,ymax=trimmed.bounds
step=.65
x,y=np.meshgrid(np.arange(xmin,xmax,step),np.arange(ymin,ymax,step))
cells=box(x.ravel(),y.ravel(),x.ravel()+step,y.ravel()+step)
tree=STRtree(cells)
lut={}
roof_v=[]
roof_f=[]
for n in tree.query(trimmed,predicate="intersects"):
    clipped=trimmed.intersection(cells[n])
    if clipped.area<=1e-9:
        continue
    for f in constrained_delaunay_triangles(clipped).geoms:
        corners=np.array(f.exterior.coords[:-1])
        if np.linalg.det(corners[1:]-corners[:1])<0:
            corners=corners[::-1]
        face=[]
        for v in corners:
            key=tuple(np.round(v,5))
            if key not in lut:
                lut[key]=len(roof_v)
                roof_v.append(key)
            face.append(lut[key])
        if len(set(face))==3:
            roof_f.append(face)
roof_xy=np.array(roof_v)
# Hipped form comes from the owner rendering. The exact eave height and
# pitch are trial values set to the visible relationship with the old roof.
eave=9.25
rise=np.minimum(4.15,distance(points(roof_xy),roof_outline.boundary)*.70)
roof_z=eave+rise
for i,v in enumerate(roof_xy):
    location=Point(v)
    gap=roof_seam.distance(location)
    if gap>=2.25:
        continue
    match=nearest_points(location,roof_seam)[1]
    xy_match=np.array(match.coords[0])
    choices=old_index.query(match.buffer(.00003),predicate="intersects")
    assert len(choices)
    z=max(old_roof[j,0,2]+(xy_match-old_roof[j,0,:2])@slopes[j] for j in choices)
    w=gap/2.25
    w=w*w*(3-2*w)
    roof_z[i]=z*(1-w)+roof_z[i]*w
out={
    "baseline_sha256":index["master_sha256"],
    "source_plan":plan["plan_source"],
    "source_drawings_review":"fairway_drawings_review/report.md",
    "retained_shell_join":snaps,
    "wall_outlines_m":outline.tolist(),
    "base_z_m":0.0,"story_planes_m":[0.0,3.15,6.3,9.25],
    "roof":{"vertices":np.column_stack((roof_xy,roof_z)).tolist(),"faces":roof_f},
    "wall_area_m2":footprint.area,
    "roof_seam_xy_m":[list(part.coords) for part in getattr(roof_seam,"geoms",[roof_seam]) if part.geom_type=="LineString"],
    "roof_plan_overlap_removed_m2":roof_outline.intersection(old_surface).area,
    "top_eave_z_m_approx":eave,"ridge_max_z_m_approx":float(roof_z.max()),
    "limits":"Trial exterior from the public project plan and design renders. The eave and roof heights, illustrative window spacing and façade detail are not surveyed. The approved established structure and interiors stay linked and unmodified.",
}
(WORK/"fairway-junction-proposal.json").write_text(json.dumps(out,separators=(",",":"))+"\n")
print("wing area",footprint.area,"join",snaps,"highest roof",out["ridge_max_z_m_approx"])
