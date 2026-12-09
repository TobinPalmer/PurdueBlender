"""Make the GIS-aligned west-wall VARIANT of the frozen r11 exterior builder (coordinator / user request 2026-12-09).

usage (from the repo root):
    python audit/neil_armstrong_hall/second_pass/variants/r11_gis_west_wall/make_variant.py

Reads modular/buildings/build_neil_armstrong_hall_second_pass_r11.py, applies the parameter overrides below and writes
build_neil_armstrong_hall_second_pass_r11_gis.py plus variant.patch (unified diff) next to this file. Nothing else in
the builder changes; the interior module is the same frozen build_neil_armstrong_hall_interior_r11.py.
"""
import difflib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", ".."))
SRC = os.path.join(ROOT, "modular", "buildings", "build_neil_armstrong_hall_second_pass_r11.py")
DST = os.path.join(HERE, "build_neil_armstrong_hall_second_pass_r11_gis.py")

# west wall / NW entrance overrides. Local asset frame = campus XY minus the placement marker (-109.0, 400.1893);
# Purdue GIS FID 399 ARMS converted with the project approximation (cache _placement_audit / sources).
VARIANT_BLOCK = '''W_W = W_W0 - U_DIAG * 10.9
SW_SAG = 4.0                           # how far the top floor's west curve bows out past its chord (user: half of 8 m)
# ---------------- r11_gis VARIANT (not the user's design; audit/neil_armstrong_hall/second_pass/variants/r11_gis_west_wall)
# West wall on the Purdue GIS FID 399 outline instead of the user's widened 45-deg wall + 4 m curved top floor:
#  - W corner = GIS W corner (-80.97, -8.04); the NW face keeps its U_DIAG direction through it (GIS NW face points
#    lie within 0.5 m of that line)
#  - S corner where the GIS west wall meets the existing SE face line through W_E (= GIS S corner within 0.3 m)
#  - straight west wall, no bow (GIS is straight): W_W = W_W0, SW_SAG = 0
#  - N corner where the existing NE side (W_E -> BAR[0]) meets the moved NW face, so the bar's SW corner is unchanged
#  - entrance corner (and with it the glazed doors bay, the NW red roof point, the bar's NW corner and the statue)
#    28 m along the NW face from the W corner (GIS inner corner is ~33-35 m; 28 m is the most the unchanged NE side
#    allows without opening a gap between the wing and the bar)
_EC_ORIG = ENTRY_CORNER
W_W0 = Vector((-80.97, -8.04))
W_S = Vector((-57.14, -37.06))
_bar0 = Vector((-45.85, BAR_S_Y))
_d = (_bar0 - W_E).normalized()
_den = _d.x * U_DIAG.y - _d.y * U_DIAG.x
_k = ((W_W0.x - W_E.x) * U_DIAG.y - (W_W0.y - W_E.y) * U_DIAG.x) / _den
W_N = W_E + _d * _k
ENTRY_CORNER = W_W0 + U_DIAG * 28.0
EC_SHIFT = ENTRY_CORNER - _EC_ORIG
# the north glass section keeps its east end (the atrium behind it is fixed in x), so it shortens by the bar's NW
# corner shift (BAR_NW.x = EC.x - 0.62 / 0.78 * (BAR_NW_Y - EC.y))
NORTH_GLASS = 22.0 - (EC_SHIFT.x + 0.62 / 0.78 * EC_SHIFT.y)
W_W = W_W0
SW_SAG = 0.0
# ---------------- end r11_gis VARIANT
'''

REPL = [
    ("W_W = W_W0 - U_DIAG * 10.9\r\nSW_SAG = 4.0                           # how far the top floor's west curve bows out past its chord (user: half of 8 m)\r\n",
     VARIANT_BLOCK.replace("\n", "\r\n")),
    ("SW_CURVE = _sw_curve()                 # glass top floor's west side: W corner -> S corner\r\n",
     "SW_CURVE = _sw_curve()                 # glass top floor's west side: W corner -> S corner\r\n"
     "SW_CURVE = [W_W, W_S]                  # r11_gis: straight west side (collinear samples break inset())\r\n"),
    ("STATUE_OFFSET = Vector((-75.95 - 5.2, -2.3 + 6.1, 0.0))\r\n",
     "STATUE_OFFSET = Vector((-75.95 - 5.2, -2.3 + 6.1, 0.0))\r\n"
     "STATUE_OFFSET = STATUE_OFFSET + Vector((EC_SHIFT.x, EC_SHIFT.y, 0.0))   # r11_gis: follows the entrance corner\r\n"),
    ("    here = os.path.dirname(os.path.abspath(f))\r\n",
     "    here = os.path.dirname(os.path.abspath(f))\r\n"
     "    here = os.path.normpath(os.path.join(here, '..', '..', '..', '..', '..', 'modular', 'buildings'))   # r11_gis\r\n"),
]


def main():
    src = open(SRC, encoding="utf-8", newline="").read()
    out = src
    for a, b in REPL:
        n = out.count(a)
        if n != 1:
            raise SystemExit("pattern found %d times: %r" % (n, a[:60]))
        out = out.replace(a, b)
    rel = [l for l in out.split("\r\n") if l.startswith("RELEASE = ")]
    if rel:
        out = out.replace(rel[0], rel[0].replace('RELEASE = "r11 a', 'RELEASE = "r11_gis a'), 1)
    open(DST, "w", encoding="utf-8", newline="").write(out)
    diff = difflib.unified_diff(src.replace("\r\n", "\n").splitlines(True), out.replace("\r\n", "\n").splitlines(True),
                                "modular/buildings/build_neil_armstrong_hall_second_pass_r11.py",
                                "variants/r11_gis_west_wall/build_neil_armstrong_hall_second_pass_r11_gis.py")
    open(os.path.join(HERE, "variant.patch"), "w", encoding="utf-8").write("".join(diff))
    print("wrote", DST)


if __name__ == "__main__":
    main()
