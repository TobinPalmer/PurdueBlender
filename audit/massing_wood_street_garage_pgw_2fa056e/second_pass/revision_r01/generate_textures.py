"""Generate crisp 2x-supersampled antialiased TrueType RGBA textures for R144 Wood Street Parking Garage (PGW)."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(size, bold=True):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial Bold.ttf",
        "/System/Library/Fonts/SFNS.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def save_2x(img_2x, fname):
    w, h = img_2x.size
    out = img_2x.resize((w // 2, h // 2), Image.Resampling.LANCZOS)
    path = os.path.join(OUT_DIR, fname)
    out.save(path, "PNG")
    print(f"Saved {path} ({out.size[0]}x{out.size[1]})")


def draw_centered(draw, box, text, font, fill):
    x0, y0, x1, y1 = box
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = x0 + (x1 - x0 - tw) / 2 - bb[0]
    ty = y0 + (y1 - y0 - th) / 2 - bb[1]
    draw.text((tx, ty), text, font=font, fill=fill)


def make_clearance_bar():
    W, H = 2048, 256
    img = Image.new("RGBA", (W, H), (235, 186, 36, 255))
    d = ImageDraw.Draw(img)
    # Black diagonal hazard chevrons on left & right ends
    for sx in range(-H, 280, 72):
        d.polygon([(sx, H), (sx + 36, H), (sx + 36 + H, 0), (sx + H, 0)], fill=(26, 26, 28, 255))
    for sx in range(W - 360, W + H, 72):
        d.polygon([(sx, H), (sx + 36, H), (sx + 36 - H, 0), (sx - H, 0)], fill=(26, 26, 28, 255))
    # Clean yellow center plaque with crisp dark border
    d.rectangle([240, 14, W - 240, H - 14], fill=(238, 190, 38, 255), outline=(22, 22, 24, 255), width=10)
    draw_centered(d, (250, 16, W - 250, H - 16), "MAX CLEARANCE  7'-2\"", get_font(126, True), (20, 20, 22, 255))
    save_2x(img, "pgw_clearance_bar.png")


def make_portal_signs():
    # 2x2 atlas: TL=ENTER, TR=EXIT, BL=GRANT ST PERMIT/VISITOR, BR=DO NOT ENTER / ONE WAY
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (24, 24, 26, 255))
    d = ImageDraw.Draw(img)
    gold = (207, 185, 145, 255)
    bright_gold = (232, 206, 148, 255)
    white = (244, 244, 242, 255)
    green = (42, 138, 72, 255)
    red = (182, 38, 38, 255)

    # Quadrant 0 (TL): WOOD STREET GARAGE - ENTER
    d.rectangle([20, 20, 1004, 492], fill=(22, 22, 24, 255), outline=gold, width=10)
    d.rectangle([38, 38, 986, 152], fill=gold)
    draw_centered(d, (40, 38, 984, 152), "PURDUE UNIVERSITY  •  WOOD STREET GARAGE (PGW)", get_font(34, True), (20, 20, 22, 255))
    d.rounded_rectangle([90, 190, 440, 440], radius=22, fill=green)
    draw_centered(d, (90, 190, 440, 440), "ENTER", get_font(96, True), white)
    draw_centered(d, (470, 195, 960, 310), "PERMIT & VISITOR", get_font(54, True), bright_gold)
    draw_centered(d, (470, 310, 960, 425), "CLEARANCE 7'-2\"", get_font(50, True), white)

    # Quadrant 1 (TR): EXIT - THANK YOU
    d.rectangle([1044, 20, 2028, 492], fill=(22, 22, 24, 255), outline=gold, width=10)
    d.rectangle([1062, 38, 2010, 152], fill=gold)
    draw_centered(d, (1064, 38, 2008, 152), "WOOD STREET PARKING GARAGE  •  W. WOOD ST.", get_font(36, True), (20, 20, 22, 255))
    d.rounded_rectangle([1110, 190, 1450, 440], radius=22, fill=red)
    draw_centered(d, (1110, 190, 1450, 440), "EXIT", get_font(104, True), white)
    draw_centered(d, (1480, 205, 1990, 320), "PAY AT GATE", get_font(58, True), bright_gold)
    draw_centered(d, (1480, 320, 1990, 430), "KEEP RIGHT  •  YIELD", get_font(44, True), white)

    # Quadrant 2 (BL): GRANT ST PORTAL
    d.rectangle([20, 532, 1004, 1004], fill=(22, 22, 24, 255), outline=gold, width=10)
    d.rectangle([38, 550, 986, 664], fill=gold)
    draw_centered(d, (40, 550, 984, 664), "WOOD STREET GARAGE  •  120 S. GRANT ST.", get_font(38, True), (20, 20, 22, 255))
    draw_centered(d, (60, 700, 964, 830), "A / B / C PERMITS  •  ENTER / EXIT", get_font(52, True), white)
    draw_centered(d, (60, 840, 964, 960), "MAX CLEARANCE 7'-2\"  •  SPEED LIMIT 5 MPH", get_font(40, True), bright_gold)

    # Quadrant 3 (BR): ONE WAY / WATCH FOR PEDESTRIANS
    d.rectangle([1044, 532, 2028, 1004], fill=(22, 22, 24, 255), outline=gold, width=10)
    draw_centered(d, (1080, 580, 1992, 740), "ONE WAY  →", get_font(112, True), white)
    draw_centered(d, (1080, 760, 1992, 930), "WATCH FOR PEDESTRIANS  •  5 MPH", get_font(48, True), bright_gold)

    save_2x(img, "pgw_portal_enter_exit.png")


def make_wayfinding_sign():
    # Overhead black & Purdue-gold hanging wayfinding bar
    W, H = 2048, 384
    img = Image.new("RGBA", (W, H), (22, 22, 24, 255))
    d = ImageDraw.Draw(img)
    gold = (212, 188, 138, 255)
    d.rectangle([18, 18, W - 18, H - 18], fill=(22, 22, 24, 255), outline=gold, width=14)
    draw_centered(d, (40, 32, W - 40, H - 32), "←  EXIT    •    ELEVATORS    •    STAIRS  →", get_font(96, True), (246, 244, 236, 255))
    save_2x(img, "pgw_wayfinding_sign.png")


def make_level_plaques():
    # 4x2 atlas: Levels 1..7 + Level 8 Roof (color-coded parking deck markers)
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (240, 240, 238, 255))
    d = ImageDraw.Draw(img)
    specs = [
        ("1", "GROUND", (40, 92, 148, 255), "ENTRANCE / EXIT"),
        ("2", "LEVEL 2", (46, 122, 82, 255), "GRANT ST LEVEL"),
        ("3", "LEVEL 3", (156, 98, 34, 255), "PARKING DECK"),
        ("4", "LEVEL 4", (124, 52, 98, 255), "PARKING DECK"),
        ("5", "LEVEL 5", (38, 114, 126, 255), "PARKING DECK"),
        ("6", "LEVEL 6", (166, 62, 48, 255), "PARKING DECK"),
        ("7", "LEVEL 7", (68, 76, 136, 255), "PARKING DECK"),
        ("8", "ROOF", (26, 26, 28, 255), "OPEN AIR DECK"),
    ]
    cw, ch = W // 4, H // 2
    for idx, (num, title, col, sub) in enumerate(specs):
        gx, gy = idx % 4, idx // 4
        x0, y0 = gx * cw, gy * ch
        d.rectangle([x0 + 16, y0 + 16, x0 + cw - 16, y0 + ch - 16], fill=col, outline=(240, 236, 224, 255), width=8)
        d.rectangle([x0 + 26, y0 + 26, x0 + cw - 26, y0 + 120], fill=(22, 22, 24, 255))
        draw_centered(d, (x0 + 28, y0 + 28, x0 + cw - 28, y0 + 118), title, get_font(56, True), (218, 194, 140, 255))
        draw_centered(d, (x0 + 24, y0 + 135, x0 + cw - 24, y0 + 385), num, get_font(220, True), (248, 248, 246, 255))
        draw_centered(d, (x0 + 24, y0 + 395, x0 + cw - 24, y0 + ch - 26), sub, get_font(34, True), (238, 236, 228, 255))
    save_2x(img, "pgw_level_plaques.png")


def make_elevator_directory():
    W, H = 1536, 1024
    img = Image.new("RGBA", (W, H), (24, 24, 26, 255))
    d = ImageDraw.Draw(img)
    gold = (207, 185, 145, 255)
    white = (244, 244, 240, 255)
    d.rectangle([28, 28, W - 28, H - 28], fill=(22, 22, 24, 255), outline=gold, width=16)
    d.rectangle([54, 54, W - 54, 210], fill=gold)
    draw_centered(d, (54, 54, W - 54, 210), "WOOD STREET PARKING GARAGE  (PGW)", get_font(56, True), (20, 20, 22, 255))
    draw_centered(d, (64, 230, W - 64, 330), "ELEVATOR DIRECTORY  •  120 S. GRANT ST.", get_font(44, True), gold)
    lines = [
        ("LEVEL 8 (ROOF)", "OPEN-AIR ROOFTOP PARKING DECK"),
        ("LEVELS 3 – 7", "COVERED PERMIT & VISITOR PARKING"),
        ("LEVEL 2", "S. GRANT ST. PORTAL & RAWLS HALL ACCESS"),
        ("LEVEL 1 (GROUND)", "W. WOOD ST. ENTER / EXIT & ADA LOBBY (PGW1)"),
        ("LOWER TUNNEL", "RAWLS HALL • KRANNERT • YOUNG • PMU"),
    ]
    y = 370
    for left, right in lines:
        d.line([(90, y - 16), (W - 90, y - 16)], fill=(64, 62, 56, 255), width=3)
        d.text((100, y + 6), left, font=get_font(42, True), fill=gold)
        d.text((540, y + 6), right, font=get_font(38, False), fill=white)
        y += 116
    save_2x(img, "pgw_elevator_directory.png")


if __name__ == "__main__":
    make_clearance_bar()
    make_portal_signs()
    make_wayfinding_sign()
    make_level_plaques()
    make_elevator_directory()
    print("ALL PGW TEXTURES GENERATED!")
