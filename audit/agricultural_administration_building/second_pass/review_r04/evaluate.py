"""Grade the exact Agricultural Administration Building release against reviewed references."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

out = Path(__file__).resolve().parent
root = out.parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--evidence", type=Path, default=root / "r04")
parser.add_argument("--asset", type=Path)
parser.add_argument("--sources", type=Path, default=Path("audit/agricultural_administration_building/second_pass"))
args = parser.parse_args()

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

asset_id = "agricultural_administration_building"
asset = args.asset or args.evidence / (asset_id + ".blend")
digest = hashlib.sha256(asset.read_bytes()).hexdigest()
opened = load(out / "reopen.json")
assert digest == opened["asset_sha256"] == load(args.evidence / "reopen_report.json")["sha256"]
assert digest == "bcf40ee6d1ccca1696f0bddd9fe9ccf92649804466cd91f8720e6ce598651f07"
assert opened["blender"] == "5.3.0" and opened["scene"] == "Scene" and opened["root_identity"]
assert not any(opened[k] for k in ("empty_meshes","materials_missing","unpacked_images","linked_libraries"))
assert opened["gis_fid_267_ring"]["model_vertices"] == 24 and opened["gis_fid_267_ring"]["max_symmetric_xy_offset_m"] < .002
stations = [station for row in opened["stairs"].values() for station in row]
assert len(stations) == 154 and all(s["tread_hit"] and not s["clearance_hit"] for s in stations)
routes = opened["routes"]
assert all(routes[name]["hit"] is None for name in ("formal_inner_assembly", "formal_inner_clear_width_left",
    "formal_inner_clear_width_right", "east_inner_assembly"))
for name, landing in opened["lateral_landings"].items():
    assert "stair path landing" in landing["object"]
    assert landing["world_location_m"][2] == (2.5 if name.endswith("_1") else 7.53)

renders = args.evidence / "renders"
reviewed = []
for view in sorted(renders.glob("*.jpg")):
    with Image.open(view) as picture:
        picture.verify()
    reviewed.append(view.name)

def sheet(name, rows):
    width, height = 610,345
    composite = Image.new("RGB",(width*2,height*len(rows)),"#edf0f1")
    draw = ImageDraw.Draw(composite)
    for row,(reference,model,title) in enumerate(rows):
        for col,(image,label) in enumerate(((reference,"SOURCE"),(model,"R04"))):
            x,y = col*width,row*height
            draw.text((x+10,y+7),f"{label} | {title}",fill="#152127")
            with Image.open(image) as content:
                panel=ImageOps.contain(content.convert("RGB"),(width-16,height-34))
            composite.paste(panel,(x+(width-panel.width)//2,y+22+(height-22-panel.height)//2))
    composite.save(out/name,quality=92)

source_dir = args.sources / "sources"
diagnostic = args.sources / "r01/evidence"
sheet("exterior_comparison.jpg",[
    (source_dir / "photo_purdue_ag_north_elevation.jpg",renders / "02_north_elevation.jpg","North elevation and pavilion"),
    (diagnostic / "s09_pediment_entablature_x150-620_y170-440.jpg",renders / "03_north_portal.jpg","North pediment and cornice"),
    (diagnostic / "s09_portal_x170-500_y600-910.jpg",renders / "03_north_portal.jpg","North door and inscription"),
    (source_dir / "photo_purdue_stories_2023_east_entry.jpg",renders / "04_east_AGAD3.jpg","East entry and stair windows"),
    (source_dir / "aerial_esri_2023_clean.jpg",renders / "07_roof.jpg","Roof and courtyard configuration"),
])
interior_rows = [
    (root / "int_glazing_portals_and_windows_evidence.jpg",renders / "08_formal_vestibule.jpg","Formal vestibule and door sightline"),
    (root / "int_glazing_portals_and_windows_evidence.jpg",renders / "09_arched_conference_room.jpg","Upper arched window from inside"),
    (root / "int_sanborn_1951_gis_registered_plan.jpg",renders / "08a_formal_gallery.jpg","Sanborn structural corridor evidence"),
]
if "13_upper_floor_cutaway.jpg" in reviewed:
    interior_rows.append((root / "int_sanborn_1951_gis_registered_plan.jpg",renders / "13_upper_floor_cutaway.jpg","Historic structural plan and model cutaway"))
sheet("interior_comparison.jpg",interior_rows)

def award(maximum,points,finding,sources,views):
    assert 0 <= points <= maximum and all(v in reviewed for v in views)
    return {"max":maximum,"awarded":points,"deducted":round(maximum-points,2),"finding":finding,
            "source_ids":sources,"model_views":["renders/"+v for v in views]}
exterior = {
    "windows_and_openings":award(3,2.55,"Wider paired sash divisions, East AGAD3 jamb/head and tall stair opening, and North transom are readable. South courtyard and modern West lower openings have weaker photo verification. The East approach is shown level at the façade in the render, while the source has a recessed approach.",
        ["S03","S07","S08","S09","S12"],["02_north_elevation.jpg","03_north_portal.jpg","04_east_AGAD3.jpg","05_south_courtyard.jpg","06_west_terrace.jpg"]),
    "signature_architecture":award(2.5,2.25,"Tuscan columns, hipped wings, central portico, gray cornice and pediment corrections read clearly. Both North inscription lines are now exposed; their projection and cast shadows appear exaggerated beside the source. The South porch and West trim are less well evidenced.",
        ["S04","S09","S10","S12"],["03_north_portal.jpg","05_south_courtyard.jpg","06_west_terrace.jpg"]),
    "proportions_massing_roof":award(2,1.87,"The full U-shaped GIS base, stepped wings, west terrace and roof form are clear. Roof equipment and ground approach transitions remain simplified.",
        ["S01","S02","S03","S12"],["01_north_hero.jpg","06_west_terrace.jpg","07_roof.jpg"]),
    "materials_and_colour":award(1.5,1.25,"Standing-seam relief, mottled brick, gray-painted cornice and glass are legible. Bright interior lighting and weaker blue ambient reflection remain prominent differences in exterior close views.",
        ["S03","S07","S09"],["03_north_portal.jpg","04_east_AGAD3.jpg","07_roof.jpg"]),
    "whole_building_consistency":award(1,.81,"The principal façades, roof and courtyard are all rendered in coherent proportions. Two elevations still lack suitable close contemporary photographic coverage.",
        ["S01","S03","S07","S10","S12","S13"],["01_north_hero.jpg","02_north_elevation.jpg","04_east_AGAD3.jpg","05_south_courtyard.jpg","06_west_terrace.jpg","07_roof.jpg"]),
}
interior = {
    "floor_levels_slabs_stairs":award(3,2.66,"All four floor datums register at 20 sampled positions, and the 154 tread and overhead samples at three stairs pass. Three North and one East inner vestibule horizontal checks are clear, and four East/West stair landing surfaces pass. Raised basement daylight level and terrace relationship are schematic.",
        ["S11","S16","S17","S21"],["08_formal_vestibule.jpg","08a_formal_gallery.jpg"]+(["11_east_stair.jpg"] if "11_east_stair.jpg" in reviewed else [])),
    "evidence_based_layout":award(3,2.25,"The 1951 bearing axes, three documented stair zones and two operable vestibule openings are represented. Public material confirms room uses and stair counts, while current room layouts, secondary vestibules and restricted spaces remain partly inferred.",
        ["S16","S17","S20"],["08a_formal_gallery.jpg","10_hageman_center.jpg"]+(["13_upper_floor_cutaway.jpg"] if "13_upper_floor_cutaway.jpg" in reviewed else [])),
    "signature_interior":award(2,1.71,"The formal gallery, arched-window meeting room, advising space and three stair zones read distinctly. Furniture, wall art, room character and historic details are representative.",
        ["S18","S19","S20","S21"],["08a_formal_gallery.jpg","09_arched_conference_room.jpg","10_hageman_center.jpg"]),
    "materials_ceilings_and_glazing":award(2,1.55,"Representative administrative finishes, iron/slate stair family, bronze glazing and office ceilings read. Fit-out remains generic in several areas, and room-specific material and light references are sparse.",
        ["S16","S18","S19","S20","S21"],["08_formal_vestibule.jpg","09_arched_conference_room.jpg","10_hageman_center.jpg"]),
}
def grade(criteria):
    return round(sum(c["awarded"] for c in criteria.values()),2)

def gate(status,evidence):
    return {"status":status,"evidence":evidence}

gates = {
    "identity":gate("pass","Exact independent SHA, manifest scene and asset collection, local identity root."),
    "reference_coverage":gate("fail","Current West and South close eye-level and restricted interior evidence remain incomplete."),
    "no_unresolved_material_discrepancy":gate("fail","Inscription relief depth, East recessed approach context and room finishes still differ from or lack confirmation in the available references."),
    "reopen":gate("pass","Independently reopened in Blender 5.3.0 with 322 active meshes."),
    "collection":gate("pass","Expected local export collection and identity root present."),
    "portability":gate("pass","No active materials absent, external images, linked libraries or empty active meshes."),
    "no_footprint_regression":gate("pass","The independent comparison with the official Purdue GIS snapshot returns all 24 base vertices with a 0.000646 m maximum XY offset."),
}
summary = {"building_id":asset_id,"building_name":"Agricultural Administration Building","rank":38,"revision":"r04",
           "asset_path":"modular/buildings/"+asset_id+".blend","asset_sha256":digest,"review_type":"primary",
           "reviewer":"Independent Codex second-pass reviewer","mode":"exterior_and_interior","review_mode":"exterior_and_interior",
           "reviewed_at":datetime.now(timezone.utc).isoformat(timespec="seconds"),"score":grade(exterior),
           "exterior_score":grade(exterior),"exterior_accepted_10":False,"max_score":10,"criteria":exterior,
           "interior_score":grade(interior),"interior_status":"partial",
           "interior":{"score":grade(interior),"max_score":10,"status":"partial","scored":True,"criteria":interior},
           "gates":gates,"failed_gates":[n for n,v in gates.items() if v["status"]=="fail"],
           "reviewed_views":["renders/"+name for name in reviewed],"notes":"review.md","reopen":"reopen.json",
           "acceptance_threshold":10.0,"accepted":False,"overall_accepted":False}
(out/"result.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
print("AGAD r04",summary["exterior_score"],summary["interior_score"],len(reviewed),"views")
