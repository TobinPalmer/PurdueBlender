# Matched-view z-buffer preview of the dry-run mesh (no Blender): projects the mesh through a calibrated photo camera
# (reviewer cam JSON: cam, yaw/pitch/roll in rad, f_px, W, H) and draws material edges over the photo. Geometry check
# only; it is NOT a render and never counts as review evidence.
# Usage: python dry_match.py <mesh.json> <cam.json> <photo> <out_prefix> [scale=0.5] [roll_sign=1]
import sys, os, json, math
import numpy as np
from PIL import Image

MESH, CAM, PHOTO, OUTP = sys.argv[1:5]
SC = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
RS = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
sys.argv = [sys.argv[0], MESH, os.path.dirname(os.path.abspath(OUTP))]  # dry_preview's header parses argv
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "dry_preview.py"), encoding="utf-8").read()
G = {}
exec(src.split("mesh = json.load")[0], G)  # reuse LIN, srgb, matkey, SUN
cam = json.load(open(CAM, encoding="utf-8"))
C = np.array(cam["cam"], float)
y, p, r = cam["yaw_rad"], cam["pitch_rad"], cam["roll_rad"] * RS
F = np.array([math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p)])
R0 = np.array([math.sin(y), -math.cos(y), 0.0])
U0 = np.cross(R0, F)
R = R0 * math.cos(r) + U0 * math.sin(r); U = np.cross(R, F)
W, H, FP = int(cam["W"] * SC), int(cam["H"] * SC), cam["f_px"] * SC


def proj(P):
    d = P - C
    z = d @ F
    return W / 2 + FP * (d @ R) / z, H / 2 - FP * (d @ U) / z, z


for k, v in cam.get("check", {}).items():
    pt = [float(t) for t in k[k.rfind("(") + 1:k.rfind(")")].split(",")]
    u_, v_, _ = proj(np.array(pt))
    print("CHECK", k, "pred", round(u_ / SC, 1), round(v_ / SC, 1), "photo", v)

mesh = json.load(open(MESH, encoding="utf-8"))
names = sorted(mesh)
T, COL, MID, NRM = [], [], [], []
for oi, nm in enumerate(names):
    V = np.array(mesh[nm][0], float)
    base = np.array(G["srgb"](G["LIN"][G["matkey"](nm)]))
    for fc in mesh[nm][1]:
        P = V[fc]
        n = np.cross(P[1] - P[0], P[2] - P[0]) if len(P) == 3 else np.cross(P[2] - P[0], P[3] - P[1])
        L = np.linalg.norm(n)
        if L < 1e-9:
            continue
        for i in range(1, len(P) - 1):
            T.append((P[0], P[i], P[i + 1])); COL.append(base); MID.append(oi); NRM.append(n / L)
T = np.array(T); COL = np.array(COL); MID = np.array(MID); NRM = np.array(NRM)
SX, SY, SZ = proj(T.reshape(-1, 3))
SX, SY, SZ = SX.reshape(-1, 3), SY.reshape(-1, 3), SZ.reshape(-1, 3)
sh = 0.42 + 0.58 * np.abs(NRM @ G["SUN"])
iw = np.zeros((H, W)); img = np.full((H, W, 3), 0.8); mid = np.full((H, W), -1)
for t in range(len(T)):
    if SZ[t].min() < 0.5:
        continue
    ax, bx, cx = SX[t]; ay, by, cy = SY[t]
    mnx, mxx = int(max(0, math.floor(min(ax, bx, cx)))), int(min(W - 1, math.ceil(max(ax, bx, cx))))
    mny, mxy = int(max(0, math.floor(min(ay, by, cy)))), int(min(H - 1, math.ceil(max(ay, by, cy))))
    if mnx > mxx or mny > mxy:
        continue
    den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(den) < 1e-9:
        continue
    gx, gy = np.meshgrid(np.arange(mnx, mxx + 1) + 0.5, np.arange(mny, mxy + 1) + 0.5)
    w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
    w1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
    w2 = 1 - w0 - w1
    m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
    if not m.any():
        continue
    q = w0 / SZ[t, 0] + w1 / SZ[t, 1] + w2 / SZ[t, 2]  # 1/depth, larger is closer
    sub = iw[mny:mxy + 1, mnx:mxx + 1]
    m &= q > sub * (1 + 1e-5)
    sub[m] = q[m]
    img[mny:mxy + 1, mnx:mxx + 1][m] = COL[t] * sh[t]
    mid[mny:mxy + 1, mnx:mxx + 1][m] = MID[t]
ren = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
ren.save(OUTP + "_render.png")
ph = Image.open(PHOTO).convert("RGB").resize((W, H))
e = np.zeros((H, W), bool)
e[:, 1:] |= mid[:, 1:] != mid[:, :-1]; e[1:, :] |= mid[1:, :] != mid[:-1, :]
a = np.array(ph).copy(); a[e] = (255, 0, 0)
Image.fromarray(a).save(OUTP + "_overlay.jpg", quality=90)
side = Image.new("RGB", (2 * W, H)); side.paste(ph, (0, 0)); side.paste(ren, (W, 0))
side.save(OUTP + "_side.jpg", quality=88)
print("DRY_MATCH", OUTP, W, H, "tris", len(T))
