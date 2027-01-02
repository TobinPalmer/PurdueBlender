"""49th Hunger Games arena, the Nest of Mirrors (Sunrise on the Reaping).

    python nest_of_mirrors.py out.blend [--render outdir cam,cam width samples]

Canon: reflective surfaces everywhere; a Cornucopia with supply packs; a lake with a rock over it that
hid a tribute from everyone; light beams she followed. Wiki only: mirrored boulders, caves and cliffs,
reflective clouds, silver beetle swarms, silver tunics, reflective Cornucopia, lakes mirroring the sky.
Everything spatial (size, layout, climate, plants, shapes) is our own design. +Y is north.
"""
import bpy, bmesh, sys, os, math, random, time
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree

BOWL = 150.0                                   # radius of the valley floor (design)
LAKES = [((-48, 44), 34, 25, 0.35), ((70, -30), 24, 19, -0.5)]     # centre, semi-axes, rotation
random.seed(49)

def lake_d(x, y, lk):
    (cx, cy), a, b, rot = lk
    dx, dy = x - cx, y - cy; c, s = math.cos(rot), math.sin(rot)
    u, v = dx * c + dy * s, -dx * s + dy * c
    ang = math.atan2(v / b, u / a)
    wob = 1 + .16 * noise.noise(Vector((math.cos(ang) * 1.7, math.sin(ang) * 1.7, cx * .1)))
    return math.hypot(u / a, v / b) / wob       # < 1 is water

def ground_z(x, y):
    r = math.hypot(x, y)
    z = .6 + 1.1 * noise.noise(Vector((x * .035, y * .035, 0))) + .35 * noise.noise(Vector((x * .13, y * .13, 5)))
    flat = min(max((r - 22) / 16, 0), 1)
    z = .45 * (1 - flat) + z * flat             # central flat for the Cornucopia
    z += 7 * max((r - 115) / 45, 0) ** 2
    for lk in LAKES:
        d = lake_d(x, y, lk)
        if d < 1.3:
            t = min(max((d - .82) / .48, 0), 1); t = t * t * (3 - 2 * t)
            z = -2.2 * (1 - t) + z * t
    return z

def material(name, col, rough=.8, metal=0.0, col2=None, scale=.08, bump=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if emit:
        p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = emit
    tc = nt.nodes.new('ShaderNodeNewGeometry')
    if col2:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 7
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .4; mr.inputs['From Max'].default_value = .62
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        mx.inputs[6].default_value = (*col, 1); mx.inputs[7].default_value = (*col2, 1)
        nt.links.new(tc.outputs['Position'], n.inputs['Vector']); nt.links.new(n.outputs['Fac'], mr.inputs['Value'])
        nt.links.new(mr.outputs['Result'], mx.inputs[0]); nt.links.new(mx.outputs[2], p.inputs['Base Color'])
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale * 12; n.inputs['Detail'].default_value = 3
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .25
        nt.links.new(tc.outputs['Position'], n.inputs['Vector']); nt.links.new(n.outputs['Fac'], b.inputs['Height'])
        nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    return m

def shaft_mat():
    """Soft additive light beam: faint emission over transparency, fading at the silhouette."""
    m = bpy.data.materials.new('Light beam'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); add = nt.nodes.new('ShaderNodeAddShader')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (1, .93, .74, 1)
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.5
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = .16
    nt.links.new(lw.outputs['Facing'], inv.inputs[1]); nt.links.new(inv.outputs[0], pw.inputs[0])
    nt.links.new(pw.outputs[0], mul.inputs[0]); nt.links.new(mul.outputs[0], em.inputs['Strength'])
    nt.links.new(tr.outputs[0], add.inputs[0]); nt.links.new(em.outputs[0], add.inputs[1]); nt.links.new(add.outputs[0], o.inputs['Surface'])
    return m

def coll(name):
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c

def mesh(name, V, F, mats, idx=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F)
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    if idx:
        for p, i in zip(me.polygons, idx): p.material_index = i
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return me

def put(me, c, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), name=None):
    o = bpy.data.objects.new(name or me.name, me); c.objects.link(o)
    o.location = loc; o.scale = scale; o.rotation_euler = rot; return o

def tube(V, F, path, radii, seg=8, caps=True):
    base = len(V); n = len(path)
    for i, p in enumerate(path):
        d = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        s = d.orthogonal().normalized() if i == 0 else (s - d * s.dot(d)).normalized()
        t = d.cross(s)
        for k in range(seg):
            a = 2 * math.pi * k / seg; V.append(p + (s * math.cos(a) + t * math.sin(a)) * radii[i])
    for i in range(n - 1):
        for k in range(seg):
            a = base + i * seg + k; b = base + i * seg + (k + 1) % seg
            F.append((a, b, b + seg, a + seg))
    if caps:
        F.append(tuple(base + k for k in reversed(range(seg)))); F.append(tuple(base + (n - 1) * seg + k for k in range(seg)))

def boulder(name, mats, seed, mirror_share=.4, sub=4):
    """Angular rock; whole planar facets are swapped for mirror panels."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        v.co *= 1 + .45 * noise.noise(v.co * 1.4 + Vector((seed, 0, 0))) + .18 * noise.noise(v.co * 3.5 + Vector((0, seed, 0))) + .06 * noise.noise(v.co * 9)
        v.co.z *= .75
    rnd = random.Random(int(seed * 100) + 7); flat = {}
    bm.verts.ensure_lookup_table()
    for n in range(4 if mirror_share > .35 else 3):       # a few broad faces sheared flat and silvered
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.1, .5))).normalized()
        cap = [v for v in bm.verts if v.co.normalized().dot(d) > .77 and v.index not in flat]
        if len(cap) < 6: continue
        off = sum(v.co.dot(d) for v in cap) / len(cap)
        for v in cap: v.co += d * (off - v.co.dot(d)); flat[v.index] = n
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for p in me.polygons:
        p.material_index = 1 if all(v in flat for v in p.vertices) and len({flat[v] for v in p.vertices}) == 1 else 0
    return me

def roughen(me, amp, scale, mirrors=(1, 2)):
    """Split every edge once and break up the rock; vertices on mirror faces stay put so panels remain flat."""
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True); bm.normal_update()
    moves = []
    for v in bm.verts:
        if any(f.material_index in mirrors for f in v.link_faces): continue
        q = v.co * scale
        moves.append((v, v.normal * amp * (noise.noise(q) + .5 * noise.noise(q * 2.7 + Vector((5, 1, 3))))))
    for v, d in moves: v.co += d
    bm.to_mesh(me); bm.free(); return me

def weather(me, mirrors=(1, 2), angle=38):
    """Smooth-shade the rock but keep real creases sharp; mirror faces stay flat-shaded."""
    for p in me.polygons: p.use_smooth = p.material_index not in mirrors
    me.set_sharp_from_angle(angle=math.radians(angle))
    return me

def stone(name, base, light, dark, scale):
    """Rock with mottling, pale lichen and two sizes of surface grain."""
    m = material(name, base, .82, col2=light, scale=scale); nt = m.node_tree; p = nt.nodes['Principled BSDF']
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    def noisetex(sc, detail):
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = .65; nt.links.new(geo.outputs['Position'], n.inputs['Vector']); return n
    def over(col, n, lo, hi):
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = lo; mr.inputs['From Max'].default_value = hi
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (*col, 1)
        src = p.inputs['Base Color'].links[0].from_socket
        nt.links.new(n.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], mx.inputs[0])
        nt.links.new(src, mx.inputs[6]); nt.links.new(mx.outputs[2], p.inputs['Base Color'])
    over(dark, noisetex(scale * 9, 5), .52, .68)
    over((.27, .28, .22), noisetex(scale * 4, 8), .60, .70)
    b1 = nt.nodes.new('ShaderNodeBump'); b1.inputs['Strength'].default_value = .7; b1.inputs['Distance'].default_value = .5
    b2 = nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = .5; b2.inputs['Distance'].default_value = .09
    nt.links.new(noisetex(1.1, 6).outputs['Fac'], b1.inputs['Height']); nt.links.new(noisetex(6.5, 4).outputs['Fac'], b2.inputs['Height'])
    nt.links.new(b1.outputs['Normal'], b2.inputs['Normal']); nt.links.new(b2.outputs['Normal'], p.inputs['Normal'])
    return m

def person(M, c, loc, heading, sit=False):
    """1.65 m figure in a silver tunic, for scale."""
    parts = {}
    def limb(m, pts, rr):
        V, F = parts.setdefault(m, ([], [])); tube(V, F, [Vector(p) for p in pts], rr, 10)
    for s in (-1, 1):
        limb('dark', [(s * .12, 0, 0), (s * .12, .02, .48), (s * .11, 0, .88)], [.07, .075, .1])
        limb('tunic', [(s * .22, 0, 1.42), (s * .30, 0, 1.15)], [.075, .055])
        limb('skin', [(s * .30, 0, 1.15), (s * .33, .06, .84)], [.045, .035])
    limb('tunic', [(0, 0, .78), (0, 0, 1.05), (0, 0, 1.35), (0, 0, 1.48)], [.23, .17, .21, .09])
    limb('skin', [(0, 0, 1.46), (0, 0, 1.54), (0, 0, 1.64), (0, 0, 1.72)], [.06, .11, .11, .05])
    limb('hair', [(0, -.04, 1.35), (0, -.05, 1.6), (0, -.02, 1.76)], [.06, .13, .04])
    for m, (V, F) in parts.items():
        put(mesh('Figure ' + m, V, F, M[m], smooth=True), c, loc, rot=(0, 0, heading))

def build(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    M = dict(
        ground=material('Meadow and pale grit', (.10, .135, .06), .95, col2=(.34, .31, .25), scale=.055, bump=.5),
        rock=stone('Slate rock', (.085, .09, .095), (.19, .175, .16), (.04, .042, .048), .12),
        mirror=material('Mirror panel', (.70, .76, .78), .015, 1.0),
        mirror_rock=material('Mirror facet, warm silver', (.63, .58, .53), .03, 1.0),
        mirror_soft=material('Mirror panel, hazed', (.48, .60, .70), .13, 1.0),
        silver=material('Polished silver', (.93, .93, .91), .07, 1.0, bump=.04),
        water=material('Still mirror water', (.22, .33, .38), .004, .85),
        grass=material('Grass blades', (.16, .22, .075), .8), dry=material('Dry seed grass', (.42, .34, .15), .8),
        flower=material('White yarrow', (.75, .74, .66), .8), bark=material('Pale bark', (.55, .53, .47), .8, col2=(.16, .14, .12), scale=1.5),
        leaf=material('Silver-green leaves', (.24, .34, .20), .45), red=material('Red leaves', (.36, .10, .035), .5),
        dark=material('Dark trousers', (.018, .018, .022), .8), skin=material('Skin', (.42, .22, .14), .6),
        hair=material('Hair', (.035, .016, .008), .55), tunic=material('Silver tunic', (.75, .77, .8), .28, 1.0, bump=.25, scale=.5),
        pack=material('Supply pack canvas', (.035, .05, .03), .9), orange=material('Supply pack orange', (.5, .12, .015), .75),
        cave=material('Cave dark', (.004, .004, .005), 1.0), beetle=material('Silver beetle', (.9, .92, .95), .14, 1.0),
        cloud=material('Silver cloud', (.82, .85, .9), .3, 1.0),
    )
    land, water, cliffs = coll('Valley floor'), coll('Lakes'), coll('Mirror cliffs and caves')
    # ---- ground: fine grid inside the cliffs
    N = 260; ext = 200.0; V, F = [], []
    for j in range(N + 1):
        y = -ext + 2 * ext * j / N
        for i in range(N + 1):
            x = -ext + 2 * ext * i / N; V.append((x, y, ground_z(x, y)))
    for j in range(N):
        for i in range(N):
            a = j * (N + 1) + i; F.append((a, a + 1, a + N + 2, a + N + 1))
    put(mesh('Ground', V, F, M['ground'], smooth=True), land)
    for n, ((cx, cy), a, b, rot) in enumerate(LAKES):
        V = [(cx + math.cos(t) * a * 1.35 * math.cos(rot) - math.sin(t) * b * 1.35 * math.sin(rot),
              cy + math.cos(t) * a * 1.35 * math.sin(rot) + math.sin(t) * b * 1.35 * math.cos(rot), 0.0)
             for t in (2 * math.pi * k / 96 for k in range(96))]
        put(mesh(f'Lake {n + 1}', V, [tuple(range(96))], M['water']), water)

    rockm = [weather(roughen(boulder(f'Boulder {i}', [M['rock'], M['mirror_rock']], i * 2.3, .25 + .08 * (i % 4)), .07, 3.5, (1,)), (1,)) for i in range(10)]
    plain = []
    for k in range(4):
        me = rockm[k].copy(); me.materials[1] = M['rock']; plain.append(me)
    # ---- cliff ring: faceted walls, clusters of facets turned to mirror
    strata = stone('Banded cliff rock', (.105, .095, .088), (.25, .22, .18), (.055, .05, .047), .05)
    def cliff(name, r0, hbase, hvar, seed, seg, lev, plates, wmax):
        V, F = [], []
        def at(a, t):
            ca, sa = math.cos(a), math.sin(a)
            h = hbase + hvar * noise.noise(Vector((ca * 3.2 + seed, sa * 3.2, 0))) + .55 * hvar * noise.noise(Vector((ca * 9, sa * 9, seed)))
            flute = abs(noise.noise(Vector((ca * 17 + seed, sa * 17, t * .9))))
            bench = .22 * math.sin(t * 5 * math.pi + 3 * noise.noise(Vector((ca * 6, sa * 6, seed))))       # ledges
            r = (r0 + 30 * t ** 1.5 + 13 * noise.noise(Vector((ca * 11 + seed, sa * 11, t * 2.2))) - 16 * flute
                 + 3.5 * noise.noise(Vector((ca * 48, sa * 48, t * 11))) + bench * 8)
            return Vector((r * ca, r * sa, -2 + (h + 2) * t + 2.2 * noise.noise(Vector((ca * 30, sa * 30, t * 8)))))
        for j in range(lev + 1):
            for i in range(seg):
                V.append(at(2 * math.pi * i / seg, j / lev))
        for j in range(lev):
            for i in range(seg):
                a, b = j * seg + i, j * seg + (i + 1) % seg; F += [(a, b, b + seg), (a, b + seg, a + seg)]
        # the wall itself is the mirror: tall irregular faces ground flat and near plumb, rock ribs left between them
        owner = {}
        def bay(j0, j1, i0, width, oid, tilt=(-.17, -.07)):
            ids = []; left, right = i0, i0 + width
            for j in range(j0, j1 + 1):
                ids += [(j, i) for i in range(left, right + 1)]
            ids = [(j, i) for j, i in ids if j * seg + i % seg not in owner]
            if len(ids) < 24: return False
            ks = [j * seg + i % seg for j, i in ids]
            am = 2 * math.pi * (i0 + width / 2) / seg
            nr = Vector((math.cos(am), math.sin(am), 0)); sd_ = Vector((-nr.y, nr.x, 0))
            us = [V[k].dot(sd_) for k in ks]; zs = [V[k].z for k in ks]; ds = [V[k].dot(nr) for k in ks]
            um, zm, dm = sum(us) / len(ks), sum(zs) / len(ks), sum(ds) / len(ks)
            lean = random.uniform(*tilt)             # low faces tip forward (valley), high faces tip back (sky)
            yaw = random.uniform(-.2, .2)
            res = sorted(d - lean * (z - zm) - yaw * (u - um) for u, z, d in zip(us, zs, ds))
            base = res[int(len(res) * (.5 if tilt[0] > -.15 else .15))]     # high panes sit into the rock
            if res[-1] - res[0] > 20: return False
            # cut the outline straight: level the rows and plumb the columns, then skew the whole pane
            rows, cols = {}, {}
            for (j, i), u, z in zip(ids, us, zs):
                rows.setdefault(j, []).append(z); cols.setdefault(i, []).append(u)
            slope, skew = random.uniform(-.22, .22), random.uniform(-.16, .16)
            zlo, zhi = min(zs), max(zs); taper = random.uniform(.25, .6) if tilt[0] > -.15 else 0   # high panes are shards
            for (j, i), k, u0, z0, d in zip(ids, ks, us, zs, ds):
                u1 = sum(cols[i]) / len(cols[i]); z1 = sum(rows[j]) / len(rows[j])
                u1 = um + (u1 - um) * (1 - taper * (z1 - zlo) / max(zhi - zlo, 1))
                u, z = u1 + skew * (z1 - zm), z1 + slope * (u1 - um) * (1 + 2 * taper)
                nd = base + lean * (z - zm) + yaw * (u - um)
                V[k] = V[k] + sd_ * (u - u0) + Vector((0, 0, z - z0)) + nr * (nd - d); owner[k] = oid
            # rock laps over the outline: pull the rim (and bits of the next row in) proud of the pane, ragged
            j_lo, j_hi, i_lo, i_hi = min(rows), max(rows), min(cols), max(cols)
            for (j, i), k in zip(ids, ks):
                ring = min(j - j_lo, j_hi - j, i - i_lo, i_hi - i)
                if ring == 0 and random.random() < .5:
                    V[k] = V[k] - nr * random.uniform(.2, 1.1) + sd_ * random.uniform(-.5, .5) + Vector((0, 0, random.uniform(-.5, .5)))
                    del owner[k]
            return True
        got = tries = 0
        while got < plates and tries < plates * 25:
            tries += 1
            width = random.randint(4, wmax + 1); tall = random.randint(8, max(int(lev * .42), 8))
            j0 = random.randint(0, max(int(lev * .58) - tall, 1))
            if bay(j0, j0 + tall, random.randrange(seg), width, got + 1): got += 1
        high = tries = 0
        while high < plates // 3 and tries < plates * 12:
            tries += 1
            tall = random.randint(10, max(int(lev * .4), 11)); j0 = random.randint(int(lev * .52), lev - tall - 2)
            if bay(j0, j0 + tall, random.randrange(seg), random.randint(8, 13), got + high + 1, (-.145, -.075)): high += 1
        idx = []
        for f in F:
            o = owner.get(f[0])
            idx.append((2 if o % 4 == 0 or o > got else 1) if o and all(owner.get(k) == o for k in f) else 0)
        put(weather(roughen(mesh(name, V, F, [strata, M['mirror'], M['mirror_soft']], idx), 1.1, .45), angle=34), cliffs)
    cliff('Inner cliff ring', BOWL, 40, 20, 1.0, 640, 40, 150, 9)
    cliff('Outer crags', BOWL + 50, 74, 32, 7.0, 360, 28, 60, 7)
    # caves: dark arched mouths with a rock lip at the foot of the wall
    for deg in (20, 74, 128, 196, 250, 322):
        a = math.radians(deg); inward = Vector((-math.cos(a), -math.sin(a), 0)); side = Vector((-inward.y, inward.x, 0))
        p = -inward * (BOWL - 9); p.z = ground_z(p.x, p.y)
        arch = [(-5.5, -1), (-5, 3.5), (-3, 6.5), (0, 8), (3.2, 6), (4.8, 3), (5.5, -1)]
        V = [p + side * u + Vector((0, 0, w)) + inward * .5 for u, w in arch] + [p + side * u * .7 + Vector((0, 0, w * .75)) - inward * 12 for u, w in arch]
        n = len(arch)
        put(mesh(f'Cave {deg}', V, [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)] + [tuple(range(n, 2 * n))], M['cave']), cliffs)
        for u, w in arch:
            q = p + side * u * 1.3 + Vector((0, 0, w * 1.22))
            put(random.choice(rockm), cliffs, q, (2.8, 2.8, 2.8), (random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0, 6)), 'Cave lip')

    # ---- Cornucopia: curled polished-silver horn, mouth to the south, packs spilling out
    C = coll('Cornucopia and plates')
    path, rad = [], []
    for i in range(29):
        t = i / 28
        path.append(Vector((5.5 * math.sin(t * 2.3) * t, -5 + 15 * t, 2.9 - 1.3 * t + 5.2 * max(t - .62, 0) ** 2 * 4)))
        rad.append(3.7 * (1 - t) ** 1.15 + .12)
    rad[0] = 4.3; rad[1] = 3.75
    V, F = [], []; tube(V, F, path, rad, 48, caps=False)
    put(mesh('Cornucopia horn', V, F, M['silver'], smooth=True), C)
    inner = material('Horn interior', (.10, .10, .11), .35, 1.0)
    V, F = [], []; tube(V, F, path, [r_ * .955 for r_ in rad], 48, caps=False)
    put(mesh('Cornucopia lining', V, F, inner, smooth=True), C)
    V, F = [], []
    for i in (0, 1, 5, 9, 13, 17, 21):       # raised bands
        d = (path[i + 1] - path[max(i - 1, 0)]).normalized()
        tube(V, F, [path[i] - d * .18, path[i], path[i] + d * .18], [rad[i] + .02, rad[i] + .17, rad[i] + .02], 48, caps=False)
    put(mesh('Cornucopia bands', V, F, M['silver'], smooth=True), C)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.12, segments=2, affect='EDGES')
    packs = []
    for k, m in enumerate(('pack', 'orange', 'silver')):
        me = bpy.data.meshes.new(f'Pack {k}'); bm.to_mesh(me); me.materials.append(M[m]); packs.append(me)
    bm.free()
    for i in range(46):
        x = random.gauss(0, 2.6); y = random.uniform(-9.5, -3.5)
        put(random.choice(packs), C, (x, y, .75 + (.4 if i % 7 == 0 else 0)), (random.uniform(.5, 1.1), random.uniform(.5, .9), random.uniform(.35, .65)), (0, 0, random.uniform(0, 3)), 'Supply pack')
    V, F = [], []; tube(V, F, [Vector((0, 0, z)) for z in (-1, .55, .68)], [.8, .8, .7], 28)
    plate = mesh('Start plate', V, F, M['silver'])
    for k in range(24):                      # standard Games convention, not described for this arena
        a = 2 * math.pi * (k + .5) / 24; put(plate, C, (27 * math.cos(a), 27 * math.sin(a), ground_z(27 * math.cos(a), 27 * math.sin(a)) - .1))

    # ---- the rock over the lake: a flat slab jutting out from the west shore of lake 1
    H = coll('Rock over the lake')
    (cx, cy), a_, b_, rot = LAKES[0]
    ax = Vector((math.cos(rot), math.sin(rot), 0)); sd = Vector((-ax.y, ax.x, 0)); ctr = Vector((cx, cy, 0))
    def slabpt(u, v, z): return ctr + ax * u + sd * v + Vector((0, 0, z))
    top = [(-a_ - 7, -8), (-a_ + 2, -9.5), (-a_ + 13, -6.5), (-a_ + 19, -1), (-a_ + 15, 5), (-a_ + 3, 8.5), (-a_ - 7, 9)]
    V = [slabpt(u, v, 4.4 + .25 * noise.noise(Vector((u, v, 0)))) for u, v in top]
    V += [slabpt(u - 1.5, v * .82, 2.9 - .5 * (i in (0, 6)) ) for i, (u, v) in enumerate(top)]
    n = len(top)
    F = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    bm = bmesh.new(); bm.from_mesh(mesh('tmp', V, F, M['rock']))
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=9, use_grid_fill=True)
    for v in bm.verts:
        v.co += Vector((0, 0, .25 * noise.noise(v.co * 1.8)))
        q = v.co * .45; v.co += Vector((noise.noise(q), noise.noise(q + Vector((7, 0, 0))), .55 * noise.noise(q * 1.7 + Vector((0, 9, 0))))) * .9
    me = bpy.data.meshes.new('Overhanging rock'); bm.to_mesh(me); bm.free(); me.materials.append(M['rock']); me.materials.append(M['mirror'])
    rnd = random.Random(11); bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bm.faces.ensure_lookup_table()
    side_faces = [f for f in bm.faces if f.normal.z < .35]; used = set(); panels = 0
    for f0 in rnd.sample(side_faces, len(side_faces)):
        if panels >= 11: break
        o, nr, rad_ = f0.calc_center_median(), f0.normal.copy(), rnd.uniform(2.6, 4.2)
        grp = [f for f in side_faces if (f.calc_center_median() - o).length < rad_ and f.normal.dot(nr) > .45]
        vs = {v for f in grp for v in f.verts}
        if len(grp) < 6 or any(v.index in used for v in vs): continue
        for v in vs: v.co -= nr * (v.co - o).dot(nr); used.add(v.index)
        for f in grp: f.material_index = 1
        panels += 1
    bm.to_mesh(me); bm.free(); weather(me, (1,)); print('overhang panels', panels)
    put(me, H)
    fill = bpy.data.lights.new('Overhang bounce fill', 'AREA'); fill.shape = 'RECTANGLE'; fill.size, fill.size_y = 11, 9
    fill.energy = 380; fill.color = (.72, .82, .95)
    fo = bpy.data.objects.new('Overhang bounce fill', fill); H.objects.link(fo)
    fo.location = slabpt(-a_ + 9, -5, .5); fo.rotation_euler = (math.radians(180), 0, 0)
    fo.visible_camera = False; fo.visible_glossy = False
    fl = bpy.data.lights.new('Overhang side fill', 'AREA'); fl.shape = 'RECTANGLE'; fl.size, fl.size_y = 14, 4
    fl.energy = 1300; fl.color = (.78, .85, .95)
    so_ = bpy.data.objects.new('Overhang side fill', fl); H.objects.link(so_)
    so_.location = slabpt(-a_ + 4, -16, 1.8); so_.rotation_euler = sd.to_track_quat('-Z', 'Y').to_euler()
    so_.visible_camera = False; so_.visible_glossy = False
    for u_, v_ in ((-a_ + 1, -6.5), (-a_ + 6, 1)):
        pl = bpy.data.lights.new('Hollow fill', 'POINT'); pl.energy = 300; pl.color = (.7, .82, .95); pl.shadow_soft_size = 1.2
        po = bpy.data.objects.new('Hollow fill', pl); H.objects.link(po); po.location = slabpt(u_, v_, 1.7)
        po.visible_camera = False; po.visible_glossy = False
    for u, v, s in ((-a_ - 6, -6, 4.2), (-a_ - 7, 3, 4.6), (-a_ - 1, -4, 2.8), (-a_ - 2, 7, 3.0), (-a_ - 10, -1, 5)):
        put(random.choice(rockm), H, slabpt(u, v, 1.0), (s, s, s * .8), (0, 0, random.uniform(0, 6)), 'Rock footing')
    hero = slabpt(-a_ + 13, 0, 4.5)
    person(M, coll('Figures'), hero, math.atan2(ax.y, ax.x) - math.pi / 2 + .5)
    person(M, bpy.data.collections['Figures'], (-3.5, -12, ground_z(-3.5, -12)), 2.8)

    # ---- boulder fields, mirror shards and lake-edge stones
    B = coll('Boulder fields')
    def free(x, y, pad=1.12):
        return all(lake_d(x, y, lk) > pad for lk in LAKES) and math.hypot(x, y) > 34
    for fx, fy, fr, num in ((48, 52, 30, 110), (-62, -40, 34, 130), (20, -85, 28, 70), (-100, 20, 26, 60), (100, 45, 28, 60)):
        for i in range(num):
            x, y = random.gauss(fx, fr * .5), random.gauss(fy, fr * .5)
            if not free(x, y) or math.hypot(x - 14, y - 14) < 17: continue
            s = math.exp(random.uniform(math.log(.5), math.log(4.5)))
            put(random.choice(rockm), B, (x, y, ground_z(x, y) + s * .25), (s, s * random.uniform(.7, 1.3), s * random.uniform(.6, 1.2)),
                (random.uniform(-.2, .2), random.uniform(-.2, .2), random.uniform(0, 6.3)), 'Mirrored boulder')
    for i in range(1500):
        a = random.uniform(0, 6.283); r = random.uniform(36, BOWL - 6); x, y = r * math.cos(a), r * math.sin(a)
        if not free(x, y, 1.0): continue
        s = random.uniform(.15, .7) if r < 130 else random.uniform(1, 5)
        put(random.choice(plain if random.random() < .8 and r < 130 else rockm), B, (x, y, ground_z(x, y)), (s, s, s * .8), (0, 0, random.uniform(0, 6.3)), 'Scree')
    # freestanding mirror slabs: the "leap into a wall" illusions
    for x, y, w, h, yaw in ((34, 36, 5, 8, -.7), (58, 44, 4, 10, .5), (-48, -22, 6, 7, .9), (-74, -48, 4, 9, -.2), (44, 66, 7, 9, .2), (12, -66, 4, 6, 1.9)):
        z = ground_z(x, y)
        V = [(-w / 2, -.25, -1), (w / 2, -.25, -1), (w * .32, -.25, h), (-w * .4, -.25, h * .82), (-w / 2, .4, -1), (w / 2, .4, -1), (w * .32, .3, h), (-w * .4, .3, h * .82)]
        F = [(0, 1, 2, 3), (5, 4, 7, 6), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7)]
        put(mesh('Mirror slab', V, F, [M['mirror'], M['rock']], [0, 1, 1, 1, 1]), B, (x, y, z), rot=(0, 0, yaw))

    # ---- plants: something for the mirrors to repeat (design; canon is silent)
    P = coll('Plants')
    def tuft(name, m, n, h, seed, head=None):
        rnd = random.Random(seed); V, F, idx = [], [], []
        for i in range(n):
            bx, by = rnd.gauss(0, .28), rnd.gauss(0, .28); a = rnd.uniform(0, 6.3); hh = h * rnd.uniform(.5, 1.1)
            tip = Vector((bx + math.cos(a) * hh * .35, by + math.sin(a) * hh * .35, hh)); s = Vector((-math.sin(a), math.cos(a), 0)) * .045
            k = len(V); V += [Vector((bx, by, 0)) - s, Vector((bx, by, 0)) + s, tip]; F.append((k, k + 1, k + 2)); idx.append(0)
            if head and i % 5 == 0:
                k = len(V); V += [tip + Vector((.09, 0, 0)), tip + Vector((0, .09, 0)), tip + Vector((-.09, 0, 0)), tip + Vector((0, -.09, 0))]
                F.append((k, k + 1, k + 2, k + 3)); idx.append(1)
        return mesh(name, V, F, [m] + ([head] if head else []), idx)
    tufts = [tuft('Grass A', M['grass'], 40, .6, 1), tuft('Grass B', M['dry'], 30, .85, 2), tuft('Grass C', M['grass'], 30, .45, 3),
             tuft('Yarrow', M['grass'], 20, .7, 4, M['flower'])]
    for i in range(26000):
        a = random.uniform(0, 6.283); r = math.sqrt(random.uniform(9 ** 2, (BOWL - 8) ** 2)); x, y = r * math.cos(a), r * math.sin(a)
        if any(lake_d(x, y, lk) < 1.03 for lk in LAKES) or noise.noise(Vector((x * .055, y * .055, 0))) < -.22: continue
        s = random.uniform(.6, 1.3)
        put(random.choice(tufts), P, (x, y, ground_z(x, y) - .05), (s, s, s), (0, 0, random.uniform(0, 6.3)), 'Grass tuft')
    def tree(name, leaf, h, seed):
        rnd = random.Random(seed); V, F = [], []
        tube(V, F, [Vector((0, 0, 0)), Vector((.15, .1, h * .5)), Vector((0, 0, h * .92))], [.22, .15, .05], 7)
        for i in range(9):
            z = h * (.35 + .6 * i / 9); a = rnd.uniform(0, 6.3); d = Vector((math.cos(a), math.sin(a), .6)) * rnd.uniform(.8, 2.0)
            tube(V, F, [Vector((0, 0, z)), Vector((0, 0, z)) + d], [.06, .02], 5, caps=False)
        nb = len(F)
        for i in range(1500):
            u = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * rnd.random() ** .33
            c = Vector((u.x * h * .24, u.y * h * .24, h * .72 + u.z * h * .32))
            e = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized() * .22; f = e.orthogonal().normalized() * .11
            k = len(V); V += [c + e, c + f, c - e, c - f]; F.append((k, k + 1, k + 2, k + 3))
        return mesh(name, V, F, [M['bark'], leaf], [0] * nb + [1] * (len(F) - nb))
    trees = [tree('Birch A', M['leaf'], 10, 1), tree('Birch B', M['leaf'], 8, 2), tree('Birch C', M['red'], 7, 3), tree('Birch D', M['leaf'], 12, 4)]
    for gx, gy, num, spread in ((-92, 62, 60, 18), (-28, 98, 45, 16), (88, 8, 30, 12), (42, -58, 18, 10), (-100, -62, 45, 18), (60, 100, 35, 15), (-12, 70, 10, 6), (-30, -100, 30, 16)):
        for i in range(num):
            x, y = random.gauss(gx, spread * .6), random.gauss(gy, spread * .6)
            if not free(x, y) or math.hypot(x, y) > BOWL - 8: continue
            s = random.uniform(.7, 1.25); put(random.choice(trees), P, (x, y, ground_z(x, y) - .2), (s, s, s), (0, 0, random.uniform(0, 6.3)), 'Birch')

    # ---- silver beetle swarm pouring off one cliff (north-east)
    S = coll('Beetle swarm')
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
    for v in bm.verts: v.co.x *= 1.5; v.co.z *= .55
    bug = bpy.data.meshes.new('Beetle'); bm.to_mesh(bug); bm.free(); bug.materials.append(M['beetle'])
    a0 = math.radians(46)
    for i in range(5200):
        t = random.random() ** .8
        a = a0 + random.gauss(0, .025 + .09 * t) + .06 * math.sin(t * 7)
        r = BOWL + 9 - 45 * t + random.gauss(0, 1.5); x, y = r * math.cos(a), r * math.sin(a)
        z = max(36 * (1 - t / .62), 0) + ground_z(x, y) + abs(random.gauss(0, .4 + 2.2 * math.sin(math.pi * t)))
        s = random.uniform(.22, .42)
        put(bug, S, (x, y, z), (s, s, s), (random.uniform(-.5, .5), random.uniform(-.5, .5), random.uniform(0, 6.3)), 'Silver beetle')

    # ---- silver clouds and the light beams she followed
    K = coll('Silver clouds')
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    for v in bm.verts: v.co *= 1 + .22 * noise.noise(v.co * 1.8)
    puff = bpy.data.meshes.new('Cloud puff'); bm.to_mesh(puff); bm.free(); puff.materials.append(M['cloud'])
    vap = bpy.data.materials.new('Cloud vapour'); vap.use_nodes = True; nt = vap.node_tree; pb = nt.nodes['Principled BSDF']
    pb.inputs['Base Color'].default_value = (.66, .68, .72, 1); pb.inputs['Roughness'].default_value = .62
    pb.inputs['Specular IOR Level'].default_value = 0
    pb.inputs['Metallic'].default_value = .7
    pb.inputs['Emission Color'].default_value = (.70, .76, .86, 1); pb.inputs['Emission Strength'].default_value = .06
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
    mr_ = nt.nodes.new('ShaderNodeMapRange'); mr_.inputs['From Min'].default_value = .02; mr_.inputs['From Max'].default_value = .75
    mr_.inputs['To Min'].default_value = .5; mr_.inputs['To Max'].default_value = 0; mr_.interpolation_type = 'SMOOTHSTEP'
    nt.links.new(lw.outputs['Facing'], mr_.inputs['Value']); nt.links.new(mr_.outputs['Result'], pb.inputs['Alpha'])
    for p in puff.polygons: p.use_smooth = True
    mist = puff.copy(); mist.name = 'Vapour puff'; mist.materials[0] = vap
    for cx_, cy_, cz in ((-150, 230, 112), (30, 260, 128), (200, 150, 108), (-300, 40, 185), (220, -190, 200), (-150, -270, 190), (-40, 150, 215), (140, 250, 230), (-260, 190, 220)):
        for i in range(48):
            g = random.gauss(0, 1); s = random.uniform(6, 17); core = i < 7
            if core: s *= .28
            o = put(puff if core else mist, K, (cx_ + g * (9 if core else 30), cy_ + random.gauss(0, 5 if core else 18), cz + random.gauss(0, 3) + 5 * math.exp(-g * g)),
                    (s * 1.4, s, s * .5), (0, 0, random.uniform(0, 6)), 'Silver cloud')
            o.visible_shadow = False
    L = coll('Light beams'); bm_ = shaft_mat()
    for x, y, r1 in ((-31, 52, 5.5), (-8, 92, 7), (52, 22, 5), (-88, -12, 7)):
        V, F = [], []; base = Vector((x, y, ground_z(x, y) - 1)); tip = base + Vector((28, 20, 125))
        tube(V, F, [base, tip], [r1, r1 * .35], 48, caps=False)
        o = put(mesh('Light beam', V, F, bm_, smooth=True), L); o.visible_shadow = False

    # ---- sky, sun, cameras
    w = bpy.data.worlds.new('Nest sky'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    e = ramp.color_ramp.elements; e[0].position = 0; e[0].color = (.62, .68, .74, 1); e[1].position = .75; e[1].color = (.07, .19, .46, 1)
    mid = ramp.color_ramp.elements.new(.22); mid.color = (.34, .50, .72, 1)
    st = nt.nodes.new('ShaderNodeMapping'); st.inputs['Scale'].default_value = (1, 1, 3)
    cn = nt.nodes.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value = 2.1; cn.inputs['Detail'].default_value = 10; cn.inputs['Roughness'].default_value = .63
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .46; mr.inputs['From Max'].default_value = .68
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (.72, .75, .80, 1)
    nt.links.new(tc.outputs['Generated'], st.inputs['Vector']); nt.links.new(st.outputs['Vector'], cn.inputs['Vector'])
    nt.links.new(cn.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], mx.inputs[0])
    nt.links.new(ramp.outputs['Color'], mx.inputs[6]); nt.links.new(mx.outputs[2], nt.nodes['Background'].inputs['Color'])
    nt.nodes['Background'].inputs['Strength'].default_value = 1.0
    sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 3.6; sun.color = (1, .94, .82); sun.angle = .015
    so = bpy.data.objects.new('Sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(38))

    CC = coll('Cameras')
    def cam(name, loc, target, lens=35):
        c = bpy.data.cameras.new(name); c.lens = lens; c.clip_end = 5000
        o = bpy.data.objects.new(name, c); CC.objects.link(o); o.location = loc
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
    sc.camera = cam('aerial', (30, -290, 190), (0, 0, 0), 33)
    cam('cornucopia', (-27, -15, 4.2), (1, 0, 3.6), 35)
    hp = hero + Vector((0, 0, 1))
    cam('lake_rock', hp + ax * 17 - sd * 19 + Vector((0, 0, 0.2)), hp - ax * 3 + Vector((0, 0, -1.2)), 52)
    cam('boulders', (14, 14, 5.5), (52, 55, 5), 30)
    cam('beetles', (38, 44, 12), (108, 112, 20), 36)
    cam('tribute', (19, -19, 2.2), (-14, 22, 17), 22)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8; sc.cycles.glossy_bounces = 6; sc.cycles.transparent_max_bounces = 32
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .1
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out), compress=True)
    print('BUILT objects', len(bpy.data.objects))

def render(outdir, cams, width, samples):
    sc = bpy.context.scene; sc.cycles.samples = samples
    sc.render.resolution_x, sc.render.resolution_y = width, width * 9 // 16
    for n in cams:
        sc.camera = bpy.data.objects[n]; sc.render.filepath = os.path.join(os.path.abspath(outdir), n + '.png')
        t = time.time(); bpy.ops.render.render(write_still=True); print('RENDERED', n, round(time.time() - t, 1), 's', flush=True)

if __name__ == '__main__':
    a = sys.argv[1:]
    build(a[0])
    if '--render' in a:
        i = a.index('--render'); render(a[i + 1], a[i + 2].split(','), int(a[i + 3]), int(a[i + 4]))
