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


STEPS = {"list": step_list, "pdf": step_pdf, "views": step_views, "commons": step_commons, "cdm": step_cdm,
         "plans": step_plans}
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
