import hashlib, json, os

BID = "massing_house_1089876362_14ecd2c"
SRC_DIR = f"audit/{BID}/second_pass/sources"
# Keep JSON LiDAR summary; remove raw 3.6MB GeoTIFF so repo stays lean
tif = f"{SRC_DIR}/in2018_29951885_12_ndhm.tif"
if os.path.exists(tif):
    os.remove(tif)

idx = []
for fn in sorted(os.listdir(SRC_DIR)):
    fp = os.path.join(SRC_DIR, fn)
    if os.path.isfile(fp) and fn != "source_index.json":
        h = hashlib.sha256()
        with open(fp, "rb") as f:
            while True:
                b = f.read(65536)
                if not b:
                    break
                h.update(b)
        idx.append({"file": fn, "bytes": os.path.getsize(fp), "sha256": h.hexdigest()})

with open(f"{SRC_DIR}/source_index.json", "w") as f:
    json.dump(idx, f, indent=2)
print(f"Indexed {len(idx)} primary sources.")
