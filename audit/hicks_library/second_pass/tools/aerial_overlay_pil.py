"""Plain-Python aerial overlay for Hicks: stitch Esri tiles, draw GIS ring (local frame) and save crops.

python aerial_overlay_pil.py <tiles_dir> <out.jpg> [zoom]
"""
import json, math, sys, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw

KX = 111412.84 * math.cos(math.radians(40.4274))
KY = 111040.0
ORIGIN = (88.25, -317.24000549316406)
RING_LL = [[-86.9127625310547, 40.4246219184872], [-86.91276086787, 40.4245978424789], [-86.9125598316027, 40.4245988634171], [-86.912558623957, 40.4246218919133], [-86.912474539144, 40.4246220148059], [-86.9124744489164, 40.4245867142314], [-86.9125081043361, 40.4245866540558], [-86.9125074778488, 40.4245219813369], [-86.9124752228869, 40.4245221258443], [-86.9124747097664, 40.4244552023859], [-86.9126170186416, 40.4244545891401], [-86.9126194014345, 40.424478254399], [-86.9127030556146, 40.4244778288576], [-86.9127006045737, 40.4244527910081], [-86.912838998512, 40.4244521717112], [-86.9128395443313, 40.4245204402313], [-86.9128087623488, 40.4245205870038], [-86.9128092478194, 40.424584353622], [-86.9128423289121, 40.4245841005007], [-86.9128428098147, 40.424621295696]]


def ll_to_local(lon, lat):
    return (lon + 86.9137) * KX - ORIGIN[0], (lat - 40.4274) * KY - ORIGIN[1]


def local_to_ll(x, y):
    return -86.9137 + (x + ORIGIN[0]) / KX, 40.4274 + (y + ORIGIN[1]) / KY


def ll_to_tilef(lat, lon, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


if __name__ == "__main__":
    tdir = Path(sys.argv[1]); out = sys.argv[2]
    z = int(sys.argv[3]) if len(sys.argv) > 3 else 20
    half = float(sys.argv[4]) if len(sys.argv) > 4 else 40.0
    tdir.mkdir(parents=True, exist_ok=True)
    lon0, lat0 = local_to_ll(-half, -half)
    lon1, lat1 = local_to_ll(half, half)
    tx0, ty1 = ll_to_tilef(lat0, lon0, z)
    tx1, ty0 = ll_to_tilef(lat1, lon1, z)
    X0, X1, Y0, Y1 = int(tx0), int(tx1), int(ty0), int(ty1)
    W = (X1 - X0 + 1) * 256; H = (Y1 - Y0 + 1) * 256
    canvas = Image.new("RGB", (W, H))
    meta = []
    for tx in range(X0, X1 + 1):
        for ty in range(Y0, Y1 + 1):
            f = tdir / f"esri_{z}_{tx}_{ty}.jpg"
            url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty}/{tx}"
            if not f.exists():
                f.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "PurdueBlenderResearch/1.0 (hicks_library second pass)"}), timeout=60).read())
            canvas.paste(Image.open(f).convert("RGB"), ((tx - X0) * 256, (ty - Y0) * 256))
            meta.append({"file": f.name, "url": url})

    def px(x, y):
        lon, lat = local_to_ll(x, y)
        fx, fy = ll_to_tilef(lat, lon, z)
        return (fx - X0) * 256, (fy - Y0) * 256

    ov = canvas.copy()
    d = ImageDraw.Draw(ov)
    ring = [ll_to_local(lo, la) for lo, la in RING_LL]
    pts = [px(x, y) for x, y in ring]
    d.line(pts + [pts[0]], fill=(255, 230, 0), width=1)
    for i, (x, y) in enumerate(ring):
        p = px(x, y)
        d.text((p[0] + 2, p[1] + 2), str(i), fill=(255, 60, 60))
    # 5 m grid ticks
    for g in range(-40, 41, 10):
        a = px(g, -half); b = px(g, half)
        d.line([a, b], fill=(0, 200, 255), width=1)
        a = px(-half, g); b = px(half, g)
        d.line([a, b], fill=(0, 200, 255), width=1)
        d.text(px(g, -half + 1), str(g), fill=(0, 255, 255))
        d.text(px(-half + 1, g), str(g), fill=(0, 255, 255))
    a = px(-half, half); b = px(half, -half)
    box = (int(a[0]), int(a[1]), int(b[0]), int(b[1]))
    canvas.crop(box).save(out.replace(".jpg", "_raw.jpg"), quality=92)
    ov.crop(box).save(out, quality=92)
    Path(out.replace(".jpg", "_meta.json")).write_text(json.dumps({"zoom": z, "half_m": half, "tiles": meta,
        "ring_local": ring, "provider": "Esri World Imagery", "note": "grid lines every 10 m in Hicks local frame (origin = manifest placement origin)"}, indent=1))
    print("ring_local", [(round(x, 2), round(y, 2)) for x, y in ring])
    print("crop px", box, "size", ov.crop(box).size)
