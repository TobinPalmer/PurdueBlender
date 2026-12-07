"""MSEE comparison and contact sheets for one revision (plain Python + PIL, no Blender).

python compare_sheets.py <rev> [--prev <rev>|baseline_next30] [--sha <asset sha>] [--prev-sha <sha>] [--skip-contacts]

Writes
  audit/<id>/second_pass/<rev>/comparisons/*.jpg        licensed references (M01, DD19 = CC BY-SA 3.0) and before/after sheets
  audit/<id>/second_pass/<rev>/comparisons/comparisons_index.json
  audit/<id>/second_pass/<rev>/contact_sheet.jpg         the 13 official harness views
  audit/<id>/second_pass/<rev>/views/contact_<group>.jpg extra views (matched, elevations, close-ups, cutaways, plans, interiors)
  CACHE/<rev>_comparisons_cacheonly/*.jpg                unlicensed references (M04, M05, ECE 2019 atrium/Rice, ECN hallway): never committed
Matched pairs whose aspect ratios agree within 3 % also get a third 50/50 overlay panel so alignment can be judged.
All sheets are JPEG, <= 1600 px wide, <= 2 MB.
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ID = "materials_science_and_electrical_engineering_msee"
SP = Path(__file__).resolve().parent.parent          # audit/<id>/second_pass
WC = SP.parents[2]                                    # working copy root
CACHE = WC.parent / "cache" / ID
RES = WC / "research" / "second_pass" / "buildings" / ID

OFFICIAL = ["north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest",
            "roof", "eye_south", "eye_north", "eye_east", "eye_west"]

# (reference id, reference path, render view, label, licence, committed?)
MATCHED = [
    ("M01", RES / "sources" / "MSEE_jainrajat11_2007.jpg", "m_M01",
     "M01 Jainrajat11 2007 (Commons, CC BY-SA 3.0)", "CC BY-SA 3.0", True),
    ("DD19", SP / "sources" / "DD19_DiegoDelso_2012-10-15_1600.jpg", "m_DD19",
     "DD19 Diego Delso 2012-10-15 (Commons, CC BY-SA 3.0)", "CC BY-SA 3.0", True),
    ("M04", CACHE / "refs" / "M04_VIPER_msee_rear.jpg", "m_M04",
     "M04 VIPER lab page (licence not stated, cache only)", "not stated", False),
    ("M05", CACHE / "refs" / "view" / "M05_DanielKlass_2013_DSC0214_1600.jpg", "m_M05",
     "M05 Daniel Klass 2013 (licence not stated, cache only)", "not stated", False),
    ("ECE2019_BROWN", CACHE / "refs" / "view" / "ECE2019_brown_atrium_1600.jpg", "m_ECE2019_BROWN",
     "ECE 2019 Max W. Brown Atrium (cache only)", "not stated", False),
    ("PB1137", CACHE / "sources" / "evidence6" / "pb1137_pbuildings_1137_full.jpg", "m_PB1137",
     "PB1137 Purdue e-Archives, fanlight from inside (licence not stated, cache only)", "not stated", False),
    ("ECE2019_RICE", CACHE / "refs" / "view" / "ECE2019_rice_studio_1600.jpg", "i_rice",
     "ECE 2019 Rice Design Studio (cache only)", "not stated", False),
    ("ECN_HALL", CACHE / "refs" / "interior" / "ECN_mseeHall.jpg", "i_corridor_1F",
     "ECN MSEE hallway (cache only)", "not stated", False),
    # r02: research lead's RA1-RA3 photos (cache only; cameras for m_WANG_* fitted to window centres)
    ("WANG_NE", CACHE / "refs" / "wang_2013_11_06" / "Wang_photos_2013_11_06__IMG_1763.jpg", "m_WANG_NE",
     "WANG2013 IMG_1763 from Wang Hall, 2013-11-06 (cache only)", "not stated", False),
    ("WANG_NW", CACHE / "refs" / "wang_2013_11_06" / "Wang_photos_2013_11_06__IMG_1748.jpg", "m_WANG_NW",
     "WANG2013 IMG_1748 from Wang Hall, 2013-11-06 (cache only)", "not stated", False),
    ("PB2751", CACHE / "refs" / "view_r02_lead" / "PB2751_1500.jpg", "m_PB2751",
     "PB2751 e-Archives 2005, atrium looking SW, before the ring chandeliers (cache only)", "not stated", False),
    ("ECE309_RINGS", CACHE / "refs" / "view_r02_lead" / "ECE309_BL_1500.jpg", "m_PB1137",
     "ECE_HISTORY_309 ring chandeliers at the SW arch (cache only; viewpoint differs)", "not stated", False),
]
BEFORE_AFTER = ["southwest", "northeast", "southeast", "northwest", "eye_south", "eye_north", "roof"]
GROUPS = [("matched", "m_"), ("elevations", "e_"), ("closeups", "x_"), ("cutaways", "c_"),
          ("plans", "p_"), ("interiors", "i_")]


def font(size):
    for name in ("arial.ttf", "C:/Windows/Fonts/arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


F18 = font(18)
F14 = font(14)


def save_jpeg(im, out, maxw=1600, limit=2_000_000):
    out.parent.mkdir(parents=True, exist_ok=True)
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    for q in (88, 82, 76, 70, 62):
        im.save(out, quality=q, optimize=True)
        if out.stat().st_size <= limit:
            break
    return {"path": str(out), "size": list(im.size), "bytes": out.stat().st_size}


def panel_sheet(panels, title, out, height=760, gap=8, maxw=1600):
    """panels: list of (PIL image, caption)."""
    scaled = []
    for im, cap in panels:
        w = round(im.width * height / im.height)
        scaled.append((im.resize((w, height), Image.LANCZOS), cap))
    total = sum(s.width for s, _ in scaled) + gap * (len(scaled) - 1)
    if total > maxw:
        f = (maxw - gap * (len(scaled) - 1)) / sum(s.width for s, _ in scaled)
        scaled = [(s.resize((max(1, round(s.width * f)), max(1, round(s.height * f))), Image.LANCZOS), c)
                  for s, c in scaled]
        total = sum(s.width for s, _ in scaled) + gap * (len(scaled) - 1)
    h = max(s.height for s, _ in scaled)
    top, cap_h = 30, 24
    sheet = Image.new("RGB", (total, top + cap_h + h), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    d.text((6, 5), title, fill=(0, 0, 0), font=F18)
    x = 0
    for s, cap in scaled:
        d.text((x + 4, top + 4), cap, fill=(30, 30, 30), font=F14)
        sheet.paste(s, (x, top + cap_h))
        x += s.width + gap
    return save_jpeg(sheet, out, maxw=maxw)


def grid_sheet(items, out, cols=4, cell_w=400, title=None):
    thumbs = []
    for lab, p in items:
        im = Image.open(p).convert("RGB")
        thumbs.append((lab, im.resize((cell_w, round(im.height * cell_w / im.width)), Image.LANCZOS)))
    if not thumbs:
        return None
    rows = (len(thumbs) + cols - 1) // cols
    ch = max(t.height for _, t in thumbs)
    top = 28 if title else 0
    sheet = Image.new("RGB", (cols * cell_w, top + rows * (ch + 20)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    if title:
        d.text((6, 4), title, fill=(0, 0, 0), font=F18)
    for i, (lab, t) in enumerate(thumbs):
        x = (i % cols) * cell_w
        y = top + (i // cols) * (ch + 20)
        sheet.paste(t, (x, y + 20))
        d.text((x + 4, y + 2), lab, fill=(0, 0, 0), font=F14)
    return save_jpeg(sheet, out)


def find_view(rev_dir, name):
    for ext in (".jpg", ".png"):
        p = rev_dir / "views" / (name + ext)
        if p.exists():
            return p
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rev")
    ap.add_argument("--prev", default="baseline_next30")
    ap.add_argument("--sha", default="")
    ap.add_argument("--prev-sha", default="")
    ap.add_argument("--skip-contacts", action="store_true")
    a = ap.parse_args()
    rev_dir = SP / a.rev
    prev_dir = SP / a.prev
    s12 = a.sha[:12]
    p12 = a.prev_sha[:12]
    comp = rev_dir / "comparisons"
    cache_comp = CACHE / f"{a.rev}_comparisons_cacheonly"
    index = {"revision": a.rev, "asset_sha256": a.sha, "previous": a.prev, "previous_sha256": a.prev_sha,
             "sheets": [], "missing": []}

    for rid, rpath, view, label, lic, committed in MATCHED:
        vp = find_view(rev_dir, view)
        if not rpath.exists() or vp is None:
            index["missing"].append({"reference": rid, "ref_exists": rpath.exists(), "view": view,
                                     "view_exists": vp is not None})
            continue
        ref = Image.open(rpath).convert("RGB")
        ren = Image.open(vp).convert("RGB")
        panels = [(ref, "Reference: " + label), (ren, f"Render: {view} ({a.rev} {s12})")]
        if abs(ref.width / ref.height - ren.width / ren.height) < 0.03 * ref.width / ref.height:
            ov = Image.blend(ref, ren.resize(ref.size, Image.LANCZOS), 0.5)
            panels.append((ov, "50/50 overlay (alignment check)"))
        out = (comp if committed else cache_comp) / f"{rid}_vs_{view}.jpg"
        info = panel_sheet(panels, f"MSEE {a.rev}: {rid} vs matched render {view}", out)
        info.update({"reference": rid, "reference_path": str(rpath), "view": view, "view_path": str(vp),
                     "licence": lic, "committed": committed, "overlay": len(panels) == 3})
        index["sheets"].append(info)

    for v in BEFORE_AFTER:
        b = prev_dir / f"{v}.png"
        r = rev_dir / f"{v}.png"
        if not (b.exists() and r.exists()):
            index["missing"].append({"before_after": v, "before_exists": b.exists(), "after_exists": r.exists()})
            continue
        out = comp / f"before_after_{v}.jpg"
        info = panel_sheet([(Image.open(b).convert("RGB"), f"Before: {a.prev} {p12}"),
                            (Image.open(r).convert("RGB"), f"After: {a.rev} {s12}")],
                           f"MSEE {v}: {a.prev} -> {a.rev} (official harness view)", out, height=700)
        info.update({"before_after": v, "before": str(b), "after": str(r), "committed": True})
        index["sheets"].append(info)

    if not a.skip_contacts:
        items = [(v, rev_dir / f"{v}.png") for v in OFFICIAL if (rev_dir / f"{v}.png").exists()]
        cs = grid_sheet(items, rev_dir / "contact_sheet.jpg", cols=4, cell_w=400,
                        title=f"MSEE {a.rev} {s12}: official 13-view set ("
                              + ("sp_render_grade --ground-z 0" if a.rev == "r01" else "stock sp_render.py") + ")")
        if cs:
            index["contact_sheet"] = cs
        vdir = rev_dir / "views"
        index["view_contacts"] = []
        for gname, pre in GROUPS:
            items = [(p.stem, p) for p in sorted(vdir.glob(pre + "*.jpg"))]
            for k in range(0, len(items), 12):
                part = items[k:k + 12]
                suffix = "" if len(items) <= 12 else f"_{k // 12 + 1}"
                cols = 3 if gname in ("plans", "elevations") else 4
                cw = 530 if cols == 3 else 400
                info = grid_sheet(part, vdir / f"contact_{gname}{suffix}.jpg", cols=cols, cell_w=cw,
                                  title=f"MSEE {a.rev} {s12}: {gname}")
                if info:
                    index["view_contacts"].append(info)

    comp.mkdir(parents=True, exist_ok=True)
    for s in index["sheets"]:
        try:
            s["path"] = str(Path(s["path"]).relative_to(WC)).replace("\\", "/")
        except ValueError:
            pass
    (comp / "comparisons_index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    print(json.dumps({"sheets": len(index["sheets"]), "missing": index["missing"]}, indent=1))


if __name__ == "__main__":
    main()
