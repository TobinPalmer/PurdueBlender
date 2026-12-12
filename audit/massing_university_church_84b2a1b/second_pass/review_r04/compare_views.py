"""Pair retained source images with renders of the exact University Church revision."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageOps

here = Path(__file__).resolve().parent
staged = here.parent
model_renders = staged / 'r04/final'
out = here / 'comparisons'
out.mkdir(exist_ok=True)


def contact(filename, rows):
    width, height = 730, 445
    canvas = Image.new('RGB', (2*width, height*len(rows)), '#2a2725')
    draw = ImageDraw.Draw(canvas)
    for row, pair in enumerate(rows):
        for col, (label, file) in enumerate(pair):
            x = col * width
            y = row * height
            original = file if isinstance(file, Image.Image) else Image.open(file)
            frame = ImageOps.contain(original.convert('RGB'), (width-18,height-35))
            canvas.paste(frame,(x+(width-frame.width)//2,y+26))
            draw.text((x+10,y+8),label,fill='white')
    canvas.save(out / filename,quality=90)


views = {
    'south' : [('Bohao Zhao, 2013 southeast corner', staged / 'COMMONS-PAN-2013_south_daylight_1600.jpg'),
               ('Exact r04 at street height', here / 'daylight_street.jpg')],
    'portico': [('Purdue Debris 1965, frontal sanctuary portico', staged / 'DEBRIS-1965_sanctuary_portico_frontal_1600.jpg'),
                ('Exact r04 south elevation', model_renders / 'south.jpg')],
    'palladian': [('Purdue Debris 1963, east wing south entrance', staged / 'DEBRIS-1963_east_wing_south_gable_frontal_1600.jpg'),
                  ('Exact r04 east wing close view', here / 'east_entrance.jpg')],
    'chancel': [('Purdue Debris 1962, historic nave and chancel', staged / 'DEBRIS-1962_chancel_north_wall_interior.jpg'),
                ('Exact r04 modern lecture room toward chancel', model_renders / 'uc114_front.jpg')],
    'gallery': [('Purdue Debris 1960, historic gallery and side arches', staged / 'DEBRIS-1960-INT_sanctuary_looking_south_balcony_1600.jpg'),
                ('Exact r04 UC114 looking toward south gallery', model_renders / 'uc114_gallery.jpg')],
    'floor_plan': [('Purdue OEP first-floor plan', staged / 'OEP-PLAN-F1-2026_local_metre_grid_1600.jpg'),
                   ('Exact r04 first-floor cutaway rotated north up', Image.open(model_renders / 'f1_plan.jpg').transpose(Image.Transpose.ROTATE_180))],
    'seat_chart': [('Purdue Registrar UC114 fixed seating chart', staged / 'REGISTRAR-UC114-2026_seating_chart_1600.jpg'),
                   ('Exact r04 first-floor cutaway, front at north', model_renders / 'f1_plan.jpg')],
    'east_chapel': [('Purdue Debris 1945, East Wing chapel and social room', staged / 'DEBRIS-1945-INT_east_wing_184_chapel_and_basement_1400.jpg'),
                    ('Exact r04 former East Wing chapel reconstruction', model_renders / 'east_chapel.jpg')],
}
options = sys.argv[1:]
if not options or 'exterior' in options:
    contact('exterior.jpg',[views[key] for key in ('south','portico','palladian')])
if not options or 'interior' in options:
    contact('interior.jpg',[views[key] for key in ('chancel','gallery','east_chapel')])
if not options or 'plans' in options:
    contact('plans.jpg',[views[key] for key in ('floor_plan','seat_chart')])

if not options or 'modern' in options:
    photos = Image.open(here / 'purdue_math_2021_uc114_00_Image12.jpg')
    contact('modern_uc114.jpg', [
        [('Purdue Mathematics 2021, toward chancel and screen', photos.crop((333,60,597,259))),
         ('Exact r04 looking toward chancel and screen', model_renders / 'uc114_front.jpg')],
        [('Purdue Mathematics 2021, toward gallery', photos.crop((63,60,328,259))),
         ('Exact r04 looking toward gallery', model_renders / 'uc114_gallery.jpg')],
        [('Purdue Mathematics 2021, side view', photos.crop((872,60,1138,259))),
         ('Purdue Mathematics 2021, fitted lectern', photos.crop((603,60,869,259)))],
    ])
