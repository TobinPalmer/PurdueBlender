"""american_railway_building research, run 2 helpers (public, documented sources only).

python research_extra.py [step ...]   steps: list pdf views commons cdm   (default: all)

- list:    raw-file inventory with image size + EXIF (date, camera, focal length) for provenance / matched views
- pdf:     ME-RAIL-HAMP study (already downloaded) RAIL section idx 100-125: page contact sheet + extracted images
- views:   viewing copies (<=1600 px) of the key exterior photos in cache/scratch, committable snapshots in sources/
- commons: one diagnostic Commons API query (prints status / content type when the reply is not JSON)
- cdm:     Purdue e-Archives CONTENTdm title search for 'railway' (documented dmQuery + IIIF), photo collections only
"""
import json
import re
import sys
from pathlib import Path

import requests
from PIL import Image, ImageDraw

WC = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\american_railway_building")
RAW = CACHE / "sources"
SCR = CACHE / "scratch"
SRC = WC / "audit" / "american_railway_building" / "second_pass" / "sources"
UA = {"User-Agent": "PurdueBlenderResearch/1.0 (Purdue campus model second-pass exterior research; gotsevrossen@github)"}
TODAY = "2026-12-07"
LOG = []
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp")


def is_img(p):
    return p.suffix.lower() in IMG_EXT or "~mv2" in p.name


def save_jpg(img, path, long_edge=1600, q=88):
    img = img.convert("RGB")
    s = long_edge / max(img.size)
    if s < 1:
        img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.LANCZOS)
    img.save(path, quality=q)
    return path


def contact(files, out, cell=300, cols=5, labels=None):
    files = [Path(f) for f in files if Path(f).exists()]
    if not files:
        return None
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * (cell + 16)), (25, 25, 25))
    d = ImageDraw.Draw(sheet)
    for k, f in enumerate(files):
        try:
            im = Image.open(f).convert("RGB")
        except Exception:  # noqa: BLE001
            continue
        im.thumbnail((cell - 4, cell - 4))
        x, y = (k % cols) * cell, (k // cols) * (cell + 16)
        sheet.paste(im, (x + 2, y + 2))
        d.text((x + 4, y + cell), (labels[k] if labels else f"{k}:{f.name}")[:46], fill=(255, 255, 0))
    sheet.save(out, quality=85)
    return out


def exif_info(p):
    try:
        im = Image.open(p)
        ex = im.getexif()
        sub = ex.get_ifd(0x8769) if ex else {}
        out = {"size": f"{im.width}x{im.height}"}
        for tag, key in ((0x0110, "model"), (0x010F, "make"), (0x0132, "datetime"), (0x013B, "artist"), (0x8298, "copyright"),
                         (0x010E, "description")):
            if ex and ex.get(tag):
                out[key] = str(ex.get(tag))[:80]
        for tag, key in ((0x9003, "date_original"), (0x920A, "focal_mm"), (0xA405, "focal_35mm"), (0xA434, "lens")):
            if sub and sub.get(tag) is not None:
                out[key] = str(sub.get(tag))[:60]
        return out
    except Exception as e:  # noqa: BLE001
        return {"err": type(e).__name__}


def step_list():
    for p in sorted(RAW.iterdir()):
        if not p.is_file() or p.name.startswith("esri_"):
            continue
        info = exif_info(p) if is_img(p) else {}
        print("RAW", p.name, p.stat().st_size, json.dumps(info))


def step_pdf():
    import fitz
    f = RAW / "ME-RAIL-HAMP_Study.pdf"
    doc = fitz.open(f)
    thumbs, labels, imgs, ilabels = [], [], [], []
    for i in range(100, 126):
        pg = doc[i]
        t = re.sub(r"\s+", " ", pg.get_text())
        m = re.search(r"(SPACE OVERVIEW|EXISTING|PROPOSED|FLOOR PLAN|ELEVATION|SITE)[^.]{0,60}", t, re.I)
        print(f"PDFPAGE idx{i} imgs {len(pg.get_images())} | {t[:90]!r} | {m.group(0)[:70] if m else ''}")
        pix = pg.get_pixmap(dpi=45)
        p = SCR / f"pdf_thumb_{i:03d}.jpg"
        Image.frombytes("RGB", (pix.width, pix.height), pix.samples).save(p, quality=80)
        thumbs.append(p)
        labels.append(f"idx{i}")
        for k, info in enumerate(pg.get_images(full=True)):
            try:
                base = doc.extract_image(info[0])
            except Exception:  # noqa: BLE001
                continue
            w, h = base["width"], base["height"]
            if w * h >= 250 * 250 and not (w == 477 and h == 160):
                q = RAW / f"study_idx{i:03d}_img{k}_{w}x{h}.{base['ext']}"
                if not q.exists():
                    q.write_bytes(base["image"])
                imgs.append(q)
                ilabels.append(f"idx{i} img{k} {w}x{h}")
    contact(thumbs, SCR / "contact_pdf_rail_pages.jpg", cell=300, cols=6, labels=labels)
    contact(imgs, SCR / "contact_pdf_rail_imgs.jpg", cell=320, cols=5, labels=ilabels)
    print("PDF rail pages", len(thumbs), "images", len(imgs))


def step_views():
    picks = {
        "view_emerg_rail_building_1": "emerg_Rail-Building-1.jpg",
        "view_spoint02": "spoint_02_*",
        "view_mehist": "mehist_*",
    }
    for out, pat in picks.items():
        for p in sorted(RAW.glob(pat)):
            try:
                im = Image.open(p)
            except Exception:  # noqa: BLE001
                continue
            save_jpg(im, SCR / f"{out}.jpg", 1600)
            print("VIEW", out, p.name, im.size)
            break
    # committable snapshots (downscaled, attribution in reference_index.json)
    snaps = {"photo_purdue_emergency_rail_building_1.jpg": "emerg_Rail-Building-1.jpg",
             "photo_structurepoint_02_exterior.jpg": "spoint_02_*",
             "photo_purdue_me_history_railbldgext2.jpg": "mehist_*",
             "map_purdue_emergency_rail_eaa.jpg": "emerg_RAIL-EAA-1.jpg"}
    for out, pat in snaps.items():
        for p in sorted(RAW.glob(pat)):
            try:
                save_jpg(Image.open(p), SRC / out, 1280, 88)
                print("SNAP", out, (SRC / out).stat().st_size)
            except Exception as e:  # noqa: BLE001
                print("SNAP fail", out, type(e).__name__)
            break


def step_commons():
    try:
        r = requests.get("https://commons.wikimedia.org/w/api.php",
                         params={"action": "query", "list": "search", "srsearch": "Purdue railway", "srnamespace": 6,
                                 "srlimit": 30, "format": "json"}, headers=UA, timeout=40)
        LOG.append({"url": r.url, "status": r.status_code, "retrieved": TODAY, "kind": "commons api"})
        print("COMMONS status", r.status_code, r.headers.get("content-type"))
        try:
            d = r.json()
            print("COMMONS hits", d["query"]["searchinfo"].get("totalhits"), [m["title"] for m in d["query"]["search"]][:20])
        except Exception:  # noqa: BLE001
            print("COMMONS body", re.sub(r"\s+", " ", r.text)[:300])
    except Exception as e:  # noqa: BLE001
        print("COMMONS fail", type(e).__name__, str(e)[:160])


def step_cdm():
    host = "https://earchives.lib.purdue.edu"
    skip = {"ifarm", "theses", "bot", "debris"}
    got, labels = [], []
    for q in ("title^railway^all^and", "title^railway building^all^and", "subjec^american railway^all^and"):
        url = f"{host}/digital/bl/dmwebservices/index.php?q=dmQuery/all/{requests.utils.quote(q, safe='^')}/title!date!descri!subjec/nosort/100/1/0/0/0/0/0/0/json"
        try:
            r = requests.get(url, headers=UA, timeout=60)
            LOG.append({"url": url, "status": r.status_code, "retrieved": TODAY, "kind": "cdm dmQuery"})
            d = r.json()
            recs = d.get("records", [])
            print("CDM", q, "total", d.get("pager", {}).get("total"))
            for rec in recs:
                alias = str(rec.get("collection")).strip("/")
                if alias in skip:
                    continue
                line = f"{alias} {rec.get('pointer')} | {rec.get('title')} | {rec.get('date')} | {str(rec.get('descri') or '')[:160]}"
                print("CDM rec", line.replace("\n", " "))
                blob = f"{rec.get('title')} {rec.get('descri')} {rec.get('subjec')}"
                if re.search(r"railway", blob, re.I) and re.search(r"build|lab|exterior|view|photo", blob, re.I) and len(got) < 10:
                    p = RAW / f"cdm_{alias}_{rec.get('pointer')}.jpg"
                    try:
                        if not p.exists():
                            rr = requests.get(f"{host}/iiif/2/{alias}:{rec.get('pointer')}/full/1600,/0/default.jpg", headers=UA, timeout=90)
                            rr.raise_for_status()
                            p.write_bytes(rr.content)
                            LOG.append({"url": rr.url, "bytes": len(rr.content), "retrieved": TODAY, "kind": "cdm iiif"})
                        got.append(p)
                        labels.append(f"{alias}:{rec.get('pointer')} {str(rec.get('title'))[:30]}")
                    except Exception as e:  # noqa: BLE001
                        print("CDM iiif fail", alias, rec.get("pointer"), type(e).__name__)
        except Exception as e:  # noqa: BLE001
            print("CDM fail", q, type(e).__name__, str(e)[:160])
    if got:
        contact(got, SCR / "contact_cdm2.jpg", cell=300, cols=5, labels=labels)
    print("CDM files", len(got))


def step_plans():
    """Crop the RAIL floor plans (study idx105/106 proposed, idx109/110 existing, idx111/112 proposed mech) for
    window positions in the four walls; viewing crops in scratch, committable crops in sources/."""
    for i, k, tag in ((105, 1, "first_floor_proposed"), (106, 1, "second_floor_proposed"),
                      (109, 1, "first_floor_existing_mech"), (110, 1, "second_floor_existing_mech"),
                      (111, 1, "first_floor_proposed_mech"), (112, 1, "second_floor_proposed_mech")):
        hits = sorted(RAW.glob(f"study_idx{i:03d}_img{k}_*"))
        if not hits:
            print("PLAN missing", i)
            continue
        im = Image.open(hits[0]).convert("RGB")
        w, h = im.size
        crop = im.crop((int(0.20 * w), int(0.14 * h), int(0.80 * w), int(0.70 * h)))
        crop.save(SCR / f"plan_idx{i}.jpg", quality=90)
        save_jpg(crop, SRC / f"study_plan_idx{i}_{tag}.jpg", 1600, 88)
        print("PLAN", i, hits[0].name, im.size, "crop", crop.size)


def step_planscan():
    """Measure the wall openings in the plan crops: detect the outer grey wall band, then runs of white (opening)
    columns inside each band. Plan orientation (checked against the photos): left wall = SW entrance face, bottom =
    SE (side door), top = NW, right = NE. u is measured left-to-right as seen from outside each face (face start
    corners: NW from A (N corner), SW from D (W), SE from C (S), NE from B (E)), scaled to the GIS lengths."""
    import numpy as np
    L_LONG, L_SHORT = 15.855, 8.282
    res = {}
    for i in (105, 106, 109, 110, 111, 112):
        p = SCR / f"plan_idx{i}.jpg"
        if not p.exists():
            continue
        im = Image.open(p).convert("RGB")
        a = np.asarray(im).astype(int)
        mx, mn, mean = a.max(2), a.min(2), a.mean(2)
        grey = ((mx - mn) < 18) & (mean > 115) & (mean < 226)
        white = mn > 226
        H, W = grey.shape
        rc, cc = grey.sum(1), grey.sum(0)
        ys = np.where(rc > 0.25 * W)[0]
        xs = np.where(cc > 0.22 * H)[0]
        if len(ys) < 2 or len(xs) < 2:
            print("PLANSCAN", i, "no box")
            continue
        y0, y1, x0, x1 = int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())

        def run_len(line):
            n = 0
            for v in line:
                if not v:
                    break
                n += 1
            return n
        tt = [run_len(grey[y0:y0 + 80, x]) for x in range(x0 + 10, x1 - 10, 3) if grey[y0 + 2, x]]
        tt = [t for t in tt if 8 <= t <= 60]
        t = int(np.median(tt)) if tt else 25
        sx, sy = (x1 - x0) / L_LONG, (y1 - y0) / L_SHORT
        bands = {
            "NW": ("h", y0, lambda x: (x1 - x) / sx),
            "SE": ("h", y1 - t + 1, lambda x: (x - x0) / sx),
            "SW": ("v", x0, lambda y: (y - y0) / sy),
            "NE": ("v", x1 - t + 1, lambda y: (y1 - y) / sy),
        }
        d = ImageDraw.Draw(im)
        rec = {"box_px": [x0, y0, x1, y1], "band_px": t, "px_per_m": [round(sx, 2), round(sy, 2)],
               "wall_m": round(t / ((sx + sy) / 2), 3)}
        for face, (ori, start, conv) in bands.items():
            if ori == "h":
                blk_w = white[start + 3:start + t - 3, x0 + t:x1 - t + 1]
                fr = blk_w.mean(0)
                off = x0 + t
            else:
                blk_w = white[y0 + t:y1 - t + 1, start + 3:start + t - 3]
                fr = blk_w.mean(1)
                off = y0 + t
            op = fr > 0.45
            runs, k = [], 0
            while k < len(op):
                if op[k]:
                    j = k
                    while j < len(op) and op[j]:
                        j += 1
                    if j - k >= 8:
                        runs.append((off + k, off + j - 1))
                    k = j
                else:
                    k += 1
            items = []
            for r0, r1 in runs:
                u0, u1 = sorted((conv(r0), conv(r1 + 1)))
                items.append({"u_from_m": round(u0, 2), "u_to_m": round(u1, 2), "centre_m": round((u0 + u1) / 2, 2),
                              "width_m": round(u1 - u0, 2), "px": [r0, r1]})
                if ori == "h":
                    d.rectangle((r0, start - 6, r1, start + t + 6), outline=(255, 0, 0), width=3)
                else:
                    d.rectangle((start - 6, r0, start + t + 6, r1), outline=(255, 0, 0), width=3)
            items.sort(key=lambda e: e["centre_m"])
            rec[face] = items
            print(f"PLANSCAN idx{i} {face}: " + ", ".join(f"{e['centre_m']}({e['width_m']})" for e in items))
        d.rectangle((x0, y0, x1, y1), outline=(0, 120, 255), width=2)
        im.save(SCR / f"plan_idx{i}_scan.jpg", quality=88)
        print("PLANSCAN", i, json.dumps({k: v for k, v in rec.items() if k in ("box_px", "band_px", "px_per_m", "wall_m")}))
        res[f"idx{i}"] = rec
    (SCR / "plan_scan.json").write_text(json.dumps(res, indent=1))


def _course_period(gray_patch):
    """Dominant vertical period (px) of a brick patch from the autocorrelation of its row-mean profile."""
    import numpy as np
    prof = gray_patch.mean(1)
    prof = prof - prof.mean()
    n = len(prof)
    ac = np.correlate(prof, prof, mode="full")[n - 1:]
    ac = ac / (ac[0] + 1e-9)
    best, bv = None, -1
    for lag in range(4, n // 3):
        if ac[lag] > ac[lag - 1] and ac[lag] >= ac[lag + 1] and ac[lag] > bv:
            best, bv = lag, ac[lag]
            break
    if best is None:
        return None, None
    # refine with the 4th multiple for sub-pixel accuracy
    k = 4
    lo, hi = int(best * k * 0.85), min(n - 2, int(best * k * 1.15) + 1)
    if hi > lo:
        seg = ac[lo:hi + 1]
        m = lo + int(np.argmax(seg))
        return m / k, float(bv)
    return float(best), float(bv)


def step_zoom():
    """Height check on spoint_02 (2017) and the Purdue emergency photo: native-resolution crops with a pixel grid,
    plus brick-course periods (US modular brick, 3 courses = 203 mm) next to the measured windows."""
    import numpy as np
    for pat in ("spoint_02_*", "emerg_Rail-Building-1.jpg"):
        for p in sorted(RAW.glob(pat)):
            try:
                im = Image.open(p).convert("RGB")
            except Exception:  # noqa: BLE001
                continue
            print("ZOOM src", p.name, im.size)
            W, H = im.size
            g = np.asarray(im.convert("L")).astype(float)
            tag = "sp02" if pat.startswith("spoint") else "emerg"
            # regions in 1600-px-wide view coordinates (scaled to native)
            f = W / 1600.0
            regions = {"sp02": {"rightpair": (740, 160, 1180, 800), "leftcorner": (250, 150, 640, 800)},
                       "emerg": {"all_left": (0, 0, 800, 1066), "all_right": (800, 0, 1600, 1066)}}[tag]
            for name, (a, b, c, d) in regions.items():
                box = tuple(int(v * f) for v in (a, b, c, d))
                box = (max(0, box[0]), max(0, box[1]), min(W, box[2]), min(H, box[3]))
                cr = im.crop(box)
                s = min(1.0, 1500.0 / max(cr.size))
                cr2 = cr.resize((int(cr.width * s), int(cr.height * s)), Image.LANCZOS) if s < 1 else cr.copy()
                dd = ImageDraw.Draw(cr2)
                step = 20 if f * s < 1.5 else 10
                # grid lines every `step` px in 1600-view coordinates
                for vx in range(int(a // step * step), int(c) + 1, step):
                    X = (vx * f - box[0]) * s
                    if 0 <= X < cr2.width:
                        dd.line((X, 0, X, cr2.height), fill=(0, 255, 255) if vx % 100 == 0 else (0, 140, 140), width=1)
                        if vx % 100 == 0:
                            dd.text((X + 2, 2), str(vx), fill=(255, 255, 0))
                for vy in range(int(b // step * step), int(d) + 1, step):
                    Y = (vy * f - box[1]) * s
                    if 0 <= Y < cr2.height:
                        dd.line((0, Y, cr2.width, Y), fill=(0, 255, 255) if vy % 100 == 0 else (0, 140, 140), width=1)
                        if vy % 100 == 0:
                            dd.text((2, Y + 2), str(vy), fill=(255, 255, 0))
                cr2.save(SCR / f"zoom_{tag}_{name}.jpg", quality=90)
                print("ZOOM crop", tag, name, box, cr2.size)
            if tag == "sp02":
                # brick patches (view coords): piers / wall areas without openings
                patches = {"pier_right_pair_upper": (858, 300, 908, 460), "wall_B_corner_upper": (1040, 290, 1120, 460),
                           "wall_between_floors_right": (930, 480, 1000, 545), "pier_left_corner": (292, 380, 330, 560),
                           "parapet_right": (900, 70, 1000, 160), "parapet_left": (300, 200, 420, 255)}
                for name, (a, b, c, d) in patches.items():
                    box = tuple(int(v * f) for v in (a, b, c, d))
                    per, q = _course_period(g[box[1]:box[3], box[0]:box[2]])
                    if per:
                        print(f"COURSE {name} period {per:.2f} native px = {per / f:.3f} view px (q {q:.2f}) -> "
                              f"{per / f / 0.0677:.1f} view px/m at view x {(a + c) / 2:.0f}")
                    else:
                        print("COURSE", name, "none")


STEPS = {"list": step_list, "pdf": step_pdf, "views": step_views, "commons": step_commons, "cdm": step_cdm,
         "plans": step_plans, "planscan": step_planscan, "zoom": step_zoom}
if __name__ == "__main__":
    for s in (sys.argv[1:] or list(STEPS)):
        print(f"===== {s}")
        try:
            STEPS[s]()
        except Exception as e:  # noqa: BLE001
            print(f"STEP {s} failed:", type(e).__name__, str(e)[:300])
        sys.stdout.flush()
    old = json.loads((SCR / "fetch_log.json").read_text()) if (SCR / "fetch_log.json").exists() else []
    (SCR / "fetch_log.json").write_text(json.dumps(old + LOG, indent=1))
