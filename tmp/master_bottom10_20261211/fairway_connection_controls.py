"""Transfer approximate design passage positions to the staged shared edge."""
import json
from pathlib import Path
import numpy as np

W=Path(__file__).parent
p=json.loads((W/"fairway-junction-proposal.json").read_text())
edge=np.asarray([r["target_xy_m"] for r in p["retained_shell_join"]])
length=float(np.linalg.norm(edge[1]-edge[0]))
# Approximate pixel picks from the original public plan images. The scale
# conversion is normalized to the staged common edge; wall-face and opening
# dimensions need a resolved design scale, registration and field verification.
controls=[
    ("lower","parking.png",500,[1097,1323],[1102,1131],"Proposed corridor beside the existing stairs at the west end."),
    ("first","floors.png",445,[376,563],[462,477],"Clear passage from the proposed studies corridor through the mailroom."),
    ("second","floors.png",454,[975,1159],[1057,1076],"Clear passage between the proposed studies and the remodeled lounge."),
]
base="https://purduebyx.com/wp-content/uploads/2026/01/"
report=[]
for story,source,y,ends,opening,finding in controls:
    scale=(np.array(opening)-ends[0])/(ends[1]-ends[0])
    coordinates=edge[0]+(edge[1]-edge[0])*scale[:,None]
    report.append({
        "story":story,"source":base+source,"image_horizontal_section_y_px":y,
        "approx_shared_edge_bounds_px":ends,"approx_opening_bounds_px":opening,
        "distance_along_staged_edge_from_courtyard_end_m":(scale*length).round(3).tolist(),
        "approx_opening_campus_xy_m":coordinates.round(3).tolist(),
        "visual_finding":finding,
    })
result={
    "staged_edge_xy_m":edge.tolist(),"staged_length_m":length,"controls":report,
    "limits":"Design paths only. The schematic opening pixels are approximate image readings, and transfer uses the staged, roof-registered edge. Do not infer exact built doors, elevations, or slab/stair alignment. Existing Fairway interior was modeled schematically prior to expansion.",
}
(W/"fairway_connection_design_controls.json").write_text(json.dumps(result,indent=2)+"\n")
print([(r["story"],r["distance_along_staged_edge_from_courtyard_end_m"]) for r in report])
