# Lawson Hall second pass, part 1: materials, GIS ring, facade wall runs, punched windows, copings, roof deck.
# All heights above local grade (see facade_schedule.md). Faces are emitted wound inward; L.flush flips them.
import math
L = None   # set by the main builder

T = 0.40          # wall thickness
L1, L2, L3 = 0.90, 5.10, 10.00
RING = [(-15.553, -42.494), (-15.505, -19.360), (-13.326, -19.353), (-13.304, -10.121), (-13.209, 40.611),
        (-3.008, 40.591), (-3.005, 42.268), (0.960, 42.249), (0.952, 40.584), (14.792, 40.547), (14.778, 35.503),
        (15.011, 35.476), (14.943, -0.726),
        (15.303, -1.541), (15.506, -2.105), (15.704, -2.655), (15.906, -3.215), (16.083, -3.838), (16.233, -4.398),
        (16.377, -4.973), (16.517, -5.623), (16.634, -6.252), (16.742, -6.964), (16.823, -7.609), (16.891, -8.348),
        (16.923, -8.759), (16.962, -9.510), (16.955, -10.032), (16.958, -10.577), (16.871, -12.117), (16.792, -12.874),
        (16.687, -13.587), (16.621, -14.085), (16.502, -14.711), (16.267, -15.734), (16.014, -16.655), (15.779, -17.394),
        (15.533, -18.084), (15.273, -18.756), (15.006, -19.379),
        (14.913, -19.590), (14.884, -31.891), (14.661, -31.902), (14.657, -33.889), (13.803, -33.032), (11.553, -35.188),
        (13.567, -37.217), (9.526, -41.257), (7.506, -39.221), (5.336, -41.471), (6.190, -42.329), (4.206, -42.325),
        (4.200, -42.543)]
T1, T2, T3, T4 = (14.66, -32.47), (9.04, -32.47), (4.79, -36.70), (4.79, -42.327)
# SE frame (diagonal recess line through GIS points 49 and 44)
SE_O = (5.3355, -41.4717); SE_T = (0.7085, 0.7062); SE_N = (0.7062, -0.7085)   # SE_N points outward (SE)

def se(u, n):
    return (SE_O[0] + SE_T[0] * u + SE_N[0] * n, SE_O[1] + SE_T[1] * u + SE_N[1] * n)

EF = se(10.075, 3.1); SF = se(1.90, 3.1)

def make_mats():
    P = "LWSN_SP_"; M = {}
    M["brick"] = L.mat_brick(P + "Brick", (0.22, 0.066, 0.040), (0.17, 0.052, 0.033), (0.42, 0.40, 0.37), 0.2033, 0.0677, 0.008)
    M["stone"] = L.mat_plain(P + "CastStone", (0.58, 0.52, 0.41), 0.7, 0.0, 0.08, 4.0)
    M["ashlar"] = L.mat_brick(P + "Ashlar", (0.58, 0.51, 0.39), (0.55, 0.485, 0.37), (0.46, 0.41, 0.33), 1.6, 1.15, 0.012, 0.7)
    M["ashlar2"] = L.mat_brick(P + "AshlarStack", (0.58, 0.51, 0.39), (0.55, 0.485, 0.37), (0.46, 0.41, 0.33), 1.5, 1.35, 0.012, 0.7, offset=0.0)
    M["precast"] = L.mat_brick(P + "Precast", (0.58, 0.54, 0.46), (0.56, 0.52, 0.44), (0.45, 0.42, 0.36), 3.0, 1.5, 0.010, 0.75, offset=0.0)
    M["coping"] = L.mat_plain(P + "Coping", (0.60, 0.60, 0.58), 0.45, 0.3)
    M["frame"] = L.mat_plain(P + "Frame", (0.62, 0.63, 0.64), 0.35, 0.5)
    M["mullion"] = M["frame"]
    M["glass"] = L.mat_glass(P + "Glass", tint=(0.11, 0.13, 0.15), refl=(0.34, 0.39, 0.44), mixbase=0.48)
    M["cwglass"] = L.mat_glass(P + "CurtainGlass", tint=(0.06, 0.08, 0.10), refl=(0.32, 0.40, 0.47), mixbase=0.55)
    M["spandrel"] = L.mat_plain(P + "Spandrel", (0.10, 0.13, 0.16), 0.25, 0.2)
    M["blind"] = L.mat_plain(P + "Blind", (0.78, 0.78, 0.75), 0.8)
    M["curtain"] = L.mat_plain(P + "Curtain", (0.85, 0.84, 0.80), 0.9)
    M["roof"] = L.mat_plain(P + "RoofMembrane", (0.33, 0.33, 0.32), 0.85, 0.0, 0.1, 0.5)
    M["ceiling"] = L.mat_plain(P + "Ceiling", (0.70, 0.70, 0.68), 0.9)
    M["floor"] = L.mat_plain(P + "Floor", (0.45, 0.44, 0.42), 0.7)
    M["paving"] = L.mat_plain(P + "Paving", (0.60, 0.58, 0.53), 0.8, 0.0, 0.1, 2.0)
    M["concrete"] = L.mat_plain(P + "Concrete", (0.55, 0.54, 0.51), 0.85, 0.0, 0.1, 1.5)
    M["grass"] = L.mat_plain(P + "Grass", (0.12, 0.18, 0.06), 0.95, 0.0, 0.25, 0.8)
    M["metal"] = L.mat_plain(P + "Metal", (0.72, 0.73, 0.74), 0.3, 0.85)
    M["light"] = L.mat_emit(P + "Downlight", (1.0, 0.9, 0.75), 4.0)
    M["lantern"] = L.mat_emit(P + "Lantern", (1.0, 0.85, 0.6), 2.0)
    M["dark"] = L.mat_plain(P + "DarkVoid", (0.03, 0.03, 0.035), 0.9)
    M["soil"] = L.mat_plain(P + "Soil", (0.12, 0.09, 0.06), 0.95)
    return M

def brick_fn(water=1.2, stone_u=None):
    """Brick facade zones: stone water table, stone belt 3.9-4.7, optional stone u-range (u0, u1, zmax)."""
    def f(u, z):
        if stone_u and stone_u[0] <= u <= stone_u[1] and z <= stone_u[2]:
            return "stone"
        return "stone" if (z < water or 3.9 <= z < 4.7) else "brick"
    return f

def stone_fn(u, z):
    return "stone"

def drip(F, u0=0.0, u1=None):
    L.fbox(L.A("stone"), F, u0, F.L if u1 is None else u1, 4.62, 4.70, -0.06, 0.0)

class Win:
    """Collects openings for one wall run and builds the windows."""
    def __init__(self, F, salt):
        self.F = F; self.ops = []; self.salt = salt; self.i = 0
    def pw(self, uc, zb, zt, w=1.08, cols=1, transoms=(), sill=True, blind=True, curtain=False, glass="glass"):
        u0, u1 = uc - w / 2, uc + w / 2
        self.ops.append((u0, u1, zb, zt)); self.i += 1
        L.window(self.F, u0, u1, zb, zt, cols, transoms, sill=sill, glass=glass, curtain=curtain,
                 blind=L.blind_frac(self.i, self.salt) if blind else None)
    def surround(self, uc, zb, zt, w, s=0.22, proj=0.05):
        F = self.F; a = L.A("stone"); u0, u1 = uc - w / 2, uc + w / 2
        L.fbox(a, F, u0 - s, u1 + s, zb - s, zb, -proj, 0.02)
        L.fbox(a, F, u0 - s, u1 + s, zt, zt + s, -proj, 0.02)
        L.fbox(a, F, u0 - s, u0, zb, zt, -proj, 0.02, top=False, bottom=False)
        L.fbox(a, F, u1, u1 + s, zb, zt, -proj, 0.02, top=False, bottom=False)
    def wall(self, z0, z1, fn, zb=(1.2, 3.9, 4.7), ub=(), thick=T):
        L.wall_run(self.F, z0, z1, self.ops, thick, fn, zbreaks=zb, ubreaks=ub)

def run_y(F, Y): return F.u_of_y(Y)
def run_x(F, X): return F.u_of_x(X)

def build(REP):
    R = RING; F = L.Frame
    # ---------------- west face (GIS 3->4, plus 2->3 south part), L2/L3 19 bays at 3.158 m
    Fw = F(R[3], R[4]); Fw2 = F(R[2], R[3])
    w = Win(Fw, 3); w2 = Win(Fw2, 4)
    for k in range(19):
        Y = 39.75 - 3.158 * k
        ww = w if Y > -10.121 + 0.6 else w2
        for zb, zt in ((5.95, 7.90), (10.75, 12.70)):
            ww.pw(run_y(ww.F, Y), zb, zt)
    for Y in (39.1, 36.3, 33.4, 30.3, 27.3, 24.4, 21.4, 17.8, 2.0, -1.0, -4.4, -7.3, -10.7, -13.4, -16.2):
        ww = w if Y > -10.121 + 0.6 else w2
        ww.pw(run_y(ww.F, Y), 1.6, 3.75)
    # west porch entrance doors (porch built in part 3)
    w.ops.append((run_y(Fw, 5.3), run_y(Fw, 7.7), L1, 3.45))
    L.window(Fw, run_y(Fw, 5.3), run_y(Fw, 7.7), L1, 3.45, cols=2, transoms=(3.0,), sill=False, depth=0.20)
    w.wall(0, 15.85, brick_fn()); w2.wall(0, 15.85, brick_fn())
    drip(Fw); drip(Fw2)
    # ---------------- SW block west face (0->1): stair slot, vestibule doors behind the SW vestibule
    F0 = F(R[0], R[1]); w0 = Win(F0, 5)
    w0.pw(run_y(F0, -22.7), 2.0, 14.2, w=1.2, transoms=(4.9, 5.3, 9.8, 10.2), blind=False)
    for a, b in ((-29.6, -28.0), (-31.6, -30.0)):
        w0.ops.append((run_y(F0, a), run_y(F0, b), L1, 3.4))
        L.window(F0, run_y(F0, a), run_y(F0, b), L1, 3.4, cols=2, sill=False, depth=0.20)
    w0.wall(0, 15.85, brick_fn()); drip(F0)
    F1 = F(R[1], R[2]); Win(F1, 6).wall(0, 15.85, brick_fn()); drip(F1)
    # ---------------- north face: west part (4->5, parapet 15.85) and east part (5->9, parapet 16.1)
    Fn1 = F(R[4], R[5]); n1 = Win(Fn1, 7)
    for X in (-10.95, -5.45):
        n1.pw(run_x(Fn1, X), 1.6, 3.75)
    for X in (-10.5, -9.3):
        n1.pw(run_x(Fn1, X), 10.75, 12.70)
    n1.wall(0, 15.85, brick_fn()); drip(Fn1)
    Fn2 = F(R[5], R[9]); n2 = Win(Fn2, 8)
    for X in (-2.41, 0.57, 3.54):
        n2.pw(run_x(Fn2, X), 1.6, 3.75)
    n2.ops.append((run_x(Fn2, -1.42), run_x(Fn2, -0.42), L1, 3.2))           # exit door to the north landing
    L.window(Fn2, run_x(Fn2, -1.42), run_x(Fn2, -0.42), L1, 3.2, transoms=(2.75,), sill=False, depth=0.22, glass="glass")
    n2.ops.append((run_x(Fn2, 5.3), run_x(Fn2, 7.1), L1, 3.5))               # behind the north vestibule
    n2.pw(run_x(Fn2, 1.95), 5.95, 7.90, w=1.9, cols=2)
    n2.pw(run_x(Fn2, 2.6), 10.75, 12.70, w=3.2, cols=2)
    us = run_x(Fn2, 8.6)
    n2.wall(0, 16.1, brick_fn(stone_u=(us, 99.0, 99.0)), ub=(us,)); drip(Fn2, 0.0, us)
    # ---------------- NE stair tower (stone): 9->10 east face with a slot, 10->11 jog
    F9 = F(R[9], R[10]); s9 = Win(F9, 9)
    s9.pw(run_y(F9, 38.0), 1.5, 14.5, w=0.6, transoms=(4.9, 9.8), blind=False, sill=False)
    s9.wall(0, 16.1, stone_fn, zb=()); F10 = F(R[10], R[11]); Win(F10, 10).wall(0, 16.1, stone_fn, zb=())
    # ---------------- east face (11->12): 11 bays L2/L3, 8 wide L1 windows in stone surrounds
    Fe = F(R[11], R[12]); e = Win(Fe, 11)
    for k in range(11):
        Y = 32.6 - 3.1 * k
        e.pw(run_y(Fe, Y), 5.95, 7.90); e.pw(run_y(Fe, Y), 10.75, 12.70)
    for j in range(8):
        uc = run_y(Fe, 33.0 - 4.57 * j)
        e.pw(uc, 1.0, 3.9, w=2.9, cols=3, transoms=(3.25,), sill=False)
        e.surround(uc, 1.0, 3.9, 2.9)
    e.wall(0, 15.85, brick_fn()); drip(Fe)
    # ---------------- SE brick block (40->41 east face, 41->42 jog, 42->43 lower + L3 piece)
    F40 = F(R[40], R[41]); Win(F40, 12).wall(0, 16.15, brick_fn()); drip(F40)
    for z in (7.6, 10.7, 13.7):
        uc = run_y(F40, -25.7)
        L.fbox(L.A("stone"), F40, uc - 1.2, uc + 1.2, z - 0.225, z + 0.225, -0.04, 0.0)
    F41 = F(R[41], R[42]); Win(F41, 13).wall(0, 16.15, brick_fn())
    F42 = F(R[42], R[43]); Win(F42, 14).wall(0, 10.25, brick_fn()); drip(F42)
    F42b = F(R[42], T1); Win(F42b, 15).wall(10.0, 16.15, brick_fn(), zb=())
    # terrace north wall T1->T2 and lounge east wall T3->T4 (window), L3 piece T4->51
    Ft = F(T1, T2); Win(Ft, 16).wall(10.0, 16.15, brick_fn(), zb=())
    Fl = F(T3, T4); lw = Win(Fl, 17)
    lw.ops.append((0.85, 4.75, 10.6, 13.6))
    L.window(Fl, 0.85, 4.75, 10.6, 13.6, cols=4, transoms=(11.8, 12.7))
    lw.wall(10.0, 15.85, brick_fn(), zb=())
    F50 = F(R[50], R[51]); Win(F50, 18).wall(0, 10.25, brick_fn()); drip(F50)
    F50b = F(T4, R[51]); Win(F50b, 19).wall(10.0, 15.85, brick_fn(), zb=())
    F51 = F(R[51], R[52]); Win(F51, 20).wall(0, 15.85, brick_fn())
    # ---------------- south face (52->0): L2 punched windows, L1 storefronts in a stone frame zone; bow opening
    Fs = F(R[52], R[0]); s = Win(Fs, 21)
    for X in (2.5, -0.45, -3.4, -6.35, -9.3, -12.25, -14.45):
        s.pw(run_x(Fs, X), 5.95, 7.75)
    for a, b in ((-8.55, -6.10), (-5.20, -2.35)):
        ua, ub = sorted((run_x(Fs, a), run_x(Fs, b)))     # Fs runs east->west: u grows as x falls
        s.ops.append((ua, ub, 1.1, 3.9))
        L.window(Fs, ua, ub, 1.1, 3.9, cols=3, transoms=(3.3,), sill=False, blind=L.blind_frac(int(-a), 22))
    s.ops.append((run_x(Fs, 0.3), run_x(Fs, -10.6), 10.20, 14.55))         # L3 bow bay (part 2)
    sz = (run_x(Fs, -1.4), run_x(Fs, -9.85), 4.7)
    s.wall(0, 15.85, brick_fn(1.5, stone_u=sz), zb=(1.5, 3.9, 4.7), ub=sz[:2]); drip(Fs)
    # ---------------- copings (mitred sweeps; outward = left of travel on the clockwise ring)
    def cop(path, zt):
        prof = [(0.06, zt - 0.10), (0.06, zt + 0.03), (-(T + 0.05), zt + 0.03), (-(T + 0.05), zt - 0.10)]
        L.sweep_profile(L.A("coping"), path, prof)
    cop([T3, T4, R[51], R[52], R[0], R[1], R[2], R[3], R[4], R[5]], 15.85)
    cop([R[5], R[9], R[10], R[11]], 16.1)
    cop([R[11]] + R[12:41], 15.85)
    cop([R[40], R[41], R[42], T1, T2], 16.15)
    # ---------------- roof deck, L1 plinth
    roof = R[0:6] + R[8:43] + [T1, T2, T3, T4, R[51], R[52]]   # skip the north landing projection (6, 7)
    L.prism(L.A("ceiling"), L.cw(roof), 14.95, 15.08, side=False, top_key="roof")
    plinth = R[0:6] + R[8:44] + [EF, SF] + R[50:53]
    L.prism(L.A("floor"), L.cw(plinth), 0.0, L1, side=False, bottom=False)
    REP["notes"].append("part1 walls/windows/copings/roof built")
    return {"R": R, "EF": EF, "SF": SF, "se": se, "T": (T1, T2, T3, T4), "Fs": Fs, "Fw": Fw, "Fn2": Fn2, "F0": F0}
