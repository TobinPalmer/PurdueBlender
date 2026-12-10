"""Generate 20 crisp 2x-supersampled TrueType RGBA textures for Rank 102: Windsor Halls (Warren, Wood, Vawter & Windsor Dining Court)."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parents[1] / "textures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_BOLD  = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG   = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

GOLD     = (216, 178, 86, 255)
GOLD_DK  = (162, 124, 48, 255)
BRONZE   = (58, 42, 28, 255)
CHARCOAL = (28, 32, 38, 255)
CREAM    = (244, 238, 224, 255)
WHITE    = (250, 250, 248, 255)
CRIMSON  = (142, 28, 30, 255)
FOREST   = (34, 78, 48, 255)
NAVY     = (26, 44, 76, 255)
SLATE    = (72, 80, 90, 255)
COPPER   = (176, 86, 42, 255)


def fnt(path, sz):
    return ImageFont.truetype(path, sz)


def center_txt(dr, y, text, font, fill, W):
    bb = dr.textbbox((0, 0), text, font=font)
    dr.text(((W - (bb[2] - bb[0])) // 2, y), text, font=font, fill=fill)


def save_2x(im, name, fw, fh):
    im.resize((fw, fh), Image.LANCZOS).save(OUT_DIR / name)
    print(f"  GENERATED {name:34s} ({fw}x{fh})")


def make_bronze_plaque(fname, title, subtitle, year_line):
    W, H = 1400, 760
    im = Image.new("RGBA", (W, H), BRONZE); dr = ImageDraw.Draw(im)
    dr.rectangle([32, 32, W - 32, H - 32], outline=GOLD, width=14)
    dr.rectangle([58, 58, W - 58, H - 58], outline=GOLD_DK, width=5)
    center_txt(dr, 125, title, fnt(FONT_SERIF, 108), GOLD, W)
    center_txt(dr, 290, subtitle, fnt(FONT_BOLD, 48), CREAM, W)
    dr.line([180, 400, W - 180, 400], fill=GOLD_DK, width=6)
    center_txt(dr, 455, year_line, fnt(FONT_SERIF, 46), WHITE, W)
    center_txt(dr, 575, "WINDSOR RESIDENCE HALLS  •  PURDUE UNIVERSITY", fnt(FONT_REG, 36), GOLD, W)
    save_2x(im, fname, 700, 380)


def make_station_menu(fname, header, accent, items):
    W, H = 1600, 680
    im = Image.new("RGBA", (W, H), (28, 30, 34, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 170], fill=accent)
    dr.rectangle([20, 20, W - 20, H - 20], outline=GOLD, width=8)
    center_txt(dr, 54, header, fnt(FONT_SERIF, 56), WHITE, W)
    for i, (dish, desc) in enumerate(items):
        y = 215 + i * 112
        dr.text((84, y), dish, font=fnt(FONT_BOLD, 35), fill=GOLD)
        dr.text((590, y + 4), desc, font=fnt(FONT_REG, 30), fill=CREAM)
        if i < len(items) - 1:
            dr.line([80, y + 72, W - 80, y + 72], fill=(64, 68, 76, 255), width=2)
    save_2x(im, fname, 800, 340)


def main():
    # 1-4. Historic Cast-Bronze Residence Hall & Dining Court Plaques (Exterior & Lobby!)
    make_bronze_plaque("WND_Plaque_Warren.png", "WARREN HALL", "MARTHA E. & EUGENE K. WARREN", "DEDICATED 1939  •  203 N. RUSSELL STREET")
    make_bronze_plaque("WND_Plaque_Wood.png",   "WOOD HALL",   "ELIZABETH G. & WILLIAM R. WOOD", "DEDICATED 1939  •  205 N. RUSSELL STREET")
    make_bronze_plaque("WND_Plaque_Vawter.png", "VAWTER HALL", "EVERETT B. VAWTER RESIDENCE HALL", "DEDICATED 1951  •  211 N. RUSSELL STREET")
    make_bronze_plaque("WND_Plaque_Dining.png", "WINDSOR DINING", "PURDUE DINING & CULINARY MARKETPLACE", "HISTORIC WINDSOR COURTYARD  •  EST. 2004")

    # 5-9. Five Official Windsor Dining Court Marketplace Station Menus!
    make_station_menu("WND_Menu_Mercado.png", "EL MERCADO  •  BURRITO & BOWL BAR", COPPER, [
        ("Cilantro-Lime Bowls",  "Grilled Adobo Chicken  •  Black Beans  •  Salsa"),
        ("Roasted Veggie Tacos", "Fajita Peppers  •  Guacamole  •  Queso Fresco"),
        ("Loaded Nacho Bar",     "Warm Tortilla Chips  •  Pico de Gallo  •  Crema"),
    ])
    make_station_menu("WND_Menu_Portobello.png", "PORTOBELLO ROAD  •  PLANT-FORWARD GRILL", FOREST, [
        ("Balsamic Portobello",  "Char-Grilled Cap  •  Ciabatta  •  Herb Aioli"),
        ("Mediterranean Falafel","Warm Pita  •  Tahini Drizzle  •  Cucumber"),
        ("Harvest Grain Skillet","Quinoa  •  Roasted Squash  •  Caramelized Onion"),
    ])
    make_station_menu("WND_Menu_Pizza.png", "BRICK OVEN  •  ARTISAN PIZZA & PASTA", CRIMSON, [
        ("Margherita Flatbread", "San Marzano Tomato  •  Fresh Mozzarella  •  Basil"),
        ("Boilermaker Pepperoni","Hand-Tossed Hearth Crust  •  Aged Provolone"),
        ("Baked Penne Alfredo",  "Roasted Garlic Cream  •  Parmesan  •  Breadstick"),
    ])
    make_station_menu("WND_Menu_Harvest.png", "FRESH HARVEST  •  SALAD & DELI BAR", (44, 92, 64, 255), [
        ("Indiana Field Greens", "Baby Spinach  •  Heirloom Tomatoes  •  Pecans"),
        ("Tuscan Soup Kettle",   "Tomato Basil Bisque  •  Minestrone  •  Croutons"),
        ("Artisan Deli Wraps",   "Roast Turkey  •  Cheddar  •  Multigrain Panini"),
    ])
    make_station_menu("WND_Menu_Bakery.png", "WINDSOR BAKERY  •  CAFÉ & DESSERTS", NAVY, [
        ("Warm Belgian Waffles", "Maple Syrup  •  Fresh Strawberries  •  Whip"),
        ("House-Baked Pastries", "Cinnamon Rolls  •  Blueberry Muffins  •  Cookies"),
        ("Boiler Brew Coffee",   "Espresso  •  Hot Chocolate  •  Infused Water"),
    ])

    # 10. Windsor Dining Court Grand Marketplace Banner
    W, H = 1800, 640
    im = Image.new("RGBA", (W, H), (36, 26, 22, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([28, 28, W - 28, H - 28], outline=GOLD, width=14)
    center_txt(dr, 95, "WINDSOR DINING COURT", fnt(FONT_SERIF, 118), GOLD, W)
    dr.line([240, 265, W - 240, 265], fill=GOLD_DK, width=6)
    center_txt(dr, 315, "PURDUE UNIVERSITY RESIDENCES  •  HISTORIC WINDSOR COMMONS", fnt(FONT_BOLD, 44), CREAM, W)
    center_txt(dr, 435, "EL MERCADO   •   PORTOBELLO ROAD   •   BRICK OVEN   •   FRESH HARVEST   •   BAKERY", fnt(FONT_REG, 34), GOLD, W)
    save_2x(im, "WND_Dining_Banner.png", 900, 320)

    # 11. Tudor Heraldic Crest Shield (for Lobby Fireplaces & Exterior Ornaments!)
    W, H = 800, 960
    im = Image.new("RGBA", (W, H), CREAM); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([40, 40, W - 40, H - 40], radius=80, fill=CHARCOAL, outline=GOLD, width=22)
    dr.polygon([(120, 140), (680, 140), (680, 560), (400, 840), (120, 560)], fill=CRIMSON, outline=GOLD)
    dr.polygon([(400, 140), (680, 140), (680, 440), (400, 440)], fill=NAVY)
    dr.polygon([(120, 440), (400, 440), (400, 840), (120, 560)], fill=NAVY)
    dr.line([(400, 140), (400, 840)], fill=GOLD, width=16)
    dr.line([(120, 440), (680, 440)], fill=GOLD, width=16)
    center_txt(dr, 245, "W", fnt(FONT_SERIF, 150), GOLD, W)
    center_txt(dr, 520, "1934", fnt(FONT_SERIF, 110), WHITE, W)
    save_2x(im, "WND_Tudor_Crest.png", 400, 480)

    # 12. Real Framed Archival Photo Print — Warren Hall Historic Tudor Facade (sources/sv_01_warren_south_wide.jpg!)
    src_dir = Path(__file__).resolve().parents[1] / "sources"
    def make_framed_photo(src_name, out_name, out_w, out_h, crop_box=None):
        W, H = out_w * 2, out_h * 2
        im = Image.new("RGBA", (W, H), CREAM); dr = ImageDraw.Draw(im)
        p = src_dir / src_name
        ph = Image.open(p).convert("RGBA")
        if crop_box:
            pw, ph_h = ph.size
            ph = ph.crop((int(pw * crop_box[0]), int(ph_h * crop_box[1]), int(pw * crop_box[2]), int(ph_h * crop_box[3])))
        pad = 96
        iw, ih = W - 2 * pad, H - 2 * pad
        # Center-crop aspect fit
        sw, sh = ph.size
        if sw / sh > iw / ih:
            nw = int(sh * iw / ih); x0 = (sw - nw) // 2; ph = ph.crop((x0, 0, x0 + nw, sh))
        else:
            nh = int(sw * ih / iw); y0 = (sh - nh) // 2; ph = ph.crop((0, y0, sw, y0 + nh))
        ph = ph.resize((iw, ih), Image.Resampling.LANCZOS)
        im.paste(ph, (pad, pad))
        dr.rectangle([pad - 6, pad - 6, W - pad + 6, H - pad + 6], outline=GOLD_DK, width=8)
        dr.rectangle([24, 24, W - 24, H - 24], outline=CHARCOAL, width=10)
        save_2x(im, out_name, out_w, out_h)

    make_framed_photo("sv_01_warren_south_3rd_wide.jpg", "WND_Art_BellTower.png", 700, 480, crop_box=(0.08, 0.08, 0.92, 0.85))
    make_framed_photo("purdue_housing_windsor_hero.jpg", "WND_Art_Courtyard.png", 700, 480, crop_box=(0.04, 0.04, 0.96, 0.92))

    # 21. Woven Bordered Crimson & Purdue-Gold Tudor Wool Area Rug!
    W, H = 1200, 900
    im = Image.new("RGBA", (W, H), (118, 22, 24, 255)); dr = ImageDraw.Draw(im)
    # Subtle woven wool warp & weft texture across entire carpet
    for y in range(0, H, 6):
        c = (106, 18, 20, 255) if (y // 6) % 2 == 0 else (128, 26, 28, 255)
        dr.line([0, y, W, y], fill=c, width=3)
    for x in range(0, W, 10):
        dr.line([x, 0, x, H], fill=(96, 16, 18, 70), width=2)
    # Ornate concentric Navy, Antique Gold & Cream Tudor carpet borders + central diamond medallion!
    dr.rectangle([24, 24, W - 24, H - 24], outline=(28, 36, 58, 255), width=28)
    dr.rectangle([66, 66, W - 66, H - 66], outline=(196, 152, 68, 255), width=18)
    dr.rectangle([104, 104, W - 104, H - 104], outline=(232, 218, 188, 255), width=8)
    dr.rectangle([126, 126, W - 126, H - 126], outline=(182, 138, 56, 255), width=10)
    # Repeating geometric diamond border motifs along top, bottom, left, right bands
    for x in range(110, W - 100, 64):
        for y in (46, H - 46):
            dr.polygon([(x, y - 14), (x + 14, y), (x, y + 14), (x - 14, y)], fill=(196, 152, 68, 255))
    for y in range(110, H - 100, 64):
        for x in (46, W - 46):
            dr.polygon([(x, y - 14), (x + 14, y), (x, y + 14), (x - 14, y)], fill=(196, 152, 68, 255))
    # Central Tudor floral medallion
    cx, cy = W // 2, H // 2
    dr.polygon([(cx, cy - 170), (cx + 250, cy), (cx, cy + 170), (cx - 250, cy)], fill=(28, 36, 58, 255), outline=(196, 152, 68, 255))
    dr.polygon([(cx, cy - 125), (cx + 185, cy), (cx, cy + 125), (cx - 185, cy)], fill=(142, 32, 34, 255), outline=(232, 218, 188, 255))
    dr.polygon([(cx, cy - 64), (cx + 96, cy), (cx, cy + 64), (cx - 96, cy)], fill=(196, 152, 68, 255))
    save_2x(im, "WND_Rug_Woven.png", 600, 450)

    # 14. Windsor Halls Campus Directory & Tunnel Map Board!
    W, H = 1400, 920
    im = Image.new("RGBA", (W, H), CHARCOAL); dr = ImageDraw.Draw(im)
    dr.rectangle([30, 30, W - 30, H - 30], outline=GOLD, width=12)
    center_txt(dr, 72, "WINDSOR HALLS  •  DIRECTORY", fnt(FONT_SERIF, 66), GOLD, W)
    dr.line([120, 175, W - 120, 175], fill=GOLD_DK, width=5)
    entries = [
        ("WOOD HALL (1939)",     "West Chevron  •  Grand Parlor & Study Hall"),
        ("WARREN HALL (1939)",   "Center Chevron  •  Dining Access & Suites"),
        ("VAWTER HALL (1951)",   "North Chevron  •  4th St. Entry & Lounges"),
        ("WINDSOR DINING COURT", "Central Courtyard  •  5 Marketplace Stations"),
        ("TUNNEL NETWORK",       "Lower Level  •  All 5 Windsor Halls Connected"),
    ]
    for i, (k, v) in enumerate(entries):
        y = 225 + i * 126
        dr.text((95, y), k, font=fnt(FONT_BOLD, 38), fill=GOLD)
        dr.text((575, y + 4), v, font=fnt(FONT_REG, 32), fill=CREAM)
        dr.line([90, y + 72, W - 90, y + 72], fill=(64, 70, 80, 255), width=2)
    save_2x(im, "WND_Directory_Board.png", 700, 460)

    # 15. Study Hall Academic Board!
    W, H = 1600, 900
    im = Image.new("RGBA", (W, H), WHITE); dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 140], fill=NAVY)
    center_txt(dr, 38, "WINDSOR RESIDENCES  •  STUDY & HALL EVENTS", fnt(FONT_BOLD, 46), GOLD, W)
    rows = [
        ("MON  7:00 PM", "Windsor Women in Engineering Study Group  —  Wood 1F"),
        ("TUE  6:30 PM", "Hall Club & Student Council Meeting  —  Warren Parlor"),
        ("WED  8:00 PM", "Quiet Hours & Peer Calculus Tutoring  —  Wood Study Hall"),
        ("THU  5:30 PM", "Chef's Table Autumn Harvest Dinner  —  Windsor Dining"),
        ("SUN  4:00 PM", "Tea & Chamber Music Social  —  Vawter Fireside Lounge"),
    ]
    for i, (t, d) in enumerate(rows):
        y = 205 + i * 128
        dr.text((90, y), t, font=fnt(FONT_BOLD, 36), fill=CRIMSON)
        dr.text((435, y), d, font=fnt(FONT_REG, 34), fill=CHARCOAL)
        dr.line([80, y + 72, W - 80, y + 72], fill=(212, 218, 224, 255), width=3)
    save_2x(im, "WND_Study_Board.png", 800, 450)

    # 16. Purdue Boilermakers Bedroom Pennant
    W, H = 1400, 620
    im = Image.new("RGBA", (W, H), (22, 22, 24, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([24, 24, W - 24, H - 24], outline=GOLD, width=16)
    center_txt(dr, 120, "PURDUE", fnt(FONT_SERIF, 185), GOLD, W)
    center_txt(dr, 385, "BOILERMAKERS", fnt(FONT_BOLD, 92), WHITE, W)
    save_2x(im, "WND_Purdue_Pennant.png", 700, 310)

    # 17. Student Study Monitor Screen (Purdue Engineering CAD / Python)
    W, H = 1024, 640
    im = Image.new("RGBA", (W, H), (20, 26, 36, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 68], fill=(32, 42, 58, 255))
    dr.text((34, 18), "PURDUE UNIVERSITY  •  DATA SCIENCE & CAD LAB", font=fnt(FONT_BOLD, 28), fill=GOLD)
    dr.rectangle([40, 100, 520, 595], fill=(14, 18, 26, 255), outline=(64, 82, 108, 255), width=3)
    for i in range(12):
        w_line = 160 + ((i * 79) % 260)
        dr.rectangle([68, 128 + i * 38, 68 + w_line, 146 + i * 38], fill=(110, 210, 165, 255) if i % 3 == 0 else (140, 180, 235, 255))
    dr.rectangle([555, 100, 984, 595], fill=(16, 22, 32, 255), outline=GOLD_DK, width=3)
    pts = [(580 + k * 46, 510 - int(185 * math.sin(k * 0.62) ** 2 + k * 14)) for k in range(9)]
    dr.line(pts, fill=(255, 198, 72, 255), width=8)
    save_2x(im, "WND_Monitor_Screen.png", 512, 320)

    # 18. Dining Court Check-In / Meal Swipe Screen
    W, H = 1024, 640
    im = Image.new("RGBA", (W, H), (24, 28, 34, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 110], fill=GOLD)
    center_txt(dr, 28, "PURDUE DINING  •  WINDSOR CHECK-IN", fnt(FONT_BOLD, 38), CHARCOAL, W)
    center_txt(dr, 210, "SWIPE BOILERCARD", fnt(FONT_SERIF, 74), WHITE, W)
    center_txt(dr, 345, "ALL 5 MARKETPLACE STATIONS OPEN", fnt(FONT_BOLD, 38), GOLD, W)
    center_txt(dr, 455, "LUNCH 11:00 AM – 2:30 PM   •   DINNER 5:00 PM – 8:30 PM", fnt(FONT_REG, 30), CREAM, W)
    save_2x(im, "WND_Swipe_Screen.png", 512, 320)

    # 19. Glowing Red Hallway EXIT Sign
    W, H = 640, 320
    im = Image.new("RGBA", (W, H), (242, 240, 236, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([18, 18, W - 18, H - 18], outline=CHARCOAL, width=12)
    center_txt(dr, 72, "EXIT", fnt(FONT_BOLD, 165), (212, 24, 24, 255), W)
    save_2x(im, "WND_Exit_Sign.png", 320, 160)

    # 20. Exterior Windsor Complex Limestone-Framed Sign ("WINDSOR RESIDENCE HALLS")
    W, H = 1600, 620
    im = Image.new("RGBA", (W, H), (30, 30, 32, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([28, 28, W - 28, H - 28], outline=GOLD, width=14)
    center_txt(dr, 95, "WINDSOR HALLS", fnt(FONT_SERIF, 138), GOLD, W)
    center_txt(dr, 295, "WARREN  •  WOOD  •  VAWTER  •  DINING COURT", fnt(FONT_BOLD, 48), WHITE, W)
    center_txt(dr, 435, "PURDUE UNIVERSITY RESIDENCES  •  EST. 1934", fnt(FONT_REG, 40), CREAM, W)
    save_2x(im, "WND_Monument_Sign.png", 800, 310)

    print("[DONE] Generated all 20 crisp 2x-supersampled TrueType Windsor Halls RGBA textures.")


if __name__ == "__main__":
    main()
