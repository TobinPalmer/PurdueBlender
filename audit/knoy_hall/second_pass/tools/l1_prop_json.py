"""Dump the r02 L1 room walls (G.l1_rooms) for liu_l1_zoom.py: proposed walls as [ax, ay, bx, by]
(prop_l1.json) and a copy of the parts JSON without the first-pass trace pieces that
G.l1_trace_drop drops (parts_kept.json).  Read-only on the repo.
usage: python l1_prop_json.py <parts.json> <out_dir>
"""
import json
import os
import sys

WC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(WC, "modular", "buildings"))
import build_knoy_hall_geometry as G  # noqa: E402

parts = json.load(open(sys.argv[1]))
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
walls, doors = G.l1_rooms()
prop = [[a[0], a[1], b[0], b[1]] for a, b, t in walls]
dropped = sorted(n for n in parts["objects"] if G.l1_trace_drop(n))
kept = {n: v for n, v in parts["objects"].items() if n not in dropped}
with open(os.path.join(out, "prop_l1.json"), "w") as f:
    json.dump(prop, f)
with open(os.path.join(out, "parts_kept.json"), "w") as f:
    json.dump({"objects": kept}, f)
trace_kept = sorted(n for n in kept if n.startswith(G._TR))
print("%d walls, %d doors" % (len(walls), len(doors)))
print("trace dropped (%d): %s" % (len(dropped), ", ".join(n[len(G._TR):] for n in dropped)))
print("trace kept (%d): %s" % (len(trace_kept), ", ".join(n[len(G._TR):] for n in trace_kept)))
