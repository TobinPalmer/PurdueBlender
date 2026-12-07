# lawson_hall: compact summary of a build_report.json (for change_log.md).
# python audit/lawson_hall/second_pass/tools/report_summary.py <rev>
import sys, os, json
WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
rev = sys.argv[1]
R = json.load(open(os.path.join(WC, "audit", "lawson_hall", "second_pass", rev, "build_report.json")))
print("keys:", sorted(R))
print("deleted:", len(R.get("deleted", [])))
print("shifts:", json.dumps(R.get("shifts", []))[:1500])
print("audit_summary:", R.get("audit_summary"))
au = R.get("audit", [])
for a in au:
    if a.get("action") in ("hidden", "log_only", "near_wall_kept"):
        print(" ", a.get("action"), a.get("name"), a.get("bbox"))
mv = [a for a in au if a.get("action") == "moved"]
if mv:
    mx = max(mv, key=lambda a: abs(a["delta"][0]) + abs(a["delta"][1]))
    print("moved:", len(mv), "largest:", mx["name"], mx["delta"])
for k in ("lights", "notes"):
    print(k + ":", json.dumps(R.get(k, []))[:1200])
for k, v in R.items():
    if k not in ("deleted", "shifts", "audit", "lights", "notes", "audit_summary"):
        print(k + ":", json.dumps(v)[:300])
