# Chained Blender job for american_railway_building (brief section 4 "Current load": dependent steps in ONE main-lane job).
# Runs in the same Blender process right after the builder:
#   python audit/second_pass_rossen_next30/tools/run_blender.py --building american_railway_building --no-quick \
#       --timeout 28800 --wait 36000 -- --python <builder.py> --python <this file> -- \
#       <ABS asset.blend> <ABS official_out_dir | -> <ABS matched_out_dir | -> [--foc <ABS json>] [--s03 <ABS fit json>]
#       [--s03-scale 1.0] [--views all|a,b|none] [--scale 0.6] [--samples 16] [--official-views a,b] [--res 1100]
# Order: fresh reopen + fresh_open_check -> S03 matched view -> other matched views -> official sp_render set.
# Every step reopens the saved asset from disk first; nothing here saves the .blend.
import bpy, sys, os, runpy, json, time, shutil, traceback

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
T = os.path.join(WC, "audit", "american_railway_building", "second_pass", "tools")
SP_RENDER = os.path.join(WC, "scripts", "second_pass", "sp_render.py")
FOC = os.path.join(WC, "audit", "second_pass_rossen_next30", "tools", "fresh_open_check.py")
RM = os.path.join(T, "render_matched.py")

argv = sys.argv[sys.argv.index("--") + 1:]
pos = [a for a in argv[:3]]
ASSET = os.path.abspath(pos[0])
OFF = None if pos[1] == "-" else os.path.abspath(pos[1])
MOUT = None if pos[2] == "-" else os.path.abspath(pos[2])
opts = {"--foc": "", "--s03": "", "--s03-scale": "1.0", "--views": "all", "--scale": "0.6", "--samples": "16",
        "--official-views": "", "--res": "1100"}
i = 3
while i < len(argv):
    opts[argv[i]] = argv[i + 1]
    i += 2
T0 = time.time()
RESULTS = []


def stamp():
    return "%.1f min" % ((time.time() - T0) / 60.0)


def run_script(path, args):
    saved = sys.argv[:]
    sys.argv = [saved[0], "--"] + list(args)
    try:
        runpy.run_path(path, run_name="__main__")
    except SystemExit as ex:
        if ex.code not in (None, 0):
            raise
    finally:
        sys.argv = saved


def step(name, fn):
    print("CHAIN start %s at %s" % (name, stamp()), flush=True)
    try:
        fn()
        RESULTS.append((name, "ok", stamp()))
        print("CHAIN done %s at %s" % (name, stamp()), flush=True)
    except Exception:
        traceback.print_exc()
        RESULTS.append((name, "FAILED", stamp()))
        print("CHAIN FAILED %s at %s" % (name, stamp()), flush=True)


def reopen():
    bpy.ops.wm.open_mainfile(filepath=ASSET)


def do_foc():
    reopen()
    run_script(FOC, ["Asset_american_railway_building", "Building_american_railway_building", "AssetRoot", opts["--foc"]])


def do_s03():
    reopen()
    run_script(RM, [MOUT, "--views", "s03_emergency", "--scale", opts["--s03-scale"], "--samples", opts["--samples"],
                    "--s03", opts["--s03"]])
    shutil.copy2(os.path.join(MOUT, "matched_render_meta.json"), os.path.join(MOUT, "matched_render_meta_s03.json"))


def do_matched():
    reopen()
    run_script(RM, [MOUT, "--views", opts["--views"], "--scale", opts["--scale"], "--samples", opts["--samples"]])


def do_official():
    a = [ASSET, OFF, "--collection", "Asset_american_railway_building", "--res", opts["--res"]]
    if opts["--official-views"]:
        a += ["--views", opts["--official-views"]]
    run_script(SP_RENDER, a)


if opts["--foc"]:
    step("fresh_open_check", do_foc)
if MOUT and opts["--s03"] and opts["--s03-scale"] != "0":
    step("s03_matched", do_s03)
if MOUT and opts["--views"] != "none":
    step("matched_views", do_matched)
if OFF:
    step("official_set", do_official)
print("CHAIN_SUMMARY " + json.dumps(RESULTS), flush=True)
if any(r[1] != "ok" for r in RESULTS):
    raise SystemExit(1)
print("CHAIN_OK", stamp(), flush=True)
