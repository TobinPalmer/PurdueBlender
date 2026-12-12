"""Verify the exact PGSC r04 basement changes and total the follow-up grades."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

out=Path(__file__).resolve().parent
root=out.parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--asset",type=Path,default=root/"r04/massing_purdue_graduate_student_center_af9c5c7.blend")
parser.add_argument("--renders",type=Path,default=root/"r04/inside")
parser.add_argument("--prior",type=Path,default=root/"review_r03")
parser.add_argument("--sources",type=Path,default=root/"review_r02/sources")
args=parser.parse_args()

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

digest=hashlib.sha256(args.asset.read_bytes()).hexdigest()
reopen=load(out/"reopen.json")
base=load(args.prior/"reopen.json")
summary=load(args.prior/"result.json")
assert digest==reopen["asset_sha256"]=="e0390b53083f491005a41c60758b29ff76d6dc31335aa6a37daf1943782807d1"
assert reopen["blender"]=="5.3.0" and reopen["active_meshes"]==84 and reopen["root_identity"]
assert base["asset_sha256"]==summary["asset_sha256"]
assert all(base[k]==reopen[k] for k in ("shell_fingerprints","floor_plate_probes","fid526_retained_base_vertices_max_distance_m"))
assert reopen["active_bounds_m"][:2]==base["active_bounds_m"][:2]
assert not any(reopen[k] for k in ("empty_meshes","missing_materials","unpacked_images","linked_libraries"))
assert len(reopen["basement_stair_points"])==60
assert all(s["tread"] and abs(s["tread"]["hit_m"][2]-s["target_z"])<.002 and s["headroom"] is None for s in reopen["basement_stair_points"])
access=reopen["basement_access"]
assert access["upper_approach"]["hit_m"][2]==.03
assert all(access[k]["hit_m"][2]==-3.4 for k in ("lower_landing","study_floor_south","study_floor_north"))
assert access["study_door_passage"] is None and access["return_lane_passage"] is None
assert round(abs(access["stair_width_edge_return"]["hit_m"][0]-access["wall_width_edge_return"]["hit_m"][0]),2)==.40
meta=load(args.renders/"render_meta.json")
assert meta["sha256"]==digest
views=[]
for name in meta["views"]:
    with Image.open(args.renders/(name+".jpg")) as img:
        img.verify()
    views.append("inside/"+name+".jpg")

w,h=630,355
canvas=Image.new("RGB",(w*2,h*2),"#edf0f1")
draw=ImageDraw.Draw(canvas)
for j,(title,source,model) in enumerate((("Study room", "basement-study-area-1-1.jpg","study_area.jpg"),
                                          ("Study room exit", "basement-study-area-2-1.jpg","study_exit.jpg"))):
    for i,(file,label) in enumerate(((args.sources/source,"SOURCE"),(args.renders/model,"R04"))):
        x,y=i*w,j*h
        draw.text((x+8,y+6),f"{label} | {title}",fill="#152127")
        with Image.open(file) as image:
            panel=ImageOps.contain(image.convert("RGB"),(w-15,h-33))
        canvas.paste(panel,(x+(w-panel.width)//2,y+23+(h-23-panel.height)//2))
canvas.save(out/"basement_comparison.jpg",quality=91)

interior=summary["interior"]["criteria"]
for key,score,finding,model_views in (
    ("floor_levels_slabs_stairs",2.40,"Estimated basement datum and 20-tread stair now exist. Sixty tread and headroom samples, upper and lower approaches, study floor and door clearance pass. The return beside the lower stair is only about 0.40 m wide in the modeled geometry.","inside/stair.jpg inside/study_area.jpg inside/study_exit.jpg"),
    ("evidence_based_layout",2.16,"The documented windowless study room is now represented. Its precise depth, size, location and staircase remain estimated, and present-day room layout sources are incomplete.","inside/study_area.jpg inside/study_exit.jpg"),
    ("signature_interior",1.53,"Study tables, teal chairs, painted Purdue lettering and exposed linear lighting capture some visible lower-room features. The large train mural and exact study fittings are absent.","inside/study_area.jpg inside/study_exit.jpg"),
    ("materials_ceilings_and_glazing",1.23,"The slate-colored floor, darker beams and pale walls approximate the broad palette. The real room’s tracked carpet pattern, masonry joints, gold cove details and wall equipment remain simplified.","inside/study_area.jpg inside/study_exit.jpg"),
):
    item=interior[key]
    item.update(awarded=score,deducted=round(item["max"]-score,2),finding=finding,model_views=model_views.split())
    item["source_ids"]=list(dict.fromkeys(item["source_ids"]+["Purdue OGSPS basement study area photos"]))
score=round(sum(c["awarded"] for c in interior.values()),2)
summary.update(asset_sha256=digest,revision="r04",reviewed_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
  interior_score=score,reviewed_views=views,
  inherited_exterior_review="All 24 r03 exterior geometry, UV and material fingerprints match, and the XY envelope is retained.",
  inherited_ground_review="R03 exact interior renders and photo comparisons carry forward for the unchanged ground-floor room fit-outs.")
summary["interior"]["score"]=score
summary["gates"]["reopen"]["evidence"]="Independent exact Blender 5.3.0 reopen with 84 active material-assigned meshes."
summary["gates"]["no_footprint_regression"]["evidence"]="All exterior fingerprints, retained FID 526 samples and horizontal bounds match r03. Below-grade bounds expand for the study and stair."
summary["gates"]["reference_coverage"]["evidence"]="No current room-scale plan or documented Basement dimensions, stair geometry, or current detailed south and garage-side exterior appearances."
summary["gates"]["no_unresolved_material_discrepancy"]["evidence"]="Basement study and stair are now represented, but the roughly 0.40 m modeled return path, omitted mural and simplified above-grade room fit-out remain unresolved."
(out/"result.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
print("PGSC r04",summary["exterior_score"],summary["interior_score"])
