"""Reusable articulated makerspace machinery, CAD/Haas simulators, modular lounge pods, hollow sinks & toilets for BIDC."""
import math
from bidc_core import add_beveled_box


def add_haas_cnc_mill(mb, cx, cy, z0, facing="-y"):
    """Iconic Haas VF-2 / Mini Mill CNC enclosure w/ white cabinet, red HAAS accent stripe, clear view window & control pendant!"""
    # Base steel plinth & enclosure body (1.8m x 1.3m x 2.25m)
    mb.add_box(cx - 0.88, cx + 0.88, cy - 0.62, cy + 0.62, z0, z0 + 0.84, "BIDC_Charcoal")
    mb.add_box(cx - 0.90, cx + 0.90, cy - 0.64, cy + 0.64, z0 + 0.842, z0 + 2.08, "BIDC_WhiteLaminate")
    mb.add_box(cx - 0.90, cx + 0.90, cy - 0.64, cy + 0.64, z0 + 2.085, z0 + 2.24, "BIDC_HaasRed")
    # Recessed dark machining bay window on front face + Haas control pendant on right
    yf = cy - 0.645 if facing == "-y" else cy + 0.645
    y0, y1 = (yf - 0.03, yf) if facing == "-y" else (yf, yf + 0.03)
    mb.add_box(cx - 0.56, cx + 0.44, y0, y1, z0 + 0.98, z0 + 1.88, "BIDC_Charcoal")
    py0, py1 = (y0 - 0.08, y0 - 0.002) if facing == "-y" else (y1 + 0.002, y1 + 0.08)
    mb.add_box(cx + 0.56, cx + 0.86, py0, py1, z0 + 1.12, z0 + 1.72, "BIDC_SilverACM")
    yq = (py0 - 0.004) if facing == "-y" else (py1 + 0.004)
    if facing == "-y":
        mb.add_quad((cx + 0.58, yq, z0 + 1.15), (cx + 0.84, yq, z0 + 1.15), (cx + 0.84, yq, z0 + 1.69), (cx + 0.58, yq, z0 + 1.69), "BIDC_Tex_HaasSim")
    else:
        mb.add_quad((cx + 0.84, yq, z0 + 1.15), (cx + 0.58, yq, z0 + 1.15), (cx + 0.58, yq, z0 + 1.69), (cx + 0.84, yq, z0 + 1.69), "BIDC_Tex_HaasSim")


def add_table_saw(mb, cx, cy, z0):
    """Iconic Delta Unisaw cabinet table saw w/ cast-iron deck, outfeed wing, rip fence & blade guard (shive_n33!)."""
    mb.add_box(cx - 0.42, cx + 0.42, cy - 0.42, cy + 0.42, z0, z0 + 0.84, "BIDC_Charcoal")
    mb.add_box(cx - 1.15, cx + 1.15, cy - 0.55, cy + 0.55, z0 + 0.842, z0 + 0.89, "BIDC_Stainless")
    mb.add_box(cx - 1.15, cx + 1.15, cy - 0.62, cy - 0.555, z0 + 0.845, z0 + 0.885, "BIDC_Chrome")  # Fence rail
    mb.add_box(cx + 0.24, cx + 0.34, cy - 0.55, cy + 0.55, z0 + 0.892, z0 + 0.99, "BIDC_SafetyYellow")  # Rip fence
    mb.add_box(cx - 0.02, cx + 0.02, cy - 0.14, cy + 0.14, z0 + 0.892, z0 + 1.01, "BIDC_HaasRed")  # Blade guard
    for lx in (-1.08, 1.08):
        for ly in (-0.48, 0.48):
            mb.add_cyl(cx + lx, cy + ly, 0.022, z0, z0 + 0.84, "BIDC_Charcoal", segs=8)


def add_tool_chest_bench(mb, cx, cy, z0):
    """Blue rolling multi-drawer steel tool chest workbench w/ butcher-block oak top & vise (shive_n33!)."""
    mb.add_box(cx - 0.88, cx + 0.88, cy - 0.44, cy + 0.44, z0 + 0.10, z0 + 0.88, "BIDC_ToolBlue")
    for lx in (-0.78, 0.78):
        for ly in (-0.34, 0.34): mb.add_cyl(cx + lx, cy + ly, 0.048, z0, z0 + 0.098, "BIDC_Charcoal", segs=10)
    # 2 columns x 5 chrome drawer pulls on South & North faces
    for col_x in (cx - 0.44, cx + 0.44):
        for r in range(5):
            rz = z0 + 0.17 + r * 0.14
            mb.add_box(col_x - 0.34, col_x + 0.34, cy - 0.46, cy - 0.442, rz, rz + 0.022, "BIDC_Chrome")
            mb.add_box(col_x - 0.34, col_x + 0.34, cy + 0.442, cy + 0.46, rz, rz + 0.022, "BIDC_Chrome")
    mb.add_box(cx - 0.94, cx + 0.94, cy - 0.50, cy + 0.50, z0 + 0.882, z0 + 0.94, "BIDC_ReclaimedOak")
    mb.add_box(cx + 0.62, cx + 0.86, cy - 0.42, cy - 0.24, z0 + 0.942, z0 + 1.09, "BIDC_HaasRed")  # Bench vise!


def add_3d_printer_bay(mb, cx, cy, z0, count=3):
    """Articulated steel lab bench w/ recessed-chamber glazed Bambu X1E / Stratasys 3D printers & hollow flanged filament spools!"""
    w = count * 0.78 + 0.24
    hw = w * 0.5
    mb.add_box(cx - hw, cx + hw, cy - 0.42, cy + 0.42, z0 + 0.76, z0 + 0.81, "BIDC_WhiteLaminate")
    for lx in (-hw + 0.06, hw - 0.06):
        for ly in (-0.36, 0.36): mb.add_box(cx + lx - 0.025, cx + lx + 0.025, cy + ly - 0.025, cy + ly + 0.025, z0, z0 + 0.758, "BIDC_Charcoal")
    for k in range(count):
        px = cx - hw + 0.50 + k * 0.78
        # Open-front enclosure housing (base, top, back, left & right walls) revealing real interior print chamber!
        mb.add_box(px - 0.24, px + 0.24, cy - 0.24, cy + 0.24, z0 + 0.812, z0 + 0.90, "BIDC_SilverACM")   # Base
        mb.add_box(px - 0.24, px + 0.24, cy - 0.24, cy + 0.24, z0 + 1.29, z0 + 1.36, "BIDC_SilverACM")    # Top header
        mb.add_box(px - 0.24, px + 0.24, cy + 0.14, cy + 0.24, z0 + 0.902, z0 + 1.288, "BIDC_Charcoal")   # Back chamber wall
        mb.add_box(px - 0.24, px - 0.19, cy - 0.24, cy + 0.138, z0 + 0.902, z0 + 1.288, "BIDC_SilverACM") # Left frame
        mb.add_box(px + 0.19, px + 0.24, cy - 0.24, cy + 0.138, z0 + 0.902, z0 + 1.288, "BIDC_SilverACM") # Right frame
        # Interior print bed build plate, twin chrome Z-rods, X-gantry & bright extruder head!
        mb.add_box(px - 0.14, px + 0.14, cy - 0.14, cy + 0.08, z0 + 0.94, z0 + 0.965, "BIDC_AnodizedMullion")
        mb.add_box(px - 0.06, px + 0.06, cy - 0.08, cy + 0.02, z0 + 0.968, z0 + 1.04, "BIDC_TurquoiseWall" if k % 2 == 0 else "BIDC_GoldOttoman")
        mb.add_cyl(px - 0.16, cy + 0.06, 0.009, z0 + 0.905, z0 + 1.285, "BIDC_Chrome", segs=8)
        mb.add_cyl(px + 0.16, cy + 0.06, 0.009, z0 + 0.905, z0 + 1.285, "BIDC_Chrome", segs=8)
        mb.add_box(px - 0.18, px + 0.18, cy - 0.05, cy - 0.01, z0 + 1.18, z0 + 1.21, "BIDC_Chrome")       # X-gantry
        mb.add_box(px - 0.045, px + 0.045, cy - 0.07, cy + 0.01, z0 + 1.12, z0 + 1.178, "BIDC_HaasRed")   # Extruder toolhead!
        # Single-sheet glass front chamber door + vertical chrome handle + LED status strip!
        mb.add_quad((px - 0.185, cy - 0.242, z0 + 0.908), (px + 0.185, cy - 0.242, z0 + 0.908),
                    (px + 0.185, cy - 0.242, z0 + 1.282), (px - 0.185, cy - 0.242, z0 + 1.282), "BIDC_Glass")
        mb.add_box(px + 0.145, px + 0.168, cy - 0.262, cy - 0.246, z0 + 1.04, z0 + 1.16, "BIDC_Chrome")
        mb.add_box(px - 0.15, px + 0.15, cy - 0.248, cy - 0.241, z0 + 1.305, z0 + 1.345, "BIDC_LightEmit")
        # Upright hollow flanged filament spool on rear chrome holder!
        fmat = "BIDC_TurquoiseWall" if k % 2 == 0 else "BIDC_MagentaAccent"
        mb.add_box(px - 0.02, px + 0.02, cy + 0.10, cy + 0.14, z0 + 1.362, z0 + 1.50, "BIDC_Chrome")      # Spool mast
        mb.add_cyl(px, cy + 0.00, 0.105, cy + 0.012, z0 + 1.48, "BIDC_Charcoal", segs=16, axis="y")       # Front flange
        mb.add_cyl(px, cy + 0.075, 0.105, cy + 0.087, z0 + 1.48, "BIDC_Charcoal", segs=16, axis="y")      # Rear flange
        mb.add_cyl(px, cy + 0.015, 0.088, cy + 0.072, z0 + 1.48, fmat, segs=16, axis="y")                 # Wound filament coil!
        mb.add_cyl(px, cy - 0.004, 0.036, cy + 0.092, z0 + 1.48, "BIDC_SilverACM", segs=12, axis="y")     # Center axle hub!


def add_mesh_office_chair(mb, cx, cy, z0, facing="-y", seat_mat="BIDC_LimeAccent"):
    """Ergonomic white-frame 5-star caster mesh studio chair w/ rear spine post (shive_n20/22/29!)."""
    ang = {"+y": 0.0, "-y": math.pi, "+x": -math.pi * 0.5, "-x": math.pi * 0.5}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    def pt(lx, ly, lz): return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z0 + lz)
    mb.add_cyl(cx, cy, 0.026, z0 + 0.06, z0 + 0.44, "BIDC_Chrome", segs=8)
    for k in range(5):
        a = k * 2.0 * math.pi / 5.0
        px, py = cx + 0.24 * math.cos(a), cy + 0.24 * math.sin(a)
        mb.add_cyl(px, py, 0.022, z0, z0 + 0.055, "BIDC_Charcoal", segs=6)
        mb.add_quad((cx, cy, z0 + 0.06), (px, py, z0 + 0.055), (px, py, z0 + 0.085), (cx, cy, z0 + 0.095), "BIDC_SilverACM")
    add_beveled_box(mb, cx - 0.22, cx + 0.22, cy - 0.22, cy + 0.22, z0 + 0.44, z0 + 0.50, 0.022, seat_mat)
    # Flush rear white spine connecting seat cleanly to curved mesh backrest
    for lx in (-0.11, 0.11):
        p = pt(lx, -0.235, 0.0)
        mb.add_cyl(p[0], p[1], 0.014, z0 + 0.46, z0 + 0.78, "BIDC_WhiteLaminate", segs=6)
    for k in range(5):
        a0, a1 = -0.62 + 1.24 * (k / 5.0), -0.62 + 1.24 * ((k + 1) / 5.0)
        x0, y0 = 0.28 * math.sin(a0), -0.20 + 0.28 * (1 - math.cos(a0)) * 0.35
        x1, y1 = 0.28 * math.sin(a1), -0.20 + 0.28 * (1 - math.cos(a1)) * 0.35
        t = 0.030
        mb.add_quad(pt(x0, y0, 0.56), pt(x1, y1, 0.56), pt(x1, y1, 0.94), pt(x0, y0, 0.94), "BIDC_SilverACM")
        mb.add_quad(pt(x1, y1 - t, 0.56), pt(x0, y0 - t, 0.56), pt(x0, y0 - t, 0.94), pt(x1, y1 - t, 0.94), "BIDC_WhiteLaminate")
        mb.add_quad(pt(x0, y0, 0.94), pt(x1, y1, 0.94), pt(x1, y1 - t, 0.94), pt(x0, y0 - t, 0.94), "BIDC_WhiteLaminate")


def add_haas_cad_bench(mb, cx, cy, z0):
    """Iconic BIDC 2F Design Studio CAD & Haas CNC Control Simulator bench (shive_n20!)."""
    mb.add_box(cx - 1.90, cx + 1.90, cy - 0.78, cy + 0.78, z0 + 0.72, z0 + 0.765, "BIDC_WhiteLaminate")
    for lx in (-1.80, 0.0, 1.80):
        for ly in (-0.68, 0.68): mb.add_cyl(cx + lx, cy + ly, 0.028, z0, z0 + 0.718, "BIDC_Charcoal", segs=8)
    # 2 Dual-Sided Haas CNC Control Simulator consoles in center + 2 Wide CAD Monitors flanking!
    for sx in (cx - 0.38, cx + 0.38):
        mb.add_box(sx - 0.26, sx + 0.26, cy - 0.14, cy + 0.14, z0 + 0.768, z0 + 1.44, "BIDC_SilverACM")
        mb.add_quad((sx - 0.24, cy - 0.144, z0 + 0.80), (sx + 0.24, cy - 0.144, z0 + 0.80), (sx + 0.24, cy - 0.144, z0 + 1.40), (sx - 0.24, cy - 0.144, z0 + 1.40), "BIDC_Tex_HaasSim")
        mb.add_quad((sx + 0.24, cy + 0.144, z0 + 0.80), (sx - 0.24, cy + 0.144, z0 + 0.80), (sx - 0.24, cy + 0.144, z0 + 1.40), (sx + 0.24, cy + 0.144, z0 + 1.40), "BIDC_Tex_HaasSim")
    for mx in (cx - 1.28, cx + 1.28):
        for sy, face in [(-0.22, -1), (0.22, +1)]:
            mb.add_box(mx - 0.12, mx + 0.12, cy + sy - 0.08, cy + sy + 0.08, z0 + 0.768, z0 + 0.788, "BIDC_WhiteLaminate")
            mb.add_cyl(mx, cy + sy, 0.022, z0 + 0.79, z0 + 0.96, "BIDC_WhiteLaminate", segs=8)
            mb.add_box(mx - 0.36, mx + 0.36, cy + sy - 0.025, cy + sy + 0.025, z0 + 0.962, z0 + 1.38, "BIDC_Charcoal")
            yq = cy + sy + face * 0.028
            if face < 0:
                mb.add_quad((mx - 0.34, yq, z0 + 0.98), (mx + 0.34, yq, z0 + 0.98), (mx + 0.34, yq, z0 + 1.36), (mx - 0.34, yq, z0 + 1.36), "BIDC_Tex_CADScreen")
            else:
                mb.add_quad((mx + 0.34, yq, z0 + 0.98), (mx - 0.34, yq, z0 + 0.98), (mx - 0.34, yq, z0 + 1.36), (mx + 0.34, yq, z0 + 1.36), "BIDC_Tex_CADScreen")
            mb.add_box(mx - 0.20, mx + 0.20, cy + sy + face * 0.24 - 0.07, cy + sy + face * 0.24 + 0.07, z0 + 0.768, z0 + 0.786, "BIDC_Charcoal")
        add_mesh_office_chair(mb, mx, cy - 1.05, z0, facing="+y", seat_mat="BIDC_LimeAccent")
        add_mesh_office_chair(mb, mx, cy + 1.05, z0, facing="-y", seat_mat="BIDC_LimeAccent")


def add_modular_lounge_sofa(mb, cx, cy, z0, length=2.4, facing="+y", cushion_mat="BIDC_SofaTurquoise"):
    """Smooth-beveled modern turquoise/magenta modular banquette sofa w/ charcoal plinth & wraparound counter (shive_n17!)."""
    hl = length * 0.5
    add_beveled_box(mb, cx - hl, cx + hl, cy - 0.42, cy + 0.42, z0, z0 + 0.28, 0.02, "BIDC_SofaCharcoal")
    add_beveled_box(mb, cx - hl + 0.02, cx + hl - 0.02, cy - 0.40, cy + 0.40, z0 + 0.282, z0 + 0.46, 0.04, cushion_mat)
    yb0, yb1 = (cy - 0.42, cy - 0.16) if facing == "+y" else (cy + 0.16, cy + 0.42)
    add_beveled_box(mb, cx - hl, cx + hl, yb0, yb1, z0 + 0.462, z0 + 0.88, 0.05, cushion_mat)
    # Sleek silver wraparound laptop ledge behind backrest (exact shive_n17!)
    yl0, yl1 = (cy - 0.76, cy - 0.43) if facing == "+y" else (cy + 0.43, cy + 0.76)
    mb.add_box(cx - hl, cx + hl, yl0, yl1, z0 + 0.96, z0 + 1.01, "BIDC_SilverACM")
    mb.add_box(cx - hl, cx + hl, yb0 - 0.04 if facing == "+y" else yb1 + 0.01, yb0 - 0.01 if facing == "+y" else yb1 + 0.04, z0, z0 + 0.958, "BIDC_SilverACM")


def add_recessed_sink(mb, cx, cy, z_top, facing="+y", mat="BIDC_Porcelain", hx=0.25, hy=0.165, depth=0.15):
    """Genuine recessed hollow undermount sink basin w/ 4 inner walls, dark chrome drain & curved faucet (0 SAT!)."""
    dx, dy = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}[facing]
    t, zb = 0.014, z_top - depth
    mb.add_box(cx - hx, cx + hx, cy - hy, cy + hy, zb, zb + t, mat)
    mb.add_box(cx - hx, cx - hx + t, cy - hy, cy + hy, zb + t + 0.001, z_top - 0.002, mat)
    mb.add_box(cx + hx - t, cx + hx, cy - hy, cy + hy, zb + t + 0.001, z_top - 0.002, mat)
    mb.add_box(cx - hx + t + 0.001, cx + hx - t - 0.001, cy - hy, cy - hy + t, zb + t + 0.001, z_top - 0.002, mat)
    mb.add_box(cx - hx + t + 0.001, cx + hx - t - 0.001, cy + hy - t, cy + hy, zb + t + 0.001, z_top - 0.002, mat)
    mb.add_cyl(cx, cy, 0.036, zb + t + 0.001, zb + t + 0.006, "BIDC_Chrome", segs=16)
    mb.add_cyl(cx, cy, 0.022, zb + t + 0.006, zb + t + 0.009, "BIDC_Charcoal", segs=14)
    fx, fy = cx - dx * (hy + 0.065), cy - dy * (hy + 0.065)
    mb.add_cyl(fx, fy, 0.024, z_top + 0.001, z_top + 0.022, "BIDC_Chrome", segs=12)  # Faucet escutcheon base
    mb.add_cyl(fx, fy, 0.017, z_top + 0.023, z_top + 0.19, "BIDC_Chrome", segs=12)   # Bold chrome riser
    if abs(dx) > 0.5:
        u0, u1 = (fx - 0.016, fx + dx * 0.175) if dx > 0 else (fx + dx * 0.175, fx + 0.016)
        mb.add_box(u0, u1, fy - 0.016, fy + 0.016, z_top + 0.192, z_top + 0.222, "BIDC_Chrome")
    else:
        v0, v1 = (fy - 0.016, fy + dy * 0.175) if dy > 0 else (fy + dy * 0.175, fy + 0.016)
        mb.add_box(fx - 0.016, fx + 0.016, v0, v1, z_top + 0.192, z_top + 0.222, "BIDC_Chrome")
    mb.add_cyl(fx + dx * 0.155, fy + dy * 0.155, 0.014, z_top + 0.13, z_top + 0.19, "BIDC_Chrome", segs=10)


def add_commercial_toilet(mb, cx, cy, z0, facing="-x"):
    """Smooth sculpted white porcelain wall/floor commercial toilet w/ chrome Sloan flushometer (0 SAT!)."""
    dx, dy = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}[facing]
    bx, by = cx + dx * 0.34, cy + dy * 0.34
    mb.add_lathe(bx, by, [(z0, 0.11), (z0 + 0.18, 0.095), (z0 + 0.35, 0.18), (z0 + 0.41, 0.19)], "BIDC_Porcelain", segs=18, smooth=True)
    mb.add_lathe(bx, by, [(z0 + 0.41, 0.195), (z0 + 0.44, 0.18)], "BIDC_Porcelain", segs=18, smooth=True)
    # Commercial chrome Sloan flushometer valve + vertical pipe cleanly clear of rear grab bar!
    fx, fy = cx + dx * 0.12, cy + dy * 0.12
    mb.add_cyl(fx, fy, 0.018, z0 + 0.42, z0 + 0.72, "BIDC_Chrome", segs=10)
    mb.add_cyl(fx, fy, 0.036, z0 + 0.68, z0 + 0.76, "BIDC_Chrome", segs=10)
