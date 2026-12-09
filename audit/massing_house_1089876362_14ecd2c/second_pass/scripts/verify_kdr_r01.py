import hashlib, json, os

BID = "massing_house_1089876362_14ecd2c"
BLEND = f"modular/buildings/{BID}.blend"
RDIR = f"audit/{BID}/second_pass/r01/renders"
FJSON = f"audit/{BID}/second_pass/r01/fresh_open_check.json"

sha = hashlib.sha256(open(BLEND, "rb").read()).hexdigest()
bm = os.path.getmtime(BLEND)
fj = json.load(open(FJSON))
pngs = sorted(fn for fn in os.listdir(RDIR) if fn.endswith(".png"))
dts = [os.path.getmtime(os.path.join(RDIR, fn)) - bm for fn in pngs]
stale = [fn for fn, dt in zip(pngs, dts) if dt <= 0]
print(f"BLEND_BYTES={os.path.getsize(BLEND)} SHA={sha} MATCH={sha == fj['sha256']}")
print(f"PASS_ALL={fj['PASS_ALL']} SAT={fj['diff_mat_coplanar_overlaps']}/{fj['same_mat_coplanar_overlaps']} BLOCKED={fj['blocked_glass_count']}/{fj['glass_faces_checked']}")
print(f"PNG_COUNT={len(pngs)} STALE={len(stale)} MIN_DT=+{min(dts):.1f}s MAX_DT=+{max(dts):.1f}s")
assert sha == fj["sha256"] and fj["PASS_ALL"] and len(pngs) == 26 and len(stale) == 0
print("ALL_KDR_R01_CHECKS_PASS=True")
