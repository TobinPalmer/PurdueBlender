"""Query an inventory JSON (write_inventory format) for objects whose bbox meets a box.

  python query_inv.py <inventory.json> x0 y0 z0 x1 y1 z1 [--name REGEX] [--mat REGEX]
"""
import argparse
import json
import re
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inv")
    ap.add_argument("box", nargs=6, type=float)
    ap.add_argument("--name", default="")
    ap.add_argument("--mat", default="")
    a = ap.parse_args()
    d = json.load(open(a.inv, encoding="utf-8"))
    x0, y0, z0, x1, y1, z1 = a.box
    rn = re.compile(a.name, re.I) if a.name else None
    rm = re.compile(a.mat, re.I) if a.mat else None
    n = 0
    for o in d.get("objects", []):
        bb = o.get("bbox")
        if not bb:
            continue
        lo, hi = bb
        if hi[0] < x0 or lo[0] > x1 or hi[1] < y0 or lo[1] > y1 or hi[2] < z0 or lo[2] > z1:
            continue
        if rn and not rn.search(o["name"]):
            continue
        mats = o.get("materials") or []
        if rm and not any(m and rm.search(m) for m in mats):
            continue
        n += 1
        print("%-48s %-6s v%-6s %s %s | %s" % (o["name"][:48], o["type"], o.get("verts", ""),
                                              lo, hi, ",".join(m or "-" for m in mats)[:120]))
    print("matched", n)


if __name__ == "__main__":
    sys.exit(main())
