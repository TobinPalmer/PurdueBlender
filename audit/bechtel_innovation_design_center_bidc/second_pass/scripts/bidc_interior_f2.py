"""Ground-truth 1:1 Floor 2 interior for BIDC (Rank 84): 203 Design Studio, Circular Ceiling Cloud, 2H01 Gallery, 229 3D Lab, 221 Cafe, 222 Ops & 230 ADA Restroom."""
import math
from bidc_core import (
    Z_F2, Z_ROOF, X_W_MAIN, X_W_NW, X_E, Y_N, Y_S_E,
    add_beveled_box, add_framed_art,
)
from bidc_furniture import (
    add_haas_cad_bench, add_modular_lounge_sofa, add_3d_printer_bay,
    add_mesh_office_chair, add_recessed_sink, add_commercial_toilet,
)

TW = 0.28
X_W = X_W_MAIN + TW   # -17.76
X_IN_E = X_E - TW     # +17.32
Y_IN_N = Y_N - TW     # +15.50
Z_C2 = Z_ROOF - 0.204 # 9.546m (4mm clear of 9.55m roof slab -> 0 SAT overlap AND 0 ceiling-corner gap!)


def _add_liner_x(mb, x0, x1, ya, yb, z0, z1, wins, mat):
    cur = ya
    for (wa, wb, za, zb) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(x0, x1, cur, wa, z0, z1, mat)
        if za > z0 + 0.01: mb.add_box(x0, x1, wa, wb, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(x0, x1, wa, wb, zb, z1, mat)
        cur = wb
    if yb > cur + 0.01: mb.add_box(x0, x1, cur, yb, z0, z1, mat)


def _add_guardrail_y(mb, y0, xa, xb, z0):
    """Sleek glass-and-stainless atrium / high-bay overlook guardrail (Z = z0..z0+1.08m)."""
    n = max(1, int((xb - xa) / 1.80))
    bw = (xb - xa) / n
    for i in range(n + 1):
        xm = xa + i * bw
        mb.add_cyl(xm, y0, 0.024, z0, z0 + 1.06, "BIDC_Chrome", segs=8)
    mb.add_box(xa, xb, y0 - 0.025, y0 + 0.025, z0 + 1.062, z0 + 1.10, "BIDC_Chrome")
    for i in range(n):
        mb.add_quad((xa + i * bw + 0.03, y0, z0 + 0.08), (xa + (i + 1) * bw - 0.03, y0, z0 + 0.08),
                    (xa + (i + 1) * bw - 0.03, y0, z0 + 1.02), (xa + i * bw + 0.03, y0, z0 + 1.02), "BIDC_Glass")


def _add_guardrail_x(mb, x0, ya, yb, z0):
    n = max(1, int((yb - ya) / 1.80))
    bw = (yb - ya) / n
    for i in range(n + 1):
        ym = ya + i * bw
        mb.add_cyl(x0, ym, 0.024, z0, z0 + 1.06, "BIDC_Chrome", segs=8)
    mb.add_box(x0 - 0.025, x0 + 0.025, ya, yb, z0 + 1.062, z0 + 1.10, "BIDC_Chrome")
    for i in range(n):
        mb.add_quad((x0, ya + i * bw + 0.03, z0 + 0.08), (x0, ya + (i + 1) * bw - 0.03, z0 + 0.08),
                    (x0, ya + (i + 1) * bw - 0.03, z0 + 1.02), (x0, ya + i * bw + 0.03, z0 + 1.02), "BIDC_Glass")


def build_interior_f2(mb, mb_roof):
    """Build 1:1 Floor 2 Design Studio, 2H01 Gallery, 229 3D Lab, 221 Cafe, 222 Ops, 230 Restroom + Iconic Circular Cloud & Spiral Ducts on mb_roof."""
    # =========================================================================
    # 1. FLOOR 2 SLAB (Z = 4.68..Z_F2 = 4.85m, LEAVING BOTH OPEN-TO-BELOW ATRIUMS CLEANLY OPEN!)
    # =========================================================================
    # South Gallery 2H01 slab (Y = -15.65..-8.80, X = -16.65..+11.34)
    mb.add_box(-16.65, 11.34, -15.65, -8.80, 4.68, Z_F2, "BIDC_Tex_Carpet", uv_scale=0.55)
    # West 203 Design Studio slab (X = -17.74..-5.60, Y = -8.795..+5.96)
    mb.add_box(X_W + 0.01, -5.60, -8.795, 5.96, 4.68, Z_F2, "BIDC_Tex_Carpet", uv_scale=0.55)
    # North of Central Atrium bridge (X = -5.595..+4.24, Y = -1.78..+5.96)
    mb.add_box(-5.595, 4.24, -1.78, 5.96, 4.68, Z_F2, "BIDC_Tex_Carpet", uv_scale=0.55)
    # East stair landing & 221 Cafe tiled floor (X = +4.245..+11.34, Y = -8.795..-1.78) + 229 3D Lab (Y = -1.775..15.48)
    mb.add_box(4.245, 11.34, -8.795, -1.78, 4.68, Z_F2, "BIDC_TileFloor")
    mb.add_box(4.245, 11.34, -1.775, Y_IN_N - 0.02, 4.68, Z_F2, "BIDC_Tex_Carpet", uv_scale=0.55)
    # East Wing: 222 Operations Office carpet (clear of SE portal pier!), 230/232 Restroom tile, 241 PESC carpet
    mb.add_box(11.345, 13.36, -15.58, -3.52, 4.68, Z_F2, "BIDC_Tex_Carpet", uv_scale=0.55)
    mb.add_box(13.365, X_IN_E - 0.01, -16.12, -3.52, 4.68, Z_F2, "BIDC_Tex_Carpet", uv_scale=0.55)
    mb.add_box(11.345, X_IN_E - 0.01, -3.515, 3.20, 4.68, Z_F2, "BIDC_TileFloor")
    mb.add_box(11.345, X_IN_E - 0.01, 3.205, Y_IN_N - 0.02, 4.68, Z_F2, "BIDC_Tex_Carpet", uv_scale=0.55)
    # Sleek Glass-and-Chrome Overlook Guardrails around Central Atrium & North High-Bay!
    _add_guardrail_y(mb, -8.76, -5.56, 4.20, Z_F2 + 0.002)
    _add_guardrail_y(mb, -1.82, -5.56, 4.20, Z_F2 + 0.002)
    _add_guardrail_x(mb, -5.56, -8.72, -1.86, Z_F2 + 0.002)
    _add_guardrail_x(mb, 4.20, -8.72, -6.85, Z_F2 + 0.002)  # Stair landing open at Y=-6.80..-4.40!
    _add_guardrail_x(mb, 4.20, -4.35, -1.86, Z_F2 + 0.002)
    _add_guardrail_y(mb, 5.92, -17.50, 4.20, Z_F2 + 0.002)  # Overlooking 137 2-story High-Bay!
    _add_guardrail_x(mb, 4.28, 5.96, 15.30, Z_F2 + 0.002)

    # =========================================================================
    # 2. FULL 2F INTERIOR PERIMETER LINERS (0 raw exterior brick/metal indoors, 0 blocked glazing!)
    # =========================================================================
    # West wall drywall liner punched strictly around 2F West slot windows (and stopping below 7.56m West clerestory ribbon!)
    _add_liner_x(mb, X_W + 0.015, X_W + 0.055, -10.18, 5.95, Z_F2 + 0.002, 7.54, [
        (-7.45, -6.90, 4.85, 7.35), (-3.55, -3.00, 4.85, 7.35), (0.35, 0.90, 4.85, 7.35), (4.25, 4.80, 4.85, 7.35),
    ], "BIDC_WhiteDrywall")
    # Magenta accent panel on West wall of 203 Design Studio (shive_n20/22!)
    mb.add_box(X_W + 0.058, X_W + 0.078, -6.50, -3.95, Z_F2 + 0.002, 7.50, "BIDC_MagentaAccent")
    # East wall interior liners: 222 Ops drywall (punched around 3 tall East portrait windows & Ops window!), 230 Restroom subway tile, 241 PESC drywall
    _add_liner_x(mb, X_IN_E - 0.055, X_IN_E - 0.015, -14.78, -3.52, Z_F2 + 0.002, Z_C2, [
        (-12.90, -12.00, 5.55, 8.85), (-11.40, -10.50, 5.55, 8.85), (-9.90, -9.00, 5.55, 8.85), (-6.80, -4.60, 5.55, 8.35),
    ], "BIDC_WhiteDrywall")
    mb.add_box(14.16, 16.08, Y_S_E + TW + 0.015, Y_S_E + TW + 0.055, Z_F2 + 0.002, Z_C2, "BIDC_WhiteDrywall")
    _add_liner_x(mb, X_IN_E - 0.055, X_IN_E - 0.015, -3.51, 3.19, Z_F2 + 0.002, Z_C2, [
        (0.40, 2.20, 6.20, 7.60),
    ], "BIDC_SubwayTile")
    mb.add_box(X_IN_E - 0.055, X_IN_E - 0.015, 3.21, Y_IN_N - 0.06, Z_F2 + 0.002, Z_C2, "BIDC_WhiteDrywall")
    # North wall of 229 3D Lab & 241 PESC punched around 2F North window (X = 8.80..12.40)
    mb.add_box(4.32, 8.80, Y_IN_N - 0.055, Y_IN_N - 0.015, Z_F2 + 0.002, Z_C2, "BIDC_WhiteDrywall")
    mb.add_box(8.80, 12.40, Y_IN_N - 0.055, Y_IN_N - 0.015, Z_F2 + 0.002, 5.45, "BIDC_WhiteDrywall")
    mb.add_box(8.80, 12.40, Y_IN_N - 0.055, Y_IN_N - 0.015, 8.35, Z_C2, "BIDC_WhiteDrywall")
    mb.add_box(12.40, X_IN_E - 0.06, Y_IN_N - 0.055, Y_IN_N - 0.015, Z_F2 + 0.002, Z_C2, "BIDC_WhiteDrywall")

    # =========================================================================
    # 3. 4 MASSIVE RAW WEATHERED-STEEL STRUCTURAL COLUMNS (shive_n17, shive_n22!)
    # =========================================================================
    for (cx, cy) in [(-9.20, -9.40), (-9.20, 4.40), (5.20, -9.40), (5.20, 4.40)]:
        mb.add_box(cx - 0.28, cx + 0.28, cy - 0.28, cy + 0.28, Z_F2 + 0.002, Z_C2, "BIDC_RawSteel")

    # =========================================================================
    # 4. 2H01 SOUTH SLANTED-GLASS COLLABORATION GALLERY & LOUNGE PODS (shive_n17, shive_n22!)
    # =========================================================================
    # Iconic Turquoise Modular Banquette Sofa w/ Wraparound Silver Laptop Counter
    add_modular_lounge_sofa(mb, -12.40, -12.20, Z_F2 + 0.002, length=4.20, facing="+y", cushion_mat="BIDC_SofaTurquoise")
    # Magenta Modular Lounge Cluster w/ Round Gold Ottoman
    add_modular_lounge_sofa(mb, -4.20, -13.20, Z_F2 + 0.002, length=2.80, facing="+y", cushion_mat="BIDC_SofaMagenta")
    mb.add_cyl(-4.20, -11.40, 0.56, Z_F2 + 0.002, Z_F2 + 0.44, "BIDC_GoldOttoman", segs=22, smooth=True)
    # Teardrop White Collaboration Media Booth w/ Mounted CAD Monitor & 5 Ergonomic Lime Chairs!
    mb.add_box(1.60, 4.20, -13.10, -11.50, Z_F2 + 0.72, Z_F2 + 0.765, "BIDC_WhiteLaminate")
    mb.add_cyl(2.90, -12.30, 0.12, Z_F2 + 0.002, Z_F2 + 0.718, "BIDC_Chrome", segs=12)
    mb.add_box(4.22, 4.42, -13.10, -11.50, Z_F2 + 0.002, Z_F2 + 2.15, "BIDC_ReclaimedOak")  # Media wall pylon!
    add_framed_art(mb, "-x", 4.21, -12.30, Z_F2 + 1.38, 1.25, 0.74, "BIDC_Tex_CADScreen")
    for (cx, cy, f) in [(1.15, -12.30, "+x"), (2.35, -13.55, "+y"), (3.45, -13.55, "+y"), (2.35, -11.05, "-y"), (3.45, -11.05, "-y")]:
        add_mesh_office_chair(mb, cx, cy, Z_F2 + 0.002, facing=f, seat_mat="BIDC_LimeAccent")
    # Warm Reclaimed-Oak Core Pier wrapping East Gallery & Framed Student Project Poster
    mb.add_box(7.80, 10.60, -11.40, -10.20, Z_F2 + 0.002, Z_C2, "BIDC_ReclaimedOak")
    add_framed_art(mb, "-y", -11.41, 9.20, Z_F2 + 1.85, 1.35, 1.75, "BIDC_Tex_Poster2")

    # =========================================================================
    # 5. 203 OPEN DESIGN STUDIO & HAAS CNC CONTROL SIMULATOR ISLANDS (shive_n20!)
    # =========================================================================
    add_haas_cad_bench(mb, -11.80, -4.60, Z_F2 + 0.002)
    add_haas_cad_bench(mb, -11.80, 1.60, Z_F2 + 0.002)
    # Central collaboration drafting table north of Atrium overlooking High-Bay
    mb.add_box(-3.60, 1.20, 1.40, 2.80, Z_F2 + 0.72, Z_F2 + 0.77, "BIDC_WhiteLaminate")
    for lx in (-3.45, 1.05):
        for ly in (1.55, 2.65): mb.add_cyl(lx, ly, 0.028, Z_F2 + 0.002, Z_F2 + 0.718, "BIDC_Charcoal", segs=8)
    for cx in (-2.6, -1.2, 0.2):
        add_mesh_office_chair(mb, cx, 0.95, Z_F2 + 0.002, facing="+y", seat_mat="BIDC_SofaTurquoise")
        add_mesh_office_chair(mb, cx, 3.25, Z_F2 + 0.002, facing="-y", seat_mat="BIDC_SofaTurquoise")

    # =========================================================================
    # 6. 221 DESIGN STUDIO CAFE / COFFEE BAR (X=4.60..11.20, Y=-8.60..-1.80)
    # =========================================================================
    mb.add_box(4.60, 11.30, -1.86, -1.70, Z_F2 + 0.002, Z_C2, "BIDC_WhiteDrywall")
    mb.add_box(4.60, 11.30, -1.875, -1.862, Z_F2 + 0.002, Z_F2 + 0.11, "BIDC_Charcoal")
    add_framed_art(mb, "-y", -1.86, 8.20, Z_F2 + 2.15, 2.20, 1.05, "BIDC_Tex_CafeMenu", frame_mat="BIDC_ReclaimedOak")
    # Cafe service counter cleanly split around genuine hollow stainless sink (X=9.60, Y=-2.28)!
    cz0, cz1 = Z_F2 + 0.002, Z_F2 + 0.92
    mb.add_box(5.40, 9.35, -2.62, -1.92, cz0, cz1, "BIDC_ReclaimedOak")
    mb.add_box(9.85, 11.05, -2.62, -1.92, cz0, cz1, "BIDC_ReclaimedOak")
    mb.add_box(9.35, 9.85, -2.62, -2.445, cz0, cz1, "BIDC_ReclaimedOak")
    mb.add_box(9.35, 9.85, -2.115, -1.92, cz0, cz1, "BIDC_ReclaimedOak")
    mb.add_box(5.38, 9.35, -2.64, -1.90, cz1 + 0.002, cz1 + 0.05, "BIDC_Granite")
    mb.add_box(9.85, 11.07, -2.64, -1.90, cz1 + 0.002, cz1 + 0.05, "BIDC_Granite")
    mb.add_box(9.35, 9.85, -2.64, -2.445, cz1 + 0.002, cz1 + 0.05, "BIDC_Granite")
    mb.add_box(9.35, 9.85, -2.115, -1.90, cz1 + 0.002, cz1 + 0.05, "BIDC_Granite")
    add_recessed_sink(mb, 9.60, -2.28, cz1 + 0.05, facing="-y", mat="BIDC_Stainless", hx=0.25, hy=0.165, depth=0.16)
    # Articulated Commercial Espresso Machine (recessed brew head, twin portafilters, drip tray & cups!) & Stocked Pastry Case!
    mb.add_box(6.05, 6.90, -2.48, -1.98, cz1 + 0.055, cz1 + 0.14, "BIDC_Charcoal")     # Drip base
    mb.add_box(6.05, 6.90, -2.20, -1.98, cz1 + 0.142, cz1 + 0.56, "BIDC_Stainless")    # Rear boiler tower
    mb.add_box(6.05, 6.90, -2.48, -2.205, cz1 + 0.42, cz1 + 0.56, "BIDC_Stainless")    # Upper grouphead hood
    for px in (6.30, 6.65):
        mb.add_cyl(px, -2.34, 0.045, cz1 + 0.34, cz1 + 0.418, "BIDC_Chrome", segs=10)  # Portafilter baskets
        mb.add_cyl(px, -2.34, 0.036, cz1 + 0.145, cz1 + 0.24, "BIDC_Porcelain", segs=10)  # Espresso cups!
    mb.add_box(7.35, 8.45, -2.52, -2.04, cz1 + 0.145, cz1 + 0.48, "BIDC_Glass")
    mb.add_box(7.35, 8.45, -2.52, -2.04, cz1 + 0.055, cz1 + 0.14, "BIDC_Charcoal")
    for px in (7.58, 7.90, 8.22):
        mb.add_cyl(px, -2.28, 0.07, cz1 + 0.145, cz1 + 0.23, "BIDC_GoldOttoman", segs=12)  # Fresh bakery pastries!
    # Seamless continuous white drywall East wall of 221 Cafe (flush from Y=-8.70..-1.88, punched around 222 doorway Y=-5.45..-4.25 -> ZERO vertical seam!)
    mb.add_box(11.25, 11.295, -8.70, -5.46, Z_F2 + 0.002, Z_C2, "BIDC_WhiteDrywall")
    mb.add_box(11.25, 11.295, -4.24, -1.88, Z_F2 + 0.002, Z_C2, "BIDC_WhiteDrywall")
    mb.add_box(11.25, 11.295, -5.455, -4.245, Z_F2 + 2.32, Z_C2, "BIDC_WhiteDrywall")
    # 2F East Collaboration Zone between Cafe & 3D Lab (X=4.8..11.0, Y=-1.6..+3.1 — zero empty rooms on F2!)
    for ty in (-0.35, 1.85):
        mb.add_box(6.20, 9.40, ty - 0.55, ty + 0.55, Z_F2 + 0.72, Z_F2 + 0.77, "BIDC_WhiteLaminate")
        for lx in (6.35, 9.25):
            for ly in (ty - 0.45, ty + 0.45): mb.add_cyl(lx, ly, 0.025, Z_F2 + 0.002, Z_F2 + 0.718, "BIDC_Charcoal", segs=8)
        for cx in (7.0, 8.6):
            add_mesh_office_chair(mb, cx, ty - 0.88, Z_F2 + 0.002, facing="+y", seat_mat="BIDC_SofaTurquoise")
            add_mesh_office_chair(mb, cx, ty + 0.88, Z_F2 + 0.002, facing="-y", seat_mat="BIDC_SofaTurquoise")
    # 3 Round bistro cafe tables w/ lime stools
    for bx in (6.2, 8.2, 10.1):
        mb.add_cyl(bx, -5.60, 0.48, Z_F2 + 0.72, Z_F2 + 0.76, "BIDC_WhiteLaminate", segs=16)
        mb.add_cyl(bx, -5.60, 0.04, Z_F2 + 0.002, Z_F2 + 0.718, "BIDC_Chrome", segs=8)
        for dy in (-0.82, 0.82):
            add_mesh_office_chair(mb, bx, -5.60 + dy, Z_F2 + 0.002, facing="+y" if dy < 0 else "-y", seat_mat="BIDC_LimeAccent")

    # =========================================================================
    # 7. 229 3D PRINTING & RAPID PROTOTYPING LAB (X=4.60..11.20, Y=3.40..15.40)
    # =========================================================================
    mb.add_box(4.60, 11.21, 3.24, 3.40, Z_F2 + 0.002, Z_C2, "BIDC_WhiteDrywall")
    # Partition between 229 3D Lab & 241 PESC punched cleanly w/ framed doorway (Y=4.10..5.35 -> connected!)
    mb.add_box(11.22, 11.38, 3.24, 4.10, Z_F2 + 0.002, Z_C2, "BIDC_WhiteDrywall")
    mb.add_box(11.22, 11.38, 5.35, Y_IN_N - 0.06, Z_F2 + 0.002, Z_C2, "BIDC_WhiteDrywall")
    mb.add_box(11.22, 11.38, 4.105, 5.345, Z_F2 + 2.32, Z_C2, "BIDC_WhiteDrywall")
    mb.add_box(11.21, 11.39, 4.10, 4.16, Z_F2 + 0.002, Z_F2 + 2.318, "BIDC_Charcoal")
    mb.add_box(11.21, 11.39, 5.29, 5.35, Z_F2 + 0.002, Z_F2 + 2.318, "BIDC_Charcoal")
    mb.add_box(11.21, 11.39, 4.165, 5.285, Z_F2 + 2.26, Z_F2 + 2.318, "BIDC_Charcoal")
    add_framed_art(mb, "-x", 11.21, 8.40, Z_F2 + 2.15, 2.30, 1.25, "BIDC_Tex_3DPrintBoard")
    add_3d_printer_bay(mb, 7.90, 6.20, Z_F2 + 0.002, count=4)
    add_3d_printer_bay(mb, 7.90, 10.20, Z_F2 + 0.002, count=4)
    # Enclosed Universal Laser Cutter w/ silver overhead exhaust duct
    mb.add_box(6.80, 8.60, 13.00, 14.00, Z_F2 + 0.002, Z_F2 + 1.08, "BIDC_SilverACM")
    mb.add_box(6.95, 8.45, 12.98, 13.95, Z_F2 + 1.085, Z_F2 + 1.15, "BIDC_Charcoal")
    mb.add_cyl(7.70, 13.50, 0.10, Z_F2 + 1.155, Z_C2, "BIDC_GalvDuct", segs=10)

    # =========================================================================
    # 8. 222 SE OPERATIONS OFFICE & 230/232 2F 4-WALL SUBWAY-TILED ADA RESTROOM
    # =========================================================================
    # 222 Operations Office West wall punched cleanly w/ framed doorway (Y=-5.45..-4.25 -> connected to 221/F2 Gallery!)
    mb.add_box(11.30, 11.46, -15.40, -5.45, Z_F2 + 0.002, Z_C2, "BIDC_WhiteDrywall")
    mb.add_box(11.30, 11.46, -4.25, -3.52, Z_F2 + 0.002, Z_C2, "BIDC_WhiteDrywall")
    mb.add_box(11.30, 11.46, -5.445, -4.255, Z_F2 + 2.32, Z_C2, "BIDC_WhiteDrywall")
    mb.add_box(11.296, 11.47, -5.45, -5.39, Z_F2 + 0.002, Z_F2 + 2.318, "BIDC_Charcoal")
    mb.add_box(11.296, 11.47, -4.31, -4.25, Z_F2 + 0.002, Z_F2 + 2.318, "BIDC_Charcoal")
    mb.add_box(11.296, 11.47, -5.385, -4.315, Z_F2 + 2.26, Z_F2 + 2.318, "BIDC_Charcoal")
    mb.add_box(11.462, 11.478, -15.38, -5.48, Z_F2 + 0.002, Z_F2 + 0.11, "BIDC_Charcoal")
    mb.add_box(11.462, 11.478, -4.23, -3.65, Z_F2 + 0.002, Z_F2 + 0.11, "BIDC_Charcoal")
    mb.add_box(11.465, X_IN_E - 0.06, -3.62, -3.48, Z_F2 + 0.002, Z_C2, "BIDC_WhiteDrywall")
    add_framed_art(mb, "+x", 11.46, -9.60, Z_F2 + 2.05, 1.95, 1.05, "BIDC_Tex_OpsSign", frame_mat="BIDC_ReclaimedOak")
    add_framed_art(mb, "-y", -3.62, 15.95, Z_F2 + 2.15, 1.35, 1.75, "BIDC_Tex_Poster1")
    # Executive Shaker Oak L-Desk w/ Articulated 3-Drawer Pedestals + Brushed-Chrome Pulls & Dual CAD Monitors!
    mb.add_box(13.20, 15.60, -9.80, -8.85, Z_F2 + 0.72, Z_F2 + 0.77, "BIDC_ReclaimedOak")
    for px0, px1 in [(13.22, 13.72), (15.08, 15.58)]:
        mb.add_box(px0 + 0.02, px1 - 0.02, -9.76, -8.87, Z_F2 + 0.002, Z_F2 + 0.07, "BIDC_Charcoal")  # Recessed toe-kick
        mb.add_box(px0, px1, -9.78, -8.87, Z_F2 + 0.072, Z_F2 + 0.718, "BIDC_WhiteLaminate")
        for di in range(3):
            dz0 = Z_F2 + 0.10 + di * 0.205
            mb.add_box(px0 + 0.025, px1 - 0.025, -9.796, -9.782, dz0, dz0 + 0.18, "BIDC_SilverACM")
            mb.add_box(0.5*(px0+px1) - 0.09, 0.5*(px0+px1) + 0.09, -9.814, -9.798, dz0 + 0.08, dz0 + 0.102, "BIDC_Chrome")
    for mx in (13.95, 14.85):
        mb.add_box(mx - 0.30, mx + 0.30, -9.35, -9.29, Z_F2 + 0.90, Z_F2 + 1.28, "BIDC_Charcoal")
        mb.add_quad((mx - 0.28, -9.355, Z_F2 + 0.92), (mx + 0.28, -9.355, Z_F2 + 0.92), (mx + 0.28, -9.355, Z_F2 + 1.26), (mx - 0.28, -9.355, Z_F2 + 1.26), "BIDC_Tex_CADScreen")
    add_mesh_office_chair(mb, 14.40, -8.25, Z_F2 + 0.002, facing="-y", seat_mat="BIDC_SofaCharcoal")
    add_mesh_office_chair(mb, 13.75, -10.55, Z_F2 + 0.002, facing="+y", seat_mat="BIDC_SofaTurquoise")
    add_mesh_office_chair(mb, 15.05, -10.55, Z_F2 + 0.002, facing="+y", seat_mat="BIDC_SofaTurquoise")
    # Open-frame Articulated Stocked Bookcase cleanly left of Poster1 w/ varied individual book widths/heights + horizontal stacks!
    mb.add_box(11.95, 12.03, -4.18, -3.66, Z_F2 + 0.002, Z_F2 + 2.05, "BIDC_ReclaimedOak")
    mb.add_box(14.57, 14.65, -4.18, -3.66, Z_F2 + 0.002, Z_F2 + 2.05, "BIDC_ReclaimedOak")
    mb.add_box(12.035, 14.565, -3.70, -3.66, Z_F2 + 0.002, Z_F2 + 2.05, "BIDC_ReclaimedOak")
    mb.add_box(12.035, 14.565, -4.18, -3.705, Z_F2 + 2.01, Z_F2 + 2.05, "BIDC_ReclaimedOak")
    book_mats = ["BIDC_ToolBlue", "BIDC_HaasRed", "BIDC_GoldOttoman", "BIDC_TurquoiseWall", "BIDC_Charcoal", "BIDC_MagentaAccent", "BIDC_WhiteLaminate"]
    for si, sz in enumerate((0.45, 0.92, 1.38, 1.82)):
        mb.add_box(12.035, 14.565, -4.16, -3.705, Z_F2 + sz, Z_F2 + sz + 0.03, "BIDC_WhiteLaminate")
        if sz < 1.70:
            cur_x = 12.12
            for bi in range(14):
                bw = 0.065 + 0.035 * ((bi * 3 + si) % 4)
                bh = 0.20 + 0.045 * ((bi * 5 + si * 2) % 4)
                if cur_x + bw > 14.05: break
                mb.add_box(cur_x, cur_x + bw - 0.008, -4.08 + 0.02 * (bi % 2), -3.75, Z_F2 + sz + 0.035, Z_F2 + sz + 0.035 + bh, book_mats[(bi + si * 3) % len(book_mats)])
                cur_x += bw + (0.04 if bi % 5 == 4 else 0.006)
            # Horizontal stacked reference binders on right side of shelf!
            mb.add_box(14.12, 14.48, -4.08, -3.76, Z_F2 + sz + 0.035, Z_F2 + sz + 0.095, book_mats[si % len(book_mats)])
            mb.add_box(14.14, 14.46, -4.06, -3.78, Z_F2 + sz + 0.098, Z_F2 + sz + 0.148, book_mats[(si + 2) % len(book_mats)])
    # 230/232 2F 4-Wall Subway-Tiled ADA Restroom punched cleanly w/ framed West corridor doorway (Y=1.85..2.98)!
    mb.add_box(11.30, 11.46, -3.47, 1.85, Z_F2 + 0.002, Z_C2, "BIDC_SubwayTile")
    mb.add_box(11.30, 11.46, 2.98, 3.22, Z_F2 + 0.002, Z_C2, "BIDC_SubwayTile")
    mb.add_box(11.30, 11.46, 1.855, 2.975, Z_F2 + 2.32, Z_C2, "BIDC_SubwayTile")
    mb.add_box(11.29, 11.47, 1.85, 1.91, Z_F2 + 0.002, Z_F2 + 2.318, "BIDC_Charcoal")
    mb.add_box(11.29, 11.47, 2.92, 2.98, Z_F2 + 0.002, Z_F2 + 2.318, "BIDC_Charcoal")
    mb.add_box(11.29, 11.47, 1.915, 2.915, Z_F2 + 2.26, Z_F2 + 2.318, "BIDC_Charcoal")
    mb.add_box(11.46, X_IN_E - 0.06, -3.475, -3.435, Z_F2 + 0.002, Z_C2, "BIDC_SubwayTile")
    mb.add_box(11.46, 13.80, 3.16, 3.30, Z_F2 + 0.002, Z_C2, "BIDC_SubwayTile")
    mb.add_box(14.95, X_IN_E - 0.06, 3.16, 3.30, Z_F2 + 0.002, Z_C2, "BIDC_SubwayTile")
    mb.add_box(13.80, 14.95, 3.16, 3.30, Z_F2 + 2.35, Z_C2, "BIDC_SubwayTile")
    vz0, vz1 = Z_F2 + 0.72, Z_F2 + 0.86
    vx0, vx1, sx_c, s1y, s2y, shx, shy = 11.48, 12.16, 11.84, -1.75, -0.45, 0.165, 0.25
    mb.add_box(vx0, vx1, -2.55, s1y - shy, vz0, vz1, "BIDC_Granite")
    mb.add_box(vx0, vx1, s1y + shy, s2y - shy, vz0, vz1, "BIDC_Granite")
    mb.add_box(vx0, vx1, s2y + shy, 0.45, vz0, vz1, "BIDC_Granite")
    for sy in (s1y, s2y):
        mb.add_box(vx0, sx_c - shx, sy - shy, sy + shy, vz0, vz1, "BIDC_Granite")
        mb.add_box(sx_c + shx, vx1, sy - shy, sy + shy, vz0, vz1, "BIDC_Granite")
        add_recessed_sink(mb, sx_c, sy, vz1, facing="+x", mat="BIDC_Porcelain", hx=shx, hy=shy, depth=0.14)
    mb.add_box(11.465, 11.495, -2.50, 0.40, Z_F2 + 1.08, Z_F2 + 2.08, "BIDC_Chrome")
    mb.add_quad((11.498, -2.46, Z_F2 + 1.12), (11.498, 0.36, Z_F2 + 1.12), (11.498, 0.36, Z_F2 + 2.04), (11.498, -2.46, Z_F2 + 2.04), "BIDC_Mirror")
    mb.add_box(11.47, 11.55, -2.35, 0.25, Z_F2 + 2.14, Z_F2 + 2.22, "BIDC_LightEmit")
    mb.add_box(14.80, 17.24, -1.14, -1.08, Z_F2 + 0.30, Z_F2 + 1.98, "BIDC_StallCharcoal")
    add_commercial_toilet(mb, 17.22, -2.25, Z_F2 + 0.002, facing="-x")
    mb.add_cyl(17.16, -2.75, 0.018, -1.75, Z_F2 + 0.88, "BIDC_Chrome", segs=10, axis="y")
    mb.add_cyl(15.65, 17.05, 0.018, -3.35, Z_F2 + 0.88, "BIDC_Chrome", segs=10, axis="x")

    # 241 PESC Purdue Engineering Student Council Collaboration Suite (X=11.5..17.2, Y=3.4..15.3 — 100% populated F2!)
    mb.add_box(13.50, 15.10, 6.80, 10.60, Z_F2 + 0.72, Z_F2 + 0.77, "BIDC_ReclaimedOak")
    for ty in (7.4, 8.7, 10.0): mb.add_cyl(14.30, ty, 0.08, Z_F2 + 0.002, Z_F2 + 0.718, "BIDC_Chrome", segs=10)
    for cy in (7.5, 8.7, 9.9):
        add_mesh_office_chair(mb, 13.00, cy, Z_F2 + 0.002, facing="+x", seat_mat="BIDC_LimeAccent")
        add_mesh_office_chair(mb, 15.60, cy, Z_F2 + 0.002, facing="-x", seat_mat="BIDC_LimeAccent")
    mb.add_box(12.20, 16.20, 13.60, 14.50, Z_F2 + 0.72, Z_F2 + 0.77, "BIDC_WhiteLaminate")
    for lx in (12.35, 16.05):
        for ly in (13.70, 14.40): mb.add_cyl(lx, ly, 0.025, Z_F2 + 0.002, Z_F2 + 0.718, "BIDC_Charcoal", segs=8)
    for cx in (13.3, 15.1):
        add_mesh_office_chair(mb, cx, 13.10, Z_F2 + 0.002, facing="+y", seat_mat="BIDC_SofaMagenta")

    # =========================================================================
    # 9. ICONIC CIRCULAR ACOUSTIC CEILING CLOUD, GIANT SPIRAL HVAC DUCTS & LEDS ON mb_roof!
    #    (Placed on mb_roof so 2F architectural cutaway hides roof & ducts cleanly!)
    # =========================================================================
    # Signature BIDC Circular Grey Acoustic Soffit Cloud (R=5.2m around 203 Design Studio & Atrium, shive_n17/22!)
    mb_roof.add_cyl(-9.40, -4.60, 4.60, 8.42, 8.72, "BIDC_AcousticGrey", segs=36, smooth=True)
    for k in range(10):
        a = 2.0 * math.pi * k / 10.0
        lx, ly = -9.40 + 3.45 * math.cos(a), -4.60 + 3.45 * math.sin(a)
        mb_roof.add_cyl(lx, ly, 0.14, 8.395, 8.418, "BIDC_LightEmit", segs=12)
    # Second circular acoustic soffit cloud over 2H01 South Lounge!
    mb_roof.add_cyl(-2.00, -12.40, 3.80, 8.42, 8.72, "BIDC_AcousticGrey", segs=32, smooth=True)
    for k in range(8):
        a = 2.0 * math.pi * k / 8.0
        mb_roof.add_cyl(-2.00 + 2.75 * math.cos(a), -12.40 + 2.75 * math.sin(a), 0.14, 8.395, 8.418, "BIDC_LightEmit", segs=12)
    # Giant Silver Galvanized Spiral HVAC Ducts cleanly above acoustic clouds (Z = 8.80..9.40 < 9.55 roof!)
    mb_roof.add_cyl(-16.5, 16.5, 0.30, -10.80, 9.10, "BIDC_GalvDuct", segs=18, axis="x", smooth=True)
    mb_roof.add_cyl(-16.5, 16.5, 0.30, 3.60, 9.10, "BIDC_GalvDuct", segs=18, axis="x", smooth=True)
    mb_roof.add_cyl(-13.8, -14.8, 0.26, 5.20, 9.12, "BIDC_GalvDuct", segs=16, axis="y", smooth=True)
    mb_roof.add_cyl(7.6, -14.8, 0.26, 14.20, 9.12, "BIDC_GalvDuct", segs=16, axis="y", smooth=True)
    # Suspended crisp white linear LED light bars throughout 203, 2H01, 229 & paired parallel fixtures in 222 Ops!
    for (lx, ly) in [(-11.8, -4.6), (-11.8, 1.6), (-4.2, -12.4), (2.8, -12.4), (7.9, 6.2), (7.9, 10.2), (14.4, -7.2), (14.4, -10.8)]:
        mb_roof.add_box(lx - 1.40, lx + 1.40, ly - 0.08, ly + 0.08, 7.92, 7.98, "BIDC_LightEmit")
