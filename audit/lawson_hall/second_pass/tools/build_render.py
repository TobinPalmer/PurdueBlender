# lawson_hall: one Blender session for (1) optional build, (2) the official sp_render views, (3) matched views
# and glazing close-ups with the same sp_render lighting. Saves Blender slot waits. Never saves the asset itself
# (the builder saves; render steps only read).
# run_blender.py --building lawson_hall -- --python <this> -- <ABS out_dir> [--build] [--asset p] [--views a,b]
#                [--res 900] [--samples 12] [--match] [--mscale 1.0] [--only m_lawson_ext_2006,...]
import sys, os, runpy, json, argparse
WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("--build", action="store_true"); ap.add_argument("--asset", default=None)
ap.add_argument("--views", default=""); ap.add_argument("--res", default="900"); ap.add_argument("--samples", default="12")
ap.add_argument("--match", action="store_true"); ap.add_argument("--mscale", type=float, default=1.0)
ap.add_argument("--only", default=""); ap.add_argument("--fresh", default=None); ap.add_argument("--keep", default=None)
a = ap.parse_args(argv)
asset = a.asset or os.environ.get("LWSN_OUT") or os.path.join(WC, "modular", "buildings", "lawson_hall.blend")
if a.build:
    runpy.run_path(os.path.join(WC, "modular", "buildings", "build_lawson_hall_second_pass.py"), run_name="__main__")
if a.fresh:      # reopen the saved file from disk, then run the shared fresh-open gate on it
    import bpy
    bpy.ops.wm.open_mainfile(filepath=asset)
    sys.argv = [sys.argv[0], "--", "Asset_lawson_hall", "Building_lawson_hall", "AssetRoot_lawson_hall", a.fresh]
    runpy.run_path(os.path.join(WC, "audit", "second_pass_rossen_next30", "tools", "fresh_open_check.py"), run_name="__main__")
if a.keep:       # exact cache copy <rev>_<sha12>.blend
    import hashlib, shutil
    sha = hashlib.sha256(open(asset, "rb").read()).hexdigest()
    dst = os.path.join(os.path.dirname(WC), "cache", "lawson_hall", "assets", "%s_%s.blend" % (a.keep, sha[:12]))
    shutil.copy2(asset, dst); print("KEPT", dst, sha)
sp = ["--", asset, a.out, "--res", a.res, "--samples", a.samples, "--collection", "Asset_lawson_hall"]
if a.views:
    sp += ["--views", a.views]
sys.argv = [sys.argv[0]] + sp
runpy.run_path(os.path.join(WC, "scripts", "second_pass", "sp_render.py"), run_name="__main__")

def se(u, n):
    return (5.3355 + 0.7085 * u + 0.7062 * n, -41.4717 + 0.7062 * u - 0.7085 * n)

# name: (camera xyz, target xyz, lens mm, (w, h)); local frame, metres. Estimated from the reference viewpoints
# recorded in reference_index.json / viewpoint_log.json (approximate, not surveyed).
V = {
    "m_lawson_ext_2006": (se(5.98, 20.0) + (1.7,), se(5.98, 0.0) + (6.5,), 22, (1200, 803)),
    "m_flickr_tim1522": (se(12.0, 38.0) + (1.7,), se(6.0, 0.0) + (6.0,), 26, (1200, 900)),
    "m_w23_commons": ((22.0, -86.0, 12.0), (2.0, -40.0, 7.0), 35, (1200, 900)),
    "m_science_2024": (se(6.5, 9.0) + (2.2,), se(5.5, 0.0) + (5.5,), 18, (1000, 1000)),
    "c_commons_east": ((34.0, -14.0, 1.7), (16.0, -9.0, 6.5), 30, (1000, 750)),
    "c_east_north": ((34.0, 40.0, 1.7), (15.0, 22.0, 6.5), 30, (1000, 750)),
    "c_west_windows": ((-34.0, 2.0, 1.7), (-13.3, 12.0, 7.0), 30, (1000, 750)),
    "c_southwest": ((-30.0, -58.0, 1.7), (-14.0, -38.0, 6.0), 30, (1000, 750)),
    "c_bow_south": ((-5.0, -64.0, 7.0), (-5.0, -42.5, 10.5), 35, (1000, 750)),
    "c_north": ((4.0, 66.0, 1.7), (2.0, 40.6, 5.5), 30, (1000, 750)),
    "c_northwest": ((-32.0, 62.0, 1.7), (-13.0, 40.0, 6.0), 30, (1000, 750)),
}
if a.match:
    import bpy
    from mathutils import Vector
    sc = bpy.context.scene
    sel = [s for s in a.only.split(",") if s] or list(V)
    os.makedirs(a.out, exist_ok=True)
    for nm in sel:
        loc, tgt, lens, res = V[nm]
        cd = bpy.data.cameras.new(nm); cd.lens = lens; cd.clip_end = 3000
        c = bpy.data.objects.new(nm, cd); sc.collection.objects.link(c); c.location = loc
        c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.camera = c
        sc.render.resolution_x = int(res[0] * a.mscale); sc.render.resolution_y = int(res[1] * a.mscale)
        sc.render.resolution_percentage = 100
        sc.render.filepath = os.path.join(a.out, nm + ".png")
        bpy.ops.render.render(write_still=True)
        print("matched", nm)
    json.dump({"note": "matched/close-up cameras (estimated); sp_render lighting; Cycles CPU",
               "samples": int(a.samples), "mscale": a.mscale,
               "cameras": {k: {"loc": V[k][0], "target": V[k][1], "lens_mm": V[k][2], "res": V[k][3]} for k in sel}},
              open(os.path.join(a.out, "matched_meta.json"), "w"), indent=1)
