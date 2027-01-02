"""Shared driver: trace raster/CAD floor sheets into walls, slabs, stairs and elevators."""
import math
from planlib import Scene, inpoly
from raster import ink, cells, merge

def within(k, r):
    x, y = (k[0] + .5) * .1, (k[1] + .5) * .1
    return r[0] <= x <= r[2] and r[1] <= y <= r[3]

def frame(u_anchor, X_anchor, v_anchor, Y_anchor, sx, sy, dpi=200):
    """Sheet px at 100 dpi, north up: (u_anchor, v_anchor) sits at model (X_anchor, Y_anchor)."""
    k = dpi / 100
    xf = lambda u, v: (X_anchor + (u / k - u_anchor) * sx, Y_anchor - (v / k - v_anchor) * sy)
    def box(u0, v0, u1, v1):
        a, b = xf(u0 * k, v0 * k), xf(u1 * k, v1 * k)
        return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
    return xf, box

def floor(sc, prefix, pdf, xf, env, z0, z1, skip=(), slab=True, perimeter=False, **ink_args):
    cs = cells(ink(pdf, **ink_args), xf, env)
    cs = {k for k in cs if not any(within(k, r) for r in skip)}
    for r in merge(cs): sc.rect(*r, z0, z1, 'wall', prefix + '_Walls')
    if slab: sc.slab(env, [], z0 - 0.2, z0, 'slab', prefix + '_Slab')
    if perimeter:
        for a, b in zip(env, env[1:] + env[:1]): sc.wall(a, b, z0, z1, 'core', 0.3, prefix + '_Perimeter')

def stairs(sc, prefix, r, zs):
    for i, (a, b) in enumerate(zip(zs, zs[1:])):
        sc.switchback(r, 'x' if r[2] - r[0] > r[3] - r[1] else 'y', True, a, b, f'{prefix}_{i}')
