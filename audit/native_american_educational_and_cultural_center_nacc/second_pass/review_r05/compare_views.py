"""Make side-by-side comparisons of Purdue sources and exact r04 and r05 renders."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

here = Path(__file__).resolve().parent
r04 = here.parent / 'r04_final'
r05 = here.parent / 'r05_final'
old_review = here.parent / 'review_r04'
output = here / 'comparisons'
output.mkdir(exist_ok=True)


def sheet(output_name, rows):
    width, height = 530, 385
    image = Image.new('RGB', (3 * width, len(rows) * height), '#2a2725')
    draw = ImageDraw.Draw(image)
    for row, items in enumerate(rows):
        for col, (label, image_path) in enumerate(items):
            x, y = col * width, row * height
            frame = ImageOps.contain(Image.open(image_path).convert('RGB'), (width - 20, height - 38))
            image.paste(frame, (x + (width - frame.width) // 2, y + 29))
            draw.text((x + 10, y + 8), label, fill='white')
    image.save(output / output_name, quality=91)


sheet('exterior.jpg', [
    [('Purdue tour 0:15, east gable', r04 / 'purdue_tour_0015_east_exterior.png'),
     ('Exact r04 matched street view', old_review / 'renders/review_east_tour_match.jpg'),
     ('Exact r05 matched street view', here / 'renders/review_east_tour_match.jpg')],
    [('Purdue for Life, Fifth Street', r04 / 'purdueforlife_903_north_fifth_exterior.jpg'),
     ('Exact r04 Fifth Street view', r04 / 'renders/01_fifth_street_match.jpg'),
     ('Exact r05 Fifth Street view', r05 / 'renders/01_fifth_street_match.jpg')],
])
sheet('interior.jpg', [
    [('Purdue tour 0:25, living room', r04 / 'purdue_tour_0025_living_room.png'),
     ('Exact r04 fireplace render', r04 / 'renders/07a_welcome_fireplace.jpg'),
     ('Exact r05 wide fireplace view', here / 'renders/review_fireplace_tour_match.jpg')],
    [('Purdue tour 1:06, conference', r04 / 'purdue_tour_0066_conference.png'),
     ('Exact r04 projection conference', r04 / 'renders/10a_east_conference.jpg'),
     ('Exact r05 northeast conference', r05 / 'renders/10a_east_conference.jpg')],
    [('Purdue tour 1:01, map room area', old_review / 'comparisons/purdue_tour_0061.jpg'),
     ('Exact r04 map-room assignment', r04 / 'renders/08_map_room.jpg'),
     ('Exact r05 map-room assignment', r05 / 'renders/08_map_room.jpg')],
])
