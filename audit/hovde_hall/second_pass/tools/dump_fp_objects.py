"""Compact dump of first-pass Hovde objects (from the baseline objects.json) in the building (u, v) frame.

Classifies every object as delete / keep / relocate / UNCLASSIFIED using the same prefix lists as
modular/buildings/second_pass/build_hovde_hall_sp_place.py, and prints uv centre and uv half extents
(solved from the world AABB, assuming the object is aligned with the building frame).
"""
import json
import sys

P = sys.argv[1] if len(sys.argv) > 1 else (r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b"
                                          r"\cache\hovde_hall\baseline\objects.json")
d = json.load(open(P, encoding="utf-8"))
if isinstance(d, dict):
    for k, v in d.items():
        if isinstance(v, list) and v and isinstance(v[0], dict) and "name" in v[0]:
            d = v
            break
U = (-0.6334, 0.7738)
V = (0.7738, 0.6334)

DEL = ["HOVD_Wall_", "HOVD_Base_North", "HOVD_Base_South", "HOVD_Base_East", "HOVD_Base_West", "HOVD_Beltcourse_",
       "HOVD_Win_", "HOVD_Sill_", "HOVD_Window_Sash_Detail", "HOVD_Roof_Slab", "HOVD_Inferred_Hipped_Roof", "HOVD_R10_",
       "HOVD_R11_", "HOVD_R13_", "HOVD_Portico_", "HOVD_Col_", "HOVD_Classical_Column", "HOVD_Column_",
       "HOVD_Sign_Plaque", "HOVD_Gold_Letters", "HOVD_Door_", "HOVD_Grand_Step", "HOVD_Balustrade_", "HOVD_Urn",
       "HOVD_Plaza_Paving", "HOVD_Planter", "HOVD_Bench", "HOVD_Bike_Rack", "HOVD_Lantern_", "HOVD_Plaque_",
       "HOVD_South_End_Former_Entrance_Infill", "HOVD_Rotunda_Floor_Base", "HOVD_Rotunda_Ceiling",
       "HOVD_Rotunda_Border_", "HOVD_Rotunda_North_Wall", "HOVD_Rotunda_South_Wall", "HOVD_Rotunda_NDoor",
       "HOVD_Rotunda_NTransom", "HOVD_Rotunda_Mezzanine", "HOVD_Mezzanine_Railing", "HOVD_Stair_", "HOVD_Baluster_",
       "HOVD_Handrail_", "HOVD_Pres_Floor", "HOVD_Pres_Ceiling", "HOVD_Pres_Wainscot_", "HOVD_Pres_Room_",
       "HOVD_Board_Floor", "HOVD_Board_Ceiling", "HOVD_Board_Wainscot_", "HOVD_Board_Room_"]
KEEP = ["AssetRoot_hovde_hall", "HOVD_Root"]
REL = {"board": ["HOVD_Board_Table_", "HOVD_Chair_", "HOVD_Back_Head_", "HOVD_Base_Head_", "HOVD_Mic_",
                 "HOVD_Portfolio_", "HOVD_Board_Light", "HOVD_Lectern_", "HOVD_Board_Interpretive_",
                 "HOVD_Board_Minutes_Volume", "HOVD_Board_Acoustic_Panel", "HOVD_Board_Gold_Seal_", "HOVD_Screen_"],
       "pres": ["HOVD_Pres_", "HOVD_Flag_", "HOVD_Chesterfield_", "HOVD_Coffee_Table"],
       "lobby": ["HOVD_Chandelier_", "HOVD_Rotunda_Light", "HOVD_Portrait", "HOVD_Rotunda_Seal_"]}
FAM_SUMMARY = ["HOVD_Chair_Arm_", "HOVD_Mic_", "HOVD_Portfolio_", "HOVD_Board_Minutes_Volume", "HOVD_Pres_Book_Spine",
               "HOVD_Chandelier_Bulb"]


def cls(n):
    if n in KEEP:
        return "keep"
    if any(n.startswith(p) for p in DEL):
        return "delete"
    for g, ps in REL.items():
        if any(n.startswith(p) for p in ps):
            return g
    return "UNCLASSIFIED"


def uvc(x, y):
    return (U[0] * x + U[1] * y, V[0] * x + V[1] * y)


def halves(mn, mx):
    hx, hy = (mx[0] - mn[0]) / 2, (mx[1] - mn[1]) / 2
    amb = (hy - hx) / (0.7738 - 0.6334)
    apb = (hx + hy) / (0.6334 + 0.7738)
    return (amb + apb) / 2, (apb - amb) / 2


counts = {}
fam = {}
rows = []
for r in d:
    n = r["name"]
    c = cls(n)
    counts[c] = counts.get(c, 0) + 1
    if c == "UNCLASSIFIED":
        print("UNCLASSIFIED", n, r.get("type"), r.get("parent"))
    if c not in ("board", "pres", "lobby"):
        continue
    mn, mx = r.get("min"), r.get("max")
    if mn and mx:
        cx, cy = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2
        a, b = halves(mn, mx)
        z0, z1 = mn[2], mx[2]
    else:
        cx, cy = r["loc"][0], r["loc"][1]
        a = b = 0.0
        z0 = z1 = r["loc"][2]
    u, v = uvc(cx, cy)
    fp = next((p for p in FAM_SUMMARY if n.startswith(p)), None)
    if fp:
        f = fam.setdefault(fp, [0, 1e9, -1e9, 1e9, -1e9, 1e9, -1e9, set()])
        f[0] += 1
        f[1], f[2] = min(f[1], u), max(f[2], u)
        f[3], f[4] = min(f[3], v), max(f[4], v)
        f[5], f[6] = min(f[5], z0), max(f[6], z1)
        f[7].add(r.get("parent"))
        continue
    par = r.get("parent")
    rows.append("%-44s %-6s u%7.2f v%6.2f a%5.2f b%5.2f z%5.2f-%5.2f %s" % (
        n[:44], c, u, v, a, b, z0, z1, "" if par == "HOVD_Root" else "par=" + str(par)))
print("counts", counts)
for r in rows:
    print(r)
for k, f in fam.items():
    print("FAM %-28s n=%d u %.2f..%.2f v %.2f..%.2f z %.2f..%.2f parents=%s" % (k, f[0], f[1], f[2], f[3], f[4], f[5],
                                                                             f[6], sorted(map(str, f[7]))))
