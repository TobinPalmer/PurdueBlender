"""Reviewer comparison sheets for stewart_center r03 (reference | reviewer render)."""
import os
from PIL import Image, ImageDraw
ROOT = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30'
SRC = os.path.join(ROOT, r'audit\stewart_center\second_pass\sources')
RV = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\stewart_center\review_r03'
OUT = os.path.join(ROOT, r'audit\stewart_center\second_pass\review_r03\comparisons')
os.makedirs(OUT, exist_ok=True)
PAIRS = [
    ('pced_stew_clean.jpg', r'views\match_pced_stew_clean.png'),
    ('pmu_stewart_1_se_drone.jpg', r'views\match_pmu_stewart_1_se_drone.png'),
    ('pulibraries_150_south_1982.jpg', r'views\match_pulibraries_150_south_1982.png'),
    ('pulibraries_150_pavilions_crop.jpg', r'views\ext_se_pav.png'),
    ('ea_1324.jpg', r'views\match_ea_1324.png'),
    ('ea_1332.jpg', r'views\match_ea_1332.png'),
    ('ea_1348.jpg', r'views\match_ea_1348.png'),
    ('ea_1321.jpg', r'views\match_ea_1321.png'),
    ('ea_1326.jpg', r'views\match_ea_1326.png'),
    ('ea_1330.jpg', r'views\match_ea_1330.png'),
    ('ea_1327.jpg', r'sp\eye_west.png'),
    ('ea_1336.jpg', r'views\rv_west_eye_loeb.png'),
    ('ea_2770_aerial_2005.jpg', r'views\match_ea_2770_aerial_2005.png'),
    ('pced_academy_park_stew_ne.jpg', r'views\ext_ne_north.png'),
    ('ea_lib_1904.jpg', r'views\ext_east_gable.png'),
    ('ea_1350.jpg', r'views\int_foyer.png'),
    ('ea_1355.jpg', r'views\int_foyer_north.png'),
    ('conv_loeb_house.jpg', r'views\int_loeb_stage.png'),
    ('pced_loeb_IMG_9719.jpg', r'views\int_loeb_house.png'),
    ('pced_fowler_IMG_0953.jpg', r'views\int_fowler.png'),
    ('wa_theater.jpg', r'views\int_theatre.png'),
    ('pt_welcome_5114.jpg', r'views\int_welcome.png'),
    ('wa_admissions_lounge.jpg', r'views\int_admissions.png'),
    ('bot_stew326_trustees_2024.jpg', r'views\int_trustees.png'),
    ('ringel_gallery_pyp6.jpg', r'views\int_ringel.png'),
    ('ea_1340.jpg', r'views\int_hsse.png'),
    ('ea_1346.jpg', r'views\int_lounge.png'),
    ('pmu_plan_first.jpg', r'views\plan_f1.png'),
    ('pmu_plan_second.jpg', r'views\plan_f2.png'),
    ('pmu_plan_third.jpg', r'views\plan_f3.png'),
]
H = 620
def fit(im):
    w = int(im.width * H / im.height)
    if w > 1100:
        w = 1100
    return im.resize((w, int(im.height * w / im.width)) if w == 1100 else (w, H))
made = []
for ref, ren in PAIRS:
    rp, vp = os.path.join(SRC, ref), os.path.join(RV, ren)
    if not (os.path.exists(rp) and os.path.exists(vp)):
        print('SKIP', ref, ren); continue
    a, b = fit(Image.open(rp).convert('RGB')), fit(Image.open(vp).convert('RGB'))
    W = a.width + b.width + 10
    s = Image.new('RGB', (W, H + 24), (255, 255, 255))
    s.paste(a, (0, 24)); s.paste(b, (a.width + 10, 24))
    d = ImageDraw.Draw(s)
    d.text((4, 6), 'reference: ' + ref, fill=(0, 0, 0))
    d.text((a.width + 14, 6), 'reviewer render r03: ' + ren.replace('\\', '/'), fill=(0, 0, 0))
    name = os.path.splitext(ref)[0] + '_vs_' + os.path.splitext(os.path.basename(ren))[0] + '.jpg'
    p = os.path.join(OUT, name); s.save(p, quality=88)
    made.append((name, os.path.getsize(p)))
for n, sz in made:
    print(n, sz)
# key renders, downsized
KR = os.path.join(ROOT, r'audit\stewart_center\second_pass\review_r03\renders')
os.makedirs(KR, exist_ok=True)
for f in [r'sp\south.png', r'sp\southeast.png', r'sp\northwest.png', r'sp\roof.png', r'sp\eye_north.png', r'views\rv_ne_low.png',
          r'views\rv_sw_low.png', r'views\int_classroom.png', r'views\int_south_lobby.png', r'views\sec_loeb_y22.png', r'views\rv_sec_y-30.png', r'views\int_attic.png']:
    im = Image.open(os.path.join(RV, f)).convert('RGB'); im.thumbnail((1280, 1280))
    im.save(os.path.join(KR, os.path.basename(f).replace('.png', '.jpg')), quality=85)
print('renders', len(os.listdir(KR)))
