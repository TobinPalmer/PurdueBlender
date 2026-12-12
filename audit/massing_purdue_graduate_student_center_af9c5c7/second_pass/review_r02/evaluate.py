"""Verify and score the exact PGSC r02 visual and geometry review."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

out = Path(__file__).resolve().parent
root=out.parent
asset_id="massing_purdue_graduate_student_center_af9c5c7"
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--asset",type=Path,default=root/"modular"/"buildings"/(asset_id+"_r02_final.blend"))
parser.add_argument("--stage",type=Path,default=root/"audit"/asset_id/"second_pass")
parser.add_argument("--exterior-sources",type=Path,default=Path("audit")/asset_id/"second_pass"/"sources")
args=parser.parse_args()

def load(file):
    return json.loads(file.read_text(encoding="utf-8"))

digest=hashlib.sha256(args.asset.read_bytes()).hexdigest()
reopen=load(out/"reopen.json")
base=load(out/"baseline_reopen.json")
assert digest==reopen["asset_sha256"]=="1a600677440b18174a498e7fe7dc8e0cb49789cffd761aba67d3e6a4ce33f25a"
assert base["asset_sha256"]=="7ed66ddfd4ee563bbc42f99f6354bb9d187aeea9497f32ece8e80ed0abf386c7"
assert reopen["blender"]=="5.3.0" and reopen["root_identity"]
assert all(reopen[key]==base[key] for key in ("shell_fingerprints","active_bounds_m","fid526_retained_base_vertices_max_distance_m"))
assert len(reopen["shell_fingerprints"])==24 and reopen["active_meshes"]==49
assert not any(reopen[k] for k in ("unpacked_images","linked_libraries","missing_materials","empty_meshes"))
floor=reopen["floor_plate_probes"]
assert floor["outside_arcade"] is None and all(v["hit_m"][2]==.03 for k,v in floor.items() if k!="outside_arcade")
assert reopen["door_and_wall_probes"]["lobby_door_to_boardroom"]["hit"]["object"]=="PGSC partition"

inside=args.stage/"r02"/"inside"
model_ext=out/"exterior"
details=out/"detail"
prior_ext=args.stage/"r01"/"exterior"
assert load(inside/"render_meta.json")["sha256"]==digest
assert load(details/"render_settings.json")["asset_sha256"]==digest
assert load(model_ext/"inspection.json")["asset_sha256"]==digest
assert load(prior_ext/"render_meta.json")["asset_sha256"]==base["asset_sha256"]
views=[]
for label,folder,names,ext in (
    ("inside",inside,load(inside/"render_meta.json")["views"],"jpg"),
    ("exterior",model_ext,load(model_ext/"render_settings.json")["cameras"],"png"),
    ("detail",details,load(details/"render_settings.json")["views"],"jpg"),
    ("r01_extent_only",prior_ext,["top"],"jpg"),
):
    for name in names:
        filename=name+"."+ext
        with Image.open(folder/filename) as image:
            image.verify()
        views.append(label+"/"+filename)

def sheet(name,rows):
    w,h=620,350
    composite=Image.new("RGB",(w*2,h*len(rows)),"#edf0f1")
    drawer=ImageDraw.Draw(composite)
    for j,(src,model,title) in enumerate(rows):
        for col,(path,tag) in enumerate(((src,"SOURCE"),(model,"MODEL"))):
            x,y=col*w,j*h
            drawer.text((x+9,y+7),f"{tag} | {title}",fill="#152127")
            if path is None:
                drawer.text((x+38,y+120),"No model view of the basement study area",fill="#152127")
                continue
            with Image.open(path) as image:
                panel=ImageOps.contain(image.convert("RGB"),(w-16,h-36))
            composite.paste(panel,(x+(w-panel.width)//2,y+25+(h-25-panel.height)//2))
    composite.save(out/name,quality=92)

es=args.exterior_sources
sheet("exterior_comparison.jpg",[
    (es/"ref02_purdue_ogsps_pgsc_close_oblique.jpg",details/"front_ref02.jpg","Recessed front, signs, glazing and fascia"),
    (es/"ref01_purdue_ogsps_pgsc_main_wide.jpg",details/"front_eyelevel.jpg","Street frontage and arcade"),
    (es/"ref06_indianamap_leafoff_ortho_closeup.jpg",prior_ext/"top.jpg","Roof plan, r01 view with independently matched shell"),
    (es/"ref12_cso_siteplan_pgsc_garage_ground_cad.jpg",model_ext/"east.png","Garage interface and eastern separation walls"),
])
source=out/"sources"
sheet("interior_comparison.jpg",[
    (source/"room-105-a-and-b-1.jpg",inside/"conference.jpg","Room 105 event space"),
    (source/"room-108-1.jpg",inside/"boardroom.jpg","Room 108 boardroom"),
    (source/"room-112-1.jpg",inside/"meeting_112.jpg","Room 112 meeting room"),
    (source/"the-lounge-1.jpg",inside/"lounge.jpg","Lounge furnishings"),
    (source/"kitchen-1.jpg",inside/"kitchen.jpg","Kitchen"),
    (source/"basement-study-area-1-1.jpg",None,"Basement study area"),
])

def award(maximum,points,finding,sources,model_views):
    assert 0 <= points <= maximum and all(view in views for view in model_views)
    return {"max":maximum,"awarded":points,"deducted":round(maximum-points,2),"finding":finding,
            "source_ids":sources,"model_views":model_views}
exterior={
    "windows_and_openings":award(3,2.61,"The two-by-four entrance grid, double doors, corner glazing, narrow sidelight and two second-bay slit windows align visually. The NW rear opening treatment is schematic. Modern close South detail remains unresolved and the garage plan only supports the hidden faces at the outline level.",
        ["REF-01","REF-02","REF-11","REF-12","PRIOR-SV"],["detail/front_ref02.jpg","detail/front_eyelevel.jpg","exterior/north.png","exterior/south.png"]),
    "signature_architecture":award(2.5,2.17,"The three modeled piers, continuous bands, projecting sign, recessed doors, benches and planters read convincingly. The storefront graphic word-and-photo sequence is not visible through the dark glass. The real fascia continues into shared plaza bays outside the assigned model.",
        ["REF-01","REF-02","REF-03","REF-13","REF-14"],["detail/front_ref02.jpg","detail/front_eyelevel.jpg"]),
    "proportions_massing_roof":award(2,1.87,"The low flat profile and front parapet are coherent against imagery and LiDAR. The visible fascia datum is retained and the recessed wall keeps its documented photo-based shift against GIS. Garage-side surfaces and membrane junctions remain estimates.",
        ["REF-02","REF-06","REF-09","GIS-01"],["exterior/southwest.png","exterior/east.png","r01_extent_only/top.jpg"]),
    "materials_and_colour":award(1.5,1.04,"Soldier/header texture hierarchy, varied brick and bronze frames are evident. The close render uses brighter brick and stronger pale mortar than the darker source and the glazing suppresses the documented graphics. Roof joints and upper interface detail are sparse.",
        ["REF-02","REF-06","REF-11","REF-13"],["detail/front_ref02.jpg","detail/front_eyelevel.jpg","exterior/roof.png"]),
    "whole_building_consistency":award(1,.73,"The exact four cardinal views and measured shell are coherent. The three additional shared arcade bays and garage upper structure are outside the supplied asset. South and garage-edge finish details have weak evidence.",
        ["REF-03","REF-04","REF-06","REF-12","GIS-02"],["exterior/north.png","exterior/south.png","exterior/east.png","exterior/west.png","exterior/southwest.png"]),
}
interior={
    "floor_levels_slabs_stairs":award(3,1.80,"Nine interior floor spots read 0.030 m while the arcade control is clear. The actual Basement Study Area and its floor and stair are absent, so vertical completeness cannot be awarded.",
        ["Purdue OGSPS PGSC building page","GIS-01"],["detail/interior_cutaway.jpg","inside/conference.jpg"]),
    "evidence_based_layout":award(3,1.74,"Reception plus five identifiable rooms occupy the available shell. Large remaining portions of the floor are open with no document-backed circulation, the lobby/boardroom direct transfer hits a partition and the actual room positions are largely inferred.",
        ["Purdue OGSPS PGSC building page","REF-12"],["detail/interior_cutaway.jpg","detail/reception_desk.jpg","inside/boardroom.jpg"]),
    "signature_interior":award(2,1.15,"The curved reception desk and pendants, event room rows, board table, lounge and kitchen cabinets are recognizable. The 105 dividers and AV, lounge distinctive seating and equipment, 108 whiteboard/display, kitchen appliances, and Basement study finish are absent or appreciably simplified.",
        ["Purdue OGSPS room 105, 108, 112, kitchen, lounge and basement photographs"],["detail/reception_desk.jpg","inside/conference.jpg","inside/boardroom.jpg","inside/kitchen.jpg","inside/lounge.jpg","inside/meeting_112.jpg"]),
    "materials_ceilings_and_glazing":award(2,1.01,"Generic light wall and floor fields and furniture block-outs differ from the official carpet patterns, off-white ceiling grids with visible rectangular fixtures, painted accents, display graphics and wood seating.",
        ["Purdue OGSPS room 105, 108, 112, kitchen and lounge photographs"],["inside/conference.jpg","inside/boardroom.jpg","inside/kitchen.jpg","inside/lounge.jpg","inside/meeting_112.jpg"]),
}
def grade(categories):
    return round(sum(v["awarded"] for v in categories.values()),2)
def gate(status,evidence):
    return {"status":status,"evidence":evidence}

gates={
    "identity":gate("pass","Exact SHA, GIS FID 526 and expected scene and collection verified."),
    "reference_coverage":gate("fail","Current close South edge and garage-side finishes, ground-floor partitions and Basement level/circulation geometry remain unverified."),
    "no_unresolved_material_discrepancy":gate("fail","Photo-backed front graphics are dark in exact renders. Basement is absent and public room fit-outs are partial."),
    "reopen":gate("pass","Exact Blender 5.3.0 reopen, 49 active material-assigned meshes."),
    "collection":gate("pass","Expected collection and identity root present."),
    "portability":gate("pass","No unpacked file images, linked Blender libraries, missing materials or empty active meshes."),
    "no_footprint_regression":gate("pass","All 24 exterior mesh/UV/material digests and bounds match r01; preexisting photo-supported departure from the diagram at the street return is retained."),
}
summary={"building_id":asset_id,"building_name":"Purdue Graduate Student Center","rank":42,"revision":"r02",
    "asset_path":"modular/buildings/"+asset_id+".blend","asset_sha256":digest,
    "review_type":"primary","mode":"exterior_and_interior","review_mode":"exterior_and_interior",
    "reviewer":"Independent Codex second-pass reviewer","reviewed_at":datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "score":grade(exterior),"exterior_score":grade(exterior),"exterior_accepted_10":False,"max_score":10.0,
    "criteria":exterior,"interior_score":grade(interior),"interior_status":"partial",
    "interior":{"score":grade(interior),"max_score":10.0,"scored":True,"status":"partial","criteria":interior},
    "gates":gates,"failed_gates":[k for k,v in gates.items() if v["status"]=="fail"],"reviewed_views":views,
    "notes":"review.md","reopen":"reopen.json","acceptance_threshold":10.0,"accepted":False,"overall_accepted":False}
(out/"result.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
print("PGSC r02",summary["exterior_score"],summary["interior_score"],"views",len(views))
