# Standalone photographic revisions

Run from the repository root with the full LFS library available. Use the stable README rank. Each upgrade depends on the geometry, collection names and coordinates of the corresponding library. Save the candidate outside the published asset path.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/photo_upgrades/upgrade.py -- 121 /tmp/fuse.blend
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/photo_upgrades/sections.py -- 121 /tmp/fuse.blend /tmp/fuse-review
python3 scripts/photo_upgrades/section_sheet.py /tmp/fuse-review /tmp/fuse-section.jpg
```

The upgrade script covers ranks 9, 121, 31, 8, 113, 14, 33, 140, 210, 67, 50, 170, 166 and 94. Rank 168 uses its dedicated second-pass builder. The Honors South base geometry also uses its dedicated builder and supporting audit scripts. The section tools work directly on a saved library and need no upgrade step. The sheet script requires Pillow.

The section pass opens the library in a separate Blender process, records the input digest, renders four orthographic elevations and clips a top view at the recorded height. It intersects copies of the geometry with that plane for the outline overlay. For Alpha Epsilon Pi it excludes the large preview ground from framing. The render scene uses Workbench material colors with a fallback for textures. Only the perspective views should be used to compare finishes. No inspection settings are saved to the library.

Each [review entry](../../audit/campus_photo_review/results.json) links to the latest report for that asset. Compare the SHA-256 in the report with both inspection files before using the images. A new save requires a new review. Solo ratings remain provisional under the [photographic methodology](../../METHODOLOGY.md).
