"""Generate shortened fascia prisms where the documented wing covers the old eave."""
import json
from pathlib import Path

from shapely.geometry import MultiPoint, Polygon

W=Path(__file__).parent
plan=json.loads((W/"fairway-junction-proposal.json").read_text())
wing=Polygon(plan["wall_outlines_m"])
components=json.loads((W/"fairway-trim-components.json").read_text())
targets={6666,6678,6810}
modifications=[]
for item in components:
    face_ids=item["face_indices"]
    if face_ids[0] not in targets:
        continue
    assert item["materials"]==["Ext_White_Trim"] and len(face_ids)==6
    z_values=sorted({round(v[2],6) for v in item["vertices"]})
    assert len(z_values)==2
    original=MultiPoint([v[:2] for v in item["vertices"]]).convex_hull
    kept=original.difference(wing)
    assert original.area>kept.area>0
    polys=list(getattr(kept,"geoms",[kept]))
    assert all(p.geom_type=="Polygon" and not p.interiors for p in polys)
    modifications.append({
        "original_faces":face_ids,
        "remaining_outlines":[list(p.exterior.coords)[:-1] for p in polys],
        "retained_elevations_m":z_values,
        "removed_projection_m2":original.area-kept.area,
    })
assert len(modifications)==len(targets)
(W/"fairway-fascia-proposal.json").write_text(json.dumps({
    "parent_sha256":"18f4864384913447b14f57b408bf08cd2e76ffde3c07b50779f42cdc452853ee",
    "approved_trim_components":modifications,
    "scope":"Clip three existing pale trim prisms to the known exterior footprint. Preserve old structure and openings. Smooth the addition roof with marked sharp folds.",
},indent=2)+"\n")
print([round(x["removed_projection_m2"],4) for x in modifications])
