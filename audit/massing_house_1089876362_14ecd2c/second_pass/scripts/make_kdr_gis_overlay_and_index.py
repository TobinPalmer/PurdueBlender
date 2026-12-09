import hashlib, json, math, os
from PIL import Image, ImageDraw

BID = "massing_house_1089876362_14ecd2c"
SRC_DIR = f"audit/{BID}/second_pass/sources"

ORIG_LAT = 40.4274; ORIG_LON = -86.9137
LAT_M = 111040.0; LON_M = 84810.60416539927

with open(f"{SRC_DIR}/purdue_gis_fid801.geojson") as f:
    gj = json.load(f)

ring_ll = gj["features"][0]["geometry"]["coordinates"][0]
if ring_ll[0] == ring_ll[-1]:
    ring_ll = ring_ll[:-1]

ring_xy = [((lon - ORIG_LON) * LON_M, (lat - ORIG_LAT) * LAT_M) for lon, lat in ring_ll]
print(f"Purdue GIS FID 801 vertices: {len(ring_xy)}")

best_len = 0.0; best_e = None
for i in range(len(ring_xy)):
    x1, y1 = ring_xy[i]
    x2, y2 = ring_xy[(i + 1) % len(ring_xy)]
    L = math.hypot(x2 - x1, y2 - y1)
    if L > best_len:
        best_len = L; best_e = (i, x1, y1, x2, y2)

i0, x1, y1, x2, y2 = best_e
vx, vy = -(x2 - x1) / best_len, -(y2 - y1) / best_len
if vy < 0:
    vx, vy = -vx, -vy
ux, uy = vy, -vx
theta_deg = math.degrees(math.atan2(uy, ux))
print(f"Longest edge idx={i0}->{i0+1} len={best_len:.4f}m")
print(f"uhat=({ux:.8f}, {uy:.8f}), vhat=({vx:.8f}, {vy:.8f}), theta={theta_deg:.6f} deg")

xs = [p[0] for p in ring_xy]; ys = [p[1] for p in ring_xy]
cx = 0.5 * (min(xs) + max(xs))
cy = 0.5 * (min(ys) + max(ys))
print(f"World bbox: X=[{min(xs):.4f}, {max(xs):.4f}] Y=[{min(ys):.4f}, {max(ys):.4f}] center=({cx:.4f}, {cy:.4f})")

def world_to_local(x, y):
    dx, dy = x - cx, y - cy
    return dx * ux + dy * uy, dx * vx + dy * vy

ring_uv = [world_to_local(x, y) for x, y in ring_xy]
print("\nVertex table (idx | World X, Y | Local u, v | edge len to next):")
for i in range(len(ring_xy)):
    x, y = ring_xy[i]
    u, v = ring_uv[i]
    nx, ny = ring_xy[(i + 1) % len(ring_xy)]
    el = math.hypot(nx - x, ny - y)
    print(f"  v{i:02d}: W=({x:9.4f}, {y:9.4f})  UV=({u:8.4f}, {v:8.4f})  len={el:7.4f}m")

geo_out = {
    "fid": 801,
    "cx": cx, "cy": cy,
    "ux": ux, "uy": uy,
    "vx": vx, "vy": vy,
    "theta_deg": theta_deg,
    "ring_xy": [[round(x, 6), round(y, 6)] for x, y in ring_xy],
    "ring_uv": [[round(u, 6), round(v, 6)] for u, v in ring_uv],
}
with open(f"{SRC_DIR}/kdr_fid801_frame.json", "w") as f:
    json.dump(geo_out, f, indent=2)

def latlon_to_tile(lat, lon, z):
    n = 2 ** z
    xt = (lon + 180.0) / 360.0 * n
    lr = math.radians(lat)
    yt = (1.0 - math.log(math.tan(lr) + 1.0 / math.cos(lr)) / math.pi) / 2.0 * n
    return xt, yt

CLAT = ORIG_LAT + 1020.243 / LAT_M
CLON = ORIG_LON + (-92.838) / LON_M
z = 20
xtf, ytf = latlon_to_tile(CLAT, CLON, z)
tx0, ty0 = int(xtf), int(ytf)

im = Image.open(f"{SRC_DIR}/esri_world_imagery_fid801_z20_mosaic.jpg").convert("RGB")
dr = ImageDraw.Draw(im)
pts = []
for lon, lat in ring_ll:
    xt, yt = latlon_to_tile(lat, lon, z)
    px = (xt - (tx0 - 1)) * 256.0
    py = (yt - (ty0 - 1)) * 256.0
    pts.append((px, py))
for i in range(len(pts)):
    dr.line([pts[i], pts[(i + 1) % len(pts)]], fill=(255, 220, 40), width=3)
    x, y = pts[i]
    dr.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 60, 40))
im.save(f"{SRC_DIR}/gis_footprint_overlay_z20.jpg", quality=95)
print("Saved gis_footprint_overlay_z20.jpg")

blk = f"{SRC_DIR}/gsv_11_east_rear_hill_2023-07.jpg"
if os.path.exists(blk):
    os.remove(blk)

idx_list = []
for fn in sorted(os.listdir(SRC_DIR)):
    fp = os.path.join(SRC_DIR, fn)
    if os.path.isfile(fp) and fn != "source_index.json":
        h = hashlib.sha256(open(fp, "rb").read()).hexdigest()
        idx_list.append({"file": fn, "bytes": os.path.getsize(fp), "sha256": h})
with open(f"{SRC_DIR}/source_index.json", "w") as f:
    json.dump(idx_list, f, indent=2)
print(f"Wrote source_index.json ({len(idx_list)} primary sources)")
