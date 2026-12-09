"""Complete walkable 1F Commons interior for Rank 193: Benjamin Harrison Hall (Lobby, Harrison Grille, Cavalier Club, Study, Laundry, Kitchenette, ADA Restroom)."""
import math
from harr_core import (
    add_wall_with_openings,
    add_cased_door,
    add_framed_art,
    add_sculpted_toilet,
    add_gooseneck_faucet,
    add_curved_chair,
    add_open_laptop,
    add_porthole_washer,
    add_beveled_box,
)


def _add_plush_sofa(mb, cx, cy, z0, facing="+x", mat="HARR_SofaTan", seats=3):
    """Comfortable legged upholstered lounge sofa with softly beveled rounded armrests, cushions & plump throw pillows."""
    ang = {"+y": 0.0, "-y": math.pi, "+x": -math.pi * 0.5, "-x": math.pi * 0.5}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    w = 0.72 * seats + 0.34
    d = 0.88
    def box_rot(lx0, lx1, ly0, ly1, lz0, lz1, m, bev=0.0):
        pts = [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in ((lx0, ly0), (lx1, ly0), (lx1, ly1), (lx0, ly1))]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        if bev > 0.0:
            add_beveled_box(mb, min(xs), max(xs), min(ys), max(ys), z0 + lz0, z0 + lz1, bev, m)
        else:
            mb.add_box(min(xs), max(xs), min(ys), max(ys), z0 + lz0, z0 + lz1, m)
    # 4 oak legs + softly beveled deck
    for lx in (-w * 0.44, w * 0.44):
        for ly in (-d * 0.38, d * 0.38):
            box_rot(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, 0.0, 0.14, "HARR_DarkWalnut")
    box_rot(-w * 0.5, w * 0.5, -d * 0.5, d * 0.5, 0.14, 0.32, mat, bev=0.03)
    # Softly beveled rounded armrests & contoured backrest
    box_rot(-w * 0.5, -w * 0.5 + 0.18, -d * 0.5, d * 0.5, 0.32, 0.65, mat, bev=0.055)
    box_rot(w * 0.5 - 0.18, w * 0.5, -d * 0.5, d * 0.5, 0.32, 0.65, mat, bev=0.055)
    box_rot(-w * 0.5 + 0.18, w * 0.5 - 0.18, -d * 0.5, -d * 0.5 + 0.21, 0.32, 0.88, mat, bev=0.05)
    # Softly beveled individual seat & plush back cushions
    inner_w = w - 0.36
    cw = inner_w / seats
    for k in range(seats):
        xa = -inner_w * 0.5 + k * cw + 0.015
        xb = xa + cw - 0.03
        box_rot(xa, xb, -d * 0.5 + 0.22, d * 0.5 - 0.01, 0.32, 0.47, mat, bev=0.045)
        box_rot(xa, xb, -d * 0.5 + 0.22, -d * 0.5 + 0.36, 0.47, 0.85, mat, bev=0.048)
    # Two plump beveled contrasting throw pillows
    box_rot(-inner_w * 0.46, -inner_w * 0.46 + 0.32, -d * 0.5 + 0.36, -d * 0.5 + 0.50, 0.47, 0.74, "HARR_BeddingGold", bev=0.055)
    box_rot(inner_w * 0.46 - 0.32, inner_w * 0.46, -d * 0.5 + 0.36, -d * 0.5 + 0.50, 0.47, 0.74, "HARR_WhiteGloss", bev=0.055)


def _add_troffer(mb, cx, cy, z_ceil, sx=1.18, sy=0.58):
    """Flush-recessed ceiling LED troffer panel (slim frame + emissive diffuser strictly below ceiling -> 0 SAT!)."""
    mb.add_box(cx - sx * 0.5, cx + sx * 0.5, cy - sy * 0.5, cy + sy * 0.5, z_ceil - 0.035, z_ceil - 0.004, "HARR_AlumFrame")
    mb.add_box(cx - sx * 0.46, cx + sx * 0.46, cy - sy * 0.44, cy + sy * 0.44, z_ceil - 0.042, z_ceil - 0.035, "HARR_LampGlow")


def _build_f1_shell(mb):
    """Airtight 1F floor slabs, drywall perimeter liners (matching exterior windows), ceilings & interior partitions."""
    z0, zc = 0.105, 5.60
    # 1. Continuous airtight foundation subfloor spanning Center Pavilion + SW Service Wing (Z = 0.015..0.095 -> 0 SAT, 0 grass!)
    mb.add_box(-24.16, 28.11, -19.16, 19.16, 0.015, 0.095, "HARR_Concrete")
    mb.add_box(-31.86, -24.16, -19.16, -3.84, 0.015, 0.105, "HARR_Concrete")  # SW receiving/service floor slab!
    # NE & SE glazed entrance bridge floors + West bridge floors (strictly inside bridge walls & clear of Z=0.00!)
    for sgn in (1, -1):
        ya, yb = (19.50, 30.50) if sgn > 0 else (-30.50, -19.50)
        mb.add_box(14.16, 24.06, ya, yb, 0.015, 0.65, "HARR_Terrazzo")  # matches entrance step landing Z=0.65
        mb.add_box(-8.14, -2.86, ya, yb, 0.015, 0.105, "HARR_Terrazzo")
        # Clean oak/drywall portal casing wrapping the 34cm exterior wall reveal at Y=±19.10..±19.52 (0 raw brick indoors!)
        yp0, yp1 = (19.08, 19.52) if sgn > 0 else (-19.52, -19.08)
        mb.add_box(15.20, 15.28, yp0, yp1, z0, 3.40, "HARR_OakWood")
        mb.add_box(22.72, 22.80, yp0, yp1, z0, 3.40, "HARR_OakWood")
        mb.add_box(15.28, 22.72, yp0, yp1, 3.32, 3.40, "HARR_OakWood")
        # Aluminum-framed glazed entry doors into North/South Tower ground foyer (Y=±30.52, X=16.5..21.8 -> no dark void!)
        yt_d = 30.54 if sgn > 0 else -30.54
        mb.add_box(16.50, 16.58, yt_d - 0.04, yt_d + 0.04, 0.65, 3.00, "HARR_AlumFrame")
        mb.add_box(21.72, 21.80, yt_d - 0.04, yt_d + 0.04, 0.65, 3.00, "HARR_AlumFrame")
        mb.add_box(19.12, 19.18, yt_d - 0.04, yt_d + 0.04, 0.65, 2.92, "HARR_AlumFrame")
        mb.add_box(16.58, 21.72, yt_d - 0.04, yt_d + 0.04, 2.92, 3.00, "HARR_AlumFrame")
        mb.add_box(18.00, 19.02, yt_d - 0.05, yt_d + 0.05, 1.55, 1.61, "HARR_Chrome")
        mb.add_box(19.28, 20.30, yt_d - 0.05, yt_d + 0.05, 1.55, 1.61, "HARR_Chrome")
        # Wide interior transition steps inside connector bridge down to 1F Lobby level (0 SAT!)
        for si in range(4):
            ys = (19.16 + si * 0.085) if sgn > 0 else (-19.16 - (si + 1) * 0.085)
            sh = 0.105 + (si + 1) * 0.135
            mb.add_box(15.30, 22.70, ys, ys + 0.085, 0.015, sh, "HARR_Terrazzo")

    # 2. Room finish floor slabs cleanly tiled without overlap (Z = 0.095..0.105)
    mb.add_box(7.50, 28.10, 2.50, 19.15, 0.095, 0.105, "HARR_Terrazzo")       # Main Lobby
    mb.add_box(7.50, 28.10, -19.15, 2.50, 0.095, 0.105, "HARR_OakFloor")      # Harrison Grille Dining
    mb.add_box(-12.50, 7.50, -19.15, -1.50, 0.095, 0.105, "HARR_OakFloor")    # Cavalier Club Rec Lounge
    mb.add_box(-12.50, 7.50, -1.50, 19.15, 0.095, 0.105, "HARR_CarpetCorridor") # Quiet Study Commons
    mb.add_box(-24.15, -12.50, -19.15, 19.15, 0.095, 0.105, "HARR_TileFloor") # Laundry, Kitchenette & 1F ADA Restroom

    # 3. Watertight 1F Acoustic Grid Ceiling across Center Pavilion (Z = 5.60..5.72) + Connector Ceilings!
    mb.add_box(-24.15, 28.10, -19.15, 19.15, zc, zc + 0.12, "HARR_CeilingACT")
    for sgn in (1, -1):
        ya, yb = (19.15, 30.50) if sgn > 0 else (-30.50, -19.15)
        mb.add_box(14.16, 24.06, ya, yb, 4.25, 4.35, "HARR_CeilingACT")
        mb.add_box(-8.14, -2.86, ya, yb, 4.80, 4.90, "HARR_CeilingACT")

    # 4. Watertight Drywall Perimeter Liners (strictly inside exterior brick -> ZERO raw brick indoors, ZERO blocked glass!)
    # East liner (X = 28.05..28.10, punched for all 8 breeze-block bays!)
    e_ops = [(-18.40 + bi * 4.65 + 0.25, -18.40 + bi * 4.65 + 4.30, 0.72, 5.42) for bi in range(8)]
    add_wall_with_openings(mb, "x", 28.05, 0.05, -19.15, 19.15, z0, zc, e_ops, "HARR_Drywall")
    # West liner (X = -24.15..-24.10, punched strictly for Laundry clerestory Y=0.5..7.70 -> 0 window leak in Restroom!)
    add_wall_with_openings(mb, "x", -24.15, 0.05, -19.15, 19.15, z0, zc, [(0.5, 7.70, 2.20, 4.20)], "HARR_Drywall")
    # North & South liners (Y = ±19.15..±19.10, punched for bridges, courtyard windows & NW restroom frosted window)
    for sgn in (1, -1):
        py = 19.10 if sgn > 0 else -19.15
        ops = [(-7.2, -3.8, 0.0, 2.80), (15.2, 22.8, 0.0, 3.40), (-0.5, 11.5, 0.90, 4.40)]
        if sgn > 0:
            ops.append((-21.0, -16.5, 1.55, 3.15))
        add_wall_with_openings(mb, "y", py, 0.05, -24.10, 28.05, z0, zc, ops, "HARR_Drywall")

    # 5. Seamless Interior Partition Walls & Oak-Cased Doorways (dividing all 6 showcase 1F commons zones!)
    t_p = 0.18
    # Main N-S Spine Wall at X = 7.40 (separating Lobby/Grille East from Study/Rec Center) w/ wide cased portals!
    add_wall_with_openings(mb, "x", 7.40, t_p, -19.10, 19.10, z0, zc, [
        (-13.2, -9.8, z0, 3.00),   # Grille <-> Cavalier Club Rec Lounge portal
        ( 6.0,  10.2, z0, 3.20),   # Main Lobby <-> Quiet Study Commons grand portal
    ], "HARR_Drywall")
    add_cased_door(mb, "x", 7.40, t_p, -13.2, -9.8, z0, 3.00, closed=False)
    add_cased_door(mb, "x", 7.40, t_p, 6.0, 10.2, z0, 3.20, closed=False)

    # Partial low divider + grand arch between Main Lobby & Harrison Grille (Y = 2.40, X = 7.58..28.05)
    add_wall_with_openings(mb, "y", 2.40, t_p, 7.58, 28.05, z0, zc, [
        (16.0, 24.8, z0, 3.60),    # Grand open entrance to Harrison Grille!
    ], "HARR_Drywall")
    add_cased_door(mb, "y", 2.40, t_p, 16.0, 24.8, z0, 3.60, closed=False)

    # Divider between Cavalier Club Rec Lounge & Quiet Study Commons (strictly clear of West Spine Wall X=-12.42!)
    add_wall_with_openings(mb, "y", -1.50, t_p, -12.42, 7.40, z0, zc, [
        (-4.5, -1.5, z0, 2.85),
    ], "HARR_Drywall")
    add_cased_door(mb, "y", -1.50, t_p, -4.5, -1.5, z0, 2.85, closed=False)

    # West Spine Wall at X = -12.60 (separating Study/Rec from Laundry, Kitchenette & 1F ADA Restroom)
    add_wall_with_openings(mb, "x", -12.60, t_p, -19.10, 19.10, z0, zc, [
        (-12.5, -9.5, z0, 2.70),   # Rec -> Kitchenette
        ( 1.2,   4.0, z0, 2.70),   # Study -> Central Laundry
        (10.5,  11.9, z0, 2.45),   # Study -> 1F ADA Restroom (closed privacy door!)
    ], "HARR_Drywall")
    add_cased_door(mb, "x", -12.60, t_p, -12.5, -9.5, z0, 2.70, closed=False)
    add_cased_door(mb, "x", -12.60, t_p, 1.2, 4.0, z0, 2.70, closed=False)
    add_cased_door(mb, "x", -12.60, t_p, 10.5, 11.9, z0, 2.45, closed=True)  # Privacy door hiding stalls!

    # West cross-partitions: Laundry/Kitchenette split (Y = -4.0) & Laundry/Restroom split (Y = 8.40)
    add_wall_with_openings(mb, "y", -4.00, t_p, -24.10, -12.60, z0, zc, [(-19.5, -17.0, z0, 2.65)], "HARR_Drywall")
    add_cased_door(mb, "y", -4.00, t_p, -19.5, -17.0, z0, 2.65, closed=False)
    mb.add_box(-24.10, -12.60, 8.40, 8.40 + t_p, z0, zc, "HARR_Drywall")  # Solid privacy wall for 1F ADA Restroom!

    # Ceiling LED Troffer Grid across ALL 1F rooms (including visible troffers in Laundry & 1F ADA Restroom!)
    for tx, ty in [
        (13.0, 14.5), (21.5, 14.5), (13.0, 7.5), (21.5, 7.5),           # Main Lobby
        (13.0, -3.5), (21.5, -3.5), (13.0, -13.0), (21.5, -13.0),       # Harrison Grille
        (-6.0, -7.0), (2.0, -7.0), (-6.0, -14.5), (2.0, -14.5),         # Cavalier Club Rec
        (-6.0, 4.5), (2.0, 4.5), (-6.0, 13.5), (2.0, 13.5),             # Quiet Study Commons
        (-18.5, -12.0), (-20.8, 2.2), (-16.2, 2.2),                     # Kitchenette & Central Laundry (2 visible troffers!)
        (-21.2, 13.6), (-17.8, 13.6),                                   # 1F ADA Restroom (2 visible troffers!)
    ]:
        _add_troffer(mb, tx, ty, zc)
    # Continuous 12cm oak/walnut baseboards along 1F Lobby, Grille, Rec & Study partition walls (0 SAT!)
    for x0_b, x1_b, y0_b, y1_b in [
        (7.58, 7.60, 10.22, 19.08), (7.58, 7.60, 2.60, 5.98),           # Lobby West spine
        (7.58, 7.60, -19.08, -13.22), (7.58, 7.60, -9.78, -8.52), (7.58, 7.60, 1.52, 2.38),  # Grille West spine (clear of tile!)
        (7.38, 7.40, -19.08, -13.22), (7.38, 7.40, -9.78, -1.52),       # Rec East spine
        (7.38, 7.40, -1.30, 5.98), (7.38, 7.40, 10.22, 19.08),          # Study East spine
        (-12.40, -4.52, -1.32, -1.30), (-1.48, 7.38, -1.32, -1.30),     # Study South wall
        (-12.40, -4.52, -1.52, -1.50), (-1.48, 7.38, -1.52, -1.50),     # Rec North wall
        (-12.42, -12.40, -1.30, 1.18), (-12.42, -12.40, 4.02, 10.48), (-12.42, -12.40, 11.92, 19.08),  # Study West wall
    ]:
        mb.add_box(x0_b, x1_b, y0_b, y1_b, z0, z0 + 0.12, "HARR_DarkWalnut")


def _furnish_lobby_and_grille(mb):
    """Furnish 1F Grand Main Lobby (Front Desk, Piano, Mailboxes, Lounge) & Harrison Grille Cafe!"""
    z0 = 0.105
    # === 1. MAIN LOBBY & FRONT DESK (X = 7.6..28.0, Y = 2.6..19.1) ===
    # Signature Harrison Hall Front Desk along West-North lobby wall (X = 9.8..11.2, Y = 11.2..17.6)
    mb.add_box(10.00, 11.05, 11.20, 17.60, z0, z0 + 0.10, "HARR_DarkWalnut")     # recessed toe-kick
    mb.add_box(9.90, 11.15, 11.20, 17.60, z0 + 0.10, z0 + 1.04, "HARR_OakWood")  # walnut/oak reception base
    mb.add_box(9.82, 11.25, 11.12, 17.68, z0 + 1.04, z0 + 1.12, "HARR_Quartz")   # polished quartz counter
    # Recessed brass front panels on reception desk
    for yp in (12.2, 13.8, 15.4, 16.8):
        mb.add_box(11.15, 11.18, yp - 0.62, yp + 0.62, z0 + 0.20, z0 + 0.94, "HARR_DarkWalnut")
        mb.add_box(11.18, 11.20, yp - 0.56, yp + 0.56, z0 + 0.88, z0 + 0.91, "HARR_Brass")
    # Staff monitors & ergonomic chairs behind Front Desk
    for ym in (13.0, 15.8):
        add_open_laptop(mb, 10.55, ym, z0 + 1.12, facing="-x")
        add_curved_chair(mb, 9.15, ym, z0, facing="+x", seat_mat="HARR_SofaSlate")
    # Backlit 'BENJAMIN HARRISON HALL • EST. 1966' feature sign + Directory + Brass Mailboxes on X=7.58 wall!
    add_framed_art(mb, "+x", 7.58, 14.40, z0 + 2.55, 3.60, 1.35, "HARR_Tex_FrontDesk", frame_mat="HARR_Brass")
    add_framed_art(mb, "+x", 7.58, 4.45, z0 + 2.00, 1.40, 1.75, "HARR_Tex_Directory", frame_mat="HARR_DarkWalnut")
    # Resident Brass Mailboxes bank along North-West Lobby wall (X = 11.8..15.0, Y = 18.60..19.06)
    mb.add_box(11.80, 14.90, 18.60, 19.06, z0, z0 + 2.05, "HARR_DarkWalnut")
    for mx in range(6):
        for mz in range(6):
            mb.add_box(11.92 + mx * 0.48, 12.34 + mx * 0.48, 18.57, 18.60, z0 + 0.48 + mz * 0.24, z0 + 0.68 + mz * 0.24, "HARR_Brass")

    # Official Purdue Housing Signature Feature: GLOSSY BLACK BABY GRAND PIANO & BENCH in Main Lobby!
    px, py = 23.60, 14.40
    mb.add_box(px - 0.85, px + 0.85, py - 0.95, py + 0.95, z0 + 0.72, z0 + 1.02, "HARR_PianoGloss")  # rim body
    mb.add_cyl(px - 0.40, py + 0.75, 0.72, z0 + 0.735, z0 + 1.005, "HARR_PianoGloss", segs=16)       # curved tail (0 SAT!)
    # 3 tapered glossy legs
    for lx, ly in ((px - 0.72, py - 0.78), (px + 0.72, py - 0.78), (px - 0.35, py + 1.18)):
        mb.add_cyl(lx, ly, 0.055, z0, z0 + 0.72, "HARR_PianoGloss", segs=10)
    # Piano keyboard deck + white/black keys + propped angled lid + brass prop stick!
    mb.add_box(px - 0.78, px + 0.78, py - 1.24, py - 0.95, z0 + 0.68, z0 + 0.76, "HARR_PianoGloss")
    mb.add_box(px - 0.72, px + 0.72, py - 1.22, py - 1.02, z0 + 0.76, z0 + 0.79, "HARR_WhiteGloss")
    for ki in range(18):
        if ki % 7 not in (2, 6):
            mb.add_box(px - 0.68 + ki * 0.078, px - 0.64 + ki * 0.078, py - 1.12, py - 1.02, z0 + 0.79, z0 + 0.815, "HARR_PianoGloss")
    mb.add_quad((px - 0.85, py - 0.90, z0 + 1.02), (px + 0.85, py - 0.90, z0 + 1.48),
                (px + 0.85, py + 0.95, z0 + 1.48), (px - 0.85, py + 0.95, z0 + 1.02), "HARR_PianoGloss")
    mb.add_cyl(px + 0.78, py, 0.015, z0 + 1.02, z0 + 1.46, "HARR_Brass", segs=6)
    # Padded piano bench
    mb.add_box(px - 0.42, px + 0.42, py - 1.85, py - 1.45, z0 + 0.46, z0 + 0.54, "HARR_PianoGloss")
    for lx in (px - 0.36, px + 0.36):
        for ly in (py - 1.80, py - 1.50):
            mb.add_cyl(lx, ly, 0.025, z0, z0 + 0.46, "HARR_PianoGloss", segs=8)

    # Grand Lobby Mid-Century Seating Lounge Cluster on Woven Rug (rug Z=z0+0.008..0.020, furniture on z0+0.020 -> 0 SAT!)
    mb.add_box(16.8, 24.4, 5.4, 10.4, z0 + 0.008, z0 + 0.020, "HARR_Tex_Rug")
    _add_plush_sofa(mb, 18.2, 7.9, z0 + 0.020, facing="+x", mat="HARR_SofaTan", seats=3)
    _add_plush_sofa(mb, 23.2, 7.9, z0 + 0.020, facing="-x", mat="HARR_SofaSlate", seats=3)
    _add_plush_sofa(mb, 20.7, 5.8, z0 + 0.020, facing="+y", mat="HARR_SofaTan", seats=2)
    # Walnut & quartz coffee table centered on rug
    mb.add_box(19.9, 21.5, 7.2, 8.7, z0 + 0.44, z0 + 0.50, "HARR_DarkWalnut")
    for lx in (20.0, 21.4):
        for ly in (7.3, 8.6):
            mb.add_cyl(lx, ly, 0.03, z0 + 0.020, z0 + 0.44, "HARR_DarkWalnut", segs=8)

    # === 2. HARRISON GRILLE CAFE & LATE-NIGHT DINING (X = 7.6..28.0, Y = -19.1..+2.3) ===
    # 'HARRISON GRILLE' hood sign (X=8.85) + Menu Board cleanly on solid wall strictly between doorway (-9.80) & hood (-7.00)!
    add_framed_art(mb, "+x", 8.85, -3.50, z0 + 2.48, 3.80, 0.86, "HARR_Tex_GrilleSign", frame_mat="HARR_Brass")
    add_framed_art(mb, "+x", 7.63, -8.40, z0 + 2.20, 2.38, 1.24, "HARR_Tex_GrilleMenu", frame_mat="HARR_DarkSteel")
    # Subway-tile kitchen backsplash behind grill line (X = 7.58..7.62, Y = -8.5..+1.5)
    mb.add_box(7.58, 7.62, -8.50, 1.50, z0, z0 + 2.60, "HARR_TileWall")
    # Stainless Commercial Grill, Fryers & Overhead Exhaust Hood (X = 7.65..8.75, Y = -6.8..-0.2)
    mb.add_box(7.65, 8.75, -6.80, -0.20, z0, z0 + 0.90, "HARR_Stainless")
    mb.add_box(7.80, 8.60, -6.40, -3.40, z0 + 0.90, z0 + 0.96, "HARR_DarkSteel")  # flat-top griddle
    mb.add_box(7.75, 8.85, -7.00, 0.00, z0 + 2.05, z0 + 2.95, "HARR_Stainless")   # exhaust canopy hood
    mb.add_box(7.90, 8.65, -4.50, -2.50, z0 + 2.95, 5.60, "HARR_Stainless")       # vertical exhaust riser
    # Front Service Ordering Counter + Articulated Oak Panels & Brass Trim + Stainless Sneeze Guard + POS Registers
    mb.add_box(11.30, 12.20, -8.50, 1.20, z0, z0 + 0.10, "HARR_DarkSteel")
    mb.add_box(11.20, 12.30, -8.50, 1.20, z0 + 0.10, z0 + 0.96, "HARR_OakWood")
    for yp_c in (-7.4, -5.6, -3.8, -2.0, -0.2):
        mb.add_box(12.30, 12.33, yp_c - 0.72, yp_c + 0.72, z0 + 0.18, z0 + 0.88, "HARR_DarkWalnut")
        mb.add_box(12.33, 12.35, yp_c - 0.66, yp_c + 0.66, z0 + 0.82, z0 + 0.85, "HARR_Brass")
    mb.add_box(11.12, 12.38, -8.56, 1.26, z0 + 0.96, z0 + 1.03, "HARR_Quartz")
    # Stainless sneeze guard & grab-and-go glass case on counter
    for yp in (-7.2, -4.8, -2.4, 0.0):
        mb.add_cyl(12.24, yp, 0.015, z0 + 1.03, z0 + 1.48, "HARR_Chrome", segs=6)
    mb.add_box(12.16, 12.28, -7.30, 0.10, z0 + 1.45, z0 + 1.49, "HARR_Chrome")
    mb.add_box(11.45, 12.15, -1.80, -0.20, z0 + 1.03, z0 + 1.48, "HARR_Stainless")  # pastry/cooler unit
    add_open_laptop(mb, 11.75, -7.85, z0 + 1.03, facing="+x")  # POS register 1
    add_open_laptop(mb, 11.75, -5.85, z0 + 1.03, facing="+x")  # POS register 2

    # Harrison Grille Dining Area: 4 Articulated Oak-Trimmed & Beveled Crimson Diner Booths + 6 Oak Bistro Tables!
    for yb in (-16.2, -12.6, -9.0, -5.4):
        for sgn_b in (-1, 1):
            # Recessed dark-walnut toe-kick + oak outer shell/end caps/top rail + beveled crimson seat & tufted backrest!
            y_out = yb + sgn_b * 1.15
            y_in = yb + sgn_b * 0.56
            ya, yb_s = min(y_out, y_in), max(y_out, y_in)
            ya_tk, yb_tk = (y_out, y_in - 0.08) if sgn_b < 0 else (y_in + 0.08, y_out)
            mb.add_box(23.58, 27.22, min(ya_tk, yb_tk), max(ya_tk, yb_tk), z0, z0 + 0.11, "HARR_DarkWalnut")
            # Solid oak booth base carcass + side end caps + outer back panel + top cap rail
            mb.add_box(23.50, 27.30, ya, yb_s, z0 + 0.11, z0 + 0.34, "HARR_OakWood")
            y_bk0, y_bk1 = (y_out, y_out + 0.07) if sgn_b < 0 else (y_out - 0.07, y_out)
            mb.add_box(23.50, 27.30, y_bk0, y_bk1, z0 + 0.34, z0 + 1.06, "HARR_OakWood")
            mb.add_box(23.48, 27.32, y_bk0 - 0.01, y_bk1 + 0.01, z0 + 1.06, z0 + 1.11, "HARR_DarkWalnut")
            # Side end caps strictly clear of outer back panel (0 SAT!)
            y_c0, y_c1 = (y_out + 0.08, y_in) if sgn_b < 0 else (y_in, y_out - 0.08)
            yc_a, yc_b = min(y_c0, y_c1), max(y_c0, y_c1)
            mb.add_box(23.50, 23.58, yc_a, yc_b, z0 + 0.34, z0 + 0.88, "HARR_OakWood")
            mb.add_box(27.22, 27.30, yc_a, yc_b, z0 + 0.34, z0 + 0.88, "HARR_OakWood")
            # Softly beveled crimson seat cushion & back bolster cushion (zero LEGO blocks!)
            add_beveled_box(mb, 23.60, 27.20, yc_a, yc_b, z0 + 0.34, z0 + 0.48, 0.04, "HARR_BoothCrimson")
            y_bc0, y_bc1 = (y_out + 0.08, y_out + 0.24) if sgn_b < 0 else (y_out - 0.24, y_out - 0.08)
            add_beveled_box(mb, 23.60, 27.20, min(y_bc0, y_bc1), max(y_bc0, y_bc1), z0 + 0.48, z0 + 1.05, 0.045, "HARR_BoothCrimson")
        mb.add_box(23.7, 27.1, yb - 0.45, yb + 0.45, z0 + 0.72, z0 + 0.78, "HARR_OakWood")
        mb.add_cyl(24.5, yb, 0.05, z0, z0 + 0.72, "HARR_DarkSteel", segs=8)
        mb.add_cyl(26.3, yb, 0.05, z0, z0 + 0.72, "HARR_DarkSteel", segs=8)
    for tx in (15.8, 19.6):
        for ty in (-15.0, -9.8, -4.6):
            mb.add_box(tx - 0.65, tx + 0.65, ty - 0.65, ty + 0.65, z0 + 0.72, z0 + 0.77, "HARR_OakWood")
            mb.add_cyl(tx, ty, 0.28, z0, z0 + 0.03, "HARR_DarkSteel", segs=10)
            mb.add_cyl(tx, ty, 0.055, z0 + 0.03, z0 + 0.72, "HARR_DarkSteel", segs=8)
            add_curved_chair(mb, tx - 0.85, ty, z0, facing="+x", seat_mat="HARR_BoothCrimson")
            add_curved_chair(mb, tx + 0.85, ty, z0, facing="-x", seat_mat="HARR_BoothCrimson")
            add_curved_chair(mb, tx, ty - 0.85, z0, facing="+y", seat_mat="HARR_BoothCrimson")
            add_curved_chair(mb, tx, ty + 0.85, z0, facing="-y", seat_mat="HARR_BoothCrimson")


def _furnish_rec_study_laundry_restroom(mb):
    """Furnish Cavalier Club Rec Lounge, Quiet Study & Music Room, Central Laundry, Kitchenette & 1F ADA Restroom."""
    z0, zc = 0.105, 5.60
    # === 3. CAVALIER CLUB RECREATION LOUNGE (X = -12.4..+7.3, Y = -19.0..-1.6) ===
    add_framed_art(mb, "-y", -1.52, -7.80, z0 + 2.15, 1.55, 1.95, "HARR_Tex_Cavalier", frame_mat="HARR_Brass")
    add_framed_art(mb, "-y", -1.52, 2.50, z0 + 2.05, 2.80, 1.58, "HARR_Tex_TVSports", frame_mat="HARR_DarkSteel")
    # TV media credenza + lounge sofas watching Mackey Arena broadcast!
    mb.add_box(0.60, 4.40, -2.20, -1.62, z0, z0 + 0.68, "HARR_DarkWalnut")
    mb.add_box(-0.2, 5.2, -9.0, -4.0, z0 + 0.008, z0 + 0.020, "HARR_Tex_Rug")
    _add_plush_sofa(mb, 2.50, -7.80, z0 + 0.020, facing="+y", mat="HARR_SofaSlate", seats=3)
    _add_plush_sofa(mb, 5.60, -5.60, z0, facing="-x", mat="HARR_SofaTan", seats=2)

    # Slate Billiard Table + Corner Brass Pockets + Balls + Dual Emerald Billiard Pendant (X = -7.8, Y = -9.5)
    bx, by = -7.80, -9.50
    for lx in (bx - 1.15, bx + 1.15):
        for ly in (by - 0.62, by + 0.62):
            mb.add_box(lx - 0.09, lx + 0.09, ly - 0.09, ly + 0.09, z0, z0 + 0.72, "HARR_DarkWalnut")
    mb.add_box(bx - 1.38, bx + 1.38, by - 0.78, by + 0.78, z0 + 0.72, z0 + 0.84, "HARR_DarkWalnut")
    mb.add_box(bx - 1.24, bx + 1.24, by - 0.64, by + 0.64, z0 + 0.84, z0 + 0.87, "HARR_PoolFelt")
    # 4 wood rails & 6 brass/dark pockets
    mb.add_box(bx - 1.38, bx + 1.38, by - 0.78, by - 0.64, z0 + 0.84, z0 + 0.90, "HARR_OakWood")
    mb.add_box(bx - 1.38, bx + 1.38, by + 0.64, by + 0.78, z0 + 0.84, z0 + 0.90, "HARR_OakWood")
    mb.add_box(bx - 1.38, bx - 1.24, by - 0.64, by + 0.64, z0 + 0.84, z0 + 0.90, "HARR_OakWood")
    mb.add_box(bx + 1.24, bx + 1.38, by - 0.64, by + 0.64, z0 + 0.84, z0 + 0.90, "HARR_OakWood")
    for px_p in (bx - 1.24, bx, bx + 1.24):
        for py_p in (by - 0.64, by + 0.64):
            mb.add_cyl(px_p, py_p, 0.065, z0 + 0.87, z0 + 0.91, "HARR_Brass", segs=8)
    # Cue ball & colored object balls + dual emerald-shade billiard pendant hanging from ceiling!
    mb.add_lathe(bx - 0.65, by, [(z0 + 0.87, 0.01), (z0 + 0.905, 0.035), (z0 + 0.94, 0.01)], "HARR_WhiteGloss", segs=8)
    for k, bm in enumerate(("HARR_FireRed", "HARR_BeddingGold", "HARR_BlueSpandrel", "HARR_PianoGloss")):
        mb.add_lathe(bx + 0.55 + (k // 2) * 0.08, by - 0.05 + (k % 2) * 0.09, [(z0 + 0.87, 0.01), (z0 + 0.905, 0.035), (z0 + 0.94, 0.01)], bm, segs=8)
    mb.add_cyl(bx - 0.60, by, 0.015, z0 + 2.45, zc, "HARR_Brass", segs=6)
    mb.add_cyl(bx + 0.60, by, 0.015, z0 + 2.45, zc, "HARR_Brass", segs=6)
    mb.add_box(bx - 0.80, bx + 0.80, by - 0.025, by + 0.025, z0 + 2.42, z0 + 2.46, "HARR_Brass")
    for xp in (bx - 0.58, bx + 0.58):
        mb.add_lathe(xp, by, [(z0 + 2.18, 0.24), (z0 + 2.38, 0.14), (z0 + 2.42, 0.05)], "HARR_EmeraldShade", segs=12)

    # Ping-Pong Table w/ Thin Mesh Net & Paddles (X = -7.8, Y = -14.8)
    px, py = -7.80, -14.80
    for lx in (px - 1.0, px + 1.0):
        for ly in (py - 0.55, py + 0.55):
            mb.add_cyl(lx, ly, 0.025, z0, z0 + 0.74, "HARR_DarkSteel", segs=6)
    mb.add_box(px - 1.37, px + 1.37, py - 0.76, py + 0.76, z0 + 0.74, z0 + 0.78, "HARR_PingPongBlue")
    mb.add_box(px - 1.36, px + 1.36, py - 0.012, py + 0.012, z0 + 0.78, z0 + 0.790, "HARR_WhiteGloss")
    # Slim net posts + thin mesh net + white top tape
    mb.add_cyl(px, py - 0.78, 0.012, z0 + 0.78, z0 + 0.94, "HARR_DarkSteel", segs=6)
    mb.add_cyl(px, py + 0.78, 0.012, z0 + 0.78, z0 + 0.94, "HARR_DarkSteel", segs=6)
    mb.add_box(px - 0.005, px + 0.005, py - 0.77, py + 0.77, z0 + 0.79, z0 + 0.92, "HARR_DarkSteel")
    mb.add_box(px - 0.007, px + 0.007, py - 0.77, py + 0.77, z0 + 0.92, z0 + 0.94, "HARR_WhiteGloss")
    # Two Ping-Pong Paddles (red rubber blades + oak handles) & white ball resting on table!
    for sgn_p in (-1, 1):
        px_p, py_p = px + sgn_p * 0.72, py + sgn_p * 0.25
        mb.add_cyl(px_p, py_p, 0.085, z0 + 0.785, z0 + 0.802, "HARR_FireRed", segs=12)
        mb.add_box(px_p + sgn_p * 0.08, px_p + sgn_p * 0.19, py_p - 0.018, py_p + 0.018, z0 + 0.785, z0 + 0.802, "HARR_OakWood")
    mb.add_lathe(px - 0.35, py - 0.18, [(z0 + 0.785, 0.008), (z0 + 0.808, 0.022), (z0 + 0.830, 0.008)], "HARR_WhiteGloss", segs=8)

    # === 4. QUIET STUDY COMMONS & MUSIC PRACTICE ALCOVE (X = -12.4..+7.3, Y = -1.3..+19.0) ===
    # Whiteboard cleanly on solid South Study wall East of Rec doorway (X=+2.80, strictly clear of -4.5..-1.5 portal!)
    add_framed_art(mb, "+y", -1.30, 2.80, z0 + 2.00, 3.20, 1.55, "HARR_Tex_Whiteboard", frame_mat="HARR_AlumFrame")
    add_framed_art(mb, "-x", 7.38, 14.50, z0 + 1.95, 2.20, 1.35, "HARR_Tex_CorkBoard", frame_mat="HARR_OakWood")
    # Open-Front Stocked Oak Study Bookshelves facing +Y into Study Commons (solid back at -1.28, colorful books facing camera!)
    book_mats = ("HARR_BeddingNavy", "HARR_FireRed", "HARR_BeddingGold", "HARR_ChairBlue", "HARR_BoothCrimson", "HARR_BlueSpandrel")
    for bi_s, (bx0, bx1) in enumerate(((-10.4, -8.4), (-8.1, -6.1))):
        mb.add_box(bx0, bx1, -1.28, -1.23, z0, z0 + 2.06, "HARR_DarkWalnut")      # back panel against South wall
        mb.add_box(bx0, bx0 + 0.05, -1.23, -0.82, z0, z0 + 2.06, "HARR_DarkWalnut")  # left side stile
        mb.add_box(bx1 - 0.05, bx1, -1.23, -0.82, z0, z0 + 2.06, "HARR_DarkWalnut")  # right side stile
        mb.add_box(bx0 + 0.05, bx1 - 0.05, -1.23, -0.82, z0, z0 + 0.10, "HARR_DarkWalnut")     # plinth base
        mb.add_box(bx0 + 0.05, bx1 - 0.05, -1.23, -0.80, z0 + 2.00, z0 + 2.06, "HARR_DarkWalnut")  # top crown
        for si_z, sz in enumerate((0.46, 0.92, 1.38, 1.84)):
            mb.add_box(bx0 + 0.05, bx1 - 0.05, -1.23, -0.83, z0 + sz - 0.03, z0 + sz, "HARR_OakWood")  # shelf plank
            # Individual varied-height colorful hardcover books standing cleanly on each open shelf!
            bx_c = bx0 + 0.12
            for bk in range(11):
                bw_k = 0.12 + 0.03 * ((bk + si_z) % 3)
                bh_k = 0.24 + 0.07 * ((bk * 3 + bi_s + si_z) % 3)
                if bx_c + bw_k < bx1 - 0.10:
                    mb.add_box(bx_c, bx_c + bw_k - 0.015, -1.18, -0.88, z0 + sz - 0.36, z0 + sz - 0.36 + bh_k, book_mats[(bk + si_z + bi_s * 2) % len(book_mats)])
                bx_c += bw_k
    # Wall-mounted Billiard Cue Rack & 4 Oak Cues in Cavalier Club Rec Lounge (West wall X=-12.38, Y=-7.5..-5.8)
    mb.add_box(-12.40, -12.30, -7.40, -5.90, z0 + 0.75, z0 + 0.85, "HARR_DarkWalnut")
    mb.add_box(-12.40, -12.30, -7.40, -5.90, z0 + 1.85, z0 + 1.95, "HARR_DarkWalnut")
    for k_c in range(4):
        mb.add_cyl(-12.33, -7.15 + k_c * 0.34, 0.014, z0 + 0.85, z0 + 2.15, "HARR_OakWood", segs=6)
    # 4 Collaborative Study Tables w/ Curved Ergonomic Chairs & Open Glowing Laptops!
    for sx in (-6.5, 1.5):
        for sy in (4.5, 11.8):
            mb.add_box(sx - 1.35, sx + 1.35, sy - 0.62, sy + 0.62, z0 + 0.72, z0 + 0.77, "HARR_OakWood")
            for lx in (sx - 1.22, sx + 1.22):
                for ly in (sy - 0.52, sy + 0.52):
                    mb.add_cyl(lx, ly, 0.03, z0, z0 + 0.72, "HARR_DarkSteel", segs=8)
            for dx in (-0.70, 0.70):
                add_curved_chair(mb, sx + dx, sy - 0.85, z0, facing="+y", seat_mat="HARR_ChairBlue")
                add_curved_chair(mb, sx + dx, sy + 0.85, z0, facing="-y", seat_mat="HARR_ChairBlue")
                add_open_laptop(mb, sx + dx, sy - 0.28, z0 + 0.77, facing="-y")
                add_open_laptop(mb, sx + dx, sy + 0.28, z0 + 0.77, facing="+y")
    # Upright Piano in Music Practice Alcove along West wall (X = -12.2..-11.5, Y = 14.2..16.2)
    mb.add_box(-12.35, -11.75, 14.20, 15.80, z0, z0 + 1.22, "HARR_DarkWalnut")
    mb.add_box(-11.75, -11.45, 14.22, 15.78, z0 + 0.68, z0 + 0.76, "HARR_DarkWalnut")
    mb.add_box(-11.73, -11.48, 14.28, 15.72, z0 + 0.76, z0 + 0.79, "HARR_WhiteGloss")
    mb.add_box(-11.20, -10.80, 14.60, 15.40, z0 + 0.44, z0 + 0.50, "HARR_DarkWalnut")
    for lx in (-11.15, -10.85):
        for ly in (14.65, 15.35):
            mb.add_cyl(lx, ly, 0.02, z0, z0 + 0.44, "HARR_DarkWalnut", segs=6)

    # === 5. CENTRAL COMMUNITY LAUNDRY (X = -24.0..-12.7, Y = -3.8..+8.3) ===
    # Sign raised cleanly to z0 + 2.52 (bottom at 2.13m, strictly 21cm ABOVE 1.92m tall stacked dryers!)
    add_framed_art(mb, "-y", 8.38, -19.20, z0 + 2.52, 3.30, 0.78, "HARR_Tex_Laundry", frame_mat="HARR_AlumFrame")
    # Row of 5 Porthole Front-Load Washers along West wall (facing +x) + 4 Stacked Double Dryers along North wall (facing -y)!
    for k in range(5):
        add_porthole_washer(mb, -23.60, -2.0 + k * 1.10, z0, facing="+x", stacked=False)
    for k in range(4):
        add_porthole_washer(mb, -21.20 + k * 1.15, 7.90, z0, facing="-y", stacked=True)
    # Central Folding Island Table w/ Hollow Laundry Baskets FILLED w/ Folded Clothes & Handled HE Detergent Jugs!
    mb.add_box(-19.8, -16.8, 0.6, 3.8, z0 + 0.84, z0 + 0.90, "HARR_Quartz")
    for lx in (-19.6, -17.0):
        for ly in (0.8, 3.6):
            mb.add_cyl(lx, ly, 0.03, z0, z0 + 0.84, "HARR_DarkSteel", segs=8)
    for bi_l, (by_b, bm) in enumerate(((1.4, "HARR_ChairBlue"), (2.9, "HARR_BeddingGold"))):
        mb.add_box(-18.6, -18.0, by_b - 0.22, by_b + 0.22, z0 + 0.90, z0 + 0.93, bm)
        mb.add_box(-18.6, -18.56, by_b - 0.22, by_b + 0.22, z0 + 0.93, z0 + 1.18, bm)
        mb.add_box(-18.04, -18.0, by_b - 0.22, by_b + 0.22, z0 + 0.93, z0 + 1.18, bm)
        mb.add_box(-18.56, -18.04, by_b - 0.22, by_b - 0.18, z0 + 0.93, z0 + 1.18, bm)
        mb.add_box(-18.56, -18.04, by_b + 0.18, by_b + 0.22, z0 + 0.93, z0 + 1.18, bm)
        # Folded laundry layers visibly peeking over basket rim!
        c_stack = ("HARR_WhiteGloss", "HARR_BeddingNavy", "HARR_BeddingBurg") if bi_l == 0 else ("HARR_BeddingGold", "HARR_WhiteGloss", "HARR_ChairBlue")
        for li_f, cm_f in enumerate(c_stack):
            add_beveled_box(mb, -18.54, -18.06, by_b - 0.16, by_b + 0.16, z0 + 0.94 + li_f * 0.09, z0 + 1.03 + li_f * 0.09, 0.025, cm_f)
    # Handled Red & Blue HE Detergent Jugs on folding table + Prominent Glowing BoilerExpress Kiosk on visible North wall!
    for jy, jm in ((1.98, "HARR_FireRed"), (2.34, "HARR_BlueSpandrel")):
        mb.add_box(-17.65, -17.44, jy - 0.09, jy + 0.09, z0 + 0.90, z0 + 1.18, jm)
        mb.add_box(-17.59, -17.50, jy - 0.04, jy + 0.04, z0 + 1.18, z0 + 1.24, "HARR_WhiteGloss")
        # Molded side handle loop (non-overlapping segments -> 0 SAT!)
        mb.add_box(-17.44, -17.41, jy - 0.02, jy + 0.02, z0 + 1.12, z0 + 1.16, jm)
        mb.add_box(-17.44, -17.41, jy - 0.02, jy + 0.02, z0 + 0.96, z0 + 1.00, jm)
        mb.add_box(-17.41, -17.37, jy - 0.02, jy + 0.02, z0 + 0.96, z0 + 1.16, jm)
    # Visible wall-mounted BoilerExpress Laundry Card Kiosk right beside rightmost stacked dryer (X=-16.45..-15.65, Y=8.05..8.38)
    mb.add_box(-16.45, -15.65, 8.05, 8.38, z0 + 0.98, z0 + 1.98, "HARR_DarkSteel")
    mb.add_quad((-16.38, 8.04, z0 + 1.06), (-15.72, 8.04, z0 + 1.06), (-15.72, 8.04, z0 + 1.90), (-16.38, 8.04, z0 + 1.90), "HARR_Tex_BoilerExpress")

    # === 6. COMMUNITY STUDENT KITCHENETTE (X = -24.0..-12.7, Y = -19.0..-4.1) ===
    mb.add_box(-24.08, -24.04, -15.0, -7.0, z0 + 0.90, z0 + 2.20, "HARR_TileWall")  # subway backsplash
    # Split oak lower counter runs strictly clear of commercial range (-11.4..-10.2 -> 0 SAT!)
    for ya_k, yb_k in ((-15.0, -11.44), (-10.16, -8.50)):
        mb.add_box(-24.04, -23.30, ya_k, yb_k, z0, z0 + 0.10, "HARR_DarkWalnut")
        mb.add_box(-24.04, -23.22, ya_k, yb_k, z0 + 0.10, z0 + 0.86, "HARR_OakWood")
        mb.add_box(-24.04, -23.18, ya_k, yb_k, z0 + 0.86, z0 + 0.92, "HARR_Quartz")
    add_gooseneck_faucet(mb, -23.60, -13.20, z0 + 0.92, facing="+x")
    # Commercial Range + Hood
    mb.add_box(-24.04, -23.16, -11.4, -10.2, z0, z0 + 0.92, "HARR_Stainless")
    mb.add_box(-24.04, -23.12, -11.5, -10.1, z0 + 1.95, z0 + 2.40, "HARR_Stainless")
    # Split French-Door Stainless Fridge (Y = -8.3..-7.1)
    mb.add_box(-24.04, -23.16, -8.30, -7.10, z0, z0 + 2.08, "HARR_Stainless")
    mb.add_box(-23.16, -23.14, -7.72, -7.68, z0 + 0.10, z0 + 2.06, "HARR_DarkSteel")  # split seam
    mb.add_box(-23.14, -23.10, -7.78, -7.74, z0 + 0.90, z0 + 1.65, "HARR_Chrome")
    mb.add_box(-23.14, -23.10, -7.66, -7.62, z0 + 0.90, z0 + 1.65, "HARR_Chrome")

    # === 7. 1F GROUND-FLOOR ADA RESTROOM (X = -24.0..-12.7, Y = +8.6..+19.0) ===
    # 4-wall white subway tile wainscot + dark-slate bullnose wainscot cap (mitered clear of West cap -24.03 -> 0 SAT!)
    mb.add_box(-24.08, -24.04, 8.60, 19.08, z0, 2.45, "HARR_TileWall")
    mb.add_box(-24.08, -24.03, 8.60, 19.08, 2.45, 2.51, "HARR_DarkSteel")
    mb.add_box(-12.66, -12.62, 8.60, 10.50, z0, 2.45, "HARR_TileWall")
    mb.add_box(-12.66, -12.62, 11.90, 19.08, z0, 2.45, "HARR_TileWall")
    mb.add_box(-24.04, -12.66, 8.60, 8.64, z0, 2.45, "HARR_TileWall")
    mb.add_box(-24.03, -12.66, 8.60, 8.65, 2.45, 2.51, "HARR_DarkSteel")
    add_wall_with_openings(mb, "y", 19.04, 0.04, -24.04, -12.66, z0, 2.45, [(-21.0, -16.5, 1.55, 2.45)], "HARR_TileWall")
    mb.add_box(-24.03, -21.02, 19.03, 19.08, 2.45, 2.51, "HARR_DarkSteel")
    mb.add_box(-16.48, -12.66, 19.03, 19.08, 2.45, 2.51, "HARR_DarkSteel")
    # 3-Sink Quartz Vanity along South Restroom wall (Y = 8.65..9.35, X = -21.8..-16.2)
    mb.add_box(-21.80, -16.20, 8.66, 9.24, z0, z0 + 0.10, "HARR_DarkWalnut")
    mb.add_box(-21.80, -16.20, 8.66, 9.32, z0 + 0.10, z0 + 0.82, "HARR_OakWood")
    mb.add_box(-21.82, -16.18, 8.65, 9.36, z0 + 0.82, z0 + 0.88, "HARR_Quartz")
    for k, sx_v in enumerate((-20.80, -19.00, -17.20)):
        add_gooseneck_faucet(mb, sx_v, 9.04, z0 + 0.88, facing="+y")
        mb.add_cyl(sx_v + 0.28, 8.84, 0.032, z0 + 0.88, z0 + 1.01, "HARR_Stainless", segs=8)
        mb.add_box(sx_v - 0.42, sx_v + 0.42, 8.65, 8.68, z0 + 1.15, z0 + 2.05, "HARR_DarkWalnut")
        mb.add_box(sx_v - 0.38, sx_v + 0.38, 8.68, 8.69, z0 + 1.19, z0 + 2.01, "HARR_Mirror")
        mb.add_box(sx_v - 0.36, sx_v + 0.36, 9.32, 9.34, z0 + 0.15, z0 + 0.77, "HARR_DarkWalnut")
        mb.add_box(sx_v - 0.05, sx_v + 0.05, 9.34, 9.355, z0 + 0.64, z0 + 0.68, "HARR_Chrome")
    # Visible Brushed-Stainless Paper Towel Dispenser & Grounded Waste Bin on West wall (-24.02) beside vanity!
    mb.add_box(-24.02, -23.82, 9.65, 10.10, z0 + 1.22, z0 + 1.68, "HARR_Stainless")
    mb.add_box(-23.82, -23.80, 9.70, 10.05, z0 + 1.26, z0 + 1.32, "HARR_DarkSteel")
    mb.add_box(-24.02, -23.66, 9.65, 10.10, z0, z0 + 0.66, "HARR_Stainless")
    # 2 Commercial Floor-Pilastered Toilet Stalls along West Wall (X = -24.02..-22.35, Y = 12.2..16.2)
    # Stall 1 CLOSED (Y=12.2..13.9), Stall 2 WIDE OPEN INWARD (Y=13.9..16.1) exposing sculpted toilet & ADA grab bars!
    for yp in (12.20, 13.90, 16.10):
        mb.add_box(-24.02, -22.35, yp, yp + 0.05, z0 + 0.22, z0 + 1.95, "HARR_StallPanel")
        mb.add_box(-22.35, -22.25, yp - 0.04, yp + 0.10, z0, z0 + 0.08, "HARR_Stainless")
        mb.add_box(-22.35, -22.25, yp - 0.04, yp + 0.10, z0 + 0.08, z0 + 1.98, "HARR_StallPanel")
    mb.add_box(-22.36, -22.24, 12.16, 16.22, z0 + 1.98, z0 + 2.04, "HARR_Chrome")  # overhead chrome headrail
    # Stall 1 closed door
    mb.add_box(-22.32, -22.28, 12.34, 13.82, z0 + 0.24, z0 + 1.92, "HARR_StallPanel")
    mb.add_box(-22.28, -22.26, 13.56, 13.68, z0 + 0.96, z0 + 1.06, "HARR_Chrome")
    # Stall 2 inward-swung door (hinged on Y=16.02, swung inward toward -X along north divider -> 100% unobstructed toilet!)
    mb.add_box(-23.22, -22.36, 15.86, 15.90, z0 + 0.24, z0 + 1.92, "HARR_StallPanel")
    for yt in (13.05, 14.95):
        add_sculpted_toilet(mb, -23.96, yt, z0, facing="+x")
        mb.add_box(-24.00, -23.94, yt - 0.42, yt + 0.42, z0 + 0.90, z0 + 0.94, "HARR_Chrome")  # ADA rear grab bar
        mb.add_box(-23.65, -22.95, yt - 0.68, yt - 0.64, z0 + 0.88, z0 + 0.92, "HARR_Chrome")  # side grab bar
        mb.add_cyl(-23.25, yt - 0.62, 0.055, z0 + 0.64, z0 + 0.76, "HARR_Porcelain", segs=10)  # TP roll


def build_interior_f1(mb):
    """Build complete walkable 1F Commons interior of Benjamin Harrison Hall."""
    _build_f1_shell(mb)
    _furnish_lobby_and_grille(mb)
    _furnish_rec_study_laundry_restroom(mb)
