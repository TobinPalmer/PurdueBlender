# Re-render only the S03 matched view of a packaged revision and rebuild its four S03 comparison JPEGs
# (used after the S03 camera refit; the asset is not touched).
#   python s03_refresh.py rNN
import subprocess, sys, os, json, shutil

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
C = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\american_railway_building"
SP = os.path.join(WC, "audit", "american_railway_building", "second_pass")
T = os.path.join(SP, "tools")
ASSET = os.path.join(WC, "modular", "buildings", "american_railway_building.blend")
RB = [sys.executable, os.path.join(WC, "audit", "second_pass_rossen_next30", "tools", "run_blender.py"),
      "--building", "american_railway_building", "--"]
rev = sys.argv[1]
RD, DEV = os.path.join(SP, rev), os.path.join(C, "dev", rev + "_final")
CMP = os.path.join(RD, "comparisons")


def run(cmd, tail=2):
    p = subprocess.run(cmd, cwd=WC, capture_output=True, text=True)
    out = ((p.stdout or "") + (p.stderr or "")).strip().splitlines()
    print("$", " ".join(os.path.basename(c) if len(c) > 60 else c for c in cmd)[:160])
    print("\n".join(out[-tail:]))
    print("exit", p.returncode, flush=True)
    return p.returncode


meta_all = os.path.join(DEV, "matched_render_meta.json")
bak = meta_all + ".bak"
if os.path.exists(meta_all):
    shutil.copy2(meta_all, bak)
s03json = os.path.join(SP, "research_s03_fit.json")
run(RB + [ASSET, "--python", os.path.join(T, "render_matched.py"), "--", DEV, "--views", "s03_emergency",
          "--scale", "1.0", "--samples", "24", "--s03", s03json])
shutil.copy2(meta_all, os.path.join(DEV, "matched_render_meta_s03.json"))
if os.path.exists(bak):
    shutil.move(bak, meta_all)
py = sys.executable
cs, cc = os.path.join(T, "compare_sheets.py"), os.path.join(T, "crop_compare.py")
ref, ren = os.path.join(C, "sources", "emerg_Rail-Building-1.jpg"), os.path.join(DEV, "s03_emergency.png")
for j in [
    [py, cs, "pair", os.path.join(CMP, "s03_pair.jpg"), ref, ren, "S03 Purdue Emergency Preparedness photo (current) | fitted-camera render", "--overlay"],
    [py, cc, ref, ren, os.path.join(CMP, "s03_crop_upper_sw.jpg"), "240,20,820,520", "1.0", "S03 upper SW face"],
    [py, cc, ref, ren, os.path.join(CMP, "s03_crop_sw_entrance.jpg"), "290,520,630,900", "1.3", "S03 SW entrance"],
    [py, cc, ref, ren, os.path.join(CMP, "s03_crop_corner_se.jpg"), "760,60,1396,760", "0.9", "S03 corner C and SE face"],
]:
    run(j, tail=1)
rm = os.path.join(RD, "render_meta.json")
if os.path.exists(rm):
    meta = json.load(open(rm, encoding="utf-8"))
    meta.setdefault("matched_and_closeups", {})["matched_render_meta_s03"] = json.load(open(os.path.join(DEV, "matched_render_meta_s03.json")))
    meta["s03_camera"] = "research_s03_fit.json (refit with SE-face constraints, tools/fit_s03b.py)"
    for nm in ("s03_pair.jpg", "s03_crop_upper_sw.jpg", "s03_crop_sw_entrance.jpg", "s03_crop_corner_se.jpg"):
        meta.setdefault("comparisons", {})[nm] = round(os.path.getsize(os.path.join(CMP, nm)) / 1e6, 2)
    json.dump(meta, open(rm, "w", encoding="utf-8"), indent=1)
print("S03_REFRESH_DONE", rev)
