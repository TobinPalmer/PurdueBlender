"""Grade frozen Bailey Hall r05 with independent geometry and view evidence."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

out=Path(__file__).resolve().parent
root=out.parent
name="massing_ralph_bettye_bailey_hall_406c4db"
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--evidence",type=Path,default=root/"r05")
parser.add_argument("--asset",type=Path)
parser.add_argument("--sources",type=Path,default=Path("audit")/name/"second_pass/sources")
args=parser.parse_args()

def load(p):
    return json.loads(p.read_text(encoding="utf-8"))

asset=args.asset or args.evidence/(name+".blend")
sha=hashlib.sha256(asset.read_bytes()).hexdigest()
checked=load(out/"reopen.json")
assert sha==checked["asset_sha256"]==load(args.evidence/"reopen_report.json")["sha256"]=="9ee7bbc8c2b506d77d5ee90563b861f12eb12bb221fefbc3219b4effb8b83636"
assert checked["blender"]=="5.3.0" and checked["root_identity"] and checked["active_mesh_count"]==275
assert not any(checked[k] for k in ("empty_meshes","missing_materials","linked_libraries","unpacked_external_images"))
assert checked["official_gis_fid411"]["vertices"]==22 and checked["official_gis_fid411"]["max_xy_offset_m"]<.001
stations=[s for flight in checked["stair_samples"].values() for s in flight]
assert len(stations)==48 and all(s["tread"] and not s["headroom"] and abs(s["tread"]["position_m"][2]-s["expected_z"])<.005 for s in stations)
assert all(x["masonry_hit"] is None for x in checked["route_samples"].values())
renders=args.evidence/"renders"
views=[]
for file in sorted(renders.glob("*.jpg")):
    with Image.open(file) as picture:
        picture.verify()
    views.append(file.name)

def sheet(name,rows):
    w,h=625,350
    canvas=Image.new("RGB",(w*2,h*len(rows)),"#edf0f1")
    d=ImageDraw.Draw(canvas)
    for i,(title,src,model) in enumerate(rows):
        for j,(label,p) in enumerate((("SOURCE",src),("R05",model))):
            x,y=j*w,i*h
            d.text((x+8,y+7),f"{label} | {title}",fill="#152127")
            with Image.open(p) as image:
                pic=ImageOps.contain(image.convert("RGB"),(w-18,h-34))
            canvas.paste(pic,(x+(w-pic.width)//2,y+23+(h-23-pic.height)//2))
    canvas.save(out/name,quality=92)
s=args.sources
sheet("exterior_comparison.jpg",[
    ("West entry and switchback ramp",s/"P1_oep_west_south_2026.jpg",renders/"02_west_entrance.jpg"),
    ("North glass, insignia and masonry",s/"P4_purdue_lib304_north_frontal.jpg",renders/"03_north_curtainwall.jpg"),
    ("South second-floor windows",s/"D4_igio_lossless_south_f2_windows_and_se_ahu.jpg",renders/"04_south_canopy.jpg"),
    ("Roof envelope and southeast well",s/"A1_igio_2023_aerial_6in.jpg",renders/"06_roof_and_ahu.jpg"),
])
sheet("interior_comparison.jpg",[
    ("First-floor program and circulation",root/"D8_floor1_calibrated_interior_layout_diagram.jpg",renders/"14_first_floor_cutaway.jpg"),
    ("Hazleton stair and north glass",root/"P11_pmo_north_curtainwall_glazing_interior_hero.jpg",renders/"08_hazleton_stair.jpg"),
    ("Smith rehearsal fit-out and sound panels",root/"P12_pmo_smith_rehearsal_lr1_interior_west.jpg",renders/"09_smith_rehearsal.jpg"),
])
def award(maximum,points,finding,sources,models):
    assert 0<=points<=maximum and all(file in views for file in models)
    return {"max":maximum,"awarded":points,"deducted":round(maximum-points,2),"finding":finding,
            "source_ids":sources,"model_views":["renders/"+file for file in models]}

ext={
    "windows_and_openings":award(3,2.66,"The 9 by 8 northern curtain wall and three added flush south windows read in the exact views. The west window family is coherent. Close, current east and notch elevations remain sparse.",["P1","P4","P5","D2","D4"],["02_west_entrance.jpg","03_north_curtainwall.jpg","04_south_canopy.jpg","05_east_high_bay.jpg"]),
    "signature_architecture":award(2.5,2.31,"The modeled switchback ramp, entrance planters, canopy and note displays correct prominent earlier omissions. Sculpture relief, railing detail and fine landscape edges remain simplified.",["P1","P2","P4","P7","D3"],["01_northwest_hero.jpg","02_west_entrance.jpg","03_north_curtainwall.jpg"]),
    "proportions_massing_roof":award(2,1.90,"The C-plan, Smith high bay and stepped roof read correctly. The four-fan mechanical unit, well and basic drainage forms are modeled. Roof surface seams, drainage detailing and service fittings remain approximate.",["A1","D1","D4","D5","G2"],["01_northwest_hero.jpg","05_east_high_bay.jpg","06_roof_and_ahu.jpg"]),
    "materials_and_colour":award(1.5,1.23,"Material families read clearly and the white membrane is corrected. The model’s brick reads muted and the front glass transmits light more evenly than the strongly reflective real window walls in daylight.",["P1","P4","P5","A1"],["02_west_entrance.jpg","03_north_curtainwall.jpg","06_roof_and_ahu.jpg"]),
    "whole_building_consistency":award(1,.79,"North, west, east, south and roof captures are coherent. The east and notch remain weakly documented and the close west entrance camera leaves some of the extended switchback outside the frame.",["P1","P4","P5","A1","D4"],["01_northwest_hero.jpg","02_west_entrance.jpg","03_north_curtainwall.jpg","04_south_canopy.jpg","05_east_high_bay.jpg","06_roof_and_ahu.jpg"]),
}
interior={
    "floor_levels_slabs_stairs":award(3,2.64,"Both datum levels and the West and South threshold transitions are represented. Forty-eight stair tread and headroom stations pass in two switchbacks. Secondary connections and actual second-floor partitions have incomplete evidence.",["P3","P11","P14","D8","D9"],["07_deufel_lobby.jpg","08_hazleton_stair.jpg","14_first_floor_cutaway.jpg"]),
    "evidence_based_layout":award(3,2.35,"The first-floor lobby, principal hall, lounge and named rehearsal zones follow the registered plan broadly. Minor support rooms and exact upper-floor office/practice layout remain estimated. The supplied renders concentrate on the first floor.",["P3","D8","D9","H4"],["07_deufel_lobby.jpg","12_stewart_lounge.jpg","13_history_gallery.jpg","14_first_floor_cutaway.jpg"]),
    "signature_interior":award(2,1.80,"The lobby, Hazleton stair, reception desk and materially distinct rehearsal rooms are recognizable. Generic piano and riser geometry and simplified donor, music history and trophy displays leave recognizable detail out.",["P11","P12","P14","P15","P16"],["07_deufel_lobby.jpg","07a_reception_desk.jpg","08_hazleton_stair.jpg","09_smith_rehearsal.jpg","10_rohrman_rehearsal.jpg","11_luhman_handbells.jpg","13_history_gallery.jpg"]),
    "materials_ceilings_and_glazing":award(2,1.55,"Glass, plaster, acoustic panels, troffers and wood/metal families capture major finishes. Rehearsal floors, furnishings and exposed window reveals remain uniform or stylized compared with the available photo and walkthrough evidence.",["P11","P12","P14","P15","P16"],["07_deufel_lobby.jpg","09_smith_rehearsal.jpg","10_rohrman_rehearsal.jpg","11_luhman_handbells.jpg","12_stewart_lounge.jpg"]),
}
def total(criteria):
    return round(sum(item["awarded"] for item in criteria.values()),2)
def gate(status,evidence):
    return {"status":status,"evidence":evidence}
gates={
    "identity":gate("pass","Source FID, exact SHA-256, scene, identity root and export collection verified."),
    "reference_coverage":gate("fail","Current close east and notch exterior photos and detailed current second-floor room plan and photos remain unavailable."),
    "no_unresolved_material_discrepancy":gate("fail","Gloss and daylight glazing, upper and service rooms, music fixtures and display finish remain incomplete or approximate."),
    "reopen":gate("pass","Independent exact Blender 5.3.0 reopen with 275 active meshes."),
    "collection":gate("pass","Expected local asset and identity root."),
    "portability":gate("pass","No unpacked external images, linked libraries, empty meshes or missing materials."),
    "no_footprint_regression":gate("pass","All 22 source footprint vertices match within 0.000068 m in XY under the project transform. External paving and roof equipment extend the aggregate bounds."),
}
result={"building_id":name,"building_name":"Ralph & Bettye Bailey Hall","rank":44,"revision":"r05",
 "asset_path":"modular/buildings/"+name+".blend","asset_sha256":sha,"review_type":"primary",
 "reviewer":"Independent Codex second-pass reviewer","review_mode":"exterior_and_interior","mode":"exterior_and_interior",
 "reviewed_at":datetime.now(timezone.utc).isoformat(timespec="seconds"),"score":total(ext),"exterior_score":total(ext),
 "exterior_accepted_10":False,"max_score":10.0,"criteria":ext,"interior_score":total(interior),"interior_status":"partial",
 "interior":{"score":total(interior),"max_score":10.0,"scored":True,"status":"partial","criteria":interior},
 "gates":gates,"failed_gates":[key for key,item in gates.items() if item["status"]=="fail"],
 "reviewed_views":["renders/"+n for n in views],"notes":"review.md","reopen":"reopen.json","acceptance_threshold":10.0,"accepted":False,"overall_accepted":False}
(out/"result.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
print("Bailey r05",result["exterior_score"],result["interior_score"],len(views))
