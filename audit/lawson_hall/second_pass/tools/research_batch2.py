"""lawson_hall research batch 2 (plain Python).

python audit/lawson_hall/second_pass/tools/research_batch2.py [ls] [plans] [w23zoom] [refs] [fetch2] [flickrmeta]

ls         listing of the cache refs folders -> cache/lawson_hall/scratch/cache_listing.txt
plans      stitch the PDF plan images (L2/L3 are 6 strips each) -> cache/lawson_hall/refs/pdf/plan_L{1,2,3}_full.png,
           plus full-resolution south (bottom 26 %) and north (top 16 %) crops and a downscaled overview sheet
w23zoom    3x zoom crops of the W23 photo above the south parapet and left of the SE tower (raised roof block check)
refs       downscaled JPEG copies of the key exterior references -> audit/lawson_hall/second_pass/sources/
fetch2     fetch the Purdue CS Lawson building information pages and their building images (2.5 s gap)
flickrmeta pull title / author / date taken / license out of the saved Flickr photo page
"""
import json, re, sys, time
from pathlib import Path

from PIL import Image, ImageDraw

REPO = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\lawson_hall")
AUD = REPO / "audit/lawson_hall/second_pass"
RS = REPO / "research/second_pass/buildings/lawson_hall"
REFS = CACHE / "refs"
WEB = REFS / "web"
PD = REFS / "pdf"
SCR = CACHE / "scratch"
what = sys.argv[1:] or ["ls", "plans", "w23zoom", "refs", "fetch2", "flickrmeta"]


def save_jpg(im, p, q=88, maxe=None):
    im = im.convert("RGB")
    if maxe and max(im.size) > maxe:
        r = maxe / max(im.size)
        im = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    im.save(p, quality=q)
    print("saved", p, im.size, p.stat().st_size)


if "ls" in what:
    lines = []
    for d in [REFS, WEB, PD, SCR, SCR / "align", CACHE / "assets"]:
        if d.exists():
            lines.append(f"== {d}")
            for p in sorted(d.iterdir()):
                lines.append(f"  {p.name}  {p.stat().st_size if p.is_file() else '<dir>'}")
    (SCR / "cache_listing.txt").write_text("\n".join(lines), encoding="utf-8")
    print("listing lines", len(lines))

if "plans" in what:
    fulls = {}
    for lvl, stem in ((1, "lawson_1_first_floor"), (2, "lawson_2_second_floor"), (3, "lawson_3_third_floor")):
        parts = sorted(PD.glob(f"{stem}_img*.png"), key=lambda p: int(re.search(r"img(\d+)", p.name).group(1)))
        ims = [Image.open(p).convert("L") for p in parts]
        if not ims:
            print("no images for", stem)
            continue
        if len(ims) == 1:
            full = ims[0]
        else:
            W = max(i.width for i in ims)
            H = sum(i.height for i in ims)
            full = Image.new("L", (W, H), 255)
            y = 0
            for i in ims:
                full.paste(i, (0, y))
                y += i.height
        p = PD / f"plan_L{lvl}_full.png"
        full.save(p)
        fulls[lvl] = full
        print("plan", lvl, [pp.name for pp in parts], full.size)
        W, H = full.size
        save_jpg(full.crop((0, int(H * 0.74), W, H)), PD / f"plan_L{lvl}_south.jpg", q=90)
        save_jpg(full.crop((0, 0, W, int(H * 0.16))), PD / f"plan_L{lvl}_north.jpg", q=90)
    if fulls:
        th = 900
        tiles = [f.resize((int(f.width * th / f.height), th), Image.LANCZOS) for f in fulls.values()]
        S = Image.new("L", (sum(t.width for t in tiles), th), 255)
        x = 0
        for t in tiles:
            S.paste(t, (x, 0))
            x += t.width
        save_jpg(S, PD / "plans_overview.jpg", q=85)

if "w23zoom" in what:
    src = RS / "sources/lawson_2023_commons_CC_BY_SA.jpg"
    im = Image.open(src).convert("RGB")
    s = im.width / 2000.0
    boxes = {  # on the 2000-px-wide view
        "g_tower_left_skyline": (700, 120, 900, 290),
        "h_south_parapet_skyline": (0, 60, 820, 230),
        "i_tower_right_skyline": (1020, 120, 1400, 330),
    }
    outs = []
    for k, (x0, y0, x1, y1) in boxes.items():
        c = im.crop((int(x0 * s), int(y0 * s), int(x1 * s), int(y1 * s)))
        z = 3 if k.startswith("g") else 1
        c = c.resize((c.width * z, c.height * z), Image.LANCZOS)
        p = REFS / f"w23_zoom_{k}.jpg"
        save_jpg(c, p, q=90, maxe=1800)

if "refs" in what:
    SRC = AUD / "sources"
    SRC.mkdir(parents=True, exist_ok=True)
    items = {
        "purdue_news_2006_lawson-ext.jpg": WEB / "www.purdue.edu_uns_images_+2006_lawson-ext.jpg",
        "flickr_tim1522_49472634441_b.jpg": WEB / "live.staticflickr.com_65535_49472634441_260360f350_b.jpg",
        "cs_2006_building-update-march1.jpg": WEB / "www.cs.purdue.edu_news_articles_2006_images_building-update-march1.jpg",
        "cs_2006_building-update-march3.jpg": WEB / "www.cs.purdue.edu_news_articles_2006_images_building-update-march3.jpg",
        "cs_2005_bldg-update-sept1.jpg": WEB / "www.cs.purdue.edu_news_articles_2005_images_bldg-update-sept1.jpg",
        "cs_2005_bldg-update-sept3.jpg": WEB / "www.cs.purdue.edu_news_articles_2005_images_bldg-update-sept3.jpg",
        "cs_2006_lawson-dedication4.jpg": WEB / "www.cs.purdue.edu_news_articles_2006_images_lawson-dedication4.jpg",
        "w23_commons_CC_BY_SA_2048.jpg": RS / "sources/lawson_2023_commons_CC_BY_SA.jpg",
    }
    for name, p in items.items():
        if not p.exists():
            print("missing", p)
            continue
        save_jpg(Image.open(p), SRC / name, q=86, maxe=2048 if name.startswith("w23") else 1400)
    b24 = REPO / "audit/batch2_lawson/lawson_2024_lwsn2001.png"
    if b24.exists():
        save_jpg(Image.open(b24), SRC / "purdue_science_2024_entrance.jpg", q=86, maxe=1400)
    # W23 detail crops (CC BY-SA derivative) for the review record
    for p in sorted(REFS.glob("w23_crop_*.jpg")):
        save_jpg(Image.open(p), SRC / p.name, q=85, maxe=1400)

if "fetch2" in what:
    import requests
    from bs4 import BeautifulSoup
    from urllib.parse import urljoin
    UA = {"User-Agent": "PurdueBlender-research/1.0 (lawson_hall exterior model; public pages only; rate-limited)"}
    log = []
    imgs = []
    for url in ["https://www.cs.purdue.edu/resources/lawson.html", "https://www.cs.purdue.edu/resources/building-hours.html",
                "https://www.cs.purdue.edu/about/index.html"]:
        time.sleep(2.5)
        try:
            r = requests.get(url, headers=UA, timeout=40)
        except Exception as e:
            print("ERR", url, repr(e)[:100]); continue
        print(r.status_code, len(r.content), url)
        log.append({"url": url, "status": r.status_code})
        if r.status_code != 200:
            continue
        name = re.sub(r"[^A-Za-z0-9._+-]", "_", url.split("://", 1)[1])
        (WEB / (name + ".html")).write_bytes(r.content)
        s = BeautifulSoup(r.text, "html.parser")
        txt = re.sub(r"\s+", " ", s.get_text(" "))
        for kw in ["terrace", "floor", "entrance", "Commons", "story", "storey", "square", "architect", "Tolopka", "basement"]:
            for m in re.finditer(kw, txt, re.I):
                print("   ctx", kw, "|", txt[max(0, m.start() - 120): m.end() + 120])
                break
        for t in s.find_all("img"):
            src = t.get("src") or ""
            if src and not re.search(r"(logo|icon|svg|sprite|banner)", src, re.I):
                imgs.append(urljoin(url, src))
        for t in s.find_all("meta"):
            if t.get("property") in ("og:image",) and t.get("content"):
                imgs.append(urljoin(url, t["content"]))
    for u in list(dict.fromkeys(imgs))[:20]:
        time.sleep(2.5)
        try:
            r = requests.get(u, headers=UA, timeout=40)
        except Exception as e:
            print("ERR", u, repr(e)[:100]); continue
        ct = r.headers.get("content-type", "")
        print(r.status_code, len(r.content), ct[:20], u)
        log.append({"url": u, "status": r.status_code, "bytes": len(r.content)})
        if r.status_code == 200 and "image" in ct and len(r.content) > 15000:
            name = re.sub(r"[^A-Za-z0-9._+-]", "_", u.split("://", 1)[1])[-150:]
            if not name.lower().endswith((".jpg", ".jpeg", ".png")):
                name += ".jpg"
            (WEB / name).write_bytes(r.content)
    json.dump(log, open(WEB / "fetch2_log.json", "w"), indent=1)

if "flickrmeta" in what:
    p = WEB / "www.flickr.com_photos_21820430_40N02_49472634441.html"
    if not p.exists():
        cands = sorted(WEB.glob("www.flickr.com*49472634441*.html"))
        p = cands[0] if cands else None
    if p:
        t = p.read_text(encoding="utf-8", errors="ignore")
        for pat in [r'<meta property="og:title" content="([^"]+)"', r'"ownerNsid":"([^"]+)"', r'"username":"([^"]+)"',
                    r'"realname":"([^"]*)"', r'"dateTaken":"?([^",]+)', r'"datetaken":"?([^",]+)', r'Taken on ([^<]+)<',
                    r'"license":"?(\d+)', r'license-description[^>]*>([^<]+)<', r'"title":"([^"]{0,120})"', r'(All rights reserved|Some rights reserved|CC BY[^"<]{0,20})']:
            ms = re.findall(pat, t)[:3]
            print("flickr", pat[:28], "->", ms)
    else:
        print("no flickr page saved")
