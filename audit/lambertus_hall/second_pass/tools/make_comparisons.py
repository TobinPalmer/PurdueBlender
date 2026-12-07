"""Lambertus Hall second pass: matched comparison sheets (reference | render) and before/after sheets.

Usage (from the working-copy root):
  python audit/lambertus_hall/second_pass/tools/make_comparisons.py <ABS rev dir> [--before <ABS dir>]
         [--pair render_rel=ref ...] [--height 700]

- Every <rev>/extra/m_<ref_id>.(jpg|png) is paired with the reference whose id is <ref_id> in
  audit/lambertus_hall/second_pass/reference_index.json -> <rev>/comparisons/cmp_m_<ref_id>.jpg
- DEFAULT_PAIRS (+ any --pair) pair a render (path relative to the rev dir, no extension) with a reference
  (a reference id or a path relative to the working-copy root) -> <rev>/comparisons/cmp_<render name>.jpg
- --before <dir>: for each standard view name, writes <rev>/before_after/ba_<view>.jpg (before | after)
- Writes contact sheets comparisons/contact_comparisons.jpg and before_after/contact_before_after.jpg.
All outputs are JPEG (quality 86, <= 2 MB; re-saved smaller if needed).
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
REFIDX = os.path.join(ROOT, "audit", "lambertus_hall", "second_pass", "reference_index.json")
SRC_A = "audit/lambertus_hall/second_pass/sources/"
SRC_R = "research/second_pass/buildings/lambertus_hall/sources/"
STD = ["north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest", "roof",
       "eye_north", "eye_east", "eye_south", "eye_west"]
DEFAULT_PAIRS = [
    ("extra/cut_z_L1_plan", SRC_A + "plan_B_level1.jpg", "BSA plan B (level 1)|model L1 plan cut (z+1.75 m)"),
    ("extra/cut_z_L2_plan", SRC_A + "plan_C_level2.jpg", "BSA plan C (level 2)|model L2 plan cut"),
    ("extra/cut_z_L3_plan", SRC_A + "plan_D_level3.jpg", "BSA plan D (level 3)|model L3 plan cut"),
    ("extra/cut_z_L4_plan", SRC_A + "plan_E_level4.jpg", "BSA plan E (level 4)|model L4 plan cut"),
    ("extra/cut_z_L5_plan", SRC_A + "plan_F_level5.jpg", "BSA plan F (level 5)|model L5 plan cut"),
    ("renders/roof", SRC_A + "aerial20_ring.jpg", "aerial 2020+ (ring crop)|model roof"),
    ("extra/cu_west_S_letters", SRC_A + "crop_e0007_brick.jpg", "Ennead 0007 crop|model S pier + letters"),
    ("renders/eye_west", SRC_R + "purdue_dedication_2023.jpg", "Purdue dedication 2023|model eye-level west"),
]


def font(sz):
    for f in ("arial.ttf", "segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except Exception:
            pass
    return ImageFont.load_default()


def find_img(base):
    for e in (".jpg", ".png", ".jpeg"):
        if os.path.exists(base + e):
            return base + e
    return None


def save_jpg(im, out):
    q = 86
    while True:
        im.save(out, quality=q)
        if os.path.getsize(out) <= 2_000_000 or q <= 50:
            return
        q -= 8


def pair(left, right, out, titles, h):
    L = Image.open(left).convert("RGB")
    R = Image.open(right).convert("RGB")
    L = L.resize((max(1, int(L.width * h / L.height)), h), Image.LANCZOS)
    R = R.resize((max(1, int(R.width * h / R.height)), h), Image.LANCZOS)
    top = 34
    im = Image.new("RGB", (L.width + R.width + 8, h + top), (20, 20, 20))
    im.paste(L, (0, top))
    im.paste(R, (L.width + 8, top))
    d = ImageDraw.Draw(im)
    ft = font(20)
    t = (titles or "|").split("|")
    d.text((6, 6), t[0], fill=(255, 255, 255), font=ft)
    if len(t) > 1:
        d.text((L.width + 14, 6), t[1], fill=(255, 255, 255), font=ft)
    if im.width > 2400:
        im = im.resize((2400, int(im.height * 2400 / im.width)), Image.LANCZOS)
    save_jpg(im, out)
    return im.size


def sheet(files, out, cols=2, width=1600):
    files = [f for f in files if f and os.path.exists(f)]
    if not files:
        return
    cols = max(1, min(cols, len(files)))
    cw = width // cols
    ims = []
    for p in files:
        im = Image.open(p).convert("RGB")
        ims.append(im.resize((cw, max(1, int(im.height * cw / im.width))), Image.LANCZOS))
    rows = (len(ims) + cols - 1) // cols
    ch = max(i.height for i in ims)
    sh = Image.new("RGB", (cw * cols, ch * rows), (30, 30, 30))
    for k, im in enumerate(ims):
        sh.paste(im, ((k % cols) * cw, (k // cols) * ch))
    save_jpg(sh, out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rev")
    ap.add_argument("--before", default="")
    ap.add_argument("--pair", action="append", default=[])
    ap.add_argument("--height", type=int, default=700)
    a = ap.parse_args()
    rev = os.path.abspath(a.rev)
    with open(REFIDX, encoding="utf-8") as f:
        refs = {r["id"]: r for r in json.load(f)["references"]}

    def ref_path(ref):
        if ref in refs and refs[ref].get("local_path"):
            return os.path.join(ROOT, refs[ref]["local_path"])
        return os.path.join(ROOT, ref)

    cmpd = os.path.join(rev, "comparisons")
    os.makedirs(cmpd, exist_ok=True)
    made, missing, index = [], [], []
    jobs = []
    ex = os.path.join(rev, "extra")
    if os.path.isdir(ex):
        for fn in sorted(os.listdir(ex)):
            nm, e = os.path.splitext(fn)
            if nm.startswith("m_") and e.lower() in (".jpg", ".png") and nm[2:] in refs:
                jobs.append(("extra/" + nm, nm[2:], "reference %s|model %s" % (nm[2:], nm)))
    jobs += DEFAULT_PAIRS
    for p in a.pair:
        r, ref = p.split("=", 1)
        jobs.append((r, ref, "%s|%s" % (ref, r)))
    seen = set()
    for r, ref, titles in jobs:
        if r in seen:
            continue
        seen.add(r)
        rimg = find_img(os.path.join(rev, *r.split("/")))
        fimg = ref_path(ref)
        if not rimg or not os.path.exists(fimg):
            missing.append({"render": r, "reference": ref, "render_found": bool(rimg), "ref_found": os.path.exists(fimg)})
            continue
        out = os.path.join(cmpd, "cmp_%s.jpg" % os.path.basename(r))
        size = pair(fimg, rimg, out, titles, a.height)
        made.append(out)
        index.append({"sheet": os.path.relpath(out, ROOT).replace("\\", "/"), "reference": ref,
                      "reference_path": os.path.relpath(fimg, ROOT).replace("\\", "/"),
                      "render": os.path.relpath(rimg, ROOT).replace("\\", "/"), "size": size})
    sheet(made, os.path.join(cmpd, "contact_comparisons.jpg"), cols=2)
    with open(os.path.join(cmpd, "comparisons_index.json"), "w", encoding="utf-8") as f:
        json.dump({"sheets": index, "missing": missing}, f, indent=1)
    print("comparisons:", len(made), "missing:", missing)
    if a.before:
        bad = os.path.join(rev, "before_after")
        os.makedirs(bad, exist_ok=True)
        ba = []
        for v in STD:
            b = find_img(os.path.join(os.path.abspath(a.before), v))
            n = find_img(os.path.join(rev, "renders", v))
            if b and n:
                out = os.path.join(bad, "ba_%s.jpg" % v)
                pair(b, n, out, "before (%s)|after (%s)" % (os.path.basename(os.path.abspath(a.before)), os.path.basename(rev)), 600)
                ba.append(out)
        sheet(ba, os.path.join(bad, "contact_before_after.jpg"), cols=2)
        print("before/after:", len(ba))
    return 0


if __name__ == "__main__":
    sys.exit(main())
