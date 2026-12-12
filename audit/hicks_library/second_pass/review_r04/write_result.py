import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

out=Path(__file__).resolve().parent
root=out.parent
stage=root/"audit/hicks_library/second_pass/r04"
refs=out/"references"
digest=hashlib.sha256((root/"modular/buildings/hicks_library.blend").read_bytes()).hexdigest()
meta=[json.loads((stage/group/"render_settings.json").read_text()) for group in ("exterior_final","interior_final")]
supplement=json.loads((out/"supplemental/render_settings.json").read_text())
reopen=json.loads((out/"reopen.json").read_text())
assert all(digest==m["asset_sha256"] for m in (*meta,supplement,reopen))
views=[]
for group,m in zip(("exterior_final","interior_final"),meta):
    for name,view in m["views"].items():
        path=stage/group/(name+".png")
        with Image.open(path) as image:
            assert tuple(image.size)==tuple(view["resolution"]), path
        views.append(f"{group}/{name}.png")
for name in supplement["views"]:
    with Image.open(out/"supplemental"/f"{name}.jpg") as image:
        image.verify()
    views.append(f"supplemental/{name}.jpg")

def sheet(name,rows):
    w,h=580,347
    canvas=Image.new("RGB",(2*w,len(rows)*h),"#edf0f1")
    d=ImageDraw.Draw(canvas)
    for j,(a,b,title) in enumerate(rows):
        for i,(file,label) in enumerate(((a,"SOURCE"),(b,"R04"))):
            x=i*w
            y=j*h
            image=Image.open(file).convert("RGB")
            if file.name=="pass2_r03_fixes_evidence_sheet.jpg":
                image=image.crop((5,28,678,490))
            picture=ImageOps.contain(image,(w-18,h-33))
            d.text((x+11,y+9),f"{label}  |  {title}",fill="#152127")
            canvas.paste(picture,(x+(w-picture.width)//2,y+23+(h-23-picture.height)//2))
    canvas.save(out/name,quality=90)

ex=stage/"exterior_final"
intr=stage/"interior_final"
sheet("exterior_comparison.jpg",[
    (refs/"phys23_ne_corner_616x409.jpg",ex/"phys23.png","Northeast pavilion and berm"),
    (refs/"pass2_r03_fixes_evidence_sheet.jpg",ex/"east_storefront.png","East fixed bays, brick header, and soffit"),
    (refs/"lib17_west_1200x1200.jpg",ex/"west_entrance.png","West fixed bays and entrance")
])
sheet("interior_comparison.jpg",[
    (refs/"earchives_pulibraries_233_east_stair_mural.jpg",intr/"foyer_east.png","East foyer and well"),
    (refs/"earchives_pulibraries_240_275_stair_flights.jpg",intr/"east_stair_from_g.png","East switchback from G"),
    (refs/"masterplan_hiks_ground_plan.jpg",intr/"ground_entry.png","G plan and exposed slab shoulders"),
    (refs/"purdue_stories22_compact_stacks.jpg",out/"supplemental/partial_basement.jpg","Underground repository finish")
])

def c(maximum,score,description):
    return {"max":maximum,"awarded":score,"deducted":round(maximum-score,2),"finding":description}

exterior={
 "windows_and_openings":c(3,2.72,"Uniform East bays improved; East knee wall omitted and coverage gaps remain."),
 "signature_architecture":c(2.5,2.43,"Flush soldier header and toe integration verified, flashing estimated."),
 "proportions_massing_roof":c(2,1.95,"Envelope and low profile preserved; fine roof and hardscape details remain."),
 "materials_and_colour":c(1.5,1.36,"Improved brick and pavers; finish detail and comparative light vary."),
 "whole_building_consistency":c(1,.93,"All 13 exact captures coherent except East opening geometry.")
}
interior={
 "floor_levels_slabs_stairs":c(3,1.93,"112 tread and overhead poses and six turns pass; lower door shoulders and inherited flight obstruction fail."),
 "evidence_based_layout":c(3,1.54,"Pavilion convincingly organized; majority of both underground documented footprints absent."),
 "signature_interior":c(2,1.57,"Twin switchbacks and foyer detailing present; modern stacks and commons incomplete."),
 "materials_ceilings_and_glazing":c(2,1.46,"Pavilion details improved; underground finish and lighting remain schematic.")
}
def total(criteria): return round(sum(v["awarded"] for v in criteria.values()),2)
gates={
 "identity":{"status":"pass","evidence":"Independent hash and fresh reopen."},
 "reference_coverage":{"status":"pass","evidence":"Photo and plan sources across reviewed faces and levels, with deductions for unresolved coverage."},
 "no_unresolved_material_discrepancy":{"status":"fail","evidence":"East fixed lights reach 0.10 m instead of the photographed 0.66 m knee wall."},
 "reopen":{"status":"pass","evidence":"Independent Blender 5.3 reopen."},
 "collection":{"status":"pass","evidence":"Asset and identity root present."},
 "portability":{"status":"pass","evidence":"No external images or linked libraries."},
 "no_footprint_regression":{"status":"pass","evidence":"Active exterior bounds and pavilion footprint retained."}
}
result={
 "building_id":"hicks_library","building_name":"Hicks Undergraduate Library","rank":28,"revision":"r04",
 "asset_path":"modular/buildings/hicks_library.blend","asset_sha256":digest,
 "review_type":"primary","review_mode":"exterior_and_interior","mode":"exterior_and_interior",
 "reviewer":"Independent Codex second-pass reviewer","reviewed_at":datetime.now(timezone.utc).isoformat(timespec="seconds"),
 "score":total(exterior),"exterior_score":total(exterior),"max_score":10.0,"exterior_accepted_10":False,
 "criteria":exterior,"interior_score":total(interior),"interior_status":"partial",
 "interior":{"score":total(interior),"max_score":10.0,"scored":True,"status":"partial","criteria":interior},
 "gates":gates,"failed_gates":[gate for gate,value in gates.items() if value["status"]=="fail"],
 "reviewed_views":views,"reopen":"reopen.json","notes":"review.md","acceptance_threshold":10.0,
 "threshold_approval":"Campus acceptance requires both independently verified 10.0 exterior and 10.0 interior.",
 "accepted":False,"overall_accepted":False
}
(out/"result.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
