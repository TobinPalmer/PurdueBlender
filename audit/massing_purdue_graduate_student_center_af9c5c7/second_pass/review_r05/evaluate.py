"""Verify the exact PGSC r05 basement stair relocation and focused follow-up grade."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

out=Path(__file__).resolve().parent
root=out.parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--asset",type=Path,default=root/"r05/massing_purdue_graduate_student_center_af9c5c7.blend")
parser.add_argument("--renders",type=Path,default=root/"r05/inside")
parser.add_argument("--prior",type=Path,default=root/"review_r04")
parser.add_argument("--prior-renders",type=Path,default=root/"r04/inside")
args=parser.parse_args()

def load(p):
    return json.loads(p.read_text(encoding="utf-8"))

digest=hashlib.sha256(args.asset.read_bytes()).hexdigest()
current=load(out/"reopen.json")
previous=load(args.prior/"reopen.json")
result=load(args.prior/"result.json")
assert digest==current["asset_sha256"]=="ed33ed05766b88f0f192a96cb974318e14d3eb9ccb037f1af09796220fcc59f2"
assert previous["asset_sha256"]==result["asset_sha256"]
assert current["blender"]=="5.3.0" and current["active_meshes"]==84
assert all(current[k]==previous[k] for k in ("shell_fingerprints","floor_plate_probes","active_bounds_m","fid526_retained_base_vertices_max_distance_m"))
assert not any(current[k] for k in ("empty_meshes","missing_materials","unpacked_images","linked_libraries"))
stations=current["basement_stair_points"]
assert len(stations)==60 and all(station["tread"] and station["headroom"] is None and abs(station["tread"]["hit_m"][2]-station["target_z"])<.002 for station in stations)
access=current["basement_access"]
assert all(access[key] is None for key in ("study_door_passage","return_lane_passage"))
assert access["upper_approach"]["hit_m"][2]==.03
assert all(access[key]["hit_m"][2]==-3.4 for key in ("lower_landing","study_floor_south","study_floor_north"))
assert all(row["hit_m"][2]==-3.4 for row in current["return_floor"].values())
def width(checks):
    return round(abs(checks["stair_width_edge_return"]["hit_m"][0]-checks["wall_width_edge_return"]["hit_m"][0]),2)
assert width(access)==.93 and width(previous["basement_access"])==.40
now_meta=load(args.renders/"render_meta.json")
assert now_meta["sha256"]==digest
views=[]
for name in now_meta["views"]:
    filename=name+".jpg"
    with Image.open(args.renders/filename) as image:
        image.verify()
    views.append("inside/"+filename)
w,h=635,355
sheet=Image.new("RGB",(w*2,h*2),"#edf0f1")
label=ImageDraw.Draw(sheet)
for row,name in enumerate(("stair","study_exit")):
    for col,(directory,rev) in enumerate(((args.prior_renders,"R04"),(args.renders,"R05"))):
        x,y=col*w,row*h
        label.text((x+8,y+6),f"{rev} | {name.replace('_',' ')}",fill="#152127")
        with Image.open(directory/(name+".jpg")) as render:
            picture=ImageOps.contain(render.convert("RGB"),(w-17,h-32))
        sheet.paste(picture,(x+(w-picture.width)//2,y+23+(h-23-picture.height)//2))
sheet.save(out/"basement_comparison.jpg",quality=91)

c=result["interior"]["criteria"]["floor_levels_slabs_stairs"]
c.update(awarded=2.60,deducted=.40,finding="The 20-tread basement stair matches all 60 down and up checks. The lower return now opens with approximately 0.93 m between modeled surfaces and continuous sampled floor to the study doorway. Actual existing stair dimensions and Basement setting remain estimated.")
score=round(sum(item["awarded"] for item in result["interior"]["criteria"].values()),2)
result.update(asset_sha256=digest,revision="r05",reviewed_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    interior_score=score,reviewed_views=views,
    inherited_exterior_review="All 24 exact r04 shell geometry, UV and material fingerprints match r05.")
result["interior"]["score"]=score
result["gates"]["no_footprint_regression"]["evidence"]="All 24 exterior mesh fingerprints, asset bounds and FID wall positions match exact r04."
result["gates"]["no_unresolved_material_discrepancy"]["evidence"]="The modeled lower return is widened. The basement mural, room fit-out and exact sizes still differ from or lack confirmation in the available sources."
(out/"result.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
print("PGSC r05",result["exterior_score"],score)
