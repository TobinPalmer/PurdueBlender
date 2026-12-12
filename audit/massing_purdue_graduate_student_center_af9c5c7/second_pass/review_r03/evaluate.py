"""Verify the focused PGSC r03 review and total the independent awards."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

out=Path(__file__).resolve().parent
root=out.parent
building="massing_purdue_graduate_student_center_af9c5c7"
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--asset",type=Path,default=root/"modular/buildings"/(building+"_r03.blend"))
parser.add_argument("--inside",type=Path,default=root/"audit"/building/"second_pass/r03/inside")
parser.add_argument("--prior",type=Path,default=root/"review_r02")
parser.add_argument("--exterior-source",type=Path,default=Path("audit")/building/"second_pass/sources/ref02_purdue_ogsps_pgsc_close_oblique.jpg")
args=parser.parse_args()

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

digest=hashlib.sha256(args.asset.read_bytes()).hexdigest()
new=load(out/"reopen.json")
old=load(args.prior/"reopen.json")
previous=load(args.prior/"result.json")
assert digest==new["asset_sha256"]=="d77f90a9a807fa37bd0232d9c74539d07a068e23449f129a5b9ed031bec388ac"
assert old["asset_sha256"]==previous["asset_sha256"]
assert new["active_bounds_m"]==old["active_bounds_m"]
assert new["fid526_retained_base_vertices_max_distance_m"]==old["fid526_retained_base_vertices_max_distance_m"]
assert new["blender"]=="5.3.0" and new["active_meshes"]==74
assert new["shell_fingerprints"].keys()==old["shell_fingerprints"].keys()
changed=[n for n,k in new["shell_fingerprints"].items() if k!=old["shell_fingerprints"][n]]
assert len(changed)==5 and all("graphic" in name for name in changed)
assert old["door_and_wall_probes"]["lobby_door_to_boardroom"]["hit"]["object"]=="PGSC partition"
assert new["door_and_wall_probes"]["lobby_door_to_boardroom"]["hit"] is None
assert new["floor_plate_probes"]==old["floor_plate_probes"]

detail=out/"detail"
inside=load(args.inside/"render_meta.json")
views=[]
assert inside["sha256"]==digest
detail_meta=load(detail/"render_settings.json")
assert detail_meta["asset_sha256"]==digest
for label,folder,settings in (("inside",args.inside,inside),("detail",detail,detail_meta)):
    for name in settings["views"]:
        with Image.open(folder/(name+".jpg")) as screenshot:
            screenshot.verify()
        views.append(label+"/"+name+".jpg")

def sheet(filename,rows):
    w,h=560,321
    sheet=Image.new("RGB",(w*3,h*len(rows)),"#eef1f2")
    d=ImageDraw.Draw(sheet)
    for j,(name,*images) in enumerate(rows):
        for i,(file,label) in enumerate(zip(images,("SOURCE","R02","R03"))):
            with Image.open(file) as source:
                panel=ImageOps.contain(source.convert("RGB"),(w-15,h-30))
            x,y=i*w,j*h
            d.text((x+8,y+6),f"{label} | {name}",fill="#152127")
            sheet.paste(panel,(x+(w-panel.width)//2,y+22+(h-22-panel.height)//2))
    sheet.save(out/filename,quality=91)
sheet("exterior_comparison.jpg",[("Storefront",args.exterior_source,args.prior/"detail/front_ref02.jpg",detail/"front_ref02.jpg")])
old_inside=args.inside.parents[1]/"r02/inside"
names=[("Kitchen","kitchen-1","kitchen"),("Lounge","the-lounge-1","lounge"),("Boardroom","room-108-1","boardroom"),("Meeting room","room-112-1","meeting_112")]
sheet("interior_comparison.jpg",[(title,args.prior/"sources"/(ref+".jpg"),old_inside/(view+".jpg"),args.inside/(view+".jpg")) for title,ref,view in names])

def award(groups,key,n,finding,model_views=None):
    field=groups[key]
    field.update(awarded=n,deducted=round(field["max"]-n,2),finding=finding)
    if model_views:
        field["model_views"]=model_views
ext,int_=previous["criteria"],previous["interior"]["criteria"]
award(ext,"signature_architecture",2.37,"The four colored 2025 words now show in order. The corresponding image panels remain plain, and part of the shared arcade continues beyond the model.",["detail/front_ref02.jpg","detail/front_eyelevel.jpg"])
award(ext,"materials_and_colour",1.14,"The glazing now reads the source graphics more clearly, while the model’s bright mortar and saturated brick and plain alternating panels remain different.",["detail/front_ref02.jpg","detail/front_eyelevel.jpg"])
award(int_,"evidence_based_layout",1.94,"The former lobby-to-108 partition blockage clears for the same ray. The named ground rooms are represented, while the detailed current floor plan and the Basement are unavailable in the asset.",["detail/interior_cutaway.jpg","inside/boardroom.jpg","inside/meeting_112.jpg"])
award(int_,"signature_interior",1.39,"Representative appliances and cabinets, lounge wood frames and green seats, and the Room 108 whiteboard improve comparison. Vending, exact seating and room equipment distributions and the Basement are incomplete.",["inside/kitchen.jpg","inside/lounge.jpg","inside/boardroom.jpg"])
award(int_,"materials_ceilings_and_glazing",1.20,"Added carpets, sage upholstery and honey maple better distinguish rooms. Repeated carpet pattern, wall art, ceiling lighting grids and surface characterization remain schematic.",["inside/kitchen.jpg","inside/lounge.jpg","inside/boardroom.jpg","inside/conference.jpg"])
def grade(fields):
    return round(sum(a["awarded"] for a in fields.values()),2)
previous.update({"asset_sha256":digest,"revision":"r03","reviewed_at":datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "score":grade(ext),"exterior_score":grade(ext),"interior_score":grade(int_),"reviewed_views":views,
    "inherited_exterior_review":"R02 full façade/roof comparison carried forward for 19 exactly matching exterior objects. Five changed graphics objects were visually reviewed from the same camera."})
previous["interior"]["score"]=grade(int_)
previous["gates"]["reopen"]["evidence"]="Independent Blender 5.3.0 reopen with 74 active meshes."
previous["gates"]["no_footprint_regression"]["evidence"]="Same bounds, retained FID samples and 19 matching exterior fingerprints. The five changed objects are the storefront graphics."
previous["gates"]["no_unresolved_material_discrepancy"]["evidence"]="Storefront words and Room 108 passage now pass. The alternating storefront imagery, public-room fit-out and Basement remain incomplete."
(out/"result.json").write_text(json.dumps(previous,indent=2)+"\n",encoding="utf-8")
print("PGSC r03",previous["exterior_score"],previous["interior_score"],len(views))
