"""Build research viewpoint_log.json from reference_index.json (Stewart Center, second pass).

Usage: python make_viewpoint_log.py [--dump]
  --dump  print id | viewpoint | shows for every non-plan reference (to check the estimates)

The approximate local positions are the modeler's estimates from the image content (landmarks,
facade foreshortening, shadow direction) and the viewpoint text in reference_index.json.
Local frame: metres, +X east, +Y north, origin at the manifest placement origin.
Heading: compass degrees the camera looks toward (0 = north, 90 = east).
"""
import json
import os
import sys

WC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
IDX = os.path.join(WC, 'audit', 'stewart_center', 'second_pass', 'reference_index.json')
OUT = os.path.join(WC, 'research', 'second_pass', 'buildings', 'stewart_center', 'viewpoint_log.json')

# id: (x, y, z_eye, heading_deg, horizontal_fov_deg_or_None, confidence, note)
EST = {
    'ea_1332': (-5, -150, 1.6, 0, 40, 'medium', 'far south across the mall; whole south front'),
    'ea_1348': (110, -120, 25, 315, 45, 'low', 'elevated from the SE; south and east faces, roof hips'),
    'ea_1328': (-90, -110, 1.6, 60, 45, 'low', 'SSW looking ENE along the south front'),
    'pced_stew_clean': (-150, -40, 40, 70, 60, 'medium', 'drone WSW; west entrance, Loeb west face, fly tower, roofs'),
    'ea_1327': (-75, -70, 1.6, 5, 45, 'low', 'near the SW corner looking north along the west wing'),
    'ea_1338': (-75, -70, 1.6, 10, 45, 'low', 'near the SW corner looking north'),
    'ea_1335': (-150, -10, 1.6, 90, 45, 'low', 'Memorial Mall west of the building looking east'),
    'ea_1324': (-95, -3, 1.6, 90, 50, 'medium', 'in front of the west (foyer) entrance looking east'),
    'ea_1323': (-120, 40, 1.6, 110, 45, 'low', 'WNW looking ESE at the Loeb west face'),
    'ea_1336': (-120, 40, 1.6, 110, 45, 'low', 'WNW looking ESE'),
    'ea_1321': (-95, -95, 1.6, 45, 45, 'low', 'SW looking NE at the south front during construction'),
    'ea_1334': (-160, -50, 1.6, 75, 45, 'low', 'WSW across Memorial Mall during construction'),
    'ea_1329': (-130, -35, 1.6, 80, 45, 'low', 'WSW across the lawn looking east'),
    'ea_1339': (-100, -90, 1.6, 40, 45, 'low', 'SW corner across the street'),
    'ea_1330': (-85, -15, 1.6, 50, 50, 'low', 'close, SW of the west entrance, looking NE'),
    'ea_1331': (-78, -5, 1.6, 70, 55, 'low', 'close to the west entrance stair cheek wall'),
    'ea_1326': (-90, -20, 1.6, 50, 50, 'low', 'SW of the west entrance looking NE'),
}


def kind(ref):
    rid = ref['id']
    vp = (ref.get('viewpoint') or '').lower()
    shows = ' '.join(ref.get('shows') or []).lower()
    if 'plan' in vp and ('north up' in vp or 'drawing' in vp):
        return 'plan_or_drawing'
    if rid.startswith(('lidar', 'esri')):
        return 'aerial_or_lidar'
    if shows.startswith('interior') or 'interior:' in shows[:12]:
        return 'interior_photo'
    return 'exterior_photo'


def main():
    idx = json.load(open(IDX, encoding='utf-8'))
    refs = idx['references']
    dump = '--dump' in sys.argv
    out = []
    for r in refs:
        k = kind(r)
        e = EST.get(r['id'])
        rec = {
            'id': r['id'],
            'kind': k,
            'viewpoint_text': r.get('viewpoint'),
            'shows': r.get('shows'),
            'captured': r.get('captured'),
            'local_path': r.get('local_path'),
        }
        if e:
            rec['approx_camera_local'] = {'x': e[0], 'y': e[1], 'z_eye': e[2], 'heading_deg': e[3],
                                          'hfov_deg': e[4], 'confidence': e[5], 'note': e[6]}
        else:
            rec['approx_camera_local'] = None
        out.append(rec)
        if dump and k != 'plan_or_drawing':
            print(f"{r['id']} | {k} | {r.get('viewpoint')} | {'; '.join(r.get('shows') or [])[:150]}")
    doc = {
        'building_id': 'stewart_center',
        'frame': 'asset-local metres, +X east, +Y north, origin at manifest placement origin (campus XY 91.05, -253.375)',
        'heading_convention': 'compass degrees the camera looks toward (0 = north, 90 = east)',
        'note': 'Approximate camera positions are modeler estimates from image content and the reference_index viewpoint text; they are used to place matched-view cameras. Plans and drawings are north-up and have no camera.',
        'views': out,
    }
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(doc, f, indent=1)
    print('wrote', OUT, len(out), 'views;', sum(1 for o in out if o['approx_camera_local']), 'with camera estimates')


if __name__ == '__main__':
    main()
