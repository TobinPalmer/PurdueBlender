import json, os

BID = "massing_house_1089876362_14ecd2c"
with open("modular/manifest.json") as f:
    m = json.load(f)

print("ORIGIN:", json.dumps(m["origin"], indent=2))
for key in ("assets", "buildings", "detailed_assets", "massing_assets"):
    arr = m.get(key)
    if isinstance(arr, list):
        for a in arr:
            if isinstance(a, dict) and a.get("id") == BID:
                print(f"FOUND in {key}:", json.dumps(a, indent=2))

for p in [
    f"modular/buildings/{BID}.blend",
    f"research/second_pass/buildings/{BID}",
    f"audit/{BID}",
]:
    print("PATH", p, "exists=", os.path.exists(p))
    if os.path.isdir(p):
        for root, _, files in os.walk(p):
            for fn in sorted(files):
                print("  ", os.path.join(root, fn))
