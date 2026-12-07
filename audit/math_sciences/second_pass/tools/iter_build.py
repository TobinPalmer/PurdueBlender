# One-shot iteration for math_sciences: rebuild the asset, fresh-open check, diagnostics, close-up renders and a
# contact sheet (Blender always via run_blender.py, Cycles CPU, absolute paths). Outputs go to the cache folder.
# Usage: python audit/math_sciences/second_pass/tools/iter_build.py <tag> [--res 800] [--samples 12]
#        [--views a,b] [--no-render] [--no-build]
import subprocess, sys, os, json, argparse, glob

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
C = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\math_sciences"
ap = argparse.ArgumentParser()
ap.add_argument("tag")
ap.add_argument("--res", type=int, default=800)
ap.add_argument("--samples", type=int, default=12)
ap.add_argument("--views", default="")
ap.add_argument("--no-render", action="store_true")
ap.add_argument("--no-build", action="store_true")
a = ap.parse_args()
os.chdir(WC)
RB = [sys.executable, "audit/second_pass_rossen_next30/tools/run_blender.py", "--building", "math_sciences", "--"]
A = os.path.join(WC, "modular", "buildings", "math_sciences.blend")


def run(args, log):
    lp = os.path.join(C, log)
    with open(lp, "w", encoding="utf-8", errors="replace") as f:
        r = subprocess.run(RB + args, stdout=f, stderr=subprocess.STDOUT)
    return r.returncode, open(lp, encoding="utf-8", errors="replace").read()


def errors(txt):
    return [l for l in txt.splitlines() if "Error" in l or "Traceback" in l][:12]


if not a.no_build:
    rc, txt = run([A, "--python", os.path.join(WC, "modular", "buildings", "build_math_sciences_second_pass.py")],
                  "build_%s.log" % a.tag)
    m = [l for l in txt.splitlines() if "MATH_SP_BUILD_OK" in l]
    if not m:
        print("BUILD FAILED rc", rc)
        print("\n".join(txt.splitlines()[-40:]))
        sys.exit(1)
    print(m[-1])

fo = os.path.join(C, "fresh_open_%s.json" % a.tag)
rc, txt = run([A, "--python", os.path.join(WC, "audit", "second_pass_rossen_next30", "tools", "fresh_open_check.py"), "--",
               "Asset_math_sciences", "Building_math_sciences", "AssetRoot_math_sciences", fo], "fresh_%s.log" % a.tag)
try:
    d = json.load(open(fo, encoding="utf-8"))
    for k, v in d.items():
        s = json.dumps(v)
        print("FRESH", k, s if len(s) < 300 else s[:300] + "...")
except Exception as e:
    print("FRESH FAILED", e, errors(txt))

dj = os.path.join(C, "diag_%s.json" % a.tag)
rc, txt = run([A, "--python", os.path.join(WC, "audit", "math_sciences", "second_pass", "tools", "diag_objects.py"), "--", dj],
              "diag_%s.log" % a.tag)
try:
    g = json.load(open(dj, encoding="utf-8"))
    print("DIAG excluded_collections", g["excluded_collections"], "child_collections", g["child_collections"])
    for o in g["below"]:
        print("BELOW", o["name"], o["min"], o["max"], "hide_render", o["hide_render"], o["collections"], o["materials"][:2])
    for o in g["nw_corner"]:
        print("NWC", o["name"], o["min"], o["max"], "hide_render", o["hide_render"], o["materials"][:3])
    print("HIDDEN", len(g["hidden"]), g["hidden"][:40])
    print("LIGHTS", len(g.get("lights", [])), "LIGHTLIKE", len(g.get("lightlike", [])), "WORLD", g.get("world"))
    for L in g.get("lights", [])[:40]:
        print("LIGHT", L["name"], L["light_type"], L["energy"], L["size"], L["loc"], "cam", L["visible_camera"],
              "hr", L["hide_render"], "asset", L["in_asset"])
    for L in g.get("lightlike", [])[:40]:
        print("LIGHTLIKE", L["name"], L["min"], L["max"], L["materials"], "hr", L["hide_render"])
except Exception as e:
    print("DIAG FAILED", e, errors(txt))

if not a.no_render:
    od = os.path.join(C, "view", a.tag + "_cu")
    args = [A, "--python", os.path.join(WC, "audit", "math_sciences", "second_pass", "tools", "closeups.py"), "--",
            A, od, str(a.res), str(a.samples)]
    if a.views:
        args.append(a.views)
    rc, txt = run(args, "cu_%s.log" % a.tag)
    pngs = sorted(glob.glob(os.path.join(od, "*.png")))
    print("CLOSEUPS", len(pngs), errors(txt))
    try:
        from PIL import Image, ImageDraw
        tw = 520
        ims = [Image.open(p).convert("RGB") for p in pngs]
        if ims:
            th = int(ims[0].height * tw / ims[0].width)
            cols = 3
            rows = (len(ims) + cols - 1) // cols
            sheet = Image.new("RGB", (cols * tw, rows * (th + 18)), (255, 255, 255))
            dr = ImageDraw.Draw(sheet)
            for i, (p, im) in enumerate(zip(pngs, ims)):
                x, y = (i % cols) * tw, (i // cols) * (th + 18)
                sheet.paste(im.resize((tw, th)), (x, y + 18))
                dr.text((x + 4, y + 3), os.path.basename(p), fill=(0, 0, 0))
            sheet.save(os.path.join(od, "_sheet.jpg"), quality=88)
            print("SHEET", os.path.join(od, "_sheet.jpg"))
    except Exception as e:
        print("SHEET FAILED", e)
print("ITER_DONE", a.tag)
