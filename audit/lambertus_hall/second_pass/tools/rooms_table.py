"""Print the builder's interior_rooms.json as a compact table (plain Python).

python audit/lambertus_hall/second_pass/tools/rooms_table.py audit/lambertus_hall/second_pass/r01/interior_rooms.json
"""
import json
import sys

d = json.load(open(sys.argv[1], encoding="utf-8"))
rooms = d["rooms"]
print(len(rooms), "rooms")
cur = None
for r in sorted(rooms, key=lambda r: (r["level"], round(r["x0"]), r["y0"])):
    if r["level"] != cur:
        cur = r["level"]
        print("== L%d" % cur)
    print("  %-26s x %6.2f..%6.2f  y %6.2f..%6.2f  (%.1f x %.1f)" % (
        r["kind"][:26], r["x0"], r["x1"], r["y0"], r["y1"], r["x1"] - r["x0"], r["y1"] - r["y0"]))
