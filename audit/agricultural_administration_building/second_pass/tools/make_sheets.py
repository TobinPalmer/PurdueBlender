"""AGAD second-pass sheets (plain Python + PIL; no Blender).

Usage: python make_sheets.py <rev> [--prev baseline|rNN]

Reads the chain outputs in audit/<id>/second_pass/<rev>/ and writes, all <= 1600 px wide (JPEG):
  <rev>/comparisons/matched_<SID>_<VID>.jpg     reference photo | matched render (fitted camera, viewpoint_log)
  <rev>/comparisons/before_after_<view>.jpg     <prev> view | <rev> view, one per official view present in both
  <rev>/comparisons/before_after_sheet.jpg      6 key views, <prev> above <rev>
  <rev>/contact_sheet_<rev>.jpg                 every official view of <rev>
  <rev>/closeups/contact_closeups_<rev>.jpg     every close-up
  <rev>/render_meta.json                        merged camera/render settings of parts A and B + matched + close-ups
Sheets are presentation copies; the PNGs next to them are the renders.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
BID = 'agricultural_administration_building'
SP = os.path.join(REPO, 'audit', BID, 'second_pass')
CACHE = os.path.join(os.path.dirname(REPO), 'cache', BID)
SRC = os.path.join(SP, 'sources')
PHOTOS = {
    'S03': (os.path.join(SRC, 'photo_purdue_ag_north_elevation.jpg'), 'S03 Purdue Ag north elevation'),
    'S07': (os.path.join(SRC, 'photo_purdue_stories_2023_east_entry.jpg'), 'S07 Purdue Stories 2023 east entry'),
    'S08': (os.path.join(CACHE, 'refs', 'helper2_external', 'agad_flickr_courthouselover_53919953823.jpg'),
            'S08 Flickr courthouselover 53919953823 (NE)'),
    'S09': (os.path.join(CACHE, 'refs', 'helper2_external', 'agad_flickr_jacistarkey_9403214551.jpg'),
            'S09 Flickr jacistarkey 9403214551 (north portal)'),
}
VIEWS = ['north', 'south', 'east', 'west', 'northeast', 'northwest', 'southeast', 'southwest', 'roof',
         'eye_south', 'eye_north', 'eye_east', 'eye_west']
KEY_VIEWS = ['north', 'northeast', 'east', 'eye_north', 'southwest', 'roof']
MAXW = 1600
GAP = 12
BG = (24, 24, 26)


def font(sz):
    for name in ('arial.ttf', 'DejaVuSans.ttf'):
        try:
            return ImageFont.truetype(name, sz)
        except OSError:
            pass
    return ImageFont.load_default()


F16 = font(16)


def label(im, text):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = d.textbbox((8, 6), text, font=F16)
    d.rectangle((0, 0, x1 + 8, y1 + 6), fill=(0, 0, 0))
    d.text((8, 6), text, fill=(255, 255, 255), font=F16)
    return im


def fit_h(im, h):
    return im.resize((max(1, int(round(im.width * h / float(im.height)))), h), Image.LANCZOS)


def fit_w(im, w):
    return im.resize((w, max(1, int(round(im.height * w / float(im.width))))), Image.LANCZOS)


def side_by_side(a, b, la, lb):
    """Equal heights, total width <= MAXW."""
    h = min(a.height, b.height, 900)
    a, b = fit_h(a, h), fit_h(b, h)
    tw = a.width + b.width + GAP
    if tw > MAXW:
        k = (MAXW - GAP) / float(a.width + b.width)
        h = int(h * k)
        a, b = fit_h(a, h), fit_h(b, h)
    out = Image.new('RGB', (a.width + b.width + GAP, h), BG)
    out.paste(label(a, la), (0, 0))
    out.paste(label(b, lb), (a.width + GAP, 0))
    return out


def grid(items, cols, cell_w):
    """items: [(PIL image, label)] -> grid of cells cell_w wide (heights follow the first image's aspect)."""
    if not items:
        return None
    cell_h = int(round(items[0][0].height * cell_w / float(items[0][0].width)))
    rows = (len(items) + cols - 1) // cols
    out = Image.new('RGB', (cols * cell_w + (cols - 1) * GAP, rows * cell_h + (rows - 1) * GAP), BG)
    for i, (im, lb) in enumerate(items):
        t = label(im.convert('RGB').resize((cell_w, cell_h), Image.LANCZOS), lb)
        out.paste(t, ((i % cols) * (cell_w + GAP), (i // cols) * (cell_h + GAP)))
    return out


def load_json(p):
    if os.path.exists(p):
        with open(p, encoding='utf-8') as fh:
            return json.load(fh)
    return None


def save(im, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, quality=88)
    print('wrote', os.path.relpath(path, REPO), im.size)


def main():
    argv = sys.argv[1:]
    rev = argv[0]
    prev = argv[argv.index('--prev') + 1] if '--prev' in argv else 'baseline'
    rd = os.path.join(SP, rev)
    pd = os.path.join(SP, 'baseline_next30') if prev == 'baseline' else os.path.join(SP, prev)
    rec = load_json(os.path.join(rd, 'build_record.json')) or {}
    sha12 = (rec.get('asset_sha256') or '?' * 12)[:12]
    tag = '%s %s' % (rev, sha12)

    # matched comparisons
    mm = load_json(os.path.join(rd, 'comparisons', 'matched_render_meta.json')) or {'cameras': {}}
    for sid, cam in sorted(mm['cameras'].items()):
        if not cam.get('written') or sid not in PHOTOS or not os.path.exists(PHOTOS[sid][0]):
            print('skip matched', sid, cam.get('error') or cam.get('written'))
            continue
        ref = Image.open(PHOTOS[sid][0]).convert('RGB')
        ren = Image.open(os.path.join(rd, 'comparisons', cam['file'])).convert('RGB')
        sh = side_by_side(ref, ren, 'reference: ' + PHOTOS[sid][1],
                          'render %s, fitted camera %s' % (tag, cam['view_id']))
        save(sh, os.path.join(rd, 'comparisons', 'matched_%s_%s.jpg' % (sid, cam['view_id'].split('_')[0])))

    # before / after
    pairs = []
    for v in VIEWS:
        a, b = os.path.join(pd, v + '.png'), os.path.join(rd, v + '.png')
        if os.path.exists(a) and os.path.exists(b):
            ia, ib = Image.open(a).convert('RGB'), Image.open(b).convert('RGB')
            save(side_by_side(ia, ib, '%s: %s' % (prev, v), '%s: %s' % (tag, v)),
                 os.path.join(rd, 'comparisons', 'before_after_%s.jpg' % v))
            pairs.append((v, ia, ib))
    key = [p for p in pairs if p[0] in KEY_VIEWS]
    if key:
        # two before|after pairs per row: [prev v1 | rev v1 | prev v2 | rev v2]
        items = []
        for v, ia, ib in key:
            items += [(ia, '%s %s' % (prev, v)), (ib, '%s %s' % (rev, v))]
        cols = 4 if len(items) >= 4 else len(items)
        save(grid(items, cols, (MAXW - (cols - 1) * GAP) // cols), os.path.join(rd, 'comparisons',
                                                                              'before_after_sheet.jpg'))

    # contact sheets
    got = [(Image.open(os.path.join(rd, v + '.png')), v) for v in VIEWS if os.path.exists(os.path.join(rd, v + '.png'))]
    if got:
        save(grid(got, 4, (MAXW - 3 * GAP) // 4), os.path.join(rd, 'contact_sheet_%s.jpg' % rev))
    cm = load_json(os.path.join(rd, 'closeups', 'closeups_meta.json')) or {'cameras': {}}
    cl = [(Image.open(os.path.join(rd, 'closeups', n + '.png')), n) for n in cm['cameras']
          if os.path.exists(os.path.join(rd, 'closeups', n + '.png'))]
    if cl:
        save(grid(cl, 3, (MAXW - 2 * GAP) // 3), os.path.join(rd, 'closeups', 'contact_closeups_%s.jpg' % rev))

    # merged render meta
    meta = {'revision': rev, 'asset_sha256': rec.get('asset_sha256'), 'builder_sha256': rec.get('builder_sha256'),
            'engine': 'CYCLES CPU (scripts/second_pass/sp_render.py setup_scene; denoised)',
            'review_views': {}, 'matched': mm, 'closeups': cm}
    for part in ('partA', 'partB'):
        rs = load_json(os.path.join(rd, 'render_settings_%s.json' % part))
        if rs:
            meta['review_views'][part] = rs
    if not rec:
        print('no build_record.json in', rev, '- render_meta.json not written')
        return
    with open(os.path.join(rd, 'render_meta.json'), 'w', encoding='utf-8') as fh:
        json.dump(meta, fh, indent=1, sort_keys=True, default=str)
    print('wrote', os.path.relpath(os.path.join(rd, 'render_meta.json'), REPO))


if __name__ == '__main__':
    main()
