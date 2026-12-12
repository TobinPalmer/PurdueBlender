"""Compare pre-excavation Fairway access pavement against the saved map surfaces."""
import json
from pathlib import Path

import numpy as np
from shapely import polygons, union_all
from shapely.geometry import Polygon

W=Path(__file__).parent
origin=json.loads((W.parents[1]/"modular/manifest.json").read_text())["origin"]
ext=json.loads((W/"206-ortho-2023.json").read_text())["extent"]
# Approximate painted-lot / pavement picks on an 800 px view of the full
# 2023 ortho. This is the primary west access drive and front loop only;
# side bays, islands and back pavement are excluded from the polygon.
outer=[(78,352),(110,348),(151,336),(193,321),(229,318),(253,331),
       (268,369),(292,419),(300,483),(309,515),(341,544),(376,557),
       (415,559),(454,550),(484,530),(509,548),(481,578),(441,594),
       (396,600),(350,587),(314,573),(288,550),(264,515),(248,465),
       (241,432),(224,410),(195,384),(169,371),(144,374),(116,387),(94,402)]
def world(coords):
    xp,yp=np.asarray(coords).T/800
    lon=ext["xmin"]+xp*(ext["xmax"]-ext["xmin"])
    lat=ext["ymax"]-yp*(ext["ymax"]-ext["ymin"])
    return np.column_stack(((lon-origin["lon"])*origin["longitude_to_meters"],
                            (lat-origin["lat"])*origin["latitude_to_meters"]))
outline=Polygon(world(outer))
assert outline.is_valid
index=json.loads((W/"graded-site_triangles_index.json").read_text())
x0,y0,x1,y1=outline.buffer(20).bounds
parts=[]
with np.load(W/"graded-site_triangles.npz") as a:
    for row in index["objects"]:
        name=row["name"]
        if not any(word in name.lower() for word in ("asphalt","drive","parking")):
            continue
        t=a[row["id"]][:,:,:2]
        lo=t.min(axis=1);hi=t.max(axis=1)
        sel=(lo[:,0]<=x1)&(hi[:,0]>=x0)&(lo[:,1]<=y1)&(hi[:,1]>=y0)
        t=t[sel]
        if not len(t):
            continue
        u=t[:,1:,:2]-t[:,:1,:2]
        use=np.abs(np.linalg.det(u))>1e-6
        shape=union_all(polygons(t[use]))
        if not shape.is_empty:
            parts.append((name,shape))
covered=union_all([g.intersection(outline) for _,g in parts])
report={
    "master_sha256":index["master_sha256"],
    "source":"Indiana 2023 georeferenced pre-construction imagery, 206-ortho-2023.json",
    "trace_reference_pixels_800":outer,
    "trace_world_xy_m":world(outer).round(4).tolist(),
    "traced_pavement_m2":outline.area,"modeled_paving_overlap_m2":covered.area,
    "fraction_of_traced_surface_under_modeled_pavement":covered.area/outline.area,
    "pieces":[{"name":n,"intersection_m2":g.intersection(outline).area,
                "separation_m":g.distance(outline)} for n,g in parts],
    "limits":"Approximate trace of west entry and front loop. Positive overlap establishes coverage in this projection, not a vertical connection, as-built access dimensions, or pavement outside the traced area.",
}
(W/"fairway_access_2023_measurement.json").write_text(json.dumps(report,indent=2)+"\n")
print(report["traced_pavement_m2"],report["modeled_paving_overlap_m2"],report["pieces"])
