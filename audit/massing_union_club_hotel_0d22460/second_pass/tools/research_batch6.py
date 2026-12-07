"""Union Club Hotel second pass, research batch 6 (plain Python; cache outputs only).

Larger previews of the Purdue e-Archives "Purdue Buildings and Campus Scenes" (pbuildings)
exterior photographs of the Memorial Union found by research_batch5.py, to look for views of
the hotel's west, north and courtyard faces. Uses the public IIIF image service of CONTENTdm
(documented by OCLC), falling back to the CONTENTdm utils image scaler.
Previews -> cache/earchives3/prev/, sheets -> cache/tmp/contact_ear3p_NN.jpg (4 x 2 tiles).
Usage: python research_batch6.py [ptr ...]
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import research_batch4 as RB  # noqa: E402

PREV = os.path.join(RB.CACHE, "earchives3", "prev")
PTRS = [872, 874, 875, 876, 877, 889, 893, 894, 895, 896, 902, 903, 904, 905, 907, 908, 909, 910, 911, 913,
        946, 947, 949, 950, 952, 953, 954, 955, 956, 957, 959, 960, 961, 964, 965, 966, 967, 970, 971, 972,
        973, 974, 976, 977, 979, 980, 981, 982, 1135, 1143, 1145, 1146, 1147, 1149, 1723, 1724, 1725, 1726,
        2241, 2252, 2789, 2790, 2792, 2793, 2794, 930, 931, 932, 944, 1, 2, 3]


def fetch(alias, ptr, out, width=900):
    urls = [RB.BASE + "/iiif/2/%s:%s/full/%d,/0/default.jpg" % (alias, ptr, width),
            RB.BASE + "/digital/iiif/%s/%s/full/%d,/0/default.jpg" % (alias, ptr, width),
            RB.BASE + "/utils/ajaxhelper/?CISOROOT=%s&CISOPTR=%s&action=2&DMSCALE=50&DMWIDTH=%d&DMHEIGHT=%d"
            % (alias, ptr, width, width)]
    for u in urls:
        try:
            r = RB.S.get(u, timeout=90)
        except Exception as e:  # noqa: BLE001
            print("  err", u[:90], e)
            continue
        ct = r.headers.get("Content-Type", "")
        if r.status_code == 200 and ct.startswith("image") and len(r.content) > 5000:
            open(out, "wb").write(r.content)
            return u
        print("  miss", r.status_code, ct[:20], len(r.content), u[:100])
    return None


def main():
    os.makedirs(PREV, exist_ok=True)
    ptrs = [int(a) for a in sys.argv[1:]] or PTRS
    items = []
    for ptr in ptrs:
        p = os.path.join(PREV, "pbuildings_%d.jpg" % ptr)
        if not os.path.exists(p):
            u = fetch("pbuildings", ptr, p)
            print("PREV", ptr, "ok" if u else "FAILED", (u or "")[:70])
            time.sleep(0.6)
        if os.path.exists(p):
            items.append((p, "pbuildings/%d" % ptr))
    for k in range(0, len(items), 8):
        RB.sheet(items[k:k + 8], os.path.join(RB.TMP, "contact_ear3p_%02d.jpg" % (k // 8)), cols=4, cw=400, ch=330)


if __name__ == "__main__":
    main()
