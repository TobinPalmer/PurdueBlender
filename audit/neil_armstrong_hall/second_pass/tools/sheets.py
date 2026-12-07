"""Side-by-side comparison sheets (reference | before | after) for one revision.

python sheets.py <PAIRS.json> <OUT_DIR> [--base DIR] [--height 520] [--max-mb 2.0]

PAIRS.json is a list of sheets:
  {"sheet": "matched_2016_01_NW",
   "panels": [["reference 2016_01 (Commons)", ["sources/....jpg"]],
              ["r8 (EEVEE, before)", ["r8/r8_match_2016_01_NW.png", "baseline/r0_match_2016_01_NW.png"]],
              ["r09 (Cycles)", ["r09/matched/match_2016_01_NW.png"]]],
   "note": "optional caption", "out": "optional absolute output dir (e.g. cache-only refs)"}
Each panel takes the first candidate path that exists (relative paths resolve against --base, default:
the second_pass folder above this tools folder). A panel with no existing file is left out and logged;
a sheet with fewer than 2 panels is skipped. Panels are scaled to the same height, labelled, and the
JPEG is re-saved at lower quality and then smaller size until it is at most --max-mb.
Writes <OUT_DIR>/sheets_index.json (sheet -> chosen files, skipped panels, size).
"""
import argparse
import json
import os

from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("pairs")
ap.add_argument("out_dir")
ap.add_argument("--base", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ap.add_argument("--height", type=int, default=520)
ap.add_argument("--max-mb", type=float, default=2.0)
a = ap.parse_args()

font = ImageFont.load_default(size=18)
small = ImageFont.load_default(size=15)
LABEL_H, NOTE_H, GAP = 28, 24, 6


def resolve(cands):
    for c in cands:
        p = c if os.path.isabs(c) else os.path.join(a.base, c)
        if os.path.isfile(p):
            return p
    return None


def save_capped(img, path, max_bytes):
    q, im = 88, img
    while True:
        im.save(path, "JPEG", quality=q, optimize=True)
        size = os.path.getsize(path)
        if size <= max_bytes:
            return size, q, im.size
        if q > 70:
            q -= 6
        else:
            im = im.resize((int(im.width * 0.85), int(im.height * 0.85)), Image.LANCZOS)


with open(a.pairs, encoding="utf-8-sig") as fh:  # PowerShell 5.1 writes a BOM
    sheets = json.load(fh)
os.makedirs(a.out_dir, exist_ok=True)
index = {}
for sh in sheets:
    chosen, missing, ims = [], [], []
    for label, cands in sh["panels"]:
        p = resolve(cands)
        if p is None:
            missing.append({"label": label, "candidates": cands})
            continue
        im = Image.open(p).convert("RGB")
        w = max(1, round(im.width * a.height / im.height))
        ims.append((label, im.resize((w, a.height), Image.LANCZOS)))
        chosen.append({"label": label, "file": os.path.relpath(p, a.base) if p.startswith(a.base) else p,
                       "source_px": [im.width, im.height]})
    if len(ims) < 2:
        index[sh["sheet"]] = {"skipped": "fewer than 2 panels", "chosen": chosen, "missing": missing}
        print("SKIP", sh["sheet"], "panels:", len(ims), "missing:", [m["label"] for m in missing])
        continue
    note = sh.get("note", "")
    W = sum(im.width for _, im in ims) + GAP * (len(ims) - 1)
    H = LABEL_H + a.height + (NOTE_H if note else 0)
    sheet = Image.new("RGB", (W, H), (30, 30, 30))
    dr = ImageDraw.Draw(sheet)
    x = 0
    for label, im in ims:
        sheet.paste(im, (x, LABEL_H))
        dr.text((x + 6, 4), label, fill=(255, 235, 120), font=font)
        x += im.width + GAP
    if note:
        dr.text((6, LABEL_H + a.height + 3), note, fill=(220, 220, 220), font=small)
    out_dir = sh.get("out") or a.out_dir
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, sh["sheet"] + ".jpg")
    size, q, px = save_capped(sheet, out, int(a.max_mb * 1024 * 1024))
    index[sh["sheet"]] = {"file": out if sh.get("out") else os.path.basename(out), "px": list(px),
                          "bytes": size, "quality": q, "chosen": chosen, "missing": missing, "note": note}
    print("SHEET", out, px, size, "q", q, "missing:", [m["label"] for m in missing])
with open(os.path.join(a.out_dir, "sheets_index.json"), "w", encoding="utf-8") as fh:
    json.dump(index, fh, indent=1)
print("index", os.path.join(a.out_dir, "sheets_index.json"), len(index), "sheets")
