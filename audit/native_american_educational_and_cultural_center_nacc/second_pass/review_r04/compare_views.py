from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
FINAL = HERE.parent / 'r04_final'
OUTPUT = HERE / 'comparisons'
OUTPUT.mkdir(exist_ok=True)


def contact(items, output, cell=(730, 440)):
    width, height = cell
    canvas = Image.new('RGB', (width * 2, height * ((len(items) + 1) // 2)), '#2a2725')
    draw = ImageDraw.Draw(canvas)
    for index, (label, source) in enumerate(items):
        x, y = (index % 2) * width, (index // 2) * height
        draw.text((x + 12, y + 8), label, fill='white')
        frame = ImageOps.contain(Image.open(source).convert('RGB'), (width - 20, height - 37))
        canvas.paste(frame, (x + (width - frame.width) // 2, y + 28))
    canvas.save(OUTPUT / output, quality=90)


def frame(video, second):
    source = OUTPUT / f'purdue_tour_{second:04d}.jpg'
    video.set(cv2.CAP_PROP_POS_MSEC, second * 1000)
    success, pixels = video.read()
    if not success:
        raise RuntimeError(f'Could not read source frame at {second}s')
    if not cv2.imwrite(str(source), pixels):
        raise OSError(source)
    return source


def render(filename):
    return FINAL / 'renders' / f'{filename}.jpg'


video = cv2.VideoCapture(str(HERE.parent / 'purdue_tour.mp4'))
print('Official tour length', video.get(cv2.CAP_PROP_FRAME_COUNT) / video.get(cv2.CAP_PROP_FPS))
contact([(f'Purdue NAECC tour at {second}s', frame(video, second)) for second in (15, 20, 25, 29, 35, 43, 49, 56, 61, 66, 72, 76)], 'tour_contact.jpg', (540, 320))
video.release()
contact([
    ('Purdue for Life north photograph', FINAL / 'purdueforlife_903_north_fifth_exterior.jpg'),
    ('Exact r04 north elevation', render('01_fifth_street_match')),
    ('Official Purdue NAECC tour at 15s', FINAL / 'purdue_tour_0015_east_exterior.png'),
    ('Exact r04 north and east at street height', HERE / 'renders' / 'review_east_tour_match.jpg'),
    ('2023 Indiana aerial with Purdue building footprint', FINAL / 'indiana_2023_ortho_nacc_overlay.jpg'),
    ('Exact r04 roof plan', render('06_roof_airphoto')),
], 'exterior.jpg')
contact([
    ('Official Purdue NAECC tour at 25s', FINAL / 'purdue_tour_0025_living_room.png'),
    ('Exact r04 welcome fireplace', render('07a_welcome_fireplace')),
    ('Official Purdue NAECC tour at 66s', FINAL / 'purdue_tour_0066_conference.png'),
    ('Exact r04 upper conference room', render('10a_east_conference')),
], 'interior.jpg')
