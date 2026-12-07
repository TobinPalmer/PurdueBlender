"""Fit r02 roof-level outlines to the LiDAR 2018 building DSM map (research/lidar_fine_map.txt).

Prints, per 1 m row (cell south edge y), the x-extent of runs at or above given heights, so the
4th floor (>=16 m), penthouse (>=19 m) and stem (>=12 m) edges can be read off as measured values.
Map: char = whole metres above z0 189.80 (0-9, A=10 ...), col k covers x in [-42+k, -41+k).
"""
import json
import sys
from pathlib import Path

SP = Path('audit/psychological_sciences/second_pass')
lines = (SP / 'research/lidar_fine_map.txt').read_text().splitlines()[4:]


def val(ch):
    if ch.isdigit():
        return int(ch)
    if 'A' <= ch <= 'Z':
        return 10 + ord(ch) - ord('A')
    return None


G = {}
for ln in lines:
    r = int(ln[:6].strip())
    G[r] = [val(c) for c in ln[8:8 + 84].ljust(84)]


def runs(r, thr, xlo=-42, xhi=42):
    out, cur = [], None
    for k in range(84):
        x = -42 + k
        v = G[r][k]
        ok = v is not None and v >= thr and xlo <= x < xhi
        if ok and cur is None:
            cur = x
        if not ok and cur is not None:
            out.append((cur, x))
            cur = None
    if cur is not None:
        out.append((cur, -42 + 84))
    return out


res = {}
print('F4 (>=16 m, x -16..31) runs per row; penthouse (>=19 m); main/stem deck (>=12 m)')
for r in range(23, -27, -1):
    f4 = runs(r, 16, -16, 31)
    ph = runs(r, 19, -16, 31)
    dk = runs(r, 12, -18, 31)
    res[r] = {'f4': f4, 'ph': ph, 'deck': dk}
    row = ''.join((ch if (v := G[r][k]) is None else ('#' if v >= 19 else 'H' if v >= 16 else 'd' if v >= 12 else
                   'w' if v >= 3 else '.')) for k, ch in zip(range(84), ' ' * 84))
    print(f'{r:4d} {row[22:74]} f4={f4} ph={ph} deck={dk}')
print('cols: x from -20 (left) to 32 (right); # >=19, H 16-18, d 12-15, w 3-11, . <3')
(SP / 'research/lidar_fit_r02.json').write_text(json.dumps(res, indent=0), encoding='utf-8')
