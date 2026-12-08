"""ptf_aspect_record.py: store the adopted PTF p01 camera (ptf_aspect_fit3.py run 'wall+west+VP, a, sx free')
as camera_fit.json record 'm_ptf01_aspect' and write camera_fit/PTF_p01_unsqueezed.jpg (the cover image resized
to round(1600 / a) x 833, i.e. the horizontal squeeze undone). Blender values for an un-squeezed render
(sensor_fit HORIZONTAL, sensor 36 mm, width W2): lens2 = lens * 1600 / W2, shift_x2 = sx (the squeeze in the fit
acts about the shifted principal point), shift_y2 = sy * 1600 / W2 (Blender shifts are in units of the width).
run: python ptf_aspect_record.py <ABS PTF_p01_cover_west_twilight.jpg>"""
import json, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ptf_aspect_fit3 as A3

CF_DIR = os.path.abspath(os.path.join(HERE, '..', '..', 'camera_fit'))
F = {'x': 0, 'y': 1, 'z': 2, 'hdg': 3, 'pitch': 4, 'roll': 5, 'lens': 6, 'sx': 7, 'sy': 8, 'a': 9}
q0 = np.array([-18.4, -573.7, 1.6, 54.75, 0.0, 0.0, 39.3, 0.0, 0.154, 0.715])
free = ['x', 'y', 'z', 'hdg', 'lens', 'sy', 'a', 'sx']
q = A3.lm(q0, [F[k] for k in free], True, True)
A3.report('adopted', q)

names = [p[0] for p in A3.V['points']]
rw = A3.proj(q, [w[:3] for w in A3.WALL]) - np.array([w[3:] for w in A3.WALL], float)
ro = A3.proj(q, [w[1:4] for w in A3.WEST]) - np.array([w[4:] for w in A3.WEST], float)
pc = A3.proj(q, [w[1:4] for w in A3.CHECK])
W2 = int(round(A3.W / q[9]))
k = A3.W / float(W2)
rec = {
    'params': {n: round(float(q[i]), 5) for n, i in F.items()},
    'rms_px': round(float(np.sqrt(np.mean(np.sum(rw ** 2, 1)))), 2),
    'n_points': len(A3.WALL) + len(A3.WEST), 'n_vanishing_points': len(A3.VPS),
    'fixed': ['pitch', 'roll'],
    'image': 'PTF_p01_cover_west_twilight.jpg', 'size': [A3.W, A3.H],
    'model': 'pinhole (cam_fit.project) then x_photo = cx + a (x - cx), cx = W/2 - sx W (horizontal pixel aspect a)',
    'residuals_px': {nm: [round(float(e[0]), 1), round(float(e[1]), 1)] for nm, e in zip(names, rw)},
    'west_face_residuals_px': {w[0]: [round(float(e[0]), 1), round(float(e[1]), 1)] for w, e in zip(A3.WEST, ro)},
    'vanishing_points_x': {n: {'observed': x, 'model': round(float(A3.vp_x(q, h)), 1)} for n, h, x, _ in A3.VPS},
    'checks_px': {w[0]: {'picked': [w[4], w[5]], 'model': [round(float(p[0]), 1), round(float(p[1]), 1)]}
                  for w, p in zip(A3.CHECK, pc)},
    'blender_unsqueezed': {'image': 'camera_fit/PTF_p01_unsqueezed.jpg', 'size': [W2, A3.H],
                           'lens': round(float(q[6]) * k, 3), 'shift_x': round(float(q[7]), 4),
                           'shift_y': round(float(q[8]) * k, 4), 'sensor_fit': 'HORIZONTAL', 'sensor_mm': 36.0},
    'note': 'adopted PTF p01 camera (modeler_measurements_2.md section 11); box A corner residual is unresolved '
            '(camera-model residual, lens distortion untested); the a = 1 joint fit gives wall rms 19.6 px (rejected)',
}
path = os.path.join(CF_DIR, 'camera_fit.json')
rawb = open(path, 'rb').read()
nl = '\r\n' if b'\r\n' in rawb else '\n'
raw = rawb.decode('utf-8').replace('\r\n', '\n')
d = json.loads(raw)
same = json.dumps(d, indent=1) == raw or json.dumps(d, indent=1) + '\n' == raw
d['m_ptf01_aspect'] = rec
if same:
    with open(path, 'w', encoding='utf-8', newline=nl) as f:
        f.write(json.dumps(d, indent=1) + ('\n' if raw.endswith('\n') else ''))
    print('WROTE camera_fit.json m_ptf01_aspect')
else:
    alt = os.path.join(CF_DIR, 'm_ptf01_aspect.json')
    json.dump({'m_ptf01_aspect': rec}, open(alt, 'w'), indent=1)
    print('camera_fit.json would not round-trip; wrote', alt)
print('BLENDER', json.dumps(rec['blender_unsqueezed']))
im = Image.open(sys.argv[1]).convert('RGB')
assert im.size == (A3.W, A3.H), im.size
im.resize((W2, A3.H), Image.LANCZOS).save(os.path.join(CF_DIR, 'PTF_p01_unsqueezed.jpg'), quality=92)
print('WROTE PTF_p01_unsqueezed.jpg', W2, A3.H)
