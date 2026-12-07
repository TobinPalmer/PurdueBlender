"""Side-by-side source | reviewer render strips (reviewer r01)."""
from PIL import Image, ImageDraw
import os
S = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../research/second_pass/buildings/mechanical_engineering/sources')) + os.sep
pairs = {
    'gatewood_portal_bay': ('src_crop_m02_portalbay.jpg', 'rv_close_gw_m02.png'),
    'gatewood_m12': (S + 'purdue_tour_exterior.jpg', 'rv_close_gw_portal.png'),
    'ne_corner_2015': ('src_crop_2015_ne_corner.jpg', 'rv_close_ne_corner_2015.png'),
    'old_portal_m01': (S + 'purdue_2025_current.jpg', 'rv_close_old_portal_m01.png'),
    'old_portal_m11': (S + 'pepper_completed_exterior.jpg', 'rv_close_old_portal.png'),
    'east_entry_2015': ('src_crop_2015_north_east_entries.jpg', 'rv_close_1942_entry.png'),
    'aerial_m13': (S + 'purdue_five_wings_diagram.jpg', 'rv_obl_north_aerial.png'),
    'top_m10': (S + 'aerial_world_imagery.png', 'rv_top_ortho.png'),
}
H = 700
for name, (a, b) in pairs.items():
    ims = [Image.open(p).convert('RGB') for p in (a, b)]
    ims = [im.resize((int(im.width * H / im.height), H)) for im in ims]
    out = Image.new('RGB', (ims[0].width + ims[1].width + 10, H + 30), 'white')
    out.paste(ims[0], (0, 30)); out.paste(ims[1], (ims[0].width + 10, 30))
    d = ImageDraw.Draw(out)
    d.text((8, 8), 'SOURCE: ' + os.path.basename(a), fill='black')
    d.text((ims[0].width + 18, 8), 'MODEL r1 (reviewer render): ' + b, fill='black')
    out.save(f'strip_{name}.jpg', quality=85)
    print(name)
