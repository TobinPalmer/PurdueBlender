"""Pure-Python checks of the Knoy geometry: inset polygons (slabs/ceilings), porch_u, selftest.
python audit/knoy_hall/second_pass/tools/check_inset.py
"""
import os, sys
WC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(WC, "modular", "buildings"))
import build_knoy_hall_geometry as G
from shapely.geometry import Polygon, Point

print("porch_u", [round(x, 3) for x in G.porch_u()], "ENT len", round(G.face_len("ENT"), 3))
for k in (1, 2, 3, 4, 5):
    for pi, poly in enumerate(G.region_polys(k)):
        P0 = Polygon(poly)
        for dist in (0.2, 0.4, 1.2):
            ins = G.offset_polygon(poly, [-dist] * len(poly))
            Pi = Polygon(ins)
            outside = [i for i, p in enumerate(ins) if not P0.buffer(1e-3).contains(Point(p))]
            msg = "k%d poly%d inset %.1f: n=%d valid=%s area %.1f/%.1f outside_verts=%s" % (
                k, pi, dist, len(ins), Pi.is_valid, Pi.area, P0.area, outside[:8])
            if outside or not Pi.is_valid:
                bad = Pi.difference(P0) if Pi.is_valid else None
                msg += " BAD" + ("" if bad is None else " excess_area=%.2f bounds=%s" % (bad.area, [round(b, 2) for b in bad.bounds] if not bad.is_empty else None))
                for i in outside[:8]:
                    msg += "\n    v%d %s (orig %s)" % (i, [round(c, 2) for c in ins[i]], [round(c, 2) for c in poly[i]])
            print(msg)
try:
    G.selftest()
    print("selftest ok")
except SystemExit as e:
    print("selftest exit", e)
