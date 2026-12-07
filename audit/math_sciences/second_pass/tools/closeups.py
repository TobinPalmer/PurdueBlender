# Close-up + matched-view renders for math_sciences (Cycles CPU), reusing scripts/second_pass/sp_render.py setup.
# Usage (via run_blender.py): -- <blend> --python closeups.py -- <blend> <ABS out dir> [res] [samples] [views,comma]
import bpy, sys, os, json, importlib.util, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
blend, out = argv[0], argv[1]
res = int(argv[2]) if len(argv) > 2 else 1100
samples = int(argv[3]) if len(argv) > 3 else 24
sel = argv[4].split(",") if len(argv) > 4 and argv[4] else None
here = os.path.dirname(os.path.abspath(__file__))
repo = os.path.abspath(os.path.join(here, "..", "..", "..", ".."))
spec = importlib.util.spec_from_file_location("sp_render", os.path.join(repo, "scripts", "second_pass", "sp_render.py"))
spr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(spr)

VIEWS = {
    # close-ups
    "cu_west_strips": ((-16.0, -9.0, 13.0), (-5.55, -6.0, 17.0), 55),
    "cu_west_canopy": ((-14.0, -19.5, 1.7), (-6.0, -8.0, 3.4), 32),
    "cu_west_entrance": ((-13.0, -12.5, 1.7), (-5.0, -20.0, 2.4), 30),
    "cu_top_west": ((-34.0, -2.0, 30.0), (-3.0, -5.0, 35.0), 45),
    "cu_top_east": ((46.0, -2.0, 30.0), (15.0, -5.0, 35.0), 45),
    "cu_nw_corner": ((-12.0, 20.0, 1.7), (-6.0, 11.0, 1.5), 30),
    "cu_south_base": ((4.0, -52.0, 6.0), (6.0, -30.0, 8.0), 35),
    "cu_north_neck": ((-16.0, 27.0, 1.7), (3.0, 17.0, 3.5), 28),
    "cu_east_ground": ((30.0, -24.0, 1.7), (17.5, -12.0, 3.4), 32),
    "cu_roof": ((6.0, -48.0, 62.0), (6.0, -8.0, 36.0), 35),
    "cu_singles_south": ((-12.0, -42.0, 16.0), (-4.0, -27.05, 20.0), 50),
    "cu_ne_corner": ((30.0, 26.0, 1.7), (16.5, 12.5, 1.5), 30),
    "cu_vestibule": ((-16.0, 5.0, 1.7), (-7.0, 10.5, 1.4), 32),
    # matched to reference viewpoints (approximate; see viewpoint_log.json)
    "match_823_se": ((42.0, -72.0, 1.7), (6.0, -6.0, 17.0), 35),
    "match_824_w": ((-110.0, -6.0, 14.0), (0.0, -6.0, 15.0), 50),
    "match_stats_sw": ((-28.0, -44.0, 1.7), (-5.5, -14.0, 16.0), 35),
    # r02: from the r01 reviewer's photo fits (EVENTS: yaw 160.24 deg, pitch 31.26 deg, f 528.5 px @ W 1200; fitted
    # z -0.48 raised to 0.30 above the ground plane). FLICKR: pitch raised to 13.18 deg so the crown stays in frame.
    "match_events_e": ((40.03, -19.26, 0.30), (15.90, -10.59, 15.87), 15.86),
    "match_flickr_wnw": ((-90.33, 42.89, 10.97), (-3.95, -2.04, 33.77), 67.27),
}

os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_math_sciences")
mn, mx = spr.world_bounds(list(col.all_objects))
spr.setup_scene(res)
sc.cycles.samples = samples
spr.add_ground(mn, mx)
meta = {"blend": blend, "sha256": spr.sha256(blend), "res": res, "samples": samples, "cameras": {}}
for nm, (loc, tgt, lens) in VIEWS.items():
    if sel and nm not in sel:
        continue
    for o in list(bpy.data.objects):
        if o.name.startswith("SP_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    spr.cam_at(sc, loc, tgt, lens=lens)
    sc.render.filepath = os.path.join(out, nm + ".png")
    bpy.ops.render.render(write_still=True)
    meta["cameras"][nm] = {"loc": loc, "target": tgt, "lens": lens}
    print("rendered", nm)
json.dump(meta, open(os.path.join(out, "closeups_meta.json"), "w"), indent=1)
