"""lawson_hall research batch (plain Python). Writes raw outputs to the cache folder and small JPEG copies to the audit folder.

python audit/lawson_hall/second_pass/tools/research_batch.py [sheet] [crops] [pdf] [fetch] [refsheet]

sheet    contact sheet of the baseline renders -> audit/lawson_hall/second_pass/baseline_next30/contact_sheet.jpg
crops    full-resolution crops of the W23 (CC BY-SA) photo -> cache/lawson_hall/refs/w23_crop_*.jpg + w23_crops_sheet.jpg
pdf      probe the Purdue CS plan PDFs: extract embedded images, or render vector paths at high resolution -> cache/lawson_hall/refs/pdf/
fetch    fetch public Purdue / Flickr pages and images listed below (2.5 s gap, descriptive User-Agent) -> cache/lawson_hall/refs/web/
refsheet contact sheet of every fetched image -> cache/lawson_hall/refs/web/web_sheet.jpg
"""
import io, json, re, sys, time, zlib
from pathlib import Path
from urllib.parse import urljoin

import numpy as np
from PIL import Image, ImageDraw

REPO = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\lawson_hall")
AUD = REPO / "audit/lawson_hall/second_pass"
RS = REPO / "research/second_pass/buildings/lawson_hall"
REFS = CACHE / "refs"
REFS.mkdir(parents=True, exist_ok=True)
what = sys.argv[1:] or ["sheet", "crops", "pdf", "fetch", "refsheet"]


def sheet(paths, out, cols=4, tw=520, labels=None, q=86):
    ims = []
    for p in paths:
        try:
            im = Image.open(p).convert("RGB")
        except Exception as e:  # noqa
            print("sheet skip", p, e)
            continue
        r = tw / im.width
        ims.append((im.resize((tw, max(1, int(im.height * r))), Image.LANCZOS), Path(p).name if labels is None else labels[len(ims)]))
    if not ims:
        return
    rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]
    H = sum(max(i.height for i, _ in r) + 18 for r in rows)
    S = Image.new("RGB", (cols * tw, H), (255, 255, 255))
    d = ImageDraw.Draw(S)
    y = 0
    for r in rows:
        h = max(i.height for i, _ in r)
        for k, (im, lab) in enumerate(r):
            S.paste(im, (k * tw, y + 18))
            d.text((k * tw + 4, y + 3), lab[:70], fill=(0, 0, 0))
        y += h + 18
    S.save(out, quality=q)
    print("sheet", out, S.size)


# ------------------------------------------------------------------ baseline contact sheet
if "sheet" in what:
    rd = AUD / "baseline_next30/renders"
    order = ["north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest", "roof",
             "eye_south", "eye_north", "eye_east", "eye_west"]
    ps = []
    for o in order:
        c = sorted(rd.glob(f"*{o}*.png"))
        c = [p for p in c if p.stem == o or p.stem.endswith("_" + o) or p.stem.startswith(o + "_") or p.stem == o]
        if c:
            ps.append(c[0])
    if not ps:
        ps = sorted(rd.glob("*.png"))
    sheet(ps, AUD / "baseline_next30/contact_sheet.jpg", cols=4, tw=400)

# ------------------------------------------------------------------ W23 crops (original 4032x3024)
if "crops" in what:
    src = RS / "sources/lawson_2023_commons_CC_BY_SA.jpg"
    im = Image.open(src).convert("RGB")
    W, H = im.size
    s = W / 2000.0  # crop boxes were read on a 2000-px-wide view
    boxes = {
        "a_south_L1": (0, 680, 760, 905),
        "b_south_L2L3": (0, 150, 760, 640),
        "c_se_tower_terrace": (700, 160, 1300, 420),
        "d_se_drum_canopy": (700, 400, 1320, 760),
        "e_se_storefront_steps": (700, 700, 1450, 1000),
        "f_commons_edge": (1240, 300, 1370, 900),
    }
    outs = []
    for k, (x0, y0, x1, y1) in boxes.items():
        c = im.crop((int(x0 * s), int(y0 * s), int(x1 * s), int(y1 * s)))
        p = REFS / f"w23_crop_{k}.jpg"
        c.save(p, quality=92)
        outs.append(p)
        print("crop", k, c.size)
    print("w23 size", W, H)

# ------------------------------------------------------------------ PDF plans
if "pdf" in what:
    PD = REFS / "pdf"
    PD.mkdir(exist_ok=True)
    rep = {}

    def num(d, key, default=None):
        m = re.search(rb"/" + key + rb"\s+(-?\d+(?:\.\d+)?)", d)
        return float(m.group(1)) if m else default

    def tiff_g4(data, w, h, k, black1):
        import struct
        comp = 4 if k < 0 else 3
        entries = [(256, 3, 1, w), (257, 3, 1, h), (258, 3, 1, 1), (259, 3, 1, comp), (262, 3, 1, 1 if black1 else 0),
                   (273, 4, 1, 0), (277, 3, 1, 1), (278, 3, 1, h), (279, 4, 1, len(data))]
        n = len(entries)
        off_data = 8 + 2 + n * 12 + 4
        b = bytearray(b"II*\x00" + struct.pack("<I", 8) + struct.pack("<H", n))
        for tag, typ, cnt, val in entries:
            if tag == 273:
                val = off_data
            if typ == 3:
                b += struct.pack("<HHIHH", tag, typ, cnt, val, 0)
            else:
                b += struct.pack("<HHII", tag, typ, cnt, val)
        b += struct.pack("<I", 0) + data
        return Image.open(io.BytesIO(bytes(b)))

    def png_unpredict(raw, cols, colors=1, bpc=8):
        bpp = max(1, colors * bpc // 8)
        rowlen = (cols * colors * bpc + 7) // 8
        out = bytearray(); prev = bytearray(rowlen); i = 0
        while i < len(raw):
            ft = raw[i]; row = bytearray(raw[i + 1:i + 1 + rowlen]); i += 1 + rowlen
            for x in range(len(row)):
                a = row[x - bpp] if x >= bpp else 0
                bb = prev[x] if x < len(prev) else 0
                c = prev[x - bpp] if x >= bpp else 0
                if ft == 1:
                    row[x] = (row[x] + a) & 255
                elif ft == 2:
                    row[x] = (row[x] + bb) & 255
                elif ft == 3:
                    row[x] = (row[x] + ((a + bb) >> 1)) & 255
                elif ft == 4:
                    p = a + bb - c; pa, pb, pc = abs(p - a), abs(p - bb), abs(p - c)
                    row[x] = (row[x] + (a if pa <= pb and pa <= pc else bb if pb <= pc else c)) & 255
            out += row; prev = row
        return bytes(out)

    for pdf in sorted((RS / "sources/plans").glob("*.pdf")):
        data = pdf.read_bytes()
        info = {"bytes": len(data), "images": [], "streams": 0, "path_ops": 0, "rendered": None}
        objs = {}
        for m in re.finditer(rb"(\d+)\s+(\d+)\s+obj\b", data):
            st = m.end(); en = data.find(b"endobj", st)
            objs[int(m.group(1))] = data[st:en]
        contents = []
        for oid, body in objs.items():
            si = body.find(b"stream")
            if si < 0:
                continue
            d = body[:si]
            sd = body[si + 6:]
            if sd.startswith(b"\r\n"):
                sd = sd[2:]
            elif sd.startswith(b"\n") or sd.startswith(b"\r"):
                sd = sd[1:]
            ei = sd.rfind(b"endstream")
            sd = sd[:ei].rstrip(b"\r\n")
            ln = re.search(rb"/Length\s+(\d+)(\s+\d+\s+R)?", d)
            if ln and not ln.group(2):
                L = int(ln.group(1))
                if L <= len(sd):
                    sd = sd[:L]
            info["streams"] += 1
            filters = re.findall(rb"/(FlateDecode|DCTDecode|CCITTFaxDecode|JPXDecode|LZWDecode|ASCII85Decode|RunLengthDecode)", d)
            if b"/Subtype/Image" in d.replace(b" ", b"") or b"/Subtype /Image" in d:
                w = int(num(d, b"Width", 0)); h = int(num(d, b"Height", 0)); bpc = int(num(d, b"BitsPerComponent", 8))
                cs = re.search(rb"/ColorSpace\s*(/\w+|\[[^\]]*\]|\d+\s+\d+\s+R)", d)
                rec = {"obj": oid, "w": w, "h": h, "bpc": bpc, "filters": [f.decode() for f in filters], "cs": cs.group(1).decode(errors="ignore") if cs else None}
                try:
                    im = None
                    payload = sd
                    fl = [f.decode() for f in filters]
                    if fl and fl[0] == "FlateDecode":
                        payload = zlib.decompress(payload); fl = fl[1:]
                    if fl and fl[0] == "DCTDecode":
                        im = Image.open(io.BytesIO(payload))
                    elif fl and fl[0] == "JPXDecode":
                        im = Image.open(io.BytesIO(payload))
                    elif fl and fl[0] == "CCITTFaxDecode":
                        k = int(num(d, b"K", 0)); black1 = b"/BlackIs1 true" in d
                        im = tiff_g4(payload, w, h, k, black1)
                    elif not fl:
                        pred = num(d, b"Predictor", 1)
                        colors = 3 if (rec["cs"] or "").startswith("/DeviceRGB") else 4 if (rec["cs"] or "").startswith("/DeviceCMYK") else 1
                        if pred and pred >= 10:
                            payload = png_unpredict(payload, w, colors, bpc)
                        mode = {1: "1", 8: "L"}.get(bpc, "L") if colors == 1 else ("RGB" if colors == 3 else "CMYK")
                        if bpc == 1:
                            im = Image.frombytes("1", (w, h), payload[: ((w + 7) // 8) * h])
                        else:
                            im = Image.frombytes(mode, (w, h), payload[: w * h * colors])
                    if im is not None:
                        p = PD / f"{pdf.stem}_img{oid}.png"
                        im.convert("L").save(p)
                        rec["saved"] = str(p)
                except Exception as e:
                    rec["error"] = repr(e)[:200]
                info["images"].append(rec)
                continue
            if b"/Subtype/Type1" in d or b"/FontFile" in d or b"/Length1" in d or b"/Type/XRef" in d.replace(b" ", b"") or b"/Type/ObjStm" in d.replace(b" ", b""):
                continue
            try:
                raw = zlib.decompress(sd) if b"FlateDecode" in d else sd
            except Exception:
                continue
            nops = len(re.findall(rb"(?<![\w/])(?:re|l|c|m)\s", raw))
            if nops > 50:
                contents.append((oid, raw, nops))
                info["path_ops"] += nops
        mb = re.search(rb"/MediaBox\s*\[\s*(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s*\]", data)
        info["mediabox"] = [float(v) for v in mb.groups()] if mb else None
        # vector render of the largest content stream(s)
        if contents and info["mediabox"]:
            x0m, y0m, x1m, y1m = info["mediabox"]
            SC = 7.0
            Wp, Hp = int((x1m - x0m) * SC), int((y1m - y0m) * SC)
            canvas = Image.new("L", (Wp, Hp), 255)
            dr = ImageDraw.Draw(canvas)
            tok = re.compile(rb"(-?\d*\.\d+|-?\d+)|(/[^\s/\[\]()<>{}]+)|(\[|\]|<<|>>)|(\((?:\\.|[^\\)])*\))|(<[0-9A-Fa-f\s]*>)|([A-Za-z'\"*]+)")
            for oid, raw, nops in sorted(contents, key=lambda c: -c[2]):
                ctm = np.eye(3); stack = []; ops = []; path = []; cur = None; lw = 1.0; intext = False
                gs = []

                def T(x, y):
                    v = np.array([x, y, 1.0]) @ ctm
                    return ((v[0] - x0m) * SC, (y1m - v[1]) * SC)
                for m in tok.finditer(raw):
                    if m.group(1) is not None:
                        ops.append(float(m.group(1))); continue
                    if m.group(6) is None:
                        if m.group(2) or m.group(4) or m.group(5):
                            ops.append(0.0)
                        continue
                    op = m.group(6)
                    try:
                        if op == b"BT":
                            intext = True
                        elif op == b"ET":
                            intext = False
                        elif intext:
                            pass
                        elif op == b"q":
                            gs.append((ctm.copy(), lw))
                        elif op == b"Q":
                            if gs:
                                ctm, lw = gs.pop()
                        elif op == b"cm" and len(ops) >= 6:
                            a, b_, c_, d_, e_, f_ = ops[-6:]
                            ctm = np.array([[a, b_, 0], [c_, d_, 0], [e_, f_, 1.0]]) @ ctm
                        elif op == b"w" and ops:
                            lw = ops[-1]
                        elif op == b"m" and len(ops) >= 2:
                            path.append([T(*ops[-2:])]); cur = ops[-2:]
                        elif op == b"l" and len(ops) >= 2 and path:
                            path[-1].append(T(*ops[-2:])); cur = ops[-2:]
                        elif op in (b"c", b"v", b"y") and path:
                            n_ = {b"c": 6, b"v": 4, b"y": 4}[op]
                            if len(ops) >= n_:
                                pts = ops[-n_:]
                                if op == b"c":
                                    p1, p2, p3 = pts[0:2], pts[2:4], pts[4:6]
                                elif op == b"v":
                                    p1, p2, p3 = cur, pts[0:2], pts[2:4]
                                else:
                                    p1, p2, p3 = pts[0:2], pts[2:4], pts[2:4]
                                p0 = cur
                                for tt in np.linspace(0.125, 1, 8):
                                    x = (1 - tt) ** 3 * p0[0] + 3 * (1 - tt) ** 2 * tt * p1[0] + 3 * (1 - tt) * tt * tt * p2[0] + tt ** 3 * p3[0]
                                    y = (1 - tt) ** 3 * p0[1] + 3 * (1 - tt) ** 2 * tt * p1[1] + 3 * (1 - tt) * tt * tt * p2[1] + tt ** 3 * p3[1]
                                    path[-1].append(T(x, y))
                                cur = p3
                        elif op == b"re" and len(ops) >= 4:
                            x, y, w_, h_ = ops[-4:]
                            path.append([T(x, y), T(x + w_, y), T(x + w_, y + h_), T(x, y + h_), T(x, y)])
                        elif op == b"h" and path:
                            path[-1].append(path[-1][0])
                        elif op in (b"S", b"s", b"B", b"B*", b"b", b"b*", b"f", b"F", b"f*"):
                            sc_ = float(np.sqrt(abs(np.linalg.det(ctm[:2, :2])))) or 1.0
                            wpx = max(1, int(round(lw * sc_ * SC)))
                            for sp in path:
                                if len(sp) >= 2:
                                    if op in (b"f", b"F", b"f*") and len(sp) >= 3:
                                        dr.polygon(sp, fill=0)
                                    else:
                                        dr.line(sp, fill=0, width=wpx)
                            path = []
                        elif op == b"n":
                            path = []
                    except Exception:
                        path = []
                    ops = []
            p = PD / f"{pdf.stem}_vector_x{int(SC)}.png"
            canvas.save(p)
            info["rendered"] = str(p)
            info["render_size"] = canvas.size
        rep[pdf.name] = info
        print(pdf.name, json.dumps({k: v for k, v in info.items() if k != "images"}), "images:", [(i["w"], i["h"], i["filters"], i.get("error")) for i in info["images"]][:6])
    json.dump(rep, open(PD / "pdf_probe.json", "w"), indent=1)

# ------------------------------------------------------------------ public web fetches
if "fetch" in what:
    import requests
    from bs4 import BeautifulSoup
    WEB = REFS / "web"
    WEB.mkdir(exist_ok=True)
    UA = {"User-Agent": "PurdueBlender-research/1.0 (lawson_hall exterior model; public pages only; rate-limited)"}
    log = []
    seen = set()

    def get(url, kind="page"):
        if url in seen:
            return None
        seen.add(url)
        time.sleep(2.5)
        try:
            r = requests.get(url, headers=UA, timeout=40)
        except Exception as e:
            log.append({"url": url, "error": repr(e)[:160]}); print("ERR", url, repr(e)[:120]); return None
        ct = r.headers.get("content-type", "")
        rec = {"url": url, "status": r.status_code, "ct": ct, "bytes": len(r.content)}
        log.append(rec)
        print(r.status_code, len(r.content), ct[:30], url)
        if r.status_code != 200:
            return None
        name = re.sub(r"[^A-Za-z0-9._+-]", "_", url.split("://", 1)[1])[-150:]
        if "image" in ct:
            ext = ".jpg" if "jpeg" in ct else ".png" if "png" in ct else ".gif" if "gif" in ct else ".img"
            p = WEB / (name if name.lower().endswith((".jpg", ".jpeg", ".png", ".gif")) else name + ext)
            p.write_bytes(r.content); rec["saved"] = str(p)
            try:
                im = Image.open(p); rec["size"] = im.size
            except Exception:
                pass
            return r
        p = WEB / (name + ".html"); p.write_bytes(r.content); rec["saved"] = str(p)
        return r

    def page_imgs(url, grep=r"lawson|build|bldg|update|dedic|jpg|jpeg|png", follow=r"building|lawson|dedication|update"):
        r = get(url)
        if r is None or "html" not in r.headers.get("content-type", ""):
            return [], []
        s = BeautifulSoup(r.text, "html.parser")
        imgs = []
        for t in s.find_all("img"):
            src = t.get("src") or ""
            if src and re.search(grep, src, re.I):
                imgs.append(urljoin(url, src))
        for t in s.find_all("meta"):
            if t.get("property") in ("og:image", "og:image:secure_url") and t.get("content"):
                imgs.append(urljoin(url, t["content"]))
        links = []
        for a in s.find_all("a"):
            h = a.get("href") or ""
            if re.search(r"\.(jpe?g|png)$", h, re.I):
                imgs.append(urljoin(url, h))
            elif re.search(follow, h, re.I):
                links.append((urljoin(url, h), (a.get_text() or "").strip()[:80]))
        return list(dict.fromkeys(imgs)), links

    pages = [
        "https://www.cs.purdue.edu/news/articles/2006/lawson-dedication.html",
        "https://ftp.cs.purdue.edu/news/articles/2006/building-update-march.html",
        "https://www.cs.purdue.edu/news/articles/2006/building-update-march.html",
        "https://www.cs.purdue.edu/news/articles/2005/building-update-sept.html",
        "https://www.purdue.edu/uns/html3month/2006/060914CelebrateCSded.html",
        "https://www.flickr.com/photos/21820430%40N02/49472634441",
        "https://www.gibraltardesign.com/",
    ]
    direct = [f"https://www.cs.purdue.edu/news/articles/2006/images/lawson-dedication{i}.{'JPG' if i in (5, 7) else 'jpg'}" for i in range(1, 10)]
    direct += ["https://www.purdue.edu/uns/images/+2006/kurz-lawsontour.jpg", "https://www.purdue.edu/uns/images/+2006/lawson-lobby.jpg",
               "https://www.purdue.edu/uns/images/+2006/lawsons-sculpture.jpg", "https://www.purdue.edu/uns/images/+2006/lawson-sculptureinstall.jpg"]
    allimgs = []
    found_links = {}
    for pg in pages:
        ims, links = page_imgs(pg)
        print("  page", pg, "imgs", len(ims), "links", len(links))
        for l, t in links[:40]:
            print("     link", t[:50], "|", l[:150])
        found_links[pg] = links[:60]
        allimgs += ims
    # follow building-update article links on cs.purdue.edu (one level, capped)
    extra_pages = []
    for pg, links in found_links.items():
        for l, t in links:
            if re.search(r"cs\.purdue\.edu/news/articles/200[3-7]/.*(build|lawson|dedic).*\.html", l, re.I) and l not in seen:
                extra_pages.append(l)
    for pg in list(dict.fromkeys(extra_pages))[:10]:
        ims, links = page_imgs(pg)
        print("  page+", pg, "imgs", len(ims))
        allimgs += ims
    for u in list(dict.fromkeys(direct + allimgs))[:60]:
        if re.search(r"(logo|icon|banner|spacer|button|header|footer|sprite|\.gif$|\.svg$)", u, re.I):
            continue
        get(u, "image")
    json.dump({"log": log, "links": found_links}, open(WEB / "fetch_log.json", "w"), indent=1)

if "refsheet" in what:
    WEB = REFS / "web"
    ps = [p for p in sorted(WEB.glob("*")) if p.suffix.lower() in (".jpg", ".jpeg", ".png") and p.stat().st_size > 8000]
    big = []
    for p in ps:
        try:
            im = Image.open(p)
            if im.width >= 200 and im.height >= 150:
                big.append(p)
        except Exception:
            pass
    sheet(big[:40], WEB / "web_sheet.jpg", cols=5, tw=360)
    sheet(sorted(REFS.glob("w23_crop_*.jpg")), REFS / "w23_crops_sheet.jpg", cols=2, tw=900)
