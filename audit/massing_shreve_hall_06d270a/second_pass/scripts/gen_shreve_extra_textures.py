"""Extra 2 crisp TrueType RGBA textures for Shreve Hall (heritage art & elevator floor directory)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path("audit/massing_shreve_hall_06d270a/second_pass/textures")
OUT.mkdir(parents=True, exist_ok=True)


def get_font(size, bold=True):
    cands = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
    )
    for p in cands:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def center_text(d, W, y, txt, fnt, fill):
    bb = d.textbbox((0, 0), txt, font=fnt)
    d.text(((W - (bb[2] - bb[0])) // 2, y), txt, fill=fill, font=fnt)


def gen_heritage_art():
    W, H = 1024, 576
    img = Image.new("RGBA", (W, H), (24, 34, 50, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([18, 18, W - 19, H - 19], outline=(212, 178, 96, 255), width=6)
    d.rectangle([34, 34, W - 35, H - 35], outline=(118, 102, 68, 255), width=2)
    center_text(d, W, 54, "PURDUE UNIVERSITY  •  RESIDENCE HALLS HERITAGE", get_font(26, True), (222, 188, 104, 255))
    # Architectural silhouette of Shreve Hall H-plan twin towers + north colonnade
    d.rectangle([160, 150, 290, 355], fill=(164, 78, 56, 255), outline=(228, 212, 184, 255), width=3)
    d.rectangle([734, 150, 864, 355], fill=(164, 78, 56, 255), outline=(228, 212, 184, 255), width=3)
    d.rectangle([290, 275, 734, 355], fill=(214, 202, 178, 255), outline=(238, 228, 208, 255), width=3)
    for x in range(320, 710, 38):
        d.rectangle([x, 286, x + 22, 346], fill=(38, 52, 74, 255))
    for wx in (212, 786):
        for wy in range(166, 336, 24):
            d.rectangle([wx, wy, wx + 26, wy + 14], fill=(218, 224, 232, 255))
    d.line([(120, 384), (W - 120, 384)], fill=(212, 178, 96, 255), width=3)
    center_text(d, W, 406, "ELEANOR B. SHREVE HALL", get_font(54, True), (248, 244, 234, 255))
    center_text(d, W, 476, "WALTER SCHOLER & ASSOCIATES  •  OPENED 1970  •  1275 THIRD STREET", get_font(24, False), (212, 194, 154, 255))
    img.save(OUT / "tex_shreve_heritage_art.png")


def gen_floor_dir():
    W, H = 512, 768
    img = Image.new("RGBA", (W, H), (24, 26, 30, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([12, 12, W - 13, H - 13], outline=(206, 170, 78, 255), width=6)
    d.rectangle([18, 18, W - 19, 108], fill=(206, 170, 78, 255))
    center_text(d, W, 38, "SHREVE HALL", get_font(44, True), (20, 20, 24, 255))
    center_text(d, W, 128, "BUILDING DIRECTORY", get_font(28, True), (236, 204, 108, 255))
    rows = [
        ("F5 – F8", "Upper Residential Floors"),
        ("F3 – F4", "Residential Floors & Lounges"),
        ("F2", "URSC Overlook & Study Rooms"),
        ("F2", "Conference Rooms A & B"),
        ("F1", "24-Hr Front Desk & Mailroom"),
        ("F1", "URSC Study & Purdue IT Lab"),
        ("F1", "Grand Piano Lounge"),
        ("F1", "Rec Room, Kitchen & Laundry"),
    ]
    for i, (fl, desc) in enumerate(rows):
        y = 186 + i * 68
        d.rectangle([32, y, 134, y + 48], fill=(46, 52, 62, 255), outline=(206, 170, 78, 255), width=2)
        d.text((44, y + 11), fl, fill=(242, 208, 104, 255), font=get_font(22, True))
        d.text((150, y + 12), desc, fill=(238, 240, 244, 255), font=get_font(21, False))
    img.save(OUT / "tex_shreve_floor_dir.png")


if __name__ == "__main__":
    gen_heritage_art()
    gen_floor_dir()
    print("Generated 2 extra Shreve Hall textures in", OUT)
