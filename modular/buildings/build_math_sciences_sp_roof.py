# Math Sciences second pass (r02, heights per RESEARCH ANSWER 7 / LIDAR2018) - roofs, 35.55 m screen wall, penthouse. Exec'd by the main builder after the tower
# file (uses its constants). Evidence: LIDAR2018 heightmap + AERIAL_Z20 + GIO_ORTHO_2023 (decks, cross bands, plant);
# FLICKR_4062109632 + PURDUE_EVENTS_EAST + BRNG_DJI_0527 (ribbed silver screen wall on the side-zone roofs with
# pilaster panels over the window strips, trim line, metal cap and tie-backs; brick penthouse with pilasters, metal
# coping and braced steel end frames). Antennas are not modelled (no positions in the evidence).
import math

PX0, PX1, PY0, PY1 = 3.8, 8.1, -25.5, 8.0
SCR_TOP, CAP_TOP = 35.47, 35.55


def build_roof():
    rf, sc, ph = MB("Roof"), MB("Screen35"), MB("Penthouse")
    i_ = 0.25
    # --- decks + light cross bands on the central roof ---
    rf.hrect(M["membrane"], CB_W + i_, CB_E - i_, CB_S + i_, CB_N - i_, CB_DECK)
    rf.hrect(M["membrane"], SZ_W + 0.25, CB_W, SZ_S + 0.25, SZ_N - 0.25, SZ_DECK)
    rf.hrect(M["membrane"], CB_E, SZ_E - 0.25, SZ_S + 0.25, SZ_N - 0.25, SZ_DECK)
    for yc in (5.4, -6.9, -18.8):
        rf.box(M["curb"], CB_W + i_, PX0, yc - 0.45, yc + 0.45, CB_DECK, CB_DECK + 0.15, skip=("-z", "-x", "+x"))
        rf.box(M["curb"], PX1, CB_E - i_, yc - 0.45, yc + 0.45, CB_DECK, CB_DECK + 0.15, skip=("-z", "-x", "+x"))
    # --- screen wall on both side-zone roofs (open U returning to the central block walls) ---
    SCR, CAP, SIL, ST = M["screen_silver"], M["coping_metal"], M["silver"], M["steel"]
    for pl in ([(CB_W, 13.00), (-5.10, 13.00), (-5.10, -26.75), (CB_W, -26.75)],
               [(CB_E, -26.75), (16.90, -26.75), (16.90, 13.00), (CB_E, 13.00)]):
        band(sc, SCR, pl, SZ_DECK, SCR_TOP, 0.0, inn=0.10, closed=False, top=False, bottom=False)
        band(sc, CAP, pl, SCR_TOP, CAP_TOP, 0.04, inn=0.14, closed=False, inner_z0=SCR_TOP)
        band(sc, SIL, pl, 35.05, 35.15, 0.06, closed=False)  # RA7: trim batten ~0.45 m below the top
    for yc in GROUPS_Y:  # paired raised panels over each strip pair, up to just below the cap (RA7, FLICKR crop)
        for s in (-1, 1):
            y = yc + s * STRIP_OFF
            sc.box(SCR, -5.25, -5.09, y - 0.45, y + 0.45, SZ_DECK, 35.40, skip=("+x", "-z"))
            sc.box(SCR, 16.89, 17.05, y - 0.45, y + 0.45, SZ_DECK, 35.40, skip=("-x", "-z"))
    for yb in MODB:  # tie-back rungs from the screen to the central block walls
        sc.box(ST, -5.00, CB_W, yb - 0.06, yb + 0.06, 34.90, 35.02, skip=("-x", "+x"))
        sc.box(ST, CB_E, 16.80, yb - 0.06, yb + 0.06, 34.90, 35.02, skip=("-x", "+x"))
    for yh in (5.2, -10.5):  # west exhaust hoods rising above the screen
        sc.box(M["metal"], -4.95, -4.35, yh - 0.35, yh + 0.35, SZ_DECK, 35.85, skip=("-z", "+z"))
        sc.box(M["bronze"], -5.00, -4.30, yh - 0.40, yh + 0.40, 35.85, 35.95)
    # --- penthouse: brick side walls with pilasters, metal coping ring, open braced steel end frames ---
    B = M["brick"]
    ph.box(B, PX0, PX0 + 0.30, PY0, PY1, CB_DECK, 40.10, skip=("-z", "+z"))
    ph.box(B, PX1 - 0.30, PX1, PY0, PY1, CB_DECK, 40.10, skip=("-z", "+z"))
    band(ph, CAP, [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)], 40.10, 40.50, 0.12, inn=0.40, inner_z0=40.10)
    n = 6  # RA7 item 5: the photographed W wall has 6 recessed bays between pilasters (FLICKR_4062109632)
    for k in range(n + 1):
        yc = PY0 + 0.245 + k * (PY1 - PY0 - 0.49) / n
        ph.box(B, PX0 - 0.10, PX0 + 0.01, yc - 0.225, yc + 0.225, CB_DECK, 40.095, skip=("+x", "-z"))
        ph.box(B, PX1 - 0.01, PX1 + 0.10, yc - 0.225, yc + 0.225, CB_DECK, 40.095, skip=("-x", "-z"))
    xs = [PX0 + 0.30, 5.25, 6.65, PX1 - 0.30]
    for ye in (PY0 + 0.10, PY1 - 0.10):
        for xp in (5.25, 6.65):
            ph.box(ST, xp - 0.10, xp + 0.10, ye - 0.10, ye + 0.10, CB_DECK, 40.10, skip=("-z", "+z"))
        for a, b in zip(xs[:-1], xs[1:]):
            ph.box(ST, a, b, ye - 0.08, ye + 0.08, 38.22, 38.38, skip=("-x", "+x"))
            for z0, z1 in ((CB_DECK, 38.22), (38.38, 40.10)):  # X braces, diagonals 8 mm apart (no shared planes)
                beam(ph, ST, (a, ye - 0.004, z0), (b, ye - 0.004, z1), 0.08)
                beam(ph, ST, (b, ye + 0.004, z0), (a, ye + 0.004, z1), 0.08)
    # --- plant inside the penthouse (AERIAL_Z20): two rows of units, round fan, dark box (sizes estimated) ---
    cols = [(PX0 + 0.45, PX0 + 1.85), (PX1 - 1.85, PX1 - 0.45)]
    for (ya, yb) in [(-2.8, 4.3), (-13.6, -6.8)]:
        y, k = ya, 0
        while y + 1.3 <= yb + 1e-6:
            for j, (a, b) in enumerate(cols):
                top = 39.0 + 0.3 * ((k + j) % 3)
                rf.box(M["hvac"], a, b, y, y + 1.3, CB_DECK, top, skip=("-z",))
                rf.box(M["hvac_dark"], a + 0.25, b - 0.25, y + 0.25, y + 1.05, top, top + 0.05, skip=("-z",))
            y += 1.75
            k += 1
    ring = lambda r: [(5.95 + r * math.cos(2 * math.pi * q / 16), -17.0 + r * math.sin(2 * math.pi * q / 16)) for q in range(16)]
    rf.prism(M["hvac"], ring(1.0), CB_DECK, 38.2, bottom=False)
    rf.prism(M["hvac_dark"], ring(0.8), 38.2, 38.25, bottom=False)
    rf.box(M["hvac_dark"], PX0 + 0.5, PX1 - 0.5, -23.3, -20.7, CB_DECK, 38.6, skip=("-z",))
    # r02: no plant north of the penthouse. RA7 item 4 (LIDAR2018 0.5 m grid): every return at y 8.5-13.5 is the
    # 37.0-37.1 membrane; the dark patch in GIO_ORTHO_2023 is the penthouse wall's shadow (review_r01 item 11 dropped)
    objs = []
    for mb in (rf, sc, ph):
        objs += mb.build(COLL, ROOT)
    return objs
