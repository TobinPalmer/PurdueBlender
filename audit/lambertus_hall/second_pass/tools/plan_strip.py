import sys
from PIL import Image, ImageDraw, ImageFont
PX_M = 14.567
PLANS = {  # name: (file, wall_x, off)
 'A': ('pdfimg/obj79_1766x1595.jpg', 224, None),
 'B': ('pdfimg/obj80_1857x1587.jpg', 249, 34),
 'C': ('pdfimg/obj81_1636x1563.jpg', 130, -11),
 'D': ('pdfimg/obj82_1749x1544.jpg', 142, 0),
 'E': ('pdfimg/obj85_2127x1534.jpg', 528, -33),
 'F': ('pdfimg/obj86_1657x1596.jpg', 172, -24),
}
def to_px(plan, x, y):
    f, wx, off = PLANS[plan]
    off = off or 0
    return wx + (x + 4.2) * PX_M, 386.5 + off + (11.325 - y) * PX_M
def crop(plan, x0, x1, y0, y1, scale=3, tick=1.0):
    f, wx, off = PLANS[plan]
    im = Image.open(f).convert('RGB')
    pxa, pya = to_px(plan, x0, y1); pxb, pyb = to_px(plan, x1, y0)
    box = (int(pxa), int(pya), int(pxb), int(pyb))
    c = im.crop(box).resize(((box[2]-box[0])*scale, (box[3]-box[1])*scale), Image.LANCZOS)
    W = c.width + 60
    out = Image.new('RGB', (W, c.height + 20), 'white'); out.paste(c, (60, 20))
    d = ImageDraw.Draw(out)
    y = int(y0)
    import math
    yy = math.ceil(y0 / tick) * tick
    while yy <= y1:
        _, py = to_px(plan, x0, yy); py = (py - box[1]) * scale + 20
        d.line([(50, py), (60, py)], fill='red'); d.text((2, py - 6), '%.0f' % yy if tick >= 1 else '%.1f' % yy, fill='red')
        yy += tick
    xx = math.ceil(x0 / 2) * 2
    while xx <= x1:
        px, _ = to_px(plan, xx, y1); px = (px - box[0]) * scale + 60
        d.line([(px, 12), (px, 20)], fill='blue'); d.text((px - 6, 0), '%.0f' % xx, fill='blue')
        xx += 2
    d.text((62, 22), plan, fill='magenta')
    return out
if __name__ == '__main__':
    # usage: plan_strip.py out.jpg scale tick spec [spec ...]  spec = PLAN:x0:x1:y0:y1
    out, scale, tick = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
    ims = []
    for spec in sys.argv[4:]:
        p, x0, x1, y0, y1 = spec.split(':')
        ims.append(crop(p, float(x0), float(x1), float(y0), float(y1), scale, tick))
    W = sum(i.width for i in ims) + 10 * (len(ims) - 1); H = max(i.height for i in ims)
    sheet = Image.new('RGB', (W, H), 'gray'); x = 0
    for i in ims: sheet.paste(i, (x, 0)); x += i.width + 10
    if sheet.width > 1600:
        r = 1600 / sheet.width; sheet = sheet.resize((1600, int(H * r)), Image.LANCZOS)
    sheet.save(out, quality=88); print(out, sheet.size)
