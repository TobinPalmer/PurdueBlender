"""Generate 12 crisp, generously padded 2x-supersampled TrueType RGBA textures for R189 PVAB."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
TEX_DIR = ROOT / "audit" / "massing_purdue_village_administration_building_3faae6c" / "second_pass" / "textures"
TEX_DIR.mkdir(parents=True, exist_ok=True)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/mnt/c/Windows/Fonts/arialbd.ttf",
]
FONT_REG = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/mnt/c/Windows/Fonts/arial.ttf",
]


def _font(size, bold=True):
    for p in (FONT_CANDIDATES if bold else FONT_REG):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _centered(draw, y, text, font, fill, W):
    bb = draw.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    draw.text(((W - tw) // 2, y), text, font=font, fill=fill)


def _save(img, name, target_size):
    out = img.resize(target_size, Image.Resampling.LANCZOS)
    out.save(TEX_DIR / name, format="PNG")
    print(f"  TEX {name}: {target_size}")


def main():
    # 1. Etched Transom Logo ("Purdue Village" on subtle dark-tinted glass backing, exact match to Building 74 photo)
    W, H = 1024, 320
    im = Image.new("RGBA", (W, H), (22, 26, 30, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W - 16, H - 16], outline=(190, 175, 130, 255), width=6)
    # Stylized gable house + pine icon
    d.polygon([(W // 2 - 44, 118), (W // 2, 72), (W // 2 + 44, 118)], outline=(235, 232, 224, 255), width=6)
    d.rectangle([W // 2 - 32, 118, W // 2 + 32, 160], outline=(235, 232, 224, 255), width=6)
    d.polygon([(W // 2 + 78, 160), (W // 2 + 98, 92), (W // 2 + 118, 160)], fill=(215, 222, 210, 255))
    _centered(d, 176, "PURDUE VILLAGE", _font(64, True), (242, 238, 228, 255), W)
    _centered(d, 248, "ADMINISTRATION  •  250 HARRISON ST", _font(28, False), (207, 185, 145, 255), W)
    _save(im, "tex_pvab_transom_logo.png", (512, 160))

    # 2. Reception Lobby Crest (2:1 aspect, generous margin)
    W, H = 1280, 640
    im = Image.new("RGBA", (W, H), (28, 24, 22, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([36, 36, W - 36, H - 36], outline=(207, 185, 145, 255), width=10)
    d.rectangle([56, 56, W - 56, H - 56], outline=(145, 124, 86, 255), width=4)
    _centered(d, 110, "PURDUE UNIVERSITY RESIDENCES", _font(44, True), (207, 185, 145, 255), W)
    d.line([180, 184, W - 180, 184], fill=(207, 185, 145, 255), width=4)
    _centered(d, 220, "PURDUE VILLAGE", _font(88, True), (248, 246, 240, 255), W)
    _centered(d, 330, "ADMINISTRATION BUILDING", _font(60, True), (248, 246, 240, 255), W)
    _centered(d, 445, "HOUSING OPERATIONS  •  SHOPS & STORAGE", _font(34, False), (207, 185, 145, 255), W)
    _centered(d, 505, "250 HARRISON STREET  •  EST. 1980", _font(30, False), (185, 182, 175, 255), W)
    _save(im, "tex_pvab_lobby_crest.png", (640, 320))

    # 3. Facility Directory Board (3:4 portrait)
    W, H = 960, 1280
    im = Image.new("RGBA", (W, H), (30, 32, 36, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([28, 28, W - 28, H - 28], outline=(207, 185, 145, 255), width=8)
    d.rectangle([52, 52, W - 52, 210], fill=(207, 185, 145, 255))
    _centered(d, 86, "PVAB DIRECTORY", _font(64, True), (24, 24, 26, 255), W)
    _centered(d, 158, "250 HARRISON STREET  •  BLDG 1127", _font(28, True), (45, 42, 38, 255), W)
    rows = [
        ("ROOM 101", "Resident Reception & Key Desk"),
        ("ROOM 104", "Director of Village Operations"),
        ("ROOM 106", "Leasing & Assignments Offices"),
        ("ROOM 110", "Staff Conference Room"),
        ("ROOM 112", "Staff Breakroom & Kitchenette"),
        ("ROOM 115", "ADA Public & Staff Restrooms"),
        ("BAY 120",  "Work-Order Dispatch & Mail"),
        ("BAY 130",  "Residence Halls Storage Hall"),
        ("BAY 140",  "Plumbing, Electrical & Paint"),
        ("BAY 150",  "Grounds Fleet & Loading Docks"),
    ]
    y = 260
    f_rm, f_lb = _font(36, True), _font(34, False)
    for rm, lb in rows:
        d.text((88, y), rm, font=f_rm, fill=(207, 185, 145, 255))
        d.text((310, y), lb, font=f_lb, fill=(240, 240, 236, 255))
        d.line([80, y + 58, W - 80, y + 58], fill=(64, 68, 74, 255), width=2)
        y += 94
    _save(im, "tex_pvab_directory.png", (480, 640))

    # 4. Framed Purdue Village & West Campus Map (4:3)
    W, H = 1280, 960
    im = Image.new("RGBA", (W, H), (242, 238, 228, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([24, 24, W - 24, H - 24], outline=(60, 52, 44, 255), width=10)
    d.rectangle([48, 48, W - 48, 150], fill=(32, 34, 38, 255))
    _centered(d, 74, "PURDUE VILLAGE & WEST CAMPUS SITE MAP", _font(42, True), (207, 185, 145, 255), W)
    # Stylized roads & courts
    d.rectangle([80, 180, W - 80, H - 110], fill=(224, 232, 214, 255), outline=(140, 140, 130, 255), width=3)
    d.line([180, 180, 180, H - 110], fill=(165, 165, 160, 255), width=22)  # Airport Rd
    d.line([180, 760, W - 80, 420], fill=(165, 165, 160, 255), width=20)   # Harrison St
    d.line([180, 290, W - 120, 290], fill=(185, 185, 180, 255), width=14)  # Nimitz Dr
    # Village apartment blocks
    for bx in range(280, 1080, 135):
        for by in (200, 325, 430):
            if bx < 880 or by < 400:
                d.rectangle([bx, by, bx + 95, by + 48], fill=(175, 118, 92, 255), outline=(105, 65, 48, 255), width=3)
    # Highlight PVAB footprint in gold!
    d.polygon([(350, 560), (500, 450), (575, 525), (425, 635)], fill=(207, 185, 145, 255), outline=(30, 30, 30, 255), width=5)
    d.text((385, 535), "PVAB (BLDG 1127)", font=_font(24, True), fill=(25, 25, 25, 255))
    d.text((95, 510), "AIRPORT RD", font=_font(24, True), fill=(65, 65, 65, 255))
    d.text((690, 610), "HARRISON ST", font=_font(24, True), fill=(65, 65, 65, 255))
    d.text((520, 255), "NIMITZ DR — PURDUE VILLAGE COURTS", font=_font(24, True), fill=(65, 65, 65, 255))
    _centered(d, H - 86, "FACILITIES PLANNING  •  WEST LAFAYETTE, IN", _font(28, True), (55, 52, 48, 255), W)
    _save(im, "tex_pvab_campus_map.png", (640, 480))

    # 5. Conference Room Presentation Monitor (16:9)
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (22, 28, 38, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 116], fill=(207, 185, 145, 255))
    _centered(d, 34, "PURDUE UNIVERSITY RESIDENCES  |  PVAB OPERATIONS", _font(34, True), (22, 24, 28, 255), W)
    d.text((70, 155), "QUARTERLY MAINTENANCE & HOUSING TURNOVER DASHBOARD", font=_font(32, True), fill=(242, 244, 248, 255))
    bars = [("HVAC", 0.94, (90, 185, 140)), ("PLUMBING", 0.88, (95, 160, 225)),
            ("APPLIANCES", 0.96, (207, 185, 145)), ("GROUNDS", 0.91, (140, 200, 110))]
    for i, (lbl, val, col) in enumerate(bars):
        bx = 90 + i * 280
        bh = int(val * 310)
        d.rectangle([bx, 560 - bh, bx + 170, 560], fill=(*col, 255))
        d.text((bx + 20, 510 - bh), f"{int(val*100)}%", font=_font(34, True), fill=(245, 245, 245, 255))
        d.text((bx, 580), lbl, font=_font(28, True), fill=(210, 215, 225, 255))
    _centered(d, 648, "250 HARRISON ST  •  94.2% ON-TIME WORK ORDER COMPLETION", _font(26, False), (180, 190, 205, 255), W)
    _save(im, "tex_pvab_conf_screen.png", (640, 360))

    # 6. Maintenance Work-Order Dispatch Whiteboard (16:9)
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (246, 247, 248, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, W - 18, H - 18], outline=(160, 165, 172, 255), width=8)
    d.rectangle([26, 26, W - 26, 118], fill=(32, 36, 42, 255))
    _centered(d, 50, "PVAB MAINTENANCE DISPATCH & WORK-ORDER BOARD", _font(35, True), (207, 185, 145, 255), W)
    cols = ["SHOP", "ASSIGNED", "LOCATION", "STATUS"]
    xs = [64, 310, 620, 990]
    for cx_t, title in zip(xs, cols):
        d.text((cx_t, 145), title, font=_font(30, True), fill=(40, 46, 56, 255))
    d.line([50, 192, W - 50, 192], fill=(60, 65, 75, 255), width=4)
    orders = [
        ("PLUMBING", "Crew A-1", "Bldg 132 Apt 4", "IN PROGRESS", (28, 110, 185)),
        ("ELECTRICAL", "Crew E-2", "Shreve Hall 3F", "DISPATCHED", (195, 120, 25)),
        ("APPLIANCE", "Bay 2 Van", "Hilltop Apt 18", "STAGED DOCK 2", (35, 138, 72)),
        ("FURNITURE", "Forklift 1", "Earhart Turn", "PALLETIZED", (35, 138, 72)),
        ("GROUNDS", "Mower 4", "Nimitz Mall", "SCHEDULED", (90, 96, 110)),
    ]
    y = 220
    for sh, asg, loc, st, col in orders:
        d.text((xs[0], y), sh, font=_font(28, True), fill=(35, 38, 42, 255))
        d.text((xs[1], y), asg, font=_font(28, False), fill=(55, 58, 64, 255))
        d.text((xs[2], y), loc, font=_font(28, False), fill=(55, 58, 64, 255))
        d.text((xs[3], y), st, font=_font(28, True), fill=(*col, 255))
        d.line([50, y + 62, W - 50, y + 62], fill=(210, 214, 220, 255), width=2)
        y += 92
    _save(im, "tex_pvab_work_orders.png", (640, 360))

    # 7. Office Desktop PC Screen (16:9)
    W, H = 1024, 576
    im = Image.new("RGBA", (W, H), (235, 240, 246, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 68], fill=(30, 34, 42, 255))
    d.text((28, 18), "Purdue Housing Portal  •  PVAB Operations", font=_font(28, True), fill=(207, 185, 145, 255))
    d.rectangle([28, 92, 310, 540], fill=(250, 252, 255, 255), outline=(190, 198, 210, 255), width=3)
    d.rectangle([334, 92, 996, 320], fill=(250, 252, 255, 255), outline=(190, 198, 210, 255), width=3)
    d.rectangle([334, 342, 996, 540], fill=(250, 252, 255, 255), outline=(190, 198, 210, 255), width=3)
    for idx, t in enumerate(["Leasing Queue", "Key Inventory", "Work Orders", "Dock Schedule", "Fleet Status"]):
        d.text((48, 120 + idx * 72), f"• {t}", font=_font(24, True), fill=(42, 54, 72, 255))
    d.text((360, 114), "ACTIVE INVENTORY — PVAB WAREHOUSE", font=_font(26, True), fill=(35, 45, 62, 255))
    d.text((360, 168), "Twin XL Mattresses: 148    |    Study Desks: 92", font=_font(24, False), fill=(60, 70, 82, 255))
    d.text((360, 218), "Refrigerators: 44          |    Ranges: 28", font=_font(24, False), fill=(60, 70, 82, 255))
    d.text((360, 368), "DISPATCH QUEUE: 12 Open  •  48 Completed Today", font=_font(26, True), fill=(32, 124, 72, 255))
    _save(im, "tex_pvab_pc_screen.png", (512, 288))

    # 8. Warehouse OSHA Safety Sign (2:1)
    W, H = 1024, 512
    im = Image.new("RGBA", (W, H), (242, 196, 28, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, W - 20, H - 20], outline=(24, 24, 24, 255), width=14)
    d.rectangle([44, 44, W - 44, 184], fill=(24, 24, 24, 255))
    _centered(d, 74, "CAUTION", _font(84, True), (242, 196, 28, 255), W)
    _centered(d, 224, "FORKLIFT & DOCK TRAFFIC", _font(54, True), (22, 22, 22, 255), W)
    _centered(d, 314, "KEEP AISLES CLEAR  •  PPE REQUIRED", _font(40, True), (22, 22, 22, 255), W)
    _centered(d, 396, "PURDUE UNIVERSITY FACILITIES OPERATIONS", _font(30, True), (50, 46, 38, 255), W)
    _save(im, "tex_pvab_safety_sign.png", (512, 256))

    # 9. Loading Dock Header Sign (4:1)
    W, H = 1600, 400
    im = Image.new("RGBA", (W, H), (30, 34, 40, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, W - 20, H - 20], outline=(207, 185, 145, 255), width=10)
    _centered(d, 80, "LOADING DOCK BAYS 1 – 4  •  SHIPPING & RECEIVING", _font(44, True), (248, 246, 240, 255), W)
    _centered(d, 196, "PURDUE UNIVERSITY RESIDENCES  •  HOUSING SHOPS & STORAGE", _font(36, True), (207, 185, 145, 255), W)
    _centered(d, 284, "CHOCK WHEELS BEFORE LOADING  •  AUTHORIZED VEHICLES ONLY", _font(32, False), (200, 204, 210, 255), W)
    _save(im, "tex_pvab_bay_numbers.png", (800, 200))

    # 10. Purdue Maintenance Van Side Decal (3:1)
    W, H = 960, 320
    im = Image.new("RGBA", (W, H), (236, 238, 240, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W - 16, H - 16], outline=(32, 32, 32, 255), width=6)
    d.rectangle([26, 26, W - 26, 120], fill=(28, 28, 30, 255))
    _centered(d, 44, "PURDUE UNIVERSITY", _font(54, True), (207, 185, 145, 255), W)
    _centered(d, 150, "HOUSING & FOOD SERVICES", _font(44, True), (28, 30, 34, 255), W)
    _centered(d, 224, "FACILITIES MAINTENANCE  •  UNIT 1127", _font(34, True), (90, 74, 42, 255), W)
    _save(im, "tex_pvab_van_decal.png", (480, 160))

    # 11. Illuminated Green EXIT Sign (2:1)
    W, H = 512, 256
    im = Image.new("RGBA", (W, H), (14, 72, 38, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([12, 12, W - 12, H - 12], outline=(220, 255, 228, 255), width=8)
    _centered(d, 64, "EXIT", _font(118, True), (225, 255, 232, 255), W)
    _save(im, "tex_pvab_exit_sign.png", (256, 128))

    # 12. Exterior Monument / Entry Plaque (2:1)
    W, H = 1200, 600
    im = Image.new("RGBA", (W, H), (36, 30, 26, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([28, 28, W - 28, H - 28], outline=(207, 185, 145, 255), width=12)
    d.rectangle([50, 50, W - 50, H - 50], outline=(160, 138, 96, 255), width=4)
    _centered(d, 96, "PURDUE UNIVERSITY", _font(48, True), (207, 185, 145, 255), W)
    _centered(d, 192, "PURDUE VILLAGE", _font(86, True), (248, 244, 234, 255), W)
    _centered(d, 308, "ADMINISTRATION BUILDING", _font(58, True), (248, 244, 234, 255), W)
    d.line([200, 412, W - 200, 412], fill=(207, 185, 145, 255), width=4)
    _centered(d, 446, "250 HARRISON STREET  •  BLDG PVAB", _font(36, True), (207, 185, 145, 255), W)
    _save(im, "tex_pvab_ext_monument.png", (600, 300))


if __name__ == "__main__":
    main()
