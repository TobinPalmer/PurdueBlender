"""Generate high-resolution anti-aliased RGBA textures for Wiley Dining Court (WDCT) second pass."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path("audit/massing_wiley_dining_court_wdct_8a6c669/second_pass/textures")
OUT.mkdir(parents=True, exist_ok=True)


def get_font(size, bold=True):
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_centered(draw, box, text, font, fill):
    x0, y0, x1, y1 = box
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text(((x0 + x1 - tw) / 2 - bb[0], (y0 + y1 - th) / 2 - bb[1]), text, font=font, fill=fill)


def make_station_banner(fname, title, subtitle, bg, border, accent, fg=(252, 246, 232, 255)):
    W, H = 1024, 256
    im = Image.new("RGBA", (W, H), bg)
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, W - 11, H - 11], outline=border, width=6)
    d.rectangle([22, 22, W - 23, H - 23], outline=accent, width=2)
    # Decorative side diamonds
    for cx in (66, W - 66):
        d.polygon([(cx, 128 - 18), (cx + 18, 128), (cx, 128 + 18), (cx - 18, 128)], fill=accent)
    f_big = get_font(74, bold=True)
    f_sub = get_font(30, bold=False)
    draw_centered(d, (96, 36, W - 96, 152), title, f_big, fg)
    draw_centered(d, (96, 154, W - 96, 220), subtitle, f_sub, accent)
    im.save(OUT / fname)


# 1. Lobby Header Plaque
im = Image.new("RGBA", (1280, 256), (52, 34, 24, 255))
d = ImageDraw.Draw(im)
d.rectangle([12, 12, 1267, 243], outline=(206, 174, 108, 255), width=6)
d.rectangle([24, 24, 1255, 231], outline=(156, 126, 74, 255), width=2)
draw_centered(d, (40, 34, 1240, 148), "WILEY DINING COURT", get_font(82, True), (235, 206, 138, 255))
draw_centered(d, (40, 152, 1240, 218), "PURDUE UNIVERSITY  •  RESIDENTIAL DINING", get_font(32, False), (218, 202, 170, 255))
im.save(OUT / "wdct_lobby_sign.png")

# 2. Digital Menu & Check-In Board (generous 48px side margins -> ZERO edge clipping!)
im = Image.new("RGBA", (1024, 640), (26, 28, 34, 255))
d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1024, 104], fill=(168, 132, 62, 255))
draw_centered(d, (48, 10, 976, 94), "WILEY DINING COURT — TODAY'S MENU", get_font(38, True), (24, 20, 14, 255))
cols = [
    ("CHURRASCARIA", ["Brazilian Rotisserie Beef", "Herb-Crusted Pork Loin", "Garlic Chimichurri", "Roasted Plantains"], (185, 76, 48, 255)),
    ("MOZZARELLA FRESCA", ["Artisan Margherita Pizza", "Pepperoni & Basil Pie", "Penne Vodka & Alfredo", "Garlic Breadsticks"], (76, 138, 78, 255)),
    ("LA FONDA", ["Carne Asada Tacos", "Cilantro Lime Rice", "Black Bean Quesadillas", "Fresh Salsa Verde"], (208, 136, 44, 255)),
    ("CLASSICS & DELECTABLES", ["Handcrafted Sirloin Burger", "Homestyle Mac & Cheese", "Belgian Waffle & Fruit Bar", "Fresh Bakery Pastries"], (84, 124, 178, 255)),
]
f_h = get_font(24, True)
f_b = get_font(20, False)
for i, (hdr, items, col) in enumerate(cols):
    cx = 48 + (i % 2) * 474
    cy = 132 + (i // 2) * 238
    d.rounded_rectangle([cx, cy, cx + 448, cy + 214], radius=12, fill=(38, 42, 50, 255), outline=col, width=3)
    d.rectangle([cx + 12, cy + 12, cx + 436, cy + 54], fill=col)
    draw_centered(d, (cx + 12, cy + 12, cx + 436, cy + 54), hdr, f_h, (252, 248, 240, 255))
    for k, it in enumerate(items):
        d.text((cx + 22, cy + 70 + k * 33), "• " + it, font=f_b, fill=(235, 235, 232, 255))
im.save(OUT / "wdct_menu_board.png")

# 3-8. Authentic Wiley Dining Court Culinary Station Banners
make_station_banner("wdct_sign_la_fonda.png", "LA FONDA", "AUTHENTIC MEXICAN GRILL & TAQUERIA", (134, 46, 32, 255), (222, 168, 72, 255), (236, 186, 86, 255))
make_station_banner("wdct_sign_mozzarella.png", "MOZZARELLA FRESCA", "WOOD-FIRED PIZZA & FRESH PASTA", (44, 78, 46, 255), (212, 188, 132, 255), (232, 212, 162, 255))
make_station_banner("wdct_sign_churrascaria.png", "CHURRASCARIA", "BRAZILIAN OPEN-FLAME BARBEQUE", (68, 28, 22, 255), (224, 152, 58, 255), (242, 182, 92, 255))
make_station_banner("wdct_sign_classics.png", "CLASSICS", "BURGERS • COMFORT FOOD • HOMESTYLE", (34, 52, 82, 255), (210, 184, 126, 255), (228, 206, 156, 255))
make_station_banner("wdct_sign_delectables.png", "DELECTABLES", "HANDMADE BAKERY • DESSERTS • WAFFLES", (88, 30, 38, 255), (220, 178, 108, 255), (240, 206, 146, 255))
make_station_banner("wdct_sign_caffe_origins.png", "CAFFÉ ORIGINS", "ESPRESSO • FRESH ROAST • FRUIT BAR", (30, 26, 24, 255), (206, 162, 82, 255), (232, 192, 112, 255))

# 9. South Booth Lounge Broadcast TV Screen (Purdue Boilermakers Athletics)
im = Image.new("RGBA", (1024, 576), (18, 24, 38, 255))
d = ImageDraw.Draw(im)
# Basketball court graphic
d.rectangle([0, 0, 1024, 460], fill=(24, 34, 52, 255))
d.polygon([(80, 440), (944, 440), (820, 240), (204, 240)], fill=(184, 138, 74, 255), outline=(230, 200, 140, 255))
d.ellipse([412, 290, 612, 380], fill=(20, 20, 22, 255), outline=(210, 178, 92, 255), width=5)
draw_centered(d, (412, 294, 612, 376), "P", get_font(62, True), (216, 184, 96, 255))
draw_centered(d, (60, 44, 964, 138), "MACKEY ARENA — LIVE", get_font(56, True), (236, 202, 106, 255))
draw_centered(d, (60, 142, 964, 210), "PURDUE BOILERMAKERS BASKETBALL", get_font(34, False), (230, 234, 240, 255))
# Scorebug bar
d.rectangle([0, 456, 1024, 576], fill=(16, 16, 18, 255))
d.rectangle([40, 474, 460, 558], fill=(196, 162, 76, 255))
draw_centered(d, (40, 474, 460, 558), "PURDUE   86", get_font(44, True), (18, 16, 14, 255))
d.rectangle([500, 474, 900, 558], fill=(136, 28, 34, 255))
draw_centered(d, (500, 474, 900, 558), "INDIANA   68", get_font(44, True), (248, 244, 240, 255))
draw_centered(d, (910, 474, 1010, 558), "2ND", get_font(28, True), (220, 220, 220, 255))
im.save(OUT / "wdct_tv_purdue.png")

# 10. Chef/Manager Office Production Whiteboard (generous 48px margins -> ZERO clipped text!)
im = Image.new("RGBA", (1024, 512), (244, 245, 242, 255))
d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1024, 82], fill=(42, 54, 72, 255))
draw_centered(d, (48, 10, 976, 72), "WDCT CULINARY PRODUCTION SCHEDULE (500 SEATS)", get_font(29, True), (246, 240, 224, 255))
rows = [
    ("07:00 – 10:00", "BREAKFAST", "Delectables Waffles, Omelets, Caffe Origins"),
    ("11:00 – 14:00", "LUNCH", "Churrascaria Grill, La Fonda, Mozzarella Fresca"),
    ("17:00 – 21:00", "DINNER", "Carving Station, Classics Burgers, Salad Bar"),
    ("DELIVERIES", "EAST DOCK", "06:30 Produce & Dairy  |  10:00 Dry Goods"),
]
f_r1, f_r2 = get_font(23, True), get_font(21, False)
for i, (t1, t2, t3) in enumerate(rows):
    y = 112 + i * 92
    d.line([(44, y + 76), (980, y + 76)], fill=(195, 200, 205, 255), width=2)
    d.text((48, y + 20), t1, font=f_r1, fill=(140, 48, 36, 255))
    d.text((244, y + 20), t2, font=f_r1, fill=(32, 62, 108, 255))
    d.text((428, y + 20), t3, font=f_r2, fill=(44, 48, 54, 255))
im.save(OUT / "wdct_kitchen_sched.png")

print("Generated 10 WDCT RGBA textures in", OUT)
