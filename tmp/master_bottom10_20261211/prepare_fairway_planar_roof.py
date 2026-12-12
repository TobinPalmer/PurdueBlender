"""Generate flat Fairway roof panels from a straight skeleton and fit the retained seam."""
import json
from pathlib import Path

import numpy as np
from py_straight_skeleton import compute_skeleton
from shapely import constrained_delaunay_triangles, get_parts, polygons, union_all
from shapely.geometry import Point, Polygon
from shapely.geometry.polygon import orient
from shapely.strtree import STRtree

W=Path(__file__).parent
j=json.loads((W/"fairway-junction-proposal.json").read_text())
roof=orient(Polygon(j["wall_outlines_m"]).buffer(.34,join_style="mitre"))
origin=np.asarray(roof.centroid.coords[0])
sk=compute_skeleton(exterior=[tuple(np.asarray(v)-origin) for v in list(roof.exterior.coords)[:-1]],holes=[])
with np.load(W/"graded-world_triangles.npz") as a:
    old=a["100"].astype(float)
e=old[:,1:,:2]-old[:,:1,:2]
use=np.linalg.det(e)>1e-7
old=old[use]
old_planes=np.linalg.solve(e[use],(old[:,1:,2]-old[:,:1,2])[:,:,None]).squeeze(-1)
old_xy=polygons(old[:,:,:2])
old_tree=STRtree(old_xy)
old_union=union_all(old_xy)
trimmed=max(get_parts(roof.difference(old_union)),key=lambda p:p.area)
seam=old_union.boundary.intersection(roof)
assert seam.length>10
transition=seam.buffer(1.35,quad_segs=1,join_style="mitre")
pitch=min(.7,4.15/max(n.time for n in sk.nodes))
mesh_points=[]
mesh_faces=[]
by_location={}
outside_area=0.0
strip_area=0.0
panels=[]
for index,face in enumerate(sk.get_faces()):
    nodes=[sk.nodes[i] for i in face[:-1]]
    xy=np.array([[v.position.x,v.position.y] for v in nodes])+origin
    slope_height=np.asarray([n.time*pitch for n in nodes])
    target=Polygon(xy)
    assert target.is_valid
    assert target.area>1e-6
    edge=np.column_stack((xy-origin,np.ones(len(xy))))
    coefficients=np.linalg.lstsq(edge,slope_height,rcond=None)[0]
    assert np.max(np.abs(edge@coefficients-slope_height)) < 1e-4
    remaining=target.intersection(trimmed)
    if remaining.area<1e-8:
        continue
    panels.append(remaining)
    for is_strip,region in ((False,remaining.difference(transition)),(True,remaining.intersection(transition))):
        for piece in get_parts(region):
            if piece.geom_type!="Polygon" or piece.area<1e-8:
                continue
            if is_strip:
                strip_area+=piece.area
            else:
                outside_area+=piece.area
            for tri in constrained_delaunay_triangles(piece).geoms:
                coords=np.array(tri.exterior.coords[:-1])
                if np.linalg.det(coords[1:]-coords[:1])<0:
                    coords=coords[::-1]
                ids=[]
                for pos in coords:
                    k=tuple(np.round(pos,6))
                    height=9.25+float(np.r_[pos-origin,1]@coefficients)
                    pt=Point(pos)
                    if seam.distance(pt)<.00005:
                        candidates=old_tree.query(pt.buffer(.00007))
                        options=[old[i,0,2]+(pos-old[i,0,:2])@old_planes[i] for i in candidates if old_xy[i].distance(pt)<.00007]
                        assert options
                        height=max(options)
                    if k in by_location:
                        assert abs(mesh_points[by_location[k]][2]-height)<.001
                    else:
                        by_location[k]=len(mesh_points)
                        mesh_points.append([*k,height])
                    ids.append(by_location[k])
                if len(set(ids))==3:
                    mesh_faces.append(ids)
assert trimmed.symmetric_difference(union_all(panels)).area<.001
out={"input_sha256":"eb8e3a71a18c871ad387f8f05279c67d0555b5dcb4ad4ece5327859b78f8f3fb",
     "method":"Plane per straight-skeleton face and a 1.35 m transition at the shared retained roof edge.",
     "faces":mesh_faces,"vertices":mesh_points,"core_planar_panel_count":len(panels),
     "core_projected_area_m2":outside_area,"junction_strip_area_m2":strip_area,"pitch_rise_to_run":pitch,
     "roof_seam_xy_m":[list(p.coords) for p in get_parts(seam) if p.geom_type=="LineString"],
     "source_limits":"Provisional roof planes and pitch follow the published pitched-roof design concept. Roof elevations and exact completed breaks remain unverified."
}
(W/"fairway-planar-roof-proposal.json").write_text(json.dumps(out,indent=2)+"\n")
print(len(panels),len(mesh_faces),outside_area,strip_area,len(mesh_points))
