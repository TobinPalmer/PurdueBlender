"""One headless Blender session for a revision's evidence set, run on the SAVED asset (never saves).

python audit/second_pass_rossen_next30/tools/run_blender.py --building neil_armstrong_hall --timeout 14400 -- \
    <ABS asset.blend> [--python <ABS builder>] --python <ABS this file> -- <ABS asset.blend> <ABS rev dir> \
    [--sets check,fresh,interior,plans,matched,views] [--res N] [--samples N] [--vres N] [--vsamples N] [--views a,b]
    [--cres N] [--csamples N] [--ionly a,b] [--monly a,b] [--ponly a,b]

Sets run in the order given in --sets. Before each set the asset is re-opened from disk, so no set sees another set's
(or a preceding builder's) in-memory state; that also makes the fresh-open check valid when this script runs right
after a builder that saved the asset in the same session.
  check    interior_render.py with <rev dir>/wip/cams_check.json -> <rev dir>/wip/check/ (quick WIP look; --cres
           and --csamples, default 800 px / 12 samples; cameras with their own 'res' keep it)
  fresh    shared audit/second_pass_rossen_next30/tools/fresh_open_check.py -> <rev dir>/fresh_open_<rev>.json
  matched  interior_render.py with <rev dir>/cams_ext.json   -> <rev dir>/matched/
  interior interior_render.py with <rev dir>/cams_int.json   -> <rev dir>/interior/
  plans    interior_render.py with <rev dir>/cams_plan.json  -> <rev dir>/plans/
  views    shared scripts/second_pass/sp_render.py (official views; it opens the asset itself) -> <rev dir>/views/
--res/--samples go to interior_render for matched/interior/plans (cameras with their own 'res' keep it);
--vres/--vsamples/--views go to sp_render (its defaults when omitted).
"""
import bpy, os, sys, runpy, time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
FRESH = os.path.join(REPO, "audit", "second_pass_rossen_next30", "tools", "fresh_open_check.py")
IR = os.path.join(HERE, "interior_render.py")
SPR = os.path.join(REPO, "scripts", "second_pass", "sp_render.py")
COLL, SCENE, ROOT = "Asset_neil_armstrong_hall", "Building_neil_armstrong_hall", "AssetRoot_neil_armstrong_hall"
CAMS = {"matched": "cams_ext.json", "interior": "cams_int.json", "plans": "cams_plan.json"}
SETS = ("check", "fresh", "views") + tuple(CAMS)


def call(script, args):
    sys.argv = [sys.argv[0], "--"] + [str(a) for a in args]
    t = time.time()
    print("FINAL_PASS start", os.path.basename(script), args, flush=True)
    runpy.run_path(script, run_name="__main__")
    print("FINAL_PASS done %s in %.0f s" % (os.path.basename(script), time.time() - t), flush=True)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    asset, rev_dir = a[0], a[1]
    opt = {"--sets": "fresh,matched,interior,plans,views", "--res": "", "--samples": "", "--vres": "",
           "--vsamples": "", "--views": "", "--cres": "800", "--csamples": "12",
           "--ionly": "", "--monly": "", "--ponly": ""}
    for i, s in enumerate(a):
        if s in opt and i + 1 < len(a):
            opt[s] = a[i + 1]
    if not (os.path.isabs(asset) and os.path.isabs(rev_dir)):
        raise SystemExit("final_pass: the asset and rev dir paths must be absolute")
    if os.path.normcase(os.path.abspath(bpy.data.filepath)) != os.path.normcase(os.path.abspath(asset)):
        raise SystemExit("final_pass: start Blender on the asset itself (open file: %r)" % bpy.data.filepath)
    rev = os.path.basename(os.path.normpath(rev_dir))
    sets = [s for s in opt["--sets"].split(",") if s]
    bad = [s for s in sets if s not in SETS]
    if bad:
        raise SystemExit("final_pass: unknown sets %s (known: %s)" % (bad, ",".join(SETS)))
    q = [x for k in ("--res", "--samples") if opt[k] for x in (k, opt[k])]
    for s in sets:
        if s == "views":
            v = [x for k, f in (("--vres", "--res"), ("--vsamples", "--samples"), ("--views", "--views")) if opt[k]
                 for x in (f, opt[k])]
            call(SPR, [asset, os.path.join(rev_dir, "views"), "--collection", COLL] + v)
            continue
        bpy.ops.wm.open_mainfile(filepath=asset)
        if s == "fresh":
            call(FRESH, [COLL, SCENE, ROOT, os.path.join(rev_dir, "fresh_open_%s.json" % rev)])
        elif s == "check":
            call(IR, [os.path.join(rev_dir, "wip", "check"), os.path.join(rev_dir, "wip", "cams_check.json"),
                      "--res", opt["--cres"], "--samples", opt["--csamples"]])
        else:
            only = opt[{"interior": "--ionly", "matched": "--monly", "plans": "--ponly"}[s]]
            call(IR, [os.path.join(rev_dir, s), os.path.join(rev_dir, CAMS[s])] + q + (["--only", only] if only else []))
    print("FINAL_PASS all sets done:", ",".join(sets), flush=True)


main()
