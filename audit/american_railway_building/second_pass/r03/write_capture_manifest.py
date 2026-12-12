"""Validate exact Railway r03 capture evidence and write a relative file manifest."""
import hashlib
import json
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parent
expected = "251a77eeff4cdc24998bf82407be5add852a080e6f7bdf20cc519907b9c65ab6"
sha = hashlib.sha256((root.parent / "american_railway_building.blend").read_bytes()).hexdigest()
assert sha == expected
interior = json.loads((root / "interior/render_meta.json").read_text())
exterior = json.loads((root / "exterior/inspection.json").read_text())
settings = json.loads((root / "exterior/render_settings.json").read_text())
assert sha == interior["asset_sha256"] == exterior["asset_sha256"]
assert len(interior["views"]) == 8 and len(settings["cameras"]) == 13
captures = {}
for side, ext, views in (("interior", "jpg", interior["views"]), ("exterior", "png", settings["cameras"])):
    for name in views:
        path = root / side / f"{name}.{ext}"
        with Image.open(path) as image:
            dimensions = image.size
            image.verify()
        captures[f"{side}/{name}.{ext}"] = {"dimensions_px": dimensions,
                                            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
manifest = {"asset_sha256": sha, "blender": exterior["blender"], "captures": captures,
            "fresh_open": "fresh_open_r03.json", "shell_comparison": "shell_comparison.json"}
(root/"capture_manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
