"""Assemble the independent Union Club Hotel visual grade for the frozen revision."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

out = Path(__file__).resolve().parent
root = out.parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--revision", choices=("r05",), default=out.name[-3:])
parser.add_argument("--asset", type=Path)
parser.add_argument("--evidence", type=Path)
parser.add_argument("--sources", type=Path, default=Path("audit/massing_union_club_hotel_0d22460"))
args = parser.parse_args()
new = True
stage = args.evidence or (root / "r05")
asset_id = "massing_union_club_hotel_0d22460"
asset = args.asset or stage / (asset_id + ".blend")
expected = ("376b89ab85b0fecd1f83e31ec336fa5be1afcf0de1abe992617a9492bed8d6ca" if new
            else "a5e103d30aaf15e20d9609808565533a9f1d77e9f4b88dd58b9dfb7a9dad25c9")
def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

reopen = load(out / "reopen.json")
baseline = load(root / "review_r03/baseline_reopen.json")
digest = hashlib.sha256(asset.read_bytes()).hexdigest()
assert digest == expected == reopen["asset_sha256"] == load(stage / "reopen_report.json")["sha256"]
assert reopen["footprint_world_vertex_digest"] == baseline["footprint_world_vertex_digest"]
assert reopen["active_vertex_bounds_m"] == baseline["active_vertex_bounds_m"]
assert reopen["canted_bay_polygons"] == 1332 and reopen["active_meshes"] == 739
assert not any(reopen[k] for k in ("empty_active_meshes", "unpacked_external_images", "linked_libraries", "missing_materials"))
routes = reopen["route_and_atrium_samples"]
for key in ("vestibule_to_entry", "entry_to_lobby", "mid_wing_connection", "north_wing_connection"):
    assert (routes[key]["hit"] is None) == new
assert len(reopen["grand_stair_samples"]) == 28
assert all(s["tread_hit"] and not s["headroom_hit"] for s in reopen["grand_stair_samples"])
if new:
    assert routes["grand_south_ascending_route"]["hit"] is None
    assert routes["grand_south_upper_landing"]["hit"] is None
    assert routes["builder_bar_view"]["hit"]["object"] == "West atrium paneled north wall"

renders = stage / "renders"
views = []
for image in sorted(renders.glob("*.jpg")):
    with Image.open(image) as picture:
        picture.verify()
    views.append("renders/" + image.name)
if new:
    cardinal = load(out / "cardinal/render_settings.json")
    assert cardinal["asset_sha256"] == digest and set(cardinal["views"]) == {"north", "south", "east", "west"}
    for name, settings in cardinal["views"].items():
        with Image.open(out / "cardinal" / (name+".jpg")) as picture:
            assert picture.size == tuple(settings["resolution"])
            picture.verify()
        views.append("cardinal/" + name + ".jpg")

supplemental = load(out / "supplemental/render_settings.json")
assert supplemental["asset_sha256"] == digest
for name in ("hidden_bar", "bay_suite"):
    with Image.open(out / "supplemental" / (name + ".jpg")) as picture:
        assert picture.size == tuple(supplemental["views"][name]["resolution"])
        picture.verify()
    views.append("supplemental/" + name + ".jpg")

def sheet(name, rows):
    w,h = 620,350
    canvas = Image.new("RGB",(w*2,h*len(rows)),"#edf0f1")
    draw = ImageDraw.Draw(canvas)
    for row, (source, model, title) in enumerate(rows):
        for col,(file, label) in enumerate(((source,"SOURCE"),(model,args.revision.upper()))):
            x,y = col*w,row*h
            draw.text((x+8,y+7),f"{label} | {title}",fill="#152127")
            with Image.open(file) as original:
                panel = ImageOps.contain(original.convert("RGB"),(w-16,h-32))
            canvas.paste(panel,(x+(w-panel.width)//2,y+24+(h-24-panel.height)//2))
    canvas.save(out/name,quality=91)
sources = args.sources / "second_pass/sources"
sheet("exterior_comparison.jpg", [
    (args.sources / "sources/circle_design_group_exterior.jpeg", renders / "01_grant_st_hero.jpg", "Grant Street wings and roof edges"),
    (sources / "shiel_ext_2024.jpg", renders / "02_entrance.jpg", "Porte-cochere letters, gables and eave"),
    ((root / "r04/purdue_alumnus_courtyard_2020.jpg") if new else (sources / "purdue_vpix2020_patio_south_cantedbay.jpg"),
        renders / ("06_west_patio.jpg" if new else "06_canted_bay.jpg"), "West patio and limestone canted bay"),
    (sources / "esri_z20_aerial_clean.jpg", renders / "05_roof.jpg", "Aerial mass and roof junctions"),
])
sheet("interior_comparison.jpg", [
    (root / "int_vpix2020_entryway_skylight_fireplace.jpg", renders / ("07a_lounge_skylight.jpg" if new else "07_fireplace_lounge.jpg"), "Fireplace lounge, roof and glazing"),
    (root / "int_marriott_front_desk_and_hidden_bar.jpg", renders / "08_reception_and_bookcase.jpg", "Reception desk and two-level bookcase"),
    (root / "int_marriott_lobby_west_curtainwall_and_l2_bridge.jpg", renders / "09_west_atrium.jpg", "West atrium and glazed curtain wall"),
    (root / "int_marriott_front_desk_and_hidden_bar.jpg", out / "supplemental/hidden_bar.jpg", "Hidden bar from within its modeled volume"),
    (root / "int_plans_bot2019_L01_to_L05_overview.jpg", renders / "11_grand_south_stair.jpg", "Documented Grand South circulation"),
    (root / "int_marriott_king_and_double_guestrooms.jpg", renders / "13_guestroom_cutaway.jpg", "Typical rooms and finishes"),
])

def award(maximum, given, finding, citations, model):
    assert 0 <= given <= maximum
    assert all(view in views for view in model), model
    return {"max":maximum,"awarded":given,"deducted":round(maximum-given,2),
            "finding":finding,"source_ids":citations,"model_views":model}
exterior = {
    "windows_and_openings": award(3, 2.49,
        ("Street window families, the divided C-link light, reconstructed canted bay and vision glass are readable. The North model shows 12 lights over five storeys, but North lower openings and Middle west lack eye-level confirmation. The patio glazing remains simplified."
         if new else "The canted openings and C-link divisions return. North and courtyard schedules are not fully photo-verified. Inherited masonry remains behind some vision glazing, altering depth and appearance."),
        ["MARR-EXT-01","SHIEL-EXT","PFL-PATIO-360","PUR-BOT-2019"], ["renders/02_entrance.jpg","renders/04_north_courtyard.jpg","renders/06_canted_bay.jpg"]+(["cardinal/north.jpg", "renders/06_west_patio.jpg"] if new else [])),
    "signature_architecture": award(2.5,2.27,
        "The portico, landmark tower/oriel and reconstructed limestone canted bay are identifiable. South-beam letters now clear their lanterns and the surplus entrance gable band is gone. The canted frieze has continuous returns. Its carved spandrel ornament and fine stone courses remain simplified.",
        ["SHIEL-EXT","SHIEL-EXT-2","MARR-EXT-01","PFL-PATIO-360"],["renders/01_grant_st_hero.jpg","renders/02_entrance.jpg","renders/06_canted_bay.jpg"]),
    "proportions_massing_roof": award(2,1.76,
        "The source-aligned linked wings, gables, stepped crowns and overall roof extent are coherent. Mansard transitions, roof equipment and small roof details remain approximate.",
        ["ESRI-Z20","LIDAR-2018","CDG-EXT-01"],["renders/01_grant_st_hero.jpg","renders/04_north_courtyard.jpg","renders/05_roof.jpg"]),
    "materials_and_colour": award(1.5,1.32,
        "Brick, limestone, slate and bronze read as the source material families. Repeated brick patterns, glass and slate variegation still differ from the referenced close views.",
        ["SHIEL-EXT","PFL-PATIO-360","CDG-EXT-01"],["renders/02_entrance.jpg","renders/06_canted_bay.jpg"]+(["renders/06_west_patio.jpg"] if new else [])),
    "whole_building_consistency": award(1,.83,
        ("The building reads coherently across four independently rendered elevations, roof and obliques. The protected West/North lower openings and courtyard remain underphotographed."
         if new else "The bounds repair restores usable roof and oblique coverage. The standard exterior set lacks matched direct North/South elevation views and the back-of-house façades have limited photographic checks."),
        ["PUR-BOT-2019","ESRI-Z20","PFL-PATIO-360","SHIEL-EXT"],["renders/01_grant_st_hero.jpg","renders/03_west_and_canted_bay.jpg","renders/04_north_courtyard.jpg","renders/05_roof.jpg"]+
        (["cardinal/east.jpg","cardinal/west.jpg","cardinal/north.jpg","cardinal/south.jpg"] if new else [])),
}
interior = {
    "floor_levels_slabs_stairs": award(3,2.61,
        ("Five room-floor datums, atrium voids, representative corridor floors and four key portals are visible or sampled. The Grand South ascending line and upper landing now clear, and all 28 stair tread probes pass. One sampled path from the bridge still hits an enclosed stair landing. Basement circulation remains absent."
         if new else "Five above-grade datums, two atrium voids and 28 stair tread samples are present. The footprint includes solid inherited shell caps and four tested vestibule/wing portals hit masonry."),
        ["PUR-BOT-2019","PFL-ENTRYWAY-360"],["renders/07_fireplace_lounge.jpg","renders/09_west_atrium.jpg","renders/11_grand_south_stair.jpg"]),
    "evidence_based_layout": award(3,2.30,
        "The lobby, library bridge, wings and guest floors broadly follow the plans. The 185 repeated room stamps are schematic relative to the property's documented 182 keys. Basement and much service space remain absent. The main south junction now passes, and one side of the hidden bar access is blocked by the new north wall.",
        ["PUR-BOT-2019","PUR-NEWS","MARR-INT-ROOMS"],["renders/09_west_atrium.jpg","renders/11_grand_south_stair.jpg","renders/13_guestroom_cutaway.jpg"]),
    "signature_interior": award(2,1.83,
        ("The restored skylight, fireplace, bookcase, bridge, and bar read in the source and model. The former roof intrusion is removed. A new north atrium wall blocks the photographed hidden bar front. The supplied Bay Suite review view remains dim, and supplemental lighting shows simplified oriel and room detailing."
         if new else "The reception casework, bar and bridge are recognizable. The inherited mesh blocks the fireplace vault and visually blanks the Bay Suite camera."),
        ["PFL-ENTRYWAY-360","MARR-INT-LOBBY","MARR-INT-ROOMS"],["renders/07_fireplace_lounge.jpg","renders/08_reception_and_bookcase.jpg","renders/10_hidden_bar.jpg","renders/12_bay_suite.jpg","supplemental/hidden_bar.jpg","supplemental/bay_suite.jpg"]),
    "materials_ceilings_and_glazing": award(2,1.76,
        ("Glazing reads through the corrected shell, and the fit-out evokes the dark timber, pale marble and brass. Finish patterns, casework, ambient lighting and guest furnishings stay stylized."
         if new else "Interior material families are readable around the desk and bar, but solid masonry behind glass and the false roof ceiling obscure characteristic lighting, glazing and finishes."),
        ["PFL-ENTRYWAY-360","MARR-INT-LOBBY","MARR-INT-ROOMS"],["renders/07_fireplace_lounge.jpg","renders/08_reception_and_bookcase.jpg","renders/09_west_atrium.jpg","renders/13_guestroom_cutaway.jpg"]),
}
def gate(status,evidence):
    return {"status":status,"evidence":evidence}
gates = {
    "identity":gate("pass","Independent exact-file SHA-256 and correct scene and collection."),
    "reference_coverage":gate("fail","Unobstructed modern eye-level North street side, lower Middle west and north courtyard views are missing. Exact service, basement and guestroom detail also remains incomplete."),
    "no_unresolved_material_discrepancy":gate("fail","The new atrium wall occludes the documented hidden bar front, and basement and some service circulation remain unrepresented." if new else "Masonry caps obscure the entry vault and Bay Suite and obstruct four tested portals. Canted-bay frieze has visible gaps."),
    "reopen":gate("pass","Independent reopen in Blender 5.3.0."),
    "collection":gate("pass","Expected exported collection, campus coordinate convention and identity root."),
    "portability":gate("pass","No external image or library paths. No active materialless or empty meshes."),
    "no_footprint_regression":gate("pass","Identical r02 retained footprint digest and active world bounds."),
}
def score(criteria):
    return round(sum(c["awarded"] for c in criteria.values()),2)
result = {"building_id":asset_id,"building_name":"Union Club Hotel","rank":32,"revision":args.revision,
          "asset_path":"modular/buildings/"+asset_id+".blend","asset_sha256":digest,"review_type":"primary",
          "review_mode":"exterior_and_interior","mode":"exterior_and_interior","reviewer":"Independent Codex second-pass reviewer",
          "reviewed_at":datetime.now(timezone.utc).isoformat(timespec="seconds"),"score":score(exterior),
          "exterior_score":score(exterior),"exterior_accepted_10":False,"max_score":10,"criteria":exterior,
          "interior_score":score(interior),"interior_status":"partial",
          "interior":{"score":score(interior),"max_score":10,"status":"partial","scored":True,"criteria":interior},
          "gates":gates,"failed_gates":[k for k,g in gates.items() if g["status"]=="fail"],
          "reviewed_views":views,"notes":"review.md","reopen":"reopen.json","acceptance_threshold":10.0,
          "accepted":False,"overall_accepted":False}
(out/"result.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
print(args.revision,result["exterior_score"],result["interior_score"],"reviewed images",len(views))
