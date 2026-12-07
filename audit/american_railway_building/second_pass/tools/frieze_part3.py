"""r02 evidence, part 3: SE storefront layout (S05 fit), SW tablet joints (S03 v2 fit), p.104 tablet zoom, S03 tablet
left end (vent check). Prints JSON; writes zooms to the cache dev folder."""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

WC = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CA = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\american_railway_building")
SP = WC / "audit/american_railway_building/second_pass"
A = np.array([3.024857, 7.573456]); B = np.array([8.275253, 1.16824])
C = np.array([-3.981125, -8.889172]); D = np.array([-9.231537, -2.484035])
L = float(np.linalg.norm(B - C)); e_se = (B - C) / L
Wd = float(np.linalg.norm(C - D)); e_sw = (C - D) / Wd
out = {}

# S05 (SE face): src x -> u
f5 = json.loads((SP / "research_spoint02_fit.json").read_text())["camera"]
S = 1.31
psi = math.radians(f5["heading_deg_math"]); fwd = np.array([math.cos(psi), math.sin(psi)]); right = np.array([fwd[1], -fwd[0]])
P5 = np.array(f5["location_local_m"][:2]); f = f5["focal_px_view"]; cx, cy = f5["principal_px_view"]; h5 = f5["location_local_m"][2]


def u_se(xs):
    tt = (xs / S - cx) / f
    ray = fwd + tt * right
    s, u = np.linalg.solve(np.array([[ray[0], -e_se[0]], [ray[1], -e_se[1]]]), C - P5)
    return round(float(u), 3)


def z_se(u, ys):
    dep = (C + u * e_se - P5) @ fwd
    return round(float(h5 - (ys / S - cy) * dep / f), 3)


sf = {"frame_left": 708, "frame_right": 865, "div1": 761.7, "div2": 816.7, "lamp_left": 687, "lamp_right": 862,
      "lintel_left": 695, "lintel_right": 878, "pull": 758}
out["storefront_u"] = {k: u_se(v) for k, v in sf.items()}
out["storefront_z"] = {"head_y690+765/3": z_se(7.93, 690 + 765 / 3), "lintel_top_y690+700/3": z_se(7.93, 690 + 700 / 3)}

# S03 (SW face): pixel -> (u, z) by ray / plane intersection
f3 = json.loads((SP / "research_s03_fit.json").read_text())["camera"]
al, be, ga = [math.radians(v) for v in f3["rotation_euler_deg"]]
Rx = np.array([[1, 0, 0], [0, math.cos(al), -math.sin(al)], [0, math.sin(al), math.cos(al)]])
Ry = np.array([[math.cos(be), 0, math.sin(be)], [0, 1, 0], [-math.sin(be), 0, math.cos(be)]])
Rz = np.array([[math.cos(ga), -math.sin(ga), 0], [math.sin(ga), math.cos(ga), 0], [0, 0, 1]])
R = Rz @ Ry @ Rx
P3 = np.array(f3["location"]); F3 = f3["focal_px"]; W3, H3 = f3["resolution"]
n_sw = np.array([e_sw[1], -e_sw[0], 0.0])


def uz_sw(px, py):
    d = R @ np.array([(px - W3 / 2) / F3, -(py - H3 / 2) / F3, -1.0])
    p0 = np.array([D[0], D[1], 0.0])
    t = ((p0 - P3) @ n_sw) / (d @ n_sw)
    q = P3 + t * d
    return round(float((q[:2] - D) @ e_sw), 3), round(float(q[2]), 3)


out["sw_check_n_sw_dot_cam"] = round(float((P3[:2] - D) @ n_sw[:2]), 2)
out["s03_tablet_points"] = {k: uz_sw(*v) for k, v in {
    "joint_left_of_BUILDING": (562, 97), "joint_RAILWAY_ASSOCIATION": (442, 152), "tablet_right_end_top": (662, 57),
    "tablet_right_end_bottom": (662, 96)}.items()}
print(json.dumps(out, indent=1))


def zoom(img, box, k, name):
    x0, y0, x1, y1 = box
    z = img.crop(box).resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS)
    dr = ImageDraw.Draw(z)
    for xs in range(x0 - x0 % 10 + 10, x1, 10):
        dr.line([((xs - x0) * k, 0), ((xs - x0) * k, 8 if xs % 50 else 18)], fill=(255, 255, 0), width=1)
        if xs % 50 == 0:
            dr.text(((xs - x0) * k + 2, 20), str(xs), fill=(255, 255, 0))
    for ys in range(y0 - y0 % 10 + 10, y1, 10):
        dr.line([(0, (ys - y0) * k), (8 if ys % 50 else 18, (ys - y0) * k)], fill=(255, 255, 0), width=1)
    z.save(CA / "dev" / name, quality=90)


p104 = Image.open(CA / "sources" / "study_idx104_img1_660x758.jpeg").convert("RGB")
zoom(p104, (160, 140, 660, 270), 3, "zp104_tablet3x.jpg")
s3 = Image.open(CA / "sources" / "emerg_Rail-Building-1.jpg").convert("RGB")
zoom(s3, (0, 90, 420, 330), 3, "zs3_tablet_left3x.jpg")
