"""Verify exact PLM r04 artifacts and compare the repositioned wall decorations."""
import copy
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

out = Path(__file__).resolve().parent
base = out.parent
prior = base / "r03"
candidate = base / "r04"
asset_name = "massing_purdue_lutheran_ministry_5425b3c.blend"

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

digest = hashlib.sha256((candidate / asset_name).read_bytes()).hexdigest()
old_digest = hashlib.sha256((prior / asset_name).read_bytes()).hexdigest()
reopen = load(out / "reopen.json")
old_reopen = load(base / "review_r03" / "reopen.json")
assert reopen["sha256"] == digest == "78442a805f97c755233a5d162b41b2c3384f116b518e67e05edcfc8240b78d96"
assert old_reopen["sha256"] == old_digest == reopen["prior_comparison"]["sha256"]
assert reopen["prior_comparison"]["unchanged_objects"] == 210
assert reopen["prior_comparison"]["materials_identical"] and reopen["prior_comparison"]["packed_images_identical"]
assert set(reopen["prior_comparison"]["changed_objects"]) == {
    "Black Purdue lounge pennant", "Coffee Station lettering", "Coffee Station nameplate", "Purdue gold letter",
}
for key in ("scene", "collection", "active_meshes", "bounds_m", "stair_pass_counts", "stair_stations", "guard_probes",
            "roof_pitch_degrees", "modeled_components_m", "packed_sign_px", "south_shutter_pair_meshes", "brick_uv_layers"):
    assert reopen[key] == old_reopen[key], key
assert all(row is None for row in reopen["prop_probes"].values())
assert len(reopen["aperture_probes"]) == 2
assert all(len(rows) == 25 and all(row["hit"] is None for row in rows) for rows in reopen["aperture_probes"].values())

names = ("southwest_fowler", "dining", "student_lounge")
w, h = 565, 340
sheet = Image.new("RGB", (w * 2, h * len(names)), "#eff1f2")
draw = ImageDraw.Draw(sheet)
for col, (directory, sha) in enumerate(((prior, old_digest), (candidate, digest))):
    metadata = load(directory / "render_meta.json")
    assert metadata["sha256"] == sha
    for row, view in enumerate(names):
        x, y = col * w, row * h
        draw.text((x + 10, y + 6), f"{directory.name.upper()} | {view.replace('_',' ')}", fill="#161c20")
        assert metadata["views"][view]["cutaway"] is False
        with Image.open(directory / (view + ".jpg")) as render:
            image = ImageOps.contain(render.convert("RGB"), (w - 16, h - 32))
        sheet.paste(image, (x + (w - image.width) // 2, y + 23 + (h - 23 - image.height) // 2))
sheet.save(out / "revision_comparison.jpg", quality=92)

prior_result = load(base / "review_r03" / "result.json")
assert prior_result["asset_sha256"] == old_digest
result = copy.deepcopy(prior_result)
result.update(asset_sha256=digest, revision="r04", reviewed_views={"builder": list(names)})
criterion = result["interior"]["criteria"]["room_detail_and_evidence"]
criterion.update(awarded=1.42, deducted=.58, finding="Both wall decorations mount outside door apertures. Public room views show source anchors, with residual furniture and decor differences against IN4 and IN8. Exact finishes of estimated rooms remain unresolved.")
new_score = round(sum(value["awarded"] for value in result["interior"]["criteria"].values()), 2)
result["interior"]["score"] = result["interior_score"] = new_score
result["gates"]["exact_native_asset_reopens"]["evidence"] = "Exact SHA and Blender 5.3.0 fresh reopen. Object, material and packed-image comparison against exact r03 finds only four intended room decoration edits."
result["gates"]["aperture_clearance"] = {"pass": True, "evidence": "50 modeled doorway rays and the two previous collision rays are clear."}
result["gates"]["no_unresolved_material_discrepancy"]["evidence"] = "The two modeled doorway clashes are resolved. West sign graphics, shingle surface and source-matched room furnishings remain approximate."
(out / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(f"PLM r04 {result['exterior_score']:.2f} exterior, {new_score:.2f} interior")
