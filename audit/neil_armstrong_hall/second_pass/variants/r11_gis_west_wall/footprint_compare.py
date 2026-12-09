"""Compare ray-cast footprints (footprint_raycast.py PGMs) with the Purdue GIS FID 399 outline; draw the overlay.

python footprint_compare.py <gis_local.json> <ortho.jpg> <out_dir> <label>=<mask.pgm> [<label>=<mask.pgm> ...]
Writes <out_dir>/footprint_metrics.json and <out_dir>/footprint_overlay.jpg (one panel per mask on the 2023 ortho).
"""
import json
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFont

X0, X1, Y0, Y1 = -100.0, 95.0, -60.0, 40.0          # footprint_raycast grid (local metres)
OX0, OX1, OY0, OY1 = -95.0, 95.0, -60.0, 55.0       # na_ortho_2023_hr local_box
ANCHOR = (-109.0, 400.1893310546875)


def main():
    gis_path, ortho_path, out_dir = sys.argv[1:4]
    masks = [a.split("=", 1) for a in sys.argv[4:]]
    ring = json.load(open(gis_path))[0]
    res = {"gis": "Purdue GIS FID 399 ARMS (live layer, cache _placement_audit/sources/purdue_gis_live_4326.json), "
                  "local = project lon/lat approximation minus the placement marker", "anchor_xy": ANCHOR,
           "method": "ray-cast raster (footprint_raycast.py): down-hit above grade within 1.6 m of z 1.5 AND an up-hit "
                     "within 30 m; GIS rasterised on the same grid", "masks": {}}
    gx = [p[0] for p in ring]
    res["gis_x_min_local"] = round(min(gx), 2)
    res["gis_x_min_world"] = round(min(gx) + ANCHOR[0], 2)
    panels = []
    ortho = Image.open(ortho_path).convert("RGB")
    ow, oh = ortho.size

    def opx(x, y):
        return ((x - OX0) / (OX1 - OX0) * ow, (OY1 - y) / (OY1 - OY0) * oh)

    for label, path in masks:
        m = Image.open(path).convert("L")
        w, h = m.size
        step = (X1 - X0) / w

        def gpx(x, y):
            return ((x - X0) / step, (Y1 - y) / step)

        g = Image.new("L", (w, h), 0)
        ImageDraw.Draw(g).polygon([gpx(*p) for p in ring], fill=255)
        mb = m.point(lambda v: 255 if v > 127 else 0)
        inter = ImageChops.multiply(mb, g)
        union = ImageChops.lighter(mb, g)
        cnt = lambda im: im.histogram()[255]
        a_m, a_g, a_i, a_u = cnt(mb), cnt(g), cnt(inter), cnt(union)
        px = mb.load()
        sx = sy = 0.0
        xs = []
        for j in range(h):
            for i in range(w):
                if px[i, j]:
                    sx += i
                    sy += j
                    xs.append(i)
        gp = g.load()
        gsx = gsy = 0.0
        for j in range(h):
            for i in range(w):
                if gp[i, j]:
                    gsx += i
                    gsy += j
        cm = (X0 + (sx / a_m + 0.5) * step, Y1 - (sy / a_m + 0.5) * step)
        cg = (X0 + (gsx / a_g + 0.5) * step, Y1 - (gsy / a_g + 0.5) * step)
        outside = ImageChops.subtract(mb, g)
        xmin = X0 + min(xs) * step
        res["masks"][label] = {
            "mask": os.path.basename(path), "area_m2": round(a_m * step * step, 1), "gis_area_m2": round(a_g * step * step, 1),
            "iou": round(a_i / a_u, 4), "area_outside_gis_m2": round(cnt(outside) * step * step, 1),
            "area_gis_not_covered_m2": round(cnt(ImageChops.subtract(g, mb)) * step * step, 1),
            "centroid_local": [round(c, 2) for c in cm], "gis_centroid_local": [round(c, 2) for c in cg],
            "centroid_offset_m": round(((cm[0] - cg[0]) ** 2 + (cm[1] - cg[1]) ** 2) ** 0.5, 2),
            "x_min_local": round(xmin, 2), "x_min_world": round(xmin + ANCHOR[0], 2),
            "x_min_overshoot_m": round(min(gx) - xmin, 2)}
        # overlay panel: ortho, model footprint tinted, GIS outline red
        tint = Image.new("RGB", (w, h), (40, 120, 255))
        mm = mb.resize((int(round((X1 - X0) / (OX1 - OX0) * ow)), int(round((Y1 - Y0) / (OY1 - OY0) * oh))))
        panel = ortho.copy()
        x_off, y_off = [int(round(v)) for v in opx(X0, Y1)]
        big = Image.new("L", (ow, oh), 0)
        big.paste(mm, (x_off, y_off))
        tintb = Image.new("RGB", (ow, oh), (40, 120, 255))
        panel = Image.composite(Image.blend(panel, tintb, 0.45), panel, big)
        d = ImageDraw.Draw(panel)
        d.line([opx(*p) for p in ring], fill=(255, 40, 40), width=3)
        r = res["masks"][label]
        d.rectangle([0, 0, ow, 46], fill=(0, 0, 0))
        try:
            font = ImageFont.truetype("arial.ttf", 26)
        except Exception:
            font = None
        d.text((10, 8), "%s: IoU %.3f  centroid %.2f m  x_min %.2f (GIS %.2f)  outside GIS %.0f m2   red = GIS FID 399, blue = model"
               % (label, r["iou"], r["centroid_offset_m"], r["x_min_world"], res["gis_x_min_world"], r["area_outside_gis_m2"]),
               fill=(255, 255, 255), font=font)
        panels.append(panel)
    sheet = Image.new("RGB", (ow, oh * len(panels)), (0, 0, 0))
    for k, p in enumerate(panels):
        sheet.paste(p, (0, oh * k))
    sheet.thumbnail((1800, 2400))
    sheet.save(os.path.join(out_dir, "footprint_overlay.jpg"), quality=88)
    json.dump(res, open(os.path.join(out_dir, "footprint_metrics.json"), "w"), indent=1)
    print(json.dumps(res["masks"], indent=1))


if __name__ == "__main__":
    main()
