"""
Generate 12 High-Resolution Bespoke RGBA Textures for Slayter Center of Performing Arts (SCPA):
  1.  SCPA_Fieldstone_Tex.png       (1024x1024 deep weathered Indiana granite/slate fieldstone + height alpha)
  2.  SCPA_DalleDeVerre_Tex.png     (512x1024 faceted golden-amber French glass in matte-black epoxy + glass mask alpha)
  3.  SCPA_Plaque_Dedication_Tex.png(1024x512 cast weathered bronze & gold dedication plaque)
  4.  SCPA_Poster_Concert_Tex.png   (768x1024 framed Purdue Bands & Orchestras Slayter Hill concert poster)
  5.  SCPA_Poster_Arch_Tex.png      (1024x768 framed Joseph Baker 1964 architectural shell blueprint)
  6.  SCPA_Backstage_Sign_Tex.png   (1024x256 brushed charcoal & gold backstage signage)
  7.  SCPA_Rug_Tex.png              (1024x1024 woven mid-century charcoal/cream/gold geometric green-room area rug)
  8.  SCPA_Console_Screen_Tex.png   (1024x512 dark audio DAW & DMX lighting cue monitor telemetry display)
  9.  SCPA_SheetMusic_Tex.png       (1024x768 printed two-page orchestral conductor score w/ staves & notes)
  10. SCPA_Exit_Sign_Tex.png        (512x256 glowing illuminated red < EXIT > backstage sign)
  11. SCPA_Wayfinding_Tex.png       (1024x512 brushed charcoal & gold backstage directional directory)
  12. SCPA_Callboard_Tex.png        (1024x768 framed performer callboard & concert rehearsal schedule)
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
        [24, 27, 32], [46, 43, 38], [18, 22, 28], [66, 58, 49],
        [36, 33, 30], [26, 32, 39], [56, 48, 39], [16, 18, 22],
        [82, 77, 69], [42, 36, 31], [32, 38, 44], [62, 54, 46],
        [72, 49, 36], [28, 30, 34],
    ], dtype=np.float32)
    cell_cols = np.clip(palette[rng.integers(0, len(palette), n_pts)] + rng.uniform(-8, 8, (n_pts, 3)), 12, 108)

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
    mortar_mask = np.clip((0.0102 - edge) / 0.0034, 0.0, 1.0)
    grain = rng.normal(0.0, 8.5, (N, N, 1)).astype(np.float32)
    stone_rgb = cell_cols[cid] * np.clip(0.84 + 0.30 * (d1 / (d2 + 1e-4)), 0.72, 1.12)[..., None] + grain
    mortar_rgb = np.array([92.0, 90.0, 86.0], dtype=np.float32) + grain * 0.4
    rgb = stone_rgb * (1.0 - mortar_mask[..., None]) + mortar_rgb * mortar_mask[..., None]
    bump_a = np.clip((1.0 - mortar_mask) * 230.0 + 18.0 + grain[..., 0] * 1.8, 6, 255)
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

    # 9. SCPA_SheetMusic_Tex (1024x768 two-page open orchestral conductor score w/ crisp staves, barlines & notes!)
    im9 = Image.new("RGBA", (1024, 768), (242, 237, 224, 255))
    d9 = ImageDraw.Draw(im9)
    # Center book crease shadow
    d9.rectangle((506, 0, 518, 768), fill=(208, 202, 188, 255))
    d9.line([(512, 0), (512, 768)], fill=(155, 148, 136, 255), width=2)
    d9.text((74, 34), "SLAYTER HILL CONCERT SUITE", font=load_font(22, True), fill=(32, 30, 28, 255))
    d9.text((572, 34), "PURDUE SYMPHONY BAND • SCORE", font=load_font(20, True), fill=(32, 30, 28, 255))
    d9.text((74, 66), "Allegro maestoso (d = 112)", font=load_font(16, False), fill=(52, 48, 44, 255))
    rng_n = np.random.default_rng(1965)
    for page_x in (58, 558):
        for st_i in range(6):
            y0 = 112 + st_i * 104
            for ln in range(5):
                d9.line([(page_x, y0 + ln * 11), (page_x + 408, y0 + ln * 11)], fill=(38, 36, 34, 255), width=2)
            # Measure barlines
            for bx in (page_x, page_x + 136, page_x + 272, page_x + 408):
                d9.line([(bx, y0), (bx, y0 + 44)], fill=(30, 28, 26, 255), width=2)
            # Clef mark + beamed musical note clusters across each staff
            d9.ellipse((page_x + 8, y0 + 8, page_x + 24, y0 + 34), outline=(28, 26, 24, 255), width=3)
            for grp in range(5):
                gx0 = page_x + 44 + grp * 74
                ys = [y0 + int(rng_n.integers(4, 42)) for _ in range(3)]
                for ni, ny in enumerate(ys):
                    nx = gx0 + ni * 18
                    d9.ellipse((nx - 6, ny - 4, nx + 6, ny + 4), fill=(22, 20, 18, 255))
                    d9.line([(nx + 5, ny), (nx + 5, ny - 28)], fill=(22, 20, 18, 255), width=2)
                d9.line([(gx0 + 5, ys[0] - 28), (gx0 + 41, ys[2] - 28)], fill=(22, 20, 18, 255), width=5)
    im9.save(os.path.join(OUT_DIR, "SCPA_SheetMusic_Tex.png"))

    # 10. SCPA_Exit_Sign_Tex (512x256 crisp glowing red-on-white < EXIT > backstage sign!)
    im10 = Image.new("RGBA", (512, 256), (242, 240, 236, 255))
    d10 = ImageDraw.Draw(im10)
    d10.rectangle((10, 10, 502, 246), outline=(42, 44, 48, 255), width=10)
    d10.rectangle((26, 26, 486, 230), fill=(196, 22, 22, 255))
    txt10 = "< EXIT >"
    f10 = load_font(94, True)
    bb10 = d10.textbbox((0, 0), txt10, font=f10)
    d10.text((256 - (bb10[2] - bb10[0]) // 2, 128 - (bb10[3] - bb10[1]) // 2 - 10), txt10, font=f10, fill=(255, 252, 245, 255))
    im10.save(os.path.join(OUT_DIR, "SCPA_Exit_Sign_Tex.png"))

    # 11. SCPA_Wayfinding_Tex (1024x512 brushed charcoal & gold backstage directional directory!)
    im11 = Image.new("RGBA", (1024, 512), (28, 30, 35, 255))
    d11 = ImageDraw.Draw(im11)
    d11.rectangle((16, 16, 1008, 496), outline=(206, 166, 70, 255), width=6)
    d11.rectangle((16, 16, 1008, 112), fill=(42, 45, 52, 255))
    f11_h = load_font(38, True)
    bb11 = d11.textbbox((0, 0), "BACKSTAGE DIRECTORY", font=f11_h)
    d11.text((512 - (bb11[2] - bb11[0]) // 2, 42), "BACKSTAGE DIRECTORY", font=f11_h, fill=(235, 196, 92, 255))
    rows11 = [
        ("↑   ENSEMBLE REHEARSAL & GREEN ROOM", 150, (242, 240, 234, 255)),
        ("←   WOMEN'S DRESSING • RESTROOM • STORAGE", 242, (224, 220, 212, 255)),
        ("→   MEN'S DRESSING • RESTROOM • AV / DIMMER", 334, (224, 220, 212, 255)),
        ("▲   STAGE ACCESS STAIRWAYS (WEST & EAST)", 420, (206, 168, 78, 255)),
    ]
    for txt, yy, col in rows11:
        d11.text((56, yy), txt, font=load_font(28, True), fill=col)
    im11.save(os.path.join(OUT_DIR, "SCPA_Wayfinding_Tex.png"))

    # 12. SCPA_Callboard_Tex (1024x768 framed performer callboard & concert rehearsal schedule!)
    im12 = Image.new("RGBA", (1024, 768), (168, 134, 92, 255))  # Warm corkboard backing
    d12 = ImageDraw.Draw(im12)
    rng_c = np.random.default_rng(99)
    arr12 = np.array(im12, dtype=np.float32)
    arr12[..., :3] = np.clip(arr12[..., :3] + rng_c.normal(0.0, 9.0, (768, 1024, 3)), 90, 210)
    im12 = Image.fromarray(arr12.astype(np.uint8), mode="RGBA")
    d12 = ImageDraw.Draw(im12)
    # Header banner + 3 pinned schedule/costume/rehearsal notices
    d12.rectangle((36, 32, 988, 128), fill=(26, 28, 34, 255), outline=(206, 166, 70, 255), width=4)
    d12.text((76, 56), "PURDUE BANDS • SLAYTER CALLBOARD", font=load_font(40, True), fill=(236, 198, 92, 255))
    # Card 1: Concert Call Schedule
    d12.rectangle((48, 160, 500, 720), fill=(248, 245, 236, 255), outline=(140, 134, 124, 255), width=3)
    d12.ellipse((264, 174, 284, 194), fill=(205, 36, 36, 255))
    d12.text((74, 214), "TONIGHT'S CONCERT CALL", font=load_font(26, True), fill=(24, 26, 32, 255))
    d12.line([(74, 254), (474, 254)], fill=(204, 164, 68, 255), width=4)
    for ii, line_t in enumerate([
        "5:30 PM  Equipment Load-In",
        "6:00 PM  Sound & Lighting Check",
        "6:30 PM  Performer Call / Warm-Up",
        "7:00 PM  Stage Seating & Tuning",
        "7:30 PM  DOWNBEAT • Slayter Hill",
        "9:15 PM  Strike & Case Pack-Out",
    ]):
        d12.text((74, 286 + ii * 64), line_t, font=load_font(22, False), fill=(40, 42, 48, 255))
    # Card 2: Attire & Stage Etiquette
    d12.rectangle((532, 160, 976, 430), fill=(246, 240, 216, 255), outline=(140, 134, 124, 255), width=3)
    d12.ellipse((744, 174, 764, 194), fill=(36, 108, 198, 255))
    d12.text((558, 210), "CONCERT ATTIRE", font=load_font(26, True), fill=(24, 26, 32, 255))
    for ii, line_t in enumerate([
        "• Formal Concert Black / Tuxedo",
        "• Black Dress Shoes & Socks",
        "• Garment Racks: West/East Wings",
    ]):
        d12.text((558, 264 + ii * 46), line_t, font=load_font(21, False), fill=(46, 44, 40, 255))
    # Card 3: Acoustic Shell Note
    d12.rectangle((532, 458, 976, 720), fill=(235, 242, 248, 255), outline=(140, 134, 124, 255), width=3)
    d12.ellipse((744, 472, 764, 492), fill=(214, 162, 34, 255))
    d12.text((558, 508), "STAGE & AUDIO NOTES", font=load_font(24, True), fill=(24, 34, 52, 255))
    for ii, line_t in enumerate([
        "• Keep Wing Stairways Clear",
        "• Quiet in Green Room During Set",
        "• Contact AV Booth for Monitors",
    ]):
        d12.text((558, 560 + ii * 46), line_t, font=load_font(20, False), fill=(38, 48, 62, 255))
    im12.save(os.path.join(OUT_DIR, "SCPA_Callboard_Tex.png"))

    print("Generated all 12 packed textures in", OUT_DIR)


if __name__ == "__main__":
    main()
