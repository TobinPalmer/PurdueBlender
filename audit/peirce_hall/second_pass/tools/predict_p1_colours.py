"""Predict r02b rendered wall colours in p1_match from the r01 render (same view, same lighting).
Model: rendered_linear = E * albedo_linear per channel (Standard view transform = plain sRGB OETF).
Estimate only (ignores specular and bounce terms)."""
import json
import sys
import numpy as np
from PIL import Image

IMG = sys.argv[1]
OUT = sys.argv[2]


def s2l(c):
    c = np.asarray(c, dtype=float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def l2s(c):
    c = np.clip(np.asarray(c, dtype=float), 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055) * 255.0


im = np.asarray(Image.open(IMG).convert("RGB")).astype(float)
H, W, _ = im.shape
# normalised boxes (x0, x1, y0, y1) read off the 1050x681 preview of r01/views/p1_match.jpg
BOX = {
    "wall_left_pier": (0.224, 0.271, 0.235, 0.500),
    "wall_between_rows": (0.286, 0.743, 0.235, 0.294),
    "wall_top_band": (0.286, 0.743, 0.110, 0.137),
    "wall_right_pier": (0.755, 0.815, 0.235, 0.500),
    "base_band": (0.300, 0.740, 0.603, 0.615),
}


def mixalb(c1, c2, mortar, m, tone=0.93):
    b = (np.asarray(c1) + np.asarray(c2)) / 2.0
    return tone * ((1 - m) * b + m * np.asarray(mortar))


# mortar fraction of Blender's brick texture: joint width 2 * Mortar Size, brick 0.2127 x 0.0677
def mfrac(ms, bw=0.2127, rh=0.0677):
    h = min(1.0, 2 * ms / rh)
    v = min(1.0, 2 * ms / bw)
    return h + v - h * v


r01_alb = mixalb((0.270, 0.098, 0.070), (0.315, 0.118, 0.082), (0.40, 0.37, 0.33), mfrac(0.0095))
r02b_alb = mixalb((0.355, 0.090, 0.053), (0.413, 0.108, 0.064), (0.52, 0.36, 0.28), mfrac(0.0042))
res = {"image": IMG, "size": [W, H], "mortar_fraction_r01": mfrac(0.0095), "mortar_fraction_r02b": mfrac(0.0042),
       "r01_wall_albedo_linear": r01_alb.round(4).tolist(), "r02b_wall_albedo_linear": r02b_alb.round(4).tolist(),
       "patches": {}}
wall_lin = []
for k, (x0, x1, y0, y1) in BOX.items():
    p = im[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)].reshape(-1, 3)
    mean_s = p.mean(axis=0)
    lin = s2l(p).mean(axis=0)
    res["patches"][k] = {"mean_srgb": mean_s.round(1).tolist(), "mean_linear": lin.round(4).tolist(),
                         "median_srgb": np.median(p, axis=0).round(1).tolist(), "n": int(len(p))}
    if k.startswith("wall"):
        wall_lin.append(lin)
wl = np.mean(wall_lin, axis=0)
E = wl / r01_alb
pred = E * r02b_alb
res["r01_wall_render_linear"] = wl.round(4).tolist()
res["r01_wall_render_srgb"] = l2s(wl).round(1).tolist()
res["E_per_channel"] = E.round(3).tolist()
res["pred_r02b_wall_render_srgb"] = l2s(pred).round(1).tolist()
res["target_p1_orig_wall_mean_srgb"] = "R 161-173, G 97-103, B 82-88 (research answer 5)"
# what albedo would hit the target centre (167, 100, 85)?
tgt = s2l([167, 100, 85])
res["albedo_needed_for_target_centre"] = (tgt / E).round(4).tolist()
for name, alb in {"limestone_r02b": (0.59, 0.45, 0.37), "pale_base_r02b": (0.62, 0.59, 0.515),
                  "mortar_r02b": (0.52, 0.36, 0.28)}.items():
    res["pred_" + name + "_srgb_if_lit_like_wall"] = l2s(E * np.asarray(alb) * 0.93 if name.startswith("mortar")
                                                         else E * np.asarray(alb)).round(1).tolist()
base = res["patches"]["base_band"]["mean_linear"]
res["E_base_band_vs_r01_limestone"] = (np.asarray(base) / np.asarray((0.64, 0.60, 0.52))).round(3).tolist()
json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps(res, indent=1))
