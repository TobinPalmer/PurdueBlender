"""Union Club Hotel second pass, research batch 5 (plain Python; cache outputs only).

Targeted Purdue e-Archives (CONTENTdm public web services) title searches inside the photo
collections that the all-collection full-text search of batch 4 never reached
(pbuildings, puhistphot, msp255, scrapbooks, pada, pustudents, pualumni, psd, ...).
Thumbnails -> cache/earchives3/, contact sheets -> cache/tmp/contact_ear3_NN.jpg.
Usage: python research_batch5.py [term ...]
"""
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import research_batch4 as RB  # noqa: E402

EAR3 = os.path.join(RB.CACHE, "earchives3")
ALIASES = ["pbuildings", "puhistphot", "msp255", "scrapbooks", "pada", "pustudents", "pualumni",
           "psd", "puath", "msa348", "msa284", "msa327", "msp233", "pufaculty", "pulibraries"]
TERMS = ["union", "hotel", "grant street", "union club"]


def query(alias, field, term, start):
    t = term.replace(" ", "+")
    u = (RB.BASE + "/digital/bl/dmwebservices/index.php?q=dmQuery/%s/%s^%s^all^and/"
         "title!subjec!descri!date!covera/title/200/%d/0/0/0/0/0/json" % (alias, field, t, start))
    return RB.get_json(u)


def main():
    os.makedirs(EAR3, exist_ok=True)
    terms = sys.argv[1:] or TERMS
    found = {}
    for alias in ALIASES:
        for term in terms:
            for field in ("title", "CISOSEARCHALL"):
                start = 1
                while start < 1000:
                    d = query(alias, field, term, start)
                    if not d:
                        break
                    recs = d.get("records") or []
                    tot = int((d.get("pager") or {}).get("total") or 0)
                    if start == 1:
                        print("Q %-12s %-13s %-12s total %d" % (alias, field, term, tot))
                    for rec in recs:
                        key = "%s/%s" % (rec.get("collection", "").strip("/"), rec.get("pointer"))
                        txt = " ".join(str(rec.get(k) or "") for k in ("title", "subjec", "descri", "covera"))
                        if key not in found:
                            found[key] = {"alias": rec.get("collection", "").strip("/"), "ptr": rec.get("pointer"),
                                          "filetype": rec.get("filetype"), "title": rec.get("title") or "",
                                          "date": str(rec.get("date") or ""), "txt": txt[:400], "hits": []}
                        found[key]["hits"].append("%s:%s" % (field, term))
                    if tot <= start + 199 or field == "CISOSEARCHALL":
                        break
                    start += 200
                    time.sleep(0.8)
                time.sleep(0.8)
    json.dump(found, open(os.path.join(EAR3, "search.json"), "w", encoding="utf-8"), indent=1)
    good = [f for f in found.values()
            if re.search(r"union|hotel", f["title"] + " " + f["txt"], re.I)
            and not re.search(r"\b(credit union|union station|union county|union city|union pacific|"
                              r"student union board|union of soviet)\b", f["txt"], re.I)]
    # rank: title mentions first, then hotel/club/addition/north/aerial words
    def score(f):
        s = 0
        T = f["title"].lower()
        X = (f["title"] + " " + f["txt"]).lower()
        s += 5 if "union" in T else 0
        for w, v in (("club", 4), ("hotel", 4), ("addition", 3), ("north", 2), ("aerial", 3),
                     ("construction", 2), ("west", 2), ("courtyard", 2), ("grant", 2), ("exterior", 2)):
            s += v if w in X else 0
        return -s
    good.sort(key=score)
    print("RELEVANT", len(good), "of", len(found))
    items = []
    for f in good[:192]:
        p = os.path.join(EAR3, "%s_%s.jpg" % (f["alias"], f["ptr"]))
        if not os.path.exists(p):
            for u in (RB.BASE + "/digital/api/singleitem/collection/%s/id/%s/thumbnail" % (f["alias"], f["ptr"]),
                      RB.BASE + "/utils/getthumbnail/collection/%s/id/%s" % (f["alias"], f["ptr"])):
                try:
                    r = RB.S.get(u, timeout=60)
                except Exception:  # noqa: BLE001
                    continue
                if r.status_code == 200 and r.headers.get("Content-Type", "").startswith("image"):
                    open(p, "wb").write(r.content)
                    break
            time.sleep(0.35)
        i = len(items)
        if os.path.exists(p):
            items.append((p, "e%03d %s/%s %s %s" % (i, f["alias"], f["ptr"], f["date"][:10], f["title"][:60])))
        print("  e%03d %s/%s [%s] %s | %s | %s" % (i, f["alias"], f["ptr"], f["filetype"], f["title"][:80],
                                                  f["date"][:12], f["txt"][:140].replace("\n", " ")))
    for k in range(0, len(items), 48):
        RB.sheet(items[k:k + 48], os.path.join(RB.TMP, "contact_ear3_%02d.jpg" % (k // 48)))


if __name__ == "__main__":
    main()
