"""Prepare committed reference snapshots for psychological_sciences (PSYC) second pass.

Writes downscaled JPEGs (long edge <= 1600 px, quality 88) into audit/psychological_sciences/second_pass/sources/
from originals kept in the dossier folder / cache, plus annotated ortho crops in the PSYC local frame.
Ortho registration (dossier): x = (px - 621) * 0.1696, y = (493 - py) * 0.222  (Esri World Imagery crop).
"""
import json
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

WC = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences")
DOS = WC / "research/second_pass/buildings/psychological_sciences/sources"
OUT = WC / "audit/psychological_sciences/second_pass/sources"
OUT.mkdir(parents=True, exist_ok=True)

RING = [(-38.85, 0.969), (-35.346, 0.962), (-35.309, 20.927), (-12.22, 20.883), (-12.219, 21.404), (-11.382, 21.402),
        (-11.376, 24.121), (31.629, 24.039), (31.629, 24.344), (32.391, 24.342), (32.384, 20.761), (38.858, 20.749),
        (38.85, 16.53), (35.395, 16.537), (35.357, -3.324), (-3.913, -3.249), (-3.876, -6.319), (-3.938, -16.115),
        (-1.095, -16.12), (-1.106, -21.912), (-3.796, -21.906), (-3.801, -24.345), (-13.144, -24.327),
        (-13.139, -21.889), (-15.829, -21.883), (-15.818, -16.092), (-12.976, -16.098), (-12.958, -6.573),
        (-14.024, -6.571), (-14.024, -6.394), (-31.047, -6.361), (-31.047, -6.666), (-31.809, -6.665),
        (-31.802, -3.208), (-38.858, -3.195)]
PEIRCE_OSM = [(-28.0, -24.9), (-27.6, -43.8), (-27.6, -45.6), (-27.5, -50.5), (-11.9, -50.2), (-4.4, -50.0),
              (-4.5, -43.9), (11.6, -43.6), (11.2, -24.3), (-3.2, -24.5), (-12.8, -24.7)]


def down(src, dst, edge=1600, transpose=True):
    im = Image.open(src)
    if transpose:
        im = ImageOps.exif_transpose(im)
    im = im.convert("RGB")
    im.thumbnail((edge, edge), Image.LANCZOS)
    im.save(dst, quality=88)
    return im.size


def ortho_crop(dst, x0, x1, y0, y1, sc=3, outlines=((RING, (255, 0, 255)),), grid=5, label=10):
    im = Image.open(DOS / "current_world_imagery.jpg").convert("RGB")

    def px(xl, yl):
        return 621 + xl / 0.1696, 493 - yl / 0.222
    l, t = px(x0, y1)
    r, b = px(x1, y0)
    l, t, r, b = max(0, int(l)), max(0, int(t)), min(im.width, int(r)), min(im.height, int(b))
    c = im.crop((l, t, r, b)).resize(((r - l) * sc, (b - t) * sc), Image.LANCZOS)
    dr = ImageDraw.Draw(c)
    import math
    for gx in range(int(math.ceil(x0 / grid)) * grid, int(x1) + 1, grid):
        X = (px(gx, 0)[0] - l) * sc
        dr.line([(X, 0), (X, c.height)], fill=(255, 255, 0) if gx % label == 0 else (110, 110, 0), width=1)
        if gx % label == 0:
            dr.text((X + 2, 2), "x%d" % gx, fill=(255, 255, 0))
    for gy in range(int(math.ceil(y0 / grid)) * grid, int(y1) + 1, grid):
        Y = (px(0, gy)[1] - t) * sc
        dr.line([(0, Y), (c.width, Y)], fill=(0, 255, 255) if gy % label == 0 else (0, 110, 110), width=1)
        if gy % label == 0:
            dr.text((2, Y + 2), "y%d" % gy, fill=(0, 255, 255))
    for poly, col in outlines:
        pts = [((px(a, bb)[0] - l) * sc, (px(a, bb)[1] - t) * sc) for a, bb in poly]
        dr.line(pts + [pts[0]], fill=col, width=2)
    c.thumbnail((1600, 1600), Image.LANCZOS)
    c.save(dst, quality=88)
    return c.size


def main():
    rec = {}
    rec["PSYC-V1"] = down(DOS / "psych_sciences_door_2014_original.jpg", OUT / "PSYC-V1_door_lettering_2014_1600.jpg")
    rec["PSYC-V2"] = down(CACHE / "research/psych_sciences_sign_2014_upright_full.jpg",
                          OUT / "PSYC-V2_sign_with_Peirce_NW_corner_2014_1600.jpg", transpose=False)
    p1 = WC / "research/second_pass/buildings/peirce_hall/sources/purdue_events_facade_2022.jpg"
    if not p1.exists():
        p1 = CACHE / "research/neighbours/purdue_events_facade_2022.jpg"
    shutil.copyfile(p1, OUT / "PEIRCE-P1_purdue_events_2022_478px.jpg")
    rec["PEIRCE-P1"] = Image.open(OUT / "PEIRCE-P1_purdue_events_2022_478px.jpg").size
    rec["ORT-psyc"] = ortho_crop(OUT / "PSYC-ORT1_ortho_psyc_ring_grid.jpg", -46, 46, -30, 30, sc=2,
                                 outlines=((RING, (255, 0, 255)), (PEIRCE_OSM, (255, 140, 0))))
    rec["ORT-peirce"] = ortho_crop(OUT / "PSYC-ORT1_ortho_courtyard_peirce_grid.jpg", -48, 24, -66, 2, sc=3,
                                   outlines=((RING, (255, 0, 255)), (PEIRCE_OSM, (255, 140, 0))))
    # door photo crops for material study (brick at right edge, glazing/reflection at left)
    im = Image.open(OUT / "PSYC-V1_door_lettering_2014_1600.jpg")
    w, h = im.size
    im.crop((int(w * 0.70), int(h * 0.05), w, int(h * 0.95))).save(CACHE / "research/v1_crop_right.jpg", quality=90)
    im.crop((0, int(h * 0.35), int(w * 0.6), h)).save(CACHE / "research/v1_crop_left_reflection.jpg", quality=90)
    print(json.dumps(rec))


if __name__ == "__main__":
    main()
