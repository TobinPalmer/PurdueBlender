"""Register the public Fairway site-plan illustration to retained roof and trench controls."""
import json
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw
from shapely.geometry import LineString,Point,Polygon

WORK=Path(__file__).parent
DIR=WORK/"fairway_county/project-page"
ORIGIN=json.loads((WORK.parents[1]/"modular/manifest.json").read_text())["origin"]
EXTENT=json.loads((WORK/"county-ortho/206-county-true-2025.json").read_text())["extent"]
PLAN_CONTROLS=np.array([(300,442),(362,405),(447,547),(387,583)])
ORTHO_CONTROL_PIXELS=np.array([(393,421),(519,363),(698,583),(560,640)])
# Candidate outer structure limits from the darker proposed-work polygon;
# shared edge ties to retained structure along northwest–southeast joint.
PLAN_ADDITION=np.array([(412,487),(446,466),(463,399),(530,417),(507,512),(450,547)])
PHOTO_TRENCH_AXES=np.array([(712,355),(849,382),(801,528),(686,576)])

def world(u):
    x,y=(np.asarray(u)/1050).T
    lon=EXTENT["xmin"]+x*(EXTENT["xmax"]-EXTENT["xmin"])
    lat=EXTENT["ymax"]-y*(EXTENT["ymax"]-EXTENT["ymin"])
    return np.column_stack(((lon-ORIGIN["lon"])*ORIGIN["longitude_to_meters"],
                            (lat-ORIGIN["lat"])*ORIGIN["latitude_to_meters"]))

def pixel(q):
    x,y=q
    lon=ORIGIN["lon"]+x/ORIGIN["longitude_to_meters"]
    lat=ORIGIN["lat"]+y/ORIGIN["latitude_to_meters"]
    return ((lon-EXTENT["xmin"])/(EXTENT["xmax"]-EXTENT["xmin"])*1050,
            (EXTENT["ymax"]-lat)/(EXTENT["ymax"]-EXTENT["ymin"])*1050)

def fit(src,dst):
    x,y=src.T
    y=-y
    mat=np.column_stack((np.r_[x,y],np.r_[-y,x],np.r_[np.ones(len(x)),np.zeros(len(x))],
                         np.r_[np.zeros(len(x)),np.ones(len(x))]))
    params=np.linalg.lstsq(mat,np.r_[dst[:,0],dst[:,1]],rcond=None)[0]
    a,b,c,d=params
    linear=np.array([[a,-b],[b,a]])
    return linear @ np.diag((1,-1)),np.array([c,d])

control=world(ORTHO_CONTROL_PIXELS)
R,t=fit(PLAN_CONTROLS,control)
residual=PLAN_CONTROLS @ R.T+t-control
addition=PLAN_ADDITION @ R.T+t
trench=world(PHOTO_TRENCH_AXES)
line=LineString(addition[1:5])
uncertainty=[]
for i in range(len(PLAN_CONTROLS)):
    mask=np.arange(len(PLAN_CONTROLS))!=i
    trial,translation=fit(PLAN_CONTROLS[mask],control[mask])
    uncertainty.append(float(np.linalg.norm((PLAN_ADDITION @ trial.T+translation)-addition,axis=1).max()))
result={
    "map_source":"2025 Tippecanoe County Aerial2025_TrueCertifiedWGS84 206",
    "plan_source":"https://purduebyx.com/wp-content/uploads/2026/01/parking.png",
    "main_building_plan_control_px":PLAN_CONTROLS.tolist(),
    "main_building_county_roof_control_px":ORTHO_CONTROL_PIXELS.tolist(),
    "addition_outline_plan_px":PLAN_ADDITION.tolist(),
    "proposed_outline_campus_xy_m":addition.round(3).tolist(),
    "estimated_outline_area_m2":round(Polygon(addition).area,2),
    "metres_per_plan_pixel":float(np.linalg.norm(R[:,0])),
    "retained_control_residuals_m":np.linalg.norm(residual,axis=1).round(3).tolist(),
    "leave_one_out_max_addition_vertex_delta_m":uncertainty,
    "nearest_trench_axis_distance_m":[round(line.distance(Point(v)),3) for v in trench],
    "phase_and_lims":"Owner schematic rendering of site and floor plans. This similarity uses approximate roof corners as proxies for wall corners. Construction trench axes are intermediate works; no point is a surveyed as-built wall tie.",
}
(DIR/"plan-registration.json").write_text(json.dumps(result,indent=2)+"\n")
im=Image.open(WORK/"county-ortho/206-county-true-2025.png").convert("RGB")
d=ImageDraw.Draw(im)
d.line([pixel(q) for q in [*addition,addition[0]]],fill="#47faea",width=4)
d.line([pixel(q) for q in trench],fill="#f9cc4a",width=4)
d.polygon([pixel(q) for q in PLAN_CONTROLS @ R.T+t],outline="#f38dff",width=3)
im.save(DIR/"plan-registration-overlay.jpg")
print(json.dumps(result,indent=2))
