"""Assemble the visual comparisons against the local Knoy source archive."""
from pathlib import Path
from PIL import Image, ImageDraw

review = Path(__file__).parent
stage = review.parent / "r02"
sources = Path("audit/knoy_hall/second_pass/sources")

def sheet(name, pairs):
    w, h = 1300, 390
    canvas = Image.new("RGB", (w, h * len(pairs)), (25,25,25))
    draw = ImageDraw.Draw(canvas)
    for row, pair in enumerate(pairs):
        for col, path in enumerate(pair):
            with Image.open(path) as image:
                image.thumbnail((630, 355))
                x, y = col * 650, row * h
                canvas.paste(image, (x + (630 - image.width)//2, y + 22))
                draw.text((x+4,y+4), path.stem, fill="white")
    canvas.save(review/name,quality=88)

details=stage/"details"
outside=stage/"exterior"
def source(name): return sources / (name+".jpg")
def detail(name): return details / (name+".jpg")
def ext(name): return outside / (name+".jpg")
sheet("entrances_compared.jpg", [
    (source("gateway2018_p38_knoy_hall_1984_entrance"),detail("match_p38")),
    (source("purdue_polytechnic_knoy_featured"),detail("match_featured")),
    (source("flickr_69087768_knoy_west_nw_entrance"),detail("close_west_entrance")),
])
sheet("envelope_compared.jpg", [
    (source("ecn_cam67_2020_08_04_knoy_sunlit_south_west"),ext("sw")),
    (source("ecn_cam68_2020_08_25_knoy_nw_west_oblique"),ext("nw")),
    (source("purdue_campus_bldg75_historic_photo"),ext("ne")),
    (source("indianamap_ortho_2023_knoy_roof_detail"),ext("top")),
])
sheet("interior_compared.jpg", [
    (source("psd4198_knoy_hallway_2009"),detail("int_lobby")),
    (source("polytechnic_knoy_interior_labs_sheet"),detail("int_lab_L1")),
    (source("polytechnic_knoy_interior_labs_sheet"),detail("int_lab_L3")),
])
