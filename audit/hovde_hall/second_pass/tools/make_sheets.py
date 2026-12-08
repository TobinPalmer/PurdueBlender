"""Comparison sheets for the Hovde Hall second pass (PIL in system Python; never touches the asset).

python audit/hovde_hall/second_pass/tools/make_sheets.py --rev r01 [--prev baseline_next30]
Inputs : <rev>/<view>.png (sp_render set), <rev>/views/*.jpg|png + render_meta.json (render_views.py),
         <prev>/<view>.png, reference_index.json (author / licence of each reference).
Outputs: <rev>/comparisons/*.jpg (JPEG q88, at most about 2 MB each):
  match_<view>.jpg          reference | render, for references that may be shown (Commons CC, dossier screenshots)
  matched_earchives.jpg     renders only for the e-Archives camera matches (the archive photos are NOT composited)
  before_after_<view>.jpg   <prev> | <rev> for the 13 official sp_render views
  sp_overview.jpg, interior_N.jpg, cutaway_plans.jpg, cutaway_sections.jpg, glazing.jpg
"""
import argparse
import json
import os

from PIL import Image, ImageDraw, ImageFont

WC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
SP = os.path.join(WC, "audit", "hovde_hall", "second_pass")
SPV = ["north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest", "roof",
       "eye_south", "eye_north", "eye_east", "eye_west"]
EARCH = {"m_e601": "e-Archives pbuildings/601", "m_e603": "e-Archives pbuildings/603",
         "m_e604": "e-Archives pbuildings/604"}


def font(sz):
    for f in ("arial.ttf", "segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def fit(im, w=None, h=None):
    if w:
        h2 = max(1, round(im.height * w / im.width))
        return im.resize((w, h2), Image.LANCZOS)
    w2 = max(1, round(im.width * h / im.height))
    return im.resize((w2, h), Image.LANCZOS)


def label(im, text, sz=19):
    band = sz + 12
    out = Image.new("RGB", (im.width, im.height + band), (30, 30, 30))
    out.paste(im.convert("RGB"), (0, band))
    ImageDraw.Draw(out).text((8, 5), text, fill=(240, 240, 240), font=font(sz))
    return out


def cat(ims, horiz=True, gap=8):
    if horiz:
        w, h = sum(i.width for i in ims) + gap * (len(ims) - 1), max(i.height for i in ims)
    else:
        w, h = max(i.width for i in ims), sum(i.height for i in ims) + gap * (len(ims) - 1)
    out = Image.new("RGB", (w, h), (255, 255, 255))
    p = 0
    for i in ims:
        out.paste(i, (p, 0) if horiz else (0, p))
        p += (i.width if horiz else i.height) + gap
    return out


def grid(ims, cols, gap=8):
    rows = [cat(ims[k:k + cols], True, gap) for k in range(0, len(ims), cols)]
    return cat(rows, False, gap)


def save(im, path, maxw=2000):
    if im.width > maxw:
        im = fit(im, w=maxw)
    for q in (88, 80, 72, 64):
        im.convert("RGB").save(path, "JPEG", quality=q, optimize=True)
        if os.path.getsize(path) < 2.0e6:
            break
    print("wrote %s %.2f MB" % (os.path.relpath(path, WC), os.path.getsize(path) / 1e6))


def find(d, name):
    for ext in (".png", ".jpg"):
        p = os.path.join(d, name + ext)
        if os.path.isfile(p):
            return p
    return None


INT_REF = {"i_recep_photo": "audit/hovde_hall/second_pass/sources/oep_aed_hovd_200_2026.jpg"}


def overlay(a, b, name, rev, out):
    """r02: 50/50 blend of reference and render when both have the same aspect ratio (alignment check)."""
    if abs(a.width / a.height - b.width / b.height) > 0.02:
        return
    ov = Image.blend(a.convert("RGB").resize(b.size), b.convert("RGB"), 0.5)
    save(label(ov, "%s: reference and %s render blended 50/50 (same camera, same frame)" % (name, rev), 16),
         os.path.join(out, "overlay_%s.jpg" % name), maxw=1600)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", required=True)
    ap.add_argument("--prev", default="baseline_next30")
    o = ap.parse_args()
    rd, pd = os.path.join(SP, o.rev), os.path.join(SP, o.prev)
    vd = os.path.join(rd, "views")
    out = os.path.join(rd, "comparisons")
    os.makedirs(out, exist_ok=True)
    refs = {}
    with open(os.path.join(SP, "reference_index.json"), encoding="utf-8") as f:
        for e in json.load(f).get("entries", []):
            if e.get("local_path"):
                refs[e["local_path"].replace("\\", "/")] = e
    meta = {"views": []}
    if os.path.isfile(os.path.join(vd, "render_meta.json")):
        with open(os.path.join(vd, "render_meta.json"), encoding="utf-8") as f:
            meta = json.load(f)
    byg = {}
    for v in meta["views"]:
        byg.setdefault(v["group"], []).append(v)
    # matched views
    ear = []
    for v in byg.get("matched", []):
        rp = find(vd, v["name"])
        if not rp:
            continue
        if v["name"] in EARCH or not v.get("ref"):
            ear.append(label(fit(Image.open(rp), w=900), "%s render, camera matched to %s (archive photo not "
                                                           "reproduced; compare online)" % (o.rev, EARCH.get(v["name"], "?")), 16))
            continue
        ref = v["ref"].replace("\\", "/")
        e = refs.get(ref, {})
        if "archives" in (e.get("provider", "") + ref).lower():
            continue
        a = Image.open(os.path.join(WC, ref))
        b = Image.open(rp)
        h = 760 if a.width / a.height < 1.9 else 640
        cap = "Reference: %s | %s | %s" % (os.path.basename(ref), e.get("author", "dossier screenshot"),
                                           e.get("license", "see reference_index.json"))
        sheet = cat([label(fit(a, h=h), cap, 16), label(fit(b, h=h), "%s render %s (Cycles CPU, same camera)"
                                                          % (o.rev, v["name"]), 16)])
        save(sheet, os.path.join(out, "match_%s.jpg" % v["name"]), maxw=2400)
        overlay(a, b, v["name"], o.rev, out)
    if ear:
        save(grid(ear, 2), os.path.join(out, "matched_earchives.jpg"))
    # official views: overview and before/after
    sp = [(n, find(rd, n)) for n in SPV]
    sp = [(n, p) for n, p in sp if p]
    if sp:
        save(grid([label(fit(Image.open(p), w=480), n, 16) for n, p in sp], 4), os.path.join(out, "sp_overview.jpg"))
    for n, p in sp:
        q = find(pd, n)
        if q:
            sheet = cat([label(fit(Image.open(q), w=900), "%s %s (before)" % (o.prev, n), 17),
                         label(fit(Image.open(p), w=900), "%s %s (after)" % (o.rev, n), 17)])
            save(sheet, os.path.join(out, "before_after_%s.jpg" % n), maxw=1808)
    # interiors, cutaways, glazing
    ints = [label(fit(Image.open(find(vd, v["name"])), w=800), "%s: %s" % (v["name"], v.get("note", "")), 15)
            for v in byg.get("interior", []) if find(vd, v["name"])]
    for k in range(0, len(ints), 6):
        save(grid(ints[k:k + 6], 2), os.path.join(out, "interior_%d.jpg" % (k // 6 + 1)), maxw=1616)
    for name, ref in INT_REF.items():  # r02: interior views set up to match a photo
        rp = find(vd, name)
        if rp and os.path.isfile(os.path.join(WC, ref)):
            a, b = Image.open(os.path.join(WC, ref)), Image.open(rp)
            sheet = cat([label(fit(a, h=1000), "Reference: %s" % os.path.basename(ref), 16),
                         label(fit(b, h=1000), "%s render %s (Cycles CPU, camera set by eye to the photo)"
                               % (o.rev, name), 16)])
            save(sheet, os.path.join(out, "match_%s.jpg" % name), maxw=2000)
            overlay(a, b, name, o.rev, out)
    cuts = byg.get("cutaway", [])
    plans = [label(fit(Image.open(find(vd, v["name"])), w=1500), "%s: %s" % (v["name"], v.get("note", "")), 17)
             for v in cuts if v["name"].startswith("c_plan") and find(vd, v["name"])]
    if plans:
        save(cat(plans[:2], False), os.path.join(out, "cutaway_plans_G_F01.jpg"), maxw=1500)
        if len(plans) > 2:
            save(cat(plans[2:], False), os.path.join(out, "cutaway_plans_F02_F03.jpg"), maxw=1500)
    secs = [label(fit(Image.open(find(vd, v["name"])), w=1500), "%s: %s" % (v["name"], v.get("note", "")), 17)
            for v in cuts if v["name"].startswith("c_section") and find(vd, v["name"])]
    if secs:
        save(cat(secs, False), os.path.join(out, "cutaway_sections.jpg"), maxw=1500)
    gl = [label(fit(Image.open(find(vd, v["name"])), w=900), "%s: %s" % (v["name"], v.get("note", "")), 15)
          for v in byg.get("glazing", []) if find(vd, v["name"])]
    if gl:
        save(cat(gl), os.path.join(out, "glazing.jpg"), maxw=1808)


main()
