"""Verify the frozen Union r06 changes and record the independent follow-up grade."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

out = Path(__file__).resolve().parent
root = out.parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--asset", type=Path, default=root / "r06/massing_union_club_hotel_0d22460.blend")
parser.add_argument("--renders", type=Path, default=root / "r06/renders")
parser.add_argument("--prior-review", type=Path, default=root / "review_r05/result.json")
parser.add_argument("--prior-renders", type=Path, default=root / "r05/renders")
parser.add_argument("--reference", type=Path, default=root / "int_marriott_front_desk_and_hidden_bar.jpg")
args = parser.parse_args()

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

digest = hashlib.sha256(args.asset.read_bytes()).hexdigest()
previous = load(args.prior_review)
baseline = load(out / "baseline_reopen.json")
candidate = load(out / "reopen.json")
assert digest == candidate["asset_sha256"] == "5af4d915467d1fda0839eed275cb2bdee8f37e8e5b298d8cc1a30a6662bd6444"
assert baseline["asset_sha256"] == previous["asset_sha256"]
assert candidate["blender"] == "5.3.0" and len(candidate["direct_mesh_fingerprints"]) == 249
assert all(candidate[k] == baseline[k] for k in ("direct_mesh_fingerprints", "footprint_world_vertex_digest", "active_vertex_bounds_m"))
assert not any(candidate[k] for k in ("empty_active_meshes", "unpacked_external_images", "linked_libraries", "missing_materials"))
assert baseline["route_and_atrium_samples"]["builder_bar_view"]["hit"]["object"] == "West atrium paneled north wall"
for route in ("builder_bar_view", "grand_south_ascending_route", "grand_south_upper_landing", "vestibule_to_entry",
              "entry_to_lobby", "mid_wing_connection", "north_wing_connection"):
    assert candidate["route_and_atrium_samples"][route]["hit"] is None

views = []
for name in ("09_west_atrium.jpg", "10_hidden_bar.jpg"):
    with Image.open(args.renders / name) as render:
        render.verify()
    views.append("renders/" + name)
canvas = Image.new("RGB",(1800,390),"#edf0f1")
draw = ImageDraw.Draw(canvas)
for n, (path,title) in enumerate(((args.reference,"SOURCE | Marriott hotel photography"),
                                  (args.prior_renders / "10_hidden_bar.jpg","R05 | Original camera, blocked"),
                                  (args.renders / "10_hidden_bar.jpg","R06 | Original camera, restored"))):
    with Image.open(path) as src:
        pic = ImageOps.contain(src.convert("RGB"),(585,350))
    draw.text((n*600+8,6),title,fill="#152127")
    canvas.paste(pic,(n*600+(600-pic.width)//2,25+(350-pic.height)//2))
canvas.save(out / "hidden_bar_comparison.jpg",quality=91)

criteria = previous["interior"]["criteria"]
layout = criteria["evidence_based_layout"]
layout.update(awarded=2.40,deducted=.60,
    finding="The original hotel lobby-to-bar camera line now clears. Above-grade wings and 185 representative room stamps broadly follow the plans. Some room-by-room detail, service spaces and Basement remain incomplete.",
    model_views=["renders/09_west_atrium.jpg","renders/10_hidden_bar.jpg"])
signature = criteria["signature_interior"]
signature.update(awarded=1.93,deducted=.07,
    finding="The open bifold-bar sightline is restored while the lounge, bookcase, vaulted ceiling, atrium bridge and curtain wall remain recognizable. Bar furniture and joinery remain simplified.",
    model_views=["renders/09_west_atrium.jpg","renders/10_hidden_bar.jpg"])
score = round(sum(entry["awarded"] for entry in criteria.values()),2)
gate = previous["gates"]["no_unresolved_material_discrepancy"]
gate["evidence"] = "The hidden-bar obstruction is resolved. Basement and some service circulation remain absent, and guestroom finish and layout details are representative."
previous["gates"]["no_footprint_regression"]["evidence"] = "The r05 footprint digest, active bounds and 249 direct asset mesh fingerprints all match r06."
previous["gates"]["reopen"]["evidence"] = "Independent Blender 5.3.0 reopen with 740 active meshes and expected portable dependencies."
previous.update(revision="r06",asset_sha256=digest,reviewed_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                interior_score=score,reviewed_views=views,
                inherited_exterior_review="Union Club r05. All 249 direct asset mesh fingerprints match exact r06.",
                inherited_interior_evidence="Unchanged views and source comparisons carry forward from r05; r06 exact renders supplement the hidden-bar repair.")
previous["interior"]["score"] = score
(out / "result.json").write_text(json.dumps(previous,indent=2)+"\n",encoding="utf-8")
print(f"r06 exterior {previous['exterior_score']:.2f}, interior {score:.2f}, accepted {previous['accepted']}")
