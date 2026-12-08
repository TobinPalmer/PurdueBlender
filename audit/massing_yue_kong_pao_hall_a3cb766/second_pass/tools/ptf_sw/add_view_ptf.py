"""add_view_ptf.py: add the m_ptf01 view (PTF p01 cover, SW wall) to camera_fit/points.json, keeping the other views.

Points are on the SW wall plane only: photo x measured (frame peaks, joint profiles, corner), photo y measured
(luminance profiles: rail_prof.py, joint_prof.py); s along the wall from the SW corner from the brick-module map
s(x) = (1341 - x) / (c (x + 1674)), c = 0.01266 (modeler_measurements_2.md section 10). With pitch, roll and sx
fixed at 0 (verticals vertical, image centre = principal point assumed), the 6 free parameters are fixed by the
wall alone; the tower and box A are checks only.
"""
import json

PJ = (r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30\audit'
      r'\massing_yue_kong_pao_hall_a3cb766\second_pass\camera_fit\points.json')


def dump(d):
    """Same layout as add_view_p4.py (copied, not imported: that file rewrites m_p4 on import)."""
    J = json.dumps
    out = ['{', ' "note": %s,' % J(d['note']), ' "views": {']
    names = list(d['views'])
    for n, name in enumerate(names):
        V = d['views'][name]
        out.append('  %s: {' % J(name))
        keys = list(V)
        for k, key in enumerate(keys):
            end = ',' if k < len(keys) - 1 else ''
            if key in ('points', 'checks'):
                rows = [J(r) for r in V[key]]
                out.append('   %s: [' % J(key))
                pairs = [', '.join(rows[i:i + 2]) for i in range(0, len(rows), 2)]
                out += ['    ' + p + (',' if i < len(pairs) - 1 else '') for i, p in enumerate(pairs)]
                out.append('   ]' + end)
            else:
                out.append('   %s: %s%s' % (J(key), J(V[key]), end))
        out.append('  }' + (',' if n < len(names) - 1 else ''))
    out += [' }', '}']
    return '\n'.join(out) + '\n'


IMG = (r'C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/'
       r'massing_yue_kong_pao_hall_a3cb766/refs/sheets/PTF_p01_cover_west_twilight.jpg')
C, XV, X0 = 0.01266, -1674.0, 1341.0
CU, CV, DU, DV = 7.062, 3.300, -0.1732, 0.9849          # SW corner (u, v), wall direction (to the north end)


def s_of(x):
    return (X0 - x) / (C * (x - XV))


def wall(name, x, z, y, s=None):
    s = s_of(x) if s is None else s
    return [name, round(CU + DU * s, 3), round(CV + DV * s, 3), z, x, y]


pts = [wall('corner_top', 1338.0, 12.55, 133.0, s=0.0), wall('far_coping', 622.0, 12.55, 258.0)]
for x, top, bot in ((1085, 289, 598), (1070, 291, 598), (1100, 287, 597), (953, 307, 601), (966, 305, 601),
                    (834, 322, 604), (846, 321, 603)):
    pts += [wall('frame_top_x%d' % x, float(x), 10.07, float(top)), wall('frame_bot_x%d' % x, float(x), 3.07, float(bot))]
for x, ys in ((1235, (212, 326, 440, 552, 666)), (715, (292, 385, 479, 572, 665))):
    for z, y in zip((11.29, 8.85, 6.41, 3.97, 1.54), ys):
        pts.append(wall('joint%.2f_x%d' % (z, x), float(x), z, float(y)))
checks = [['towerW_top_SE', 4.166, 28.8, 15.0, None, None], ['towerW_top_SW', -0.936, 28.8, 15.0, None, None]]
d = json.load(open(PJ))
d['views']['m_ptf01'] = {
    'image': IMG, 'size': [1600, 833],
    'init': [-20.54, -611.64, 1.625, 32.46, 0.0, 0.0, 65.25, 0.0, 0.1534],
    'fixed': ['pitch', 'roll', 'sx'],
    'note': 'PTF p01 cover (SW wall, twilight). Wall-plane points only; pitch/roll/sx fixed at 0 (verticals within '
            '0.5 deg of vertical; principal point assumed at the image centre, so lens and distance trade off '
            'with an unknown crop). s along the wall from the brick-module map (measurements_2 section 10).',
    'points': pts, 'checks': checks}
text = dump(d)
json.loads(text)
open(PJ, 'w', newline='\n').write(text)
print('views', list(d['views']), 'm_ptf01 points', len(pts))
