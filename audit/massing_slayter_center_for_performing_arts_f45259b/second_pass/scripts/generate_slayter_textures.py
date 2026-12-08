"""
Generate 8 High-Resolution Bespoke RGBA Textures for Slayter Center of Performing Arts (SCPA):
  1. SCPA_Fieldstone_Tex.png       (1024x1024 seamless mosaic random-fieldstone rubble wall + height alpha)
  2. SCPA_DalleDeVerre_Tex.png     (512x1024 faceted golden-amber French glass in matte-black epoxy + glass mask alpha)
  3. SCPA_Plaque_Dedication_Tex.png(1024x512 cast weathered bronze & gold dedication plaque)
  4. SCPA_Poster_Concert_Tex.png   (768x1024 framed Purdue Bands & Orchestras Slayter Hill concert poster)
  5. SCPA_Poster_Arch_Tex.png      (1024x768 framed Joseph Baker 1964 architectural shell blueprint)
  6. SCPA_Backstage_Sign_Tex.png   (1024x256 brushed charcoal & gold backstage signage)
  7. SCPA_Rug_Tex.png              (1024x1024 woven mid-century charcoal/cream/gold geometric green-room area rug)
  8. SCPA_Console_Screen_Tex.png   (1024x512 dark audio DAW & DMX lighting cue monitor telemetry display)
"""

import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join("audit", "massing_slayter_center_for_performing_arts_f45259b", "second_pass", "textures")
os.makedirs(OUT_DIR, exist_ok=True)


def load_font(size, bold=True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def main():
    # 1. SCPA_Fieldstone_Tex (1024x1024 seamless mosaic random-fieldstone rubble wall matching sv_01 & official_02!)
    N = 1024
    rng = np.random.default_rng(1965)
    n_pts = 210
    pts_x = rng.uniform(0.0, 1.0, n_pts)
    pts_y = rng.uniform(0.0, 1.0, n_pts)
    palette = np.array([
        [36, 39, 43], [58, 55, 49], [28, 32, 38], [76, 70, 62],
        [46, 42, 38], [34, 40, 46], [64, 58, 49], [24, 26, 30],
        [86, 82, 74], [52, 46, 41], [40, 46, 51], [68, 65, 58],
    ], dtype=np.float32)
    cell_cols = np.clip(palette[rng.integers(0, len(palette), n_pts)] + rng.uniform(-7, 7, (n_pts, 3)), 18, 116)

    gx = (np.arange(N, dtype=np.float32) + 0.5) / N
    gy = (np.arange(N, dtype=np.float32) + 0.5) / N
    xx, yy = np.meshgrid(gx, gy)
    d1 = np.full((N, N), 99.0, dtype=np.float32)
    d2 = np.full((N, N), 99.0, dtype=np.float32)
    cid = np.zeros((N, N), dtype=np.int32)
    for i in range(n_pts):
        dx = np.abs(xx - pts_x[i]); dx = np.minimum(dx, 1.0 - dx)
        dy = np.abs(yy - pts_y[i]); dy = np.minimum(dy, 1.0 - dy)
        dist = np.sqrt((dx * 0.88) ** 2 + (dy * 1.18) ** 2)
        m1 = dist < d1
        d2 = np.where(m1, d1, np.minimum(d2, dist))
        d1 = np.where(m1, dist, d1)
        cid = np.where(m1, i, cid)

    edge = d2 - d1
    mortar_mask = np.clip((0.0095 - edge) / 0.0038, 0.0, 1.0)
    grain = rng.normal(0.0, 7.0, (N, N, 1)).astype(np.float32)
    stone_rgb = cell_cols[cid] + grain
    mortar_rgb = np.array([124.0, 120.0, 114.0], dtype=np.float32) + grain * 0.4
    rgb = stone_rgb * (1.0 - mortar_mask[..., None]) + mortar_rgb * mortar_mask[..., None]
    bump_a = np.clip((1.0 - mortar_mask) * 210.0 + 35.0 + grain[..., 0] * 1.5, 10, 255)
    rgba = np.dstack([np.clip(rgb, 0, 255), bump_a]).astype(np.uint8)
    Image.fromarray(rgba, mode="RGBA").save(os.path.join(OUT_DIR, "SCPA_Fieldstone_Tex.png"))

    # 2. SCPA_DalleDeVerre_Tex (512x1024 faceted amber/gold/orange French glass chunks in matte-black epoxy!)
    W2, H2 = 512, 1024
    rng2 = np.random.default_rng(1964)
    n_g = 240
    gx2 = rng2.uniform(0.0, 1.0, n_g)
    gy2 = rng2.uniform(0.0, 1.0, n_g)
    glass_pal = np.array([
        [218, 138, 12], [192, 98, 8], [232, 168, 22], [164, 68, 6],
        [204, 120, 10], [238, 182, 34], [142, 52, 6], [212, 142, 14],
    ], dtype=np.float32)
    g_cols = glass_pal[rng2.integers(0, len(glass_pal), n_g)]
    xx2, yy2 = np.meshgrid((np.arange(W2, dtype=np.float32) + 0.5) / W2,
                           (np.arange(H2, dtype=np.float32) + 0.5) / H2)
    gd1 = np.full((H2, W2), 99.0, dtype=np.float32)
    gd2 = np.full((H2, W2), 99.0, dtype=np.float32)
    gcid = np.zeros((H2, W2), dtype=np.int32)
    for i in range(n_g):
        dx = np.abs(xx2 - gx2[i]); dx = np.minimum(dx, 1.0 - dx)
        dy = np.abs(yy2 - gy2[i]); dy = np.minimum(dy, 1.0 - dy)
        dist = np.sqrt((dx * 0.72) ** 2 + (dy * 1.45) ** 2)
        m1 = dist < gd1
        gd2 = np.where(m1, gd1, np.minimum(gd2, dist))
        gd1 = np.where(m1, dist, gd1)
        gcid = np.where(m1, i, gcid)
    gedge = gd2 - gd1
    epoxy_mask = np.clip((0.0178 - gedge) / 0.0028, 0.0, 1.0)
    facet_sh = np.clip(0.82 + 0.35 * (gd1 / (gd2 + 1e-4)), 0.65, 1.15)[..., None]
    g_rgb = np.clip(g_cols[gcid] * facet_sh, 0, 255)
    ep_rgb = np.array([18.0, 17.0, 16.0], dtype=np.float32)
    rgb2 = g_rgb * (1.0 - epoxy_mask[..., None]) + ep_rgb * epoxy_mask[..., None]
    glass_fac = np.clip((1.0 - epoxy_mask) * 255.0, 0, 255)
    rgba2 = np.dstack([rgb2, glass_fac]).astype(np.uint8)
    Image.fromarray(rgba2, mode="RGBA").save(os.path.join(OUT_DIR, "SCPA_DalleDeVerre_Tex.png"))

    # 3. SCPA_Plaque_Dedication_Tex (1024x512 cast bronze & gold dedication plaque!)
    im3 = Image.new("RGBA", (1024, 512), (44, 33, 22, 255))
    d3 = ImageDraw.Draw(im3)
    d3.rectangle((18, 18, 1006, 494), outline=(196, 158, 72, 255), width=8)
    d3.rectangle((34, 34, 990, 478), outline=(152, 118, 52, 255), width=3)
    for txt, fnt, yy_t, col in [
        ("SLAYTER CENTER", load_font(54, True), 78, (226, 188, 92, 255)),
        ("OF PERFORMING ARTS", load_font(34, True), 154, (218, 180, 86, 255)),
        ("GIFT OF DR. GAMES & MARIE SLAYTER", load_font(28, False), 245, (206, 170, 84, 255)),
        ("DEDICATED MAY 1, 1965 • PURDUE UNIVERSITY", load_font(28, False), 305, (198, 162, 78, 255)),
        ("JOSEPH BAKER & ASSOCIATES, ARCHITECT", load_font(26, False), 380, (182, 148, 72, 255)),
    ]:
        bb = d3.textbbox((0, 0), txt, font=fnt)
        d3.text((512 - (bb[2] - bb[0]) // 2, yy_t), txt, font=fnt, fill=col)
    im3.save(os.path.join(OUT_DIR, "SCPA_Plaque_Dedication_Tex.png"))

    # 4. SCPA_Poster_Concert_Tex (768x1024 framed Purdue Bands concert poster!)
    im4 = Image.new("RGBA", (768, 1024), (24, 26, 30, 255))
    d4 = ImageDraw.Draw(im4)
    d4.rectangle((24, 24, 744, 1000), outline=(207, 165, 62, 255), width=6)
    d4.polygon([(384, 220), (140, 620), (165, 620), (384, 252), (603, 620), (628, 620)], fill=(207, 165, 62, 255))
    d4.polygon([(378, 160), (390, 160), (384, 235)], fill=(207, 165, 62, 255))
    for xi in range(185, 585, 36):
        d4.line([(384, 260), (xi, 490)], fill=(230, 215, 175, 220), width=2)
    d4.polygon([(190, 490), (578, 490), (528, 530), (240, 530)], fill=(242, 238, 228, 255))
    for k, sx in enumerate(range(230, 540, 38)):
        h_st = 115 + (k % 3) * 14
        d4.polygon([(sx, 660), (sx + 26, 660), (sx + 21, 660 - h_st), (sx + 5, 660 - h_st)], fill=(238, 234, 222, 255))
        if sx < 500:
            d4.rectangle((sx + 27, 565, sx + 36, 655), fill=(232, 152, 24, 255))
    d4.rectangle((140, 660, 628, 695), fill=(96, 98, 102, 255))
    for txt, fnt, yy_t, col in [
        ("PURDUE BANDS & ORCHESTRAS", load_font(34, True), 66, (216, 176, 74, 255)),
        ("SLAYTER HILL CONCERT SERIES", load_font(36, True), 748, (245, 240, 228, 255)),
        ("SLAYTER CENTER OF PERFORMING ARTS", load_font(24, True), 824, (207, 165, 62, 255)),
        ("WEST LAFAYETTE, INDIANA • EST. 1965", load_font(22, False), 886, (186, 182, 172, 255)),
    ]:
        bb = d4.textbbox((0, 0), txt, font=fnt)
        d4.text((384 - (bb[2] - bb[0]) // 2, yy_t), txt, font=fnt, fill=col)
    im4.save(os.path.join(OUT_DIR, "SCPA_Poster_Concert_Tex.png"))

    # 5. SCPA_Poster_Arch_Tex (1024x768 architectural blueprint study for Rehearsal/Green Room!)
    im5 = Image.new("RGBA", (1024, 768), (22, 42, 68, 255))
    d5 = ImageDraw.Draw(im5)
    for gx_l in range(32, 1024, 48):
        d5.line([(gx_l, 24), (gx_l, 744)], fill=(36, 64, 98, 255), width=1)
    for gy_l in range(32, 768, 48):
        d5.line([(24, gy_l), (1000, gy_l)], fill=(36, 64, 98, 255), width=1)
    d5.rectangle((28, 28, 996, 740), outline=(220, 232, 246, 255), width=4)
    d5.polygon([(512, 140), (220, 540), (804, 540)], outline=(235, 242, 250, 255), width=5)
    d5.arc((270, 340, 754, 470), 10, 170, fill=(242, 210, 110, 255), width=5)
    for sx in range(310, 720, 44):
        d5.rectangle((sx, 430, sx + 26, 540), outline=(228, 238, 248, 255), width=3)
    for txt, fnt, yy_t in [
        ("SLAYTER CENTER • ACOUSTIC SHELL & STELAE", load_font(32, True), 52),
        ("STAGE 56' FRONT × 34' REAR × 46' DEPTH • 200-TON SUSPENDED SHELL", load_font(20, False), 604),
        ("JOSEPH BAKER & ASSOCIATES • 1964 • PURDUE UNIVERSITY", load_font(22, True), 656),
    ]:
        bb = d5.textbbox((0, 0), txt, font=fnt)
        d5.text((512 - (bb[2] - bb[0]) // 2, yy_t), txt, font=fnt, fill=(235, 242, 250, 255))
    im5.save(os.path.join(OUT_DIR, "SCPA_Poster_Arch_Tex.png"))

    # 6. SCPA_Backstage_Sign_Tex (1024x256 brushed charcoal & gold facility sign!)
    im6 = Image.new("RGBA", (1024, 256), (32, 34, 38, 255))
    d6 = ImageDraw.Draw(im6)
    d6.rectangle((12, 12, 1012, 244), outline=(204, 166, 72, 255), width=5)
    for txt, fnt, yy_t, col in [
        ("SLAYTER CENTER OF PERFORMING ARTS", load_font(40, True), 54, (236, 198, 96, 255)),
        ("1209 W. STADIUM AVE • BACKSTAGE & PERFORMER ACCESS", load_font(24, False), 140, (226, 224, 218, 255)),
    ]:
        bb = d6.textbbox((0, 0), txt, font=fnt)
        d6.text((512 - (bb[2] - bb[0]) // 2, yy_t), txt, font=fnt, fill=col)
    im6.save(os.path.join(OUT_DIR, "SCPA_Backstage_Sign_Tex.png"))

    # 7. SCPA_Rug_Tex (1024x1024 mid-century woven charcoal/slate/warm-gold geometric rug for Green Room!)
    rng_r = np.random.default_rng(1966)
    im7 = Image.new("RGBA", (1024, 1024), (42, 46, 54, 255))
    d7 = ImageDraw.Draw(im7)
    d7.rectangle((28, 28, 996, 996), outline=(188, 154, 74, 255), width=14)
    d7.rectangle((56, 56, 968, 968), outline=(154, 150, 142, 255), width=6)
    # Subtle mid-century diamond & acoustic-wave lattice across rug field
    for y_r in range(112, 912, 96):
        for x_r in range(112, 912, 96):
            d7.polygon([(x_r + 48, y_r + 8), (x_r + 88, y_r + 48), (x_r + 48, y_r + 88), (x_r + 8, y_r + 48)],
                       outline=(68, 74, 86, 255), width=4)
            d7.polygon([(x_r + 48, y_r + 28), (x_r + 68, y_r + 48), (x_r + 48, y_r + 68), (x_r + 28, y_r + 48)],
                       fill=(164, 132, 62, 255) if ((x_r // 96 + y_r // 96) % 3 == 0) else (54, 59, 69, 255))
    arr7 = np.array(im7, dtype=np.float32)
    weave = (np.sin(np.arange(1024)[:, None] * 1.4) * 5.0 + np.cos(np.arange(1024)[None, :] * 1.4) * 5.0)[..., None]
    arr7[..., :3] = np.clip(arr7[..., :3] + weave + rng_r.normal(0.0, 4.5, (1024, 1024, 3)), 18, 235)
    Image.fromarray(arr7.astype(np.uint8), mode="RGBA").save(os.path.join(OUT_DIR, "SCPA_Rug_Tex.png"))

    # 8. SCPA_Console_Screen_Tex (1024x512 dark audio DAW / DMX lighting cue telemetry display!)
    im8 = Image.new("RGBA", (1024, 512), (16, 20, 28, 255))
    d8 = ImageDraw.Draw(im8)
    d8.rectangle((0, 0, 1024, 46), fill=(26, 32, 44, 255))
    d8.text((22, 12), "SCPA STAGE MIXER • 32-CH AUDIO / DMX LIGHTING CUES", font=load_font(20, True), fill=(220, 185, 86, 255))
    d8.text((810, 14), "LIVE • 48kHz", font=load_font(18, True), fill=(80, 220, 130, 255))
    # 16 channel VU meter bars + waveforms
    rng_m = np.random.default_rng(77)
    for ch in range(16):
        x0 = 28 + ch * 60
        d8.rectangle((x0, 72, x0 + 44, 340), fill=(24, 30, 40, 255), outline=(46, 56, 72, 255), width=2)
        lvl = int(rng_m.integers(45, 210))
        for seg_y in range(0, lvl, 12):
            yy = 328 - seg_y
            col_s = (60, 215, 110, 255) if seg_y < 130 else ((238, 190, 45, 255) if seg_y < 180 else (235, 65, 60, 255))
            d8.rectangle((x0 + 8, yy - 8, x0 + 36, yy), fill=col_s)
        d8.text((x0 + 9, 346), f"{ch + 1:02d}", font=load_font(15, True), fill=(175, 185, 200, 255))
    # Bottom EQ curve & lighting cue timeline
    d8.rectangle((28, 380, 996, 488), fill=(22, 28, 38, 255), outline=(52, 66, 86, 255), width=2)
    pts_eq = [(44 + i * 16, int(438 - 28 * np.sin(i * 0.24) - 14 * np.cos(i * 0.55))) for i in range(58)]
    d8.line(pts_eq, fill=(85, 195, 255, 255), width=4)
    d8.text((42, 390), "MAIN PA EQ • STAGE CANOPY WARM WASH 85% • DALLE-DE-VERRE BACKLIGHT", font=load_font(16, False), fill=(195, 210, 228, 255))
    im8.save(os.path.join(OUT_DIR, "SCPA_Console_Screen_Tex.png"))

    print("Generated all 8 packed textures in", OUT_DIR)


if __name__ == "__main__":
    main()
