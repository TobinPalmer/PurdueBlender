"""ptf_unsq_check.py: checks the Blender conversion stored in camera_fit.json m_ptf01_aspect.blender_unsqueezed.
Projects the SW-wall and west-face points with a plain pinhole (cam_fit.project, no aspect factor) at the
un-squeezed size and compares with the squeezed-photo picks scaled by W2 / 1600 in x (y unchanged)."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ptf_aspect_fit3 as A3
CF = A3.CF
R = json.load(open(os.path.join(HERE, '..', '..', 'camera_fit', 'camera_fit.json')))['m_ptf01_aspect']
p, b = R['params'], R['blender_unsqueezed']
W2, H2 = b['size']
p9 = [p['x'], p['y'], p['z'], p['hdg'], p['pitch'], p['roll'], b['lens'], b['shift_x'], b['shift_y']]
for tag, pts, obs in (('wall', [w[:3] for w in A3.WALL], [w[3:] for w in A3.WALL]),
                      ('west', [w[1:4] for w in A3.WEST], [w[4:] for w in A3.WEST])):
    xy = CF.project(p9, np.array([CF.UV(*t) for t in pts]), W2, H2)
    o = np.array(obs, float) * [W2 / float(A3.W), 1.0]
    e = xy - o
    print('%s n %d rms %.2f px (un-squeezed px) max |dx| %.1f max |dy| %.1f'
          % (tag, len(pts), np.sqrt(np.mean(np.sum(e ** 2, 1))), np.abs(e[:, 0]).max(), np.abs(e[:, 1]).max()))
