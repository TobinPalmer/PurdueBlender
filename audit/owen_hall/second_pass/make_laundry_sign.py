"""Generate dedicated packed RGBA texture owen_laundry_sign.png matching Owen Hall's bronze/gold/teal signage."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT_PATH = os.path.abspath(os.path.join("audit", "owen_hall", "second_pass", "textures", "owen_laundry_sign.png"))


def load_font(candidates, size):
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def main():
    W, H = 1280, 400
    bg = (41, 27, 18, 255)
    gold = (224, 194, 120, 255)
    border = (197, 167, 107, 255)
    teal = (36, 131, 129, 255)

    img = Image.new("RGBA", (W, H), bg)
    draw = ImageDraw.Draw(img)

    # Outer gold frame
    draw.rectangle([18, 18, W - 19, H - 19], outline=border, width=8)
    # Center Purdue teal accent divider
    draw.rectangle([210, 222, W - 210, 232], fill=teal)

    serif_cands = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/mnt/c/Windows/Fonts/georgiab.ttf",
        "/mnt/c/Windows/Fonts/timesbd.ttf",
    ]
    sans_cands = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/mnt/c/Windows/Fonts/arialbd.ttf",
    ]
    f_title = load_font(serif_cands, 62)
    f_sub = load_font(sans_cands, 36)

    title = "OWEN HALL CENTRAL LAUNDRY"
    tb = draw.textbbox((0, 0), title, font=f_title)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    draw.text(((W - tw) // 2, 118), title, font=f_title, fill=gold)

    sub = "WASHERS  \u2022  DRYERS  \u2022  BOILEREXPRESS"
    sb = draw.textbbox((0, 0), sub, font=f_sub)
    sw, sh = sb[2] - sb[0], sb[3] - sb[1]
    draw.text(((W - sw) // 2, 272), sub, font=f_sub, fill=gold)

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    img.save(OUT_PATH, "PNG")
    print("WROTE:", OUT_PATH, img.size)


if __name__ == "__main__":
    main()
