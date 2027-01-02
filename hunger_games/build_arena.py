"""75th Hunger Games arena (Catching Fire clock arena), layout pass.

Fresh scene, independent of the campus model. Run: python build_arena.py out.blend
Every dimension lives in P so reference research can override it without touching the geometry code.
Convention: +Y is 12 o'clock, angles run clockwise. Wedge N (1..12) is the hour that starts at spoke N%12,
so wedge 12 (lightning) sits between the 12 spoke and the 1 spoke.
"""
import bpy, bmesh, math, random, sys
from mathutils import Matrix, Vector, noise

P = dict(          # metres. Island, spoke and plate figures are approximate film-set measurements; jungle and dome are judgment calls
    island_r=11.5,  water_r=102.0, beach_r=112.0, jungle_r=370.0,
    dome_r=374.0,   spoke_w=2.5,   pedestal_r=74.0, crest=46.0, ridge=85.0,
)
random.seed(75)

def foam_mat():
    """Broken white water: noise-masked diffuse over transparency."""
    m = bpy.data.materials.new('Surf foam'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.72, .80, .80, 1); b.inputs['Roughness'].default_value = .8
    geo = nt.nodes.new('ShaderNodeNewGeometry'); n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = .45; n.inputs['Detail'].default_value = 8; n.inputs['Roughness'].default_value = .68
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .50; r.inputs['From Max'].default_value = .64
    nt.links.new(geo.outputs['Position'], n.inputs['Vector']); nt.links.new(n.outputs['Fac'], r.inputs['Value'])
    nt.links.new(r.outputs['Result'], b.inputs['Alpha'])
    return m

def soft_mat(name, col, alpha, scale=.05, lo=.45, hi=.75, emit=0.0):
    """Noise-patched translucent sheet for mist, fog, rain haze and shimmer."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF']); out = nt.nodes['Material Output']
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*col, 1); em.inputs['Strength'].default_value = emit or .75
    geo = nt.nodes.new('ShaderNodeNewGeometry'); n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 5
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = lo; r.inputs['From Max'].default_value = hi
    r.inputs['To Max'].default_value = alpha
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(geo.outputs['Position'], n.inputs['Vector']); nt.links.new(n.outputs['Fac'], r.inputs['Value'])
    nt.links.new(r.outputs['Result'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m

def leaf_clump(V, F, rnd, centre, rx, rz, n, size):
    for i in range(n):
        while True:
            q = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
            if q.length <= 1: break
        p = centre + Vector((q.x * rx, q.y * rx, q.z * rz))
        a = rnd.uniform(0, 6.3); u = Vector((math.cos(a), math.sin(a), rnd.uniform(-.4, .4))) * size
        v = Vector((-math.sin(a), math.cos(a), rnd.uniform(-.4, .4))) * size * .5
        b = len(V); V.extend([p - u, p - v, p + u, p + v]); F.append((b, b + 1, b + 2, b + 3))

def monkeypod_mesh(name, bark, leaf, h, seed, nleaf=55):
    """Short trunk, spreading limbs and a wide umbrella crown."""
    rnd = random.Random(seed); V, F, LF = [], [], []
    fork = Vector((0, 0, h * .42))
    tube(V, F, [Vector((0, 0, 0)), fork], [h * .045, h * .032], 6)
    ends = []
    for i in range(5):
        a = 6.283 * i / 5 + rnd.uniform(-.4, .4); R = h * rnd.uniform(.35, .6) if i else 0
        end = Vector((R * math.cos(a), R * math.sin(a), h * rnd.uniform(.82, 1.0)))
        tube(V, F, [fork, fork.lerp(end, .5) + Vector((0, 0, h * .08)), end], [h * .024, h * .016, h * .008], 5)
        ends.append(end)
    nbark = len(F)
    for e in ends: leaf_clump(V, F, rnd, e, h * .34, h * .12, nleaf, h * .055)
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(bark); me.materials.append(leaf)
    for i, p in enumerate(me.polygons): p.material_index = 0 if i < nbark else 1
    return me

def lightning_tree_mesh(name, bark, leaf, h, seed):
    """Monkeypod wrapped by a strangler fig: ribbed massive trunk, hanging aerial roots, broad crown."""
    rnd = random.Random(seed); V, F = [], []
    tube(V, F, [Vector((0, 0, 0)), Vector((0, 0, h * .5))], [h * .07, h * .05], 12)
    for i in range(16):      # strangler roots braided round the host
        a = 6.283 * i / 16
        path, rad = [], []
        for j in range(8):
            t = j / 7; R = h * (.16 * (1 - t) ** 3 + .068 - .02 * t); aa = a + 1.6 * t * (1 if i % 2 else -1)
            path.append(Vector((R * math.cos(aa), R * math.sin(aa), h * .52 * t - 1))); rad.append(h * .016 * (1 - .5 * t))
        tube(V, F, path, rad, 5)
    fork = Vector((0, 0, h * .48)); ends = []
    for i in range(11):
        a = 6.283 * i / 11 + rnd.uniform(-.2, .2); R = h * rnd.uniform(.3, .75)
        end = Vector((R * math.cos(a), R * math.sin(a), h * rnd.uniform(.72, 1.0)))
        mid = fork.lerp(end, .55) + Vector((0, 0, h * .1))
        tube(V, F, [fork, mid, end], [h * .03, h * .018, h * .006], 6); ends.append(end)
        for k in range(5):   # aerial roots
            p = fork.lerp(mid, rnd.uniform(.5, 1.6)) if k < 3 else mid.lerp(end, rnd.uniform(.1, .8))
            tube(V, F, [p, Vector((p.x + rnd.uniform(-1, 1), p.y + rnd.uniform(-1, 1), p.z - h * rnd.uniform(.2, .5)))], [h * .0035, h * .002], 3, cap=False)
    nbark = len(F)
    for e in ends: leaf_clump(V, F, rnd, e, h * .24, h * .1, 260, h * .028)
    leaf_clump(V, F, rnd, Vector((0, 0, h * .92)), h * .36, h * .13, 420, h * .03)
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(bark); me.materials.append(leaf)
    for i, p in enumerate(me.polygons): p.material_index = 0 if i < nbark else 1
    return me

def palm_mesh(name, bark, leaf, h, seed):
    rnd = random.Random(seed); V, F = [], []
    lean = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * .16 * h
    path = [Vector((0, 0, h * t)) + lean * t * t for t in (0, .25, .5, .75, 1)]
    tube(V, F, path, [.52, .38, .32, .28, .24], 7); nbark = len(F); top = path[-1]
    for i in range(16):
        a = 2 * math.pi * i / 16 + rnd.uniform(-.2, .2); L = rnd.uniform(6.5, 8.5); up = rnd.uniform(.25, 1.1)
        d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0))
        spine = [top + d * L * t + Vector((0, 0, L * (up * t - 1.05 * t * t))) for t in (0, .2, .4, .6, .8, 1)]
        for side in (-1, 1):       # separate leaflets give the feathered outline
            for j in range(10):
                k_ = j // 2; p, q = spine[k_].lerp(spine[k_ + 1], (j % 2) * .5), spine[k_].lerp(spine[k_ + 1], (j % 2) * .5 + .5)
                out = s * side * (2.1 - .17 * j) + Vector((0, 0, -.45))
                b = len(V); V.extend([p, q.lerp(p, .15), p + out + (q - p) * 1.1, p + out * .8 + (q - p) * .5]); F.append((b, b + 1, b + 2, b + 3))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(bark); me.materials.append(leaf)
    for i, p in enumerate(me.polygons): p.material_index = 0 if i < nbark else 1
    return me

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def coll(name):
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c

def obj(name, verts, faces, mat, c, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    if mat: me.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); c.objects.link(o); return o

def mat(name, col, rough=0.8, metal=0.0, bump=0.0, scale=1.0, col2=None, mix_scale=0.05):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    if col2:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = mix_scale; n.inputs['Detail'].default_value = 6
        r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 0.4; r.color_ramp.elements[1].position = 0.62
        r.color_ramp.elements[0].color = (*col, 1); r.color_ramp.elements[1].color = (*col2, 1)
        nt.links.new(geo.outputs['Position'], n.inputs['Vector']); nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
        nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.5
        nt.links.new(geo.outputs['Position'], n.inputs['Vector']); nt.links.new(n.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def polar(r, deg, z=0.0):
    a = math.radians(deg); return Vector((r * math.sin(a), r * math.cos(a), z))

def jungle_z(r, deg):
    """Steep jungle rise right behind the sand, then ragged green mountains out to the dome."""
    br = P['beach_r']
    t = min(max((r - br) / 130.0, 0), 1)
    v = polar(r, deg)
    m = min(max((r - 205) / 130.0, 0), 1)
    ridged = 1 - abs(noise.noise(v * 0.016 + Vector((4, 9, 0))))
    z = 0.8 + P['crest'] * t ** 1.15 + 3 * t * noise.noise(v * 0.04) + P['ridge'] * m * m * (3 - 2 * m) * ridged ** 3 * 1.5
    lid = .52 * math.sqrt(max((P['dome_r'] + 6) ** 2 - r * r, 0)) - 18      # keep hills and their trees inside the dome
    return min(z, max(lid, 0.8))

def ring(name, radii, zfun, mat_, c, seg=240, smooth=True):
    V, F = [], []
    for r in radii:
        for i in range(seg):
            d = 360 * i / seg; p = polar(r, d); V.append((p.x, p.y, zfun(r, d)))
    for k in range(len(radii) - 1):
        for i in range(seg):
            a, b = k * seg + i, k * seg + (i + 1) % seg
            F.append((a, b, b + seg, a + seg))
    return obj(name, V, F, mat_, c, smooth)

def rock_mesh(name, mat_, seed, sub=2, jag=0.35):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        v.co *= 1 + jag * noise.noise(v.co * 1.7 + Vector((seed, 0, 0)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat_); return me

def place(mesh, name, loc, c, scale=(1, 1, 1), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, mesh); o.location = loc; o.scale = scale; o.rotation_euler = rot; c.objects.link(o); return o

def tube(V, F, path, radii, seg=8, cap=True):
    """Sweep a circle along a path; appends into V, F."""
    base = len(V)
    for i, (p, r) in enumerate(zip(path, radii)):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        u = t.orthogonal().normalized() if i == 0 else (u - t * u.dot(t)).normalized()
        w = t.cross(u)
        V.extend(p + (u * math.cos(2 * math.pi * k / seg) + w * math.sin(2 * math.pi * k / seg)) * r for k in range(seg))
    for i in range(len(path) - 1):
        for k in range(seg):
            a, b = base + i * seg + k, base + i * seg + (k + 1) % seg
            F.append((a, b, b + seg, a + seg))
    if cap: F.append(tuple(range(len(V) - seg, len(V))))

def tree_mesh(name, bark, leaf, h, crown, nleaf, seed):
    rnd = random.Random(seed); V, F = [], []
    lean = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * 0.09 * h
    path = [Vector((0, 0, h * t)) + lean * t * t for t in (0, .33, .66, 1)]
    tube(V, F, path, [h * .03, h * .022, h * .016, h * .01], 6)
    nbark = len(F); top = path[-1]
    for i in range(nleaf):   # drooping fronds and broad leaves
        a = rnd.uniform(0, 2 * math.pi); L = crown * rnd.uniform(.6, 1.15)
        start = top + Vector((0, 0, rnd.uniform(-.28, .04) * h))
        d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)) * L * .2
        mid = start + d * L * .55 + Vector((0, 0, L * rnd.uniform(.08, .35)))
        end = start + d * L + Vector((0, 0, -L * rnd.uniform(.05, .35)))
        b = len(V); V.extend([start, mid + s, end, mid - s]); F.append((b, b + 1, b + 2, b + 3))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(bark); me.materials.append(leaf)
    for i, p in enumerate(me.polygons): p.material_index = 0 if i < nbark else 1
    return me

def build(out):
    reset()
    M = dict(
        water=mat('Salt water', (0.012, 0.09, 0.088), rough=0.12, bump=0.35, scale=0.75, col2=(0.032, 0.15, 0.13), mix_scale=0.045),
        seabed=mat('Seabed', (0.03, 0.06, 0.055)),
        sand=mat('Beach sand', (0.48, 0.36, 0.21), col2=(0.32, 0.24, 0.14), bump=0.3, scale=2.0, mix_scale=0.12),
        rock=mat('Black lava rock', (0.006, 0.006, 0.006), rough=0.5, col2=(0.028, 0.025, 0.022), bump=0.9, scale=1.1, mix_scale=0.4),
        soil=mat('Jungle floor', (0.012, 0.030, 0.008), col2=(0.028, 0.055, 0.012), bump=0.6, scale=0.4),
        bark=mat('Smooth bark', (0.085, 0.060, 0.038), rough=0.7),
        slab=mat('Cornucopia steel-grey slab', (0.46, 0.45, 0.42), rough=0.48, metal=0.35, col2=(0.30, 0.295, 0.28), bump=0.15, scale=2.5, mix_scale=0.5),
        dark=mat('Cornucopia frame', (0.018, 0.018, 0.019), rough=0.5, metal=0.8),
        plate=mat('Pedestal plate', (0.28, 0.29, 0.30), rough=0.3, metal=1.0),
    )
    leaves = [mat(f'Leaves {i}', c, rough=0.55) for i, c in enumerate(
        [(0.035, 0.13, 0.016), (0.09, 0.22, 0.022), (0.018, 0.085, 0.022), (0.19, 0.27, 0.025)])]
    W, T, I = coll('Water and island'), coll('Beach and jungle'), coll('Cornucopia and pedestals')

    # ---- water, seabed, beach, jungle floor
    ring('Seabed', [0.1, P['water_r'] + 2], lambda r, d: -3.0, M['seabed'], W, smooth=False)
    ring('Saltwater', [P['island_r'] - 3, 35, 60, 82, P['water_r'] + 1.5], lambda r, d: 0.0, M['water'], W)
    wr, br, jr = P['water_r'], P['beach_r'], P['jungle_r']
    ring('Beach', [wr - 4, wr, wr + 5, br - 6, br + 3],
         lambda r, d: {wr - 4: -1.6, wr: -0.05, wr + 5: 0.55, br - 6: 0.9, br + 3: 0.85}[r], M['sand'], T)
    ring('Jungle floor', [br + (jr + 8 - br) * i / 26 for i in range(27)], jungle_z, M['soil'], T)

    # ---- central island: jagged black lava shelf cut by surf channels
    ir = P['island_r']
    ring('Island', [0.1, ir * .5, ir * .78, ir, ir + 2],
         lambda r, d: {0.1: 1.1, ir * .5: 1.0, ir * .78: .75, ir: .25, ir + 2: -2.0}[r]
         + (0.3 * noise.noise(polar(r, d) * 0.5) if r > ir * .4 else 0), M['rock'], W, seg=96, smooth=False)
    rocks = [rock_mesh(f'Rock {i}', M['rock'], i * 7.3, sub=3, jag=0.8) for i in range(6)]
    for i in range(330):
        d = random.uniform(0, 360); r = math.sqrt(random.uniform(.12, 1.45)) * ir; s = random.uniform(.35, 1.2)
        z = random.uniform(.15, .7) if r < ir else random.uniform(-.1, .25)
        place(random.choice(rocks), f'Island lava {i}', polar(r, d, z), W,
              (s, s * random.uniform(.6, 1.4), s * random.uniform(.3, .75)), (random.uniform(-.3, .3), random.uniform(-.3, .3), random.uniform(0, 6.3)))
    foam = foam_mat()
    ring('Surf at island', [ir * .9, ir + 1.5, ir + 4.5], lambda r, d: {ir * .9: .34, ir + 1.5: .16, ir + 4.5: .06}[r], foam, W, seg=120)

    # ---- twelve rocky spokes, island to beach, one on each clock hour
    for k in range(12):
        deg = k * 30; along = polar(1, deg); side = polar(1, deg + 90); V, F = [], []
        n = 70
        for i in range(n + 1):
            r = ir - 2 + (wr + 3 - (ir - 2)) * i / n
            w = P['spoke_w'] / 2 * (1 + 0.22 * noise.noise(Vector((r * .21, k * 3.1, 0))))
            top = 0.75 + 0.22 * noise.noise(Vector((r * .35, k * 5.7, 2)))
            top *= .3 + .45 * max(0.0, noise.noise(Vector((r * .9, k * 2.3, 7))) + .35)
            w *= 1 + .35 * noise.noise(Vector((r * .8, k * 9.1, 4)))
            for off, z in ((-w - 1.3, -2.2), (-w, top * .7), (-w * .35, top), (w * .35, top), (w, top * .7), (w + 1.3, -2.2)):
                p = along * r + side * off; V.append((p.x, p.y, z))
        for i in range(n):
            for j in range(5):
                a = i * 6 + j; F.append((a, a + 6, a + 7, a + 1))
        obj(f'Spoke {k or 12} o\'clock', V, F, M['rock'], W)
        V = []
        for i in range(n + 1):
            r = ir + (wr - ir) * i / n
            for off in (-2.8, 2.8):
                p = along * r + side * off; V.append((p.x, p.y, .06))
        obj(f'Surf along spoke {k}', V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], foam, W)
        for i in range(200):
            r = random.uniform(ir, wr); s = random.uniform(.25, .75)
            p = along * r + side * random.uniform(-P['spoke_w'] * .55, P['spoke_w'] * .55)
            place(random.choice(rocks), f'Spoke rock {k}-{i}', (p.x, p.y, random.uniform(.1, .42)), W,
                  (s, s, s * .55), (random.random(), random.random(), random.uniform(0, 6.3)))

    # ---- 24 tribute pedestals standing in the water, two per wedge
    V, F = [], []
    tube(V, F, [Vector((0, 0, z)) for z in (-3, 1.0, 1.12, 1.4, 1.52)], [.45, .45, 1.15, 1.15, .95], 24)
    ped = bpy.data.meshes.new('Pedestal'); ped.from_pydata(V, [], F); ped.materials.append(M['plate'])
    for k in range(24):
        deg = k // 2 * 30 + (9.2 if k % 2 == 0 else 20.8)   # the pair stands about 15 m apart
        place(ped, f'Pedestal {k + 1:02d}', polar(P['pedestal_r'], deg), I)

    # ---- Cornucopia (film design): faceted steel-grey shed, open bay to 6 o'clock, tail blades rising to 12; about 10 x 15 m
    def beam(name, a, b, w, t, roll=0.0, tip=.45, skew=.35, m=M['slab']):
        a, b = Vector(a), Vector(b); d = (b - a).normalized()
        u = d.orthogonal().normalized() if abs(d.z) > .95 else d.cross(Vector((0, 0, 1))).normalized()
        u = Matrix.Rotation(roll, 3, d) @ u; v = u.cross(d)
        V = []
        for p, k, sk in ((a, 1.0, 0), (b, tip, skew)):
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                V.append(p + u * su * w / 2 * k + v * sv * t / 2 * k + d * (sk * w if su > 0 else 0))
        F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        o = obj(name, V, F, m, I)
        bev = o.modifiers.new('edge', 'BEVEL'); bev.width = .06; bev.segments = 1
        return o
    # faceted shell: cross-sections (y, half width, shoulder height, ridge height, ridge x offset)
    sec = [(-6.2, 4.7, 3.3, 4.4, .6), (-2.5, 5.0, 3.7, 4.2, -.7), (1.0, 3.8, 3.0, 4.9, .5), (3.6, 2.2, 2.4, 3.6, 0)]
    V = []
    for y, w, sh, rh, rx in sec:
        V += [(-w, y, .7), (-w * .93, y, sh), (rx, y, rh), (w * .93, y, sh * .92), (w, y, .7)]
    F = [(i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1) for i in range(len(sec) - 1) for j in range(4)]
    F.append(tuple((len(sec) - 1) * 5 + j for j in range(5)))     # back wall; the front stays open
    o = obj('Cornucopia shell', V, F, M['slab'], I)
    so = o.modifiers.new('thickness', 'SOLIDIFY'); so.thickness = .28; so.offset = 0
    specs = [  # start, end, width, thickness, roll
        ((-1.6, .5, 4.6), (-3.0, -9.0, 5.7), 2.3, .45, .25), ((1.9, -1.0, 4.5), (3.2, -8.6, 4.6), 1.9, .4, -.2),
        ((0, 1.0, 4.9), (.2, -7.6, 6.3), 1.5, .35, .05),     ((-3.6, 0, 2.4), (-5.6, -7.4, 3.0), 1.2, .55, .9),
        ((3.6, -.5, 2.2), (5.4, -6.6, 3.4), 1.2, .5, -.8),
        ((-.4, 1.6, 3.2), (-1.4, 7.4, 10.4), 2.6, .8, .15),  # tall tail blade
        ((1.4, 2.0, 2.6), (3.4, 7.6, 7.6), 1.5, .6, -.5),    ((-1.9, 2.2, 1.9), (-4.6, 7.0, 4.9), 1.5, .6, .6),
        ((.6, 2.6, 1.6), (1.2, 8.8, 3.6), 1.3, .8, 0),
        # long slabs jutting past the shell on both flanks, as in the concept art and film frames
        ((-2.5, -1.0, 3.6), (-7.2, -4.4, 5.8), 1.5, .5, .5), ((2.4, -1.2, 3.8), (7.0, -3.6, 6.4), 1.4, .45, -.4),
        ((-3.0, 1.0, 2.2), (-7.6, 1.6, 3.0), 1.7, .6, .2),   ((3.0, .8, 2.0), (7.4, 2.4, 2.6), 1.6, .6, -.3),
        ((-2.0, 1.6, 3.6), (-5.2, 3.2, 8.2), 1.2, .45, .9),  ((2.0, 1.2, 3.6), (5.6, 2.2, 7.4), 1.1, .45, -1.0),
        ((-3.4, -3.5, 1.2), (-5.0, -8.2, 1.5), 1.8, .7, 0),  ((3.5, -3.0, 1.3), (5.8, -7.0, 1.2), 1.7, .7, .1),
        ((-1.0, -4.0, 4.2), (-4.2, -8.8, 4.1), 1.0, .3, .6), ((.9, -3.5, 4.4), (1.2, -9.8, 3.9), 1.1, .3, -.15),
    ]
    for i, (a, b, w, t, roll) in enumerate(specs):
        beam(f'Cornucopia blade {i:02d}', a, b, w, t, roll)
    for i in range(13):      # weapon racks in the open bay
        x = -3.4 + .56 * i
        beam(f'Rack upright {i}', (x, -2.2 - (i % 2) * .5, .8), (x, -2.2 - (i % 2) * .5, 2.9 + .3 * math.sin(i)), .07, .07, tip=1, skew=0, m=M['dark'])
    for z in (1.5, 2.4):
        beam(f'Rack rail {z}', (-3.6, -2.2, z), (3.6, -2.2, z), .09, .09, tip=1, skew=0, m=M['dark'])
    for i in range(16):      # crates of supplies
        x = random.uniform(-3.6, 3.6); y = random.uniform(-7.4, -3.0); h = random.uniform(.3, .7)
        beam(f'Supply crate {i}', (x, y, .85), (x + .02, y, .85 + h), random.uniform(.5, 1.0), random.uniform(.4, .8), random.uniform(0, 3), tip=1, skew=0, m=M['dark'])

    # ---- jungle: mostly monkeypod, coconut and date palms along the sand, dense understorey
    pods = [monkeypod_mesh(f'Monkeypod {i}', M['bark'], leaves[i % 4], random.uniform(9, 14), 100 + i) for i in range(7)]
    frond = [mat(f'Palm frond {i}', c, rough=.45) for i, c in enumerate([(.16, .33, .025), (.27, .38, .035)])]
    palms = [palm_mesh(f'Palm {i}', M['bark'], frond[i % 2], random.uniform(13, 19), 300 + i) for i in range(6)]
    bushes = []
    for i in range(3):      # low broadleaf clumps that hide the trunks at the sand line
        V, F = [], []; rnd = random.Random(500 + i)
        for c, rx in ((Vector((0, 0, 1.2)), 2.8), (Vector((1.0, .6, 3.2)), 2.3), (Vector((-1.1, -.5, 4.6)), 2.1), (Vector((.3, -.8, 6.2)), 1.5)):
            leaf_clump(V, F, rnd, c, rx, rx * .75, 60, .65)
        me = bpy.data.meshes.new(f'Bush {i}'); me.from_pydata(V, [], F); me.materials.append(leaves[(0, 1, 3)[i]]); bushes.append(me)
    under = [tree_mesh(f'Understorey {i}', M['bark'], leaves[(i + 1) % 4], random.uniform(2, 3.5), 2.8, 45, 200 + i) for i in range(4)]
    J = coll('Jungle trees')
    def scatter(meshes, spacing, r0, r1, tag, jit=.48):
        r = r0; n = 0
        while r < r1:
            count = int(2 * math.pi * r / spacing)
            for i in range(count):
                d = 360 * (i + random.uniform(-jit, jit)) / count
                rr = r + random.uniform(-jit, jit) * spacing
                if rr < r0: continue
                if (polar(rr, d) - polar(170, 15)).length < 20: continue   # clearing round the lightning tree
                s = random.uniform(.75, 1.25)
                place(random.choice(meshes), f'{tag} {n}', polar(rr, d, jungle_z(rr, d) - .3), J, (s, s, s), (0, 0, random.uniform(0, 6.3))); n += 1
            r += spacing * .87
        return n
    nt = scatter(pods, 8.0, br + 12, P['jungle_r'], 'Monkeypod'); nt += scatter(palms, 9.5, br + 30, 260, 'Palm')
    nt += scatter(palms, 14.0, br + 1, br + 30, 'Shore palm'); nu = scatter(under, 5.6, br + 1, 250, 'Shrub')
    nu += scatter(bushes, 3.0, br + .8, br + 16, 'Edge bush'); nu += scatter(bushes, 7.0, br + 16, 220, 'Bush')

    L = coll('Sector landmarks')
    big = lightning_tree_mesh('Lightning tree', M['bark'], leaves[2], 44, 12)
    place(big, 'Lightning tree (12 to 1 wedge)', polar(170, 15, jungle_z(170, 15) - .5), L)
    twin = lightning_tree_mesh('Decoy tree', M['bark'], leaves[2], 29, 13)
    for k in range(1, 12):   # every other wedge has a look-alike tall tree
        place(twin, f'Decoy tree wedge {k + 1}', polar(170, 15 + 30 * k, jungle_z(170, 15 + 30 * k) - .5), L, rot=(0, 0, k * 1.7))

    mist = soft_mat('Hillside mist', (.70, .76, .74), .42, scale=.022, lo=.5, hi=.72)
    Mc = coll('Mist')
    for rr, lift in ((196, 5), (262, 9), (325, 13)):
        ring(f'Mist bank {rr}', [rr - 16, rr, rr + 16], lambda r, d: jungle_z(r, d) + lift + (2 if r == rr else 0), mist, Mc, seg=180).visible_shadow = False

    # ---- force field dome: nearly invisible, glints at grazing angles
    f = bpy.data.materials.new('Force field'); f.use_nodes = True; nt_ = f.node_tree
    nt_.nodes.remove(nt_.nodes['Principled BSDF']); o_ = nt_.nodes['Material Output']
    tr = nt_.nodes.new('ShaderNodeBsdfTransparent'); em = nt_.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (.5, .75, 1, 1); em.inputs['Strength'].default_value = .8
    lw = nt_.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .12
    mx = nt_.nodes.new('ShaderNodeMixShader'); mul = nt_.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = .22
    nt_.links.new(lw.outputs['Facing'], mul.inputs[0]); nt_.links.new(mul.outputs[0], mx.inputs[0])
    nt_.links.new(tr.outputs[0], mx.inputs[1]); nt_.links.new(em.outputs[0], mx.inputs[2]); nt_.links.new(mx.outputs[0], o_.inputs['Surface'])
    V, F = [], []; seg, lev = 96, 24; R = P['dome_r'] + 6
    for j in range(lev + 1):
        el = math.pi / 2 * j / lev
        for i in range(seg):
            p = polar(R * math.cos(el), 360 * i / seg); V.append((p.x, p.y, R * .52 * math.sin(el)))
    for j in range(lev):
        for i in range(seg):
            a, b = j * seg + i, j * seg + (i + 1) % seg; F.append((a, b, b + seg, a + seg))
    D = coll('Force field'); obj('Force field dome', V, F, f, D, smooth=True).visible_shadow = False

    def dome_pt(deg, el, off=0.0):
        p = polar((R + off) * math.cos(el), deg); return Vector((p.x, p.y, (R + off) * .52 * math.sin(el)))
    def strut(V, F, pts, r): tube(V, F, pts, [r] * len(pts), 5, cap=False)
    G = coll('Dome girders'); V, F = [], []       # stadium-roof lattice, outside the projection skin
    for i in range(36):
        strut(V, F, [dome_pt(i * 10, math.radians(a), 5) for a in range(0, 88, 8)], .9)
        for a in range(0, 72, 16):
            strut(V, F, [dome_pt(i * 10, math.radians(a), 5), dome_pt(i * 10 + 10, math.radians(a + 16), 5)], .45)
    for a in range(16, 88, 16):
        strut(V, F, [dome_pt(i * 5, math.radians(a), 5) for i in range(73)], .7)
    obj('Dome girder lattice', V, F, mat('Girder steel', (.09, .10, .11), rough=.45, metal=.9), G)
    # the force field shows itself as hexagons where it shimmers (over the 12 o'clock hills)
    hexm = soft_mat('Hex shimmer', (.62, .82, 1.0), .2, scale=.02, lo=.42, hi=.62, emit=1.6)
    V, F = [], []; a = 2.4 / R
    for row in range(-9, 10):
        for col in range(-12, 13):
            cx = col * a * 3; cy = row * a * math.sqrt(3) + (col % 2) * 0
            for dx, dy in ((0, 0), (1.5 * a, a * math.sqrt(3) / 2)):
                u, v = cx + dx, cy + dy
                if (u / (30 * a)) ** 2 + (v / (14 * a)) ** 2 > 1: continue
                pts = [dome_pt(8 + math.degrees(u + a * math.cos(k * math.pi / 3)) * 1.25,
                               math.radians(27) + (v + a * math.sin(k * math.pi / 3)) * 1.25, -2) for k in range(7)]
                strut(V, F, pts, .16)
    obj('Force field hex shimmer', V, F, hexm, D).visible_shadow = False

    # ---- sector hazards (hidden except on the clock views). Hours 5-6 and 7-10 are unknown, so left as plain jungle.
    H = coll('Sector hazards')
    def wedge_xy(hour, r, frac):          # hour 0 = the 12-1 wedge
        return polar(r, hour * 30 + 30 * frac)
    def on_ground(hour, r, frac, lift=0.0):
        p = wedge_xy(hour, r, frac); p.z = jungle_z(r, hour * 30 + 30 * frac) + lift; return p
    bolt = soft_mat('Lightning', (.75, .85, 1.0), 1.0, lo=0.0, hi=.01, emit=30)
    V, F = [], []; top = on_ground(0, 170, .5, 40)
    for s in range(3):
        pts = [top]; p = top.copy()
        for j in range(12):
            p += Vector((random.uniform(-6, 6) + s * 2, random.uniform(-6, 6), 9)); pts.append(p.copy())
        tube(V, F, pts, [.8] * len(pts), 5)
    obj('Hazard 12-1 lightning', V, F, bolt, H)
    blood = mat('Blood rain', (.35, .004, .004), rough=.25)
    V, F = [], []
    for i in range(5200):
        r = math.sqrt(random.uniform(118 ** 2, 270 ** 2)); f = random.uniform(.03, .97)
        p = on_ground(1, r, f, random.uniform(6, 42)); b = len(V)
        V += [p + Vector((-.22, 0, 0)), p + Vector((.22, 0, 0)), p + Vector((0, 0, 5.5))]; F.append((b, b + 1, b + 2))
    obj('Hazard 1-2 blood rain', V, F, blood, H)
    ring_fog = soft_mat('Nerve fog', (.86, .90, .86), .72, scale=.09, lo=.38, hi=.66)
    puff = rock_mesh('Fog puff', ring_fog, 3.3, sub=3, jag=.5)
    for i in range(150):
        r = random.uniform(108, 215); s = random.uniform(5, 11) * (.6 if r < 125 else 1)
        place(puff, f'Hazard 2-3 fog {i}', on_ground(2, r, random.uniform(.12, .88), random.uniform(1, 7)), H, (s, s, s * .55), (0, 0, random.random() * 6))
    fur = mat('Monkey fur', (.48, .15, .015), rough=.9)
    ball = rock_mesh('Monkey part', fur, 9.1, sub=2, jag=.12)
    for i in range(34):
        p = on_ground(3, random.uniform(116, 175), random.uniform(.08, .92), random.uniform(9, 20))
        for off, sc_ in (((0, 0, 0), (1.3, .8, .8)), ((1.5, 0, .6), (.6, .55, .55)), ((.7, .6, -.7), (.25, .25, .8)),
                         ((.7, -.6, -.7), (.25, .25, .8)), ((-.9, .5, -.7), (.25, .25, .8)), ((-.9, -.5, -.7), (.25, .25, .8))):
            place(ball, f'Hazard 3-4 monkey {i}', p + Vector(off) * 2.4, H, tuple(v * 2.4 for v in sc_))
    black = mat('Jabberjay black', (.004, .004, .006), rough=.35)
    V, F = [], []
    for i in range(420):
        p = on_ground(4, random.uniform(118, 220), random.uniform(.06, .94), random.uniform(22, 40))
        a = random.random() * 6; d = Vector((math.cos(a), math.sin(a), 0)) * 2.6; s = Vector((-d.y, d.x, 0))
        b = len(V); V += [p + d * .5, p - s + Vector((0, 0, .7)), p - d * .5, p + s + Vector((0, 0, .7))]; F.append((b, b + 1, b + 2, b + 3))
    obj('Hazard 4-5 jabberjays', V, F, black, H)
    # 10-11 wave: a breaking wall of water pouring down the wedge, narrowing toward the island
    wm = mat('Wave water', (.02, .18, .18), rough=.1, bump=.8, scale=.5, col2=(.30, .52, .52), mix_scale=.25)
    prof = [(-26, .2), (-14, 5), (-7, 12), (0, 16), (5, 15), (9, 10), (8, 6), (6, 1)]   # (radial offset, height); crest leans inward
    nseg = 40; V, F = [], []
    for i in range(nseg + 1):
        f = .04 + .92 * i / nseg; k = math.sin(math.pi * i / nseg) ** .35
        for dr, h in prof:
            r = 125 - dr * 1.6 + 6 * noise.noise(Vector((i * .3, dr, 0)))
            p = on_ground(9, r, f); p.z = max(p.z, 0) + h * 1.7 * k * (1 + .18 * noise.noise(Vector((i * .45, h, 3)))); V.append(p)
    n_ = len(prof)
    F = [(i * n_ + j, (i + 1) * n_ + j, (i + 1) * n_ + j + 1, i * n_ + j + 1) for i in range(nseg) for j in range(n_ - 1)]
    obj('Hazard 10-11 giant wave', V, F, wm, H, smooth=True)
    crest = [Vector(V[i * n_ + 4]) for i in range(nseg + 1)]
    spray = rock_mesh('Spray', mat('Wave foam', (.8, .86, .86), rough=.8), 5.5, sub=2, jag=.7)
    for i in range(520):
        c = random.choice(crest); s = random.uniform(.8, 3.2)
        place(spray, f'Hazard 10-11 spray {i}', c + Vector((random.uniform(-4, 4), random.uniform(-4, 4), random.uniform(-7, 2))), H, (s, s, s * .6))
    bug = mat('Insect black', (.002, .002, .002), rough=.3)
    V, F = [], []
    for i in range(3800):
        p = on_ground(11, random.gauss(145, 16), min(max(random.gauss(.5, .18), .05), .95), abs(random.gauss(22, 5))); b = len(V)
        V += [p, p + Vector((3.6, .6, .3)), p + Vector((1.0, 2.7, 1.2))]; F.append((b, b + 1, b + 2))
    obj('Hazard 11-12 insects', V, F, bug, H)

    # ---- sun, humid sky, cameras
    sc = bpy.context.scene
    w = bpy.data.worlds.new('Arena sky'); sc.world = w; w.use_nodes = True; nt_ = w.node_tree
    tc = nt_.nodes.new('ShaderNodeTexCoord'); sep = nt_.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt_.nodes.new('ShaderNodeValToRGB')
    nt_.links.new(tc.outputs['Generated'], sep.inputs[0]); nt_.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    e = ramp.color_ramp.elements; e[0].position = 0.0; e[0].color = (.88, .58, .45, 1); e[1].position = .6; e[1].color = (.22, .27, .52, 1)
    mid = ramp.color_ramp.elements.new(.18); mid.color = (.72, .43, .52, 1)
    st = nt_.nodes.new('ShaderNodeMapping'); st.inputs['Scale'].default_value = (1, 1, 3.5)
    cn = nt_.nodes.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value = 2.4; cn.inputs['Detail'].default_value = 9; cn.inputs['Roughness'].default_value = .65
    cr = nt_.nodes.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = .52; cr.inputs['From Max'].default_value = .72
    cm = nt_.nodes.new('ShaderNodeMix'); cm.data_type = 'RGBA'; cm.inputs[7].default_value = (1.0, .64, .52, 1)
    nt_.links.new(tc.outputs['Generated'], st.inputs['Vector']); nt_.links.new(st.outputs['Vector'], cn.inputs['Vector'])
    nt_.links.new(cn.outputs['Fac'], cr.inputs['Value']); nt_.links.new(cr.outputs['Result'], cm.inputs[0])
    nt_.links.new(ramp.outputs['Color'], cm.inputs[6])
    nt_.links.new(cm.outputs[2], nt_.nodes['Background'].inputs['Color']); nt_.nodes['Background'].inputs['Strength'].default_value = .9
    sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 5.2; sun.color = (1, .86, .66); sun.angle = .01
    so = bpy.data.objects.new('Sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(57), 0, math.radians(-52))
    for k, (y, z, watt) in enumerate(((-2.5, 3.0, 450), (1.0, 2.6, 250))):     # soft fill so the racks read inside the bay
        l = bpy.data.lights.new(f'Bay fill {k}', 'POINT'); l.energy = watt; l.color = (1, .82, .62); l.shadow_soft_size = .8
        o_l = bpy.data.objects.new(l.name, l); sc.collection.objects.link(o_l); o_l.location = (0, y, z)
    C = coll('Cameras')
    def cam(name, loc, target, lens=35, ortho=0):
        c = bpy.data.cameras.new(name); c.lens = lens; c.clip_end = 5000
        if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
        o = bpy.data.objects.new(name, c); C.objects.link(o); o.location = loc
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
    cam('top', (0, -.01, 900), (0, 0, 0), ortho=790)
    cam('clock', (0, -260, 560), (0, -8, 0), lens=46)
    sc.camera = cam('aerial', (0, -285, 345), (0, 0, 0), lens=34)
    cam('exterior', (0, -1050, 520), (0, 0, 20), lens=45)
    cam('overhead', polar(112, 222, 46), polar(30, 45, 0), lens=30)            # film overhead of the spokes
    cam('island', polar(44, 196, 3.6), (0, 0, 5.2), lens=35)                   # Cornucopia concept art
    cam('corn', polar(30, 250, 2.6), (0, -.5, 3.8), lens=42)                   # film frame at the Cornucopia
    cam('bay', polar(22, 196, 2.6), (0, -1, 2.8), lens=35)                     # set photo of the open bay
    cam('jungle', polar(96, 190, 5), polar(170, 16, 30), lens=50)              # jungle wall behind the Cornucopia
    cam('tribute', polar(P['pedestal_r'], 195, 2.4), (0, 0, 4), lens=35)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
    sc.cycles.transparent_max_bounces = 8; sc.cycles.max_bounces = 5
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .45
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print('trees', nt, 'shrubs', nu, 'objects', len(bpy.data.objects))

if __name__ == '__main__':
    build(sys.argv[-1])
