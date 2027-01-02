"""Rebuild the Student Legal Services pull-up banner face from the SLS 10-year anniversary photo
(purdue.edu/odos/sls/images/_hero/sls-10-year-anniversary-hero.jpg).
Two left-column icons and their labels are hidden by people in the photo: circles are inferred, no labels."""
import bpy, bmesh, math

banner = bpy.data.objects['SCHM_207_Student_Legal_Services']
for c in list(banner.children):
    bpy.data.objects.remove(c, do_unlink=True)

# Strip the old face graphics. Keep feet/base, pole, top bar and the white panel.
bm = bmesh.new(); bm.from_mesh(banner.data)
names = [m.name for m in banner.data.materials]
drop = [f for f in bm.faces
        if max(v.co.z for v in f.verts) > .11 and not names[f.material_index].endswith('satin')
        and not (names[f.material_index].endswith('ivory') and max(abs(v.co.x) for v in f.verts) > .41)]
bmesh.ops.delete(bm, geom=drop, context='FACES')
bm.to_mesh(banner.data); bm.free()

def mat(key, rgb):
    name = 'SCHM Banner ' + key
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    lin = [(c / 255 / 12.92) if c / 255 <= .04045 else ((c / 255 + .055) / 1.055) ** 2.4 for c in rgb]
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin, 1); b.inputs['Roughness'].default_value = .6
    m.diffuse_color = (*lin, 1)
    return m

white = mat('white', (246, 246, 243)); coral = mat('coral', (197, 83, 66)); dark = mat('dark', (72, 52, 52))
red = mat('red', (150, 55, 45)); orange = mat('orange', (230, 130, 45)); olive = mat('olive', (110, 108, 45))
violet = mat('violet', (112, 108, 160)); grey = mat('grey', (90, 78, 82)); brown = mat('brown', (100, 65, 50))
panel_index = next(i for i, m in enumerate(banner.data.materials) if m.name.endswith('ivory'))
banner.data.materials[panel_index] = white

# Photo pixel -> banner-local metres (panel is 378 px = 0.838 m wide).
S = .00222
X = lambda px: (px - 779) * S
Z = lambda py: 2.102 - (py - 46) * S

def finish(ob):
    ob.parent = banner
    for col in banner.users_collection:
        col.objects.link(ob)
    return ob

def poly(name, pts, m, y=-.0065):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(X(a), y, Z(b)) for a, b in pts], [], [list(range(len(pts)))[::-1]])
    me.update()
    if me.polygons[0].normal.y > 0:
        me.flip_normals()
    me.materials.append(m)
    return finish(bpy.data.objects.new(name, me))

def rect(name, a, b, c, d, m, y=-.0065):
    return poly(name, [(a, b), (c, b), (c, d), (a, d)], m, y)

def disc(name, cx, cy, r, m, y=-.0065, n=28):
    return poly(name, [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)], m, y)

FONTS = '/usr/share/fonts/truetype/'
def font(*paths):
    for p in paths:
        try:
            return bpy.data.fonts.load(FONTS + p, check_existing=True)
        except RuntimeError:
            pass
    return None

bold = font('dejavu/DejaVuSansCondensed-Bold.ttf', 'dejavu/DejaVuSans-Bold.ttf', 'liberation/LiberationSans-Bold.ttf')
serif = font('dejavu/DejaVuSerif.ttf', 'liberation/LiberationSerif-Regular.ttf')
italic = font('dejavu/DejaVuSerif-Italic.ttf', 'liberation/LiberationSerif-Italic.ttf')

def text(name, body, cx, top, bottom, width, f, m, y=-.008):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = 1
    if f: cu.font = f
    tmp = bpy.data.objects.new(name + ' tmp', cu); bpy.context.scene.collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp); bpy.data.curves.remove(cu)
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    sx = width * S / (max(xs) - min(xs)); sz = (bottom - top) * S / (max(ys) - min(ys))
    mx = (max(xs) + min(xs)) / 2; y0 = min(ys)
    for v in me.vertices:
        v.co = (X(cx) + (v.co.x - mx) * sx, y, Z(bottom) + (v.co.y - y0) * sz)
    me.materials.clear(); me.materials.append(m)
    return finish(bpy.data.objects.new(name, me))

# Bag-handle arc and red bag.
outer = [(763 + 48 * math.cos(math.pi + math.pi * i / 20), 110 + 43 * math.sin(math.pi + math.pi * i / 20)) for i in range(21)]
inner = [(763 + 33 * math.cos(math.pi + math.pi * i / 20), 110 + 28 * math.sin(math.pi + math.pi * i / 20)) for i in range(21)]
for i in range(20):
    poly('SCHM banner handle %02d' % i, [outer[i], outer[i + 1], inner[i + 1], inner[i]], coral)
poly('SCHM banner bag', [(642, 117), (886, 117), (884, 150), (870, 182), (842, 206), (805, 216), (722, 216),
                         (686, 206), (658, 182), (644, 150)], coral)
rect('SCHM banner bag side L', 646, 180, 665, 232, dark)
rect('SCHM banner bag side R', 861, 180, 880, 232, dark)
text('SCHM STUDENT', 'STUDENT', 762, 165, 202, 147, bold, white)
text('SCHM LEGAL', 'LEGAL', 771, 224, 330, 252, bold, dark)
text('SCHM S E R V I C E S', 'S E R V I C E S', 774, 341, 368, 244, serif, dark)
text('SCHM banner tagline', 'Essential Advice for Peace of Mind', 772, 383, 398, 232, italic, grey)

cols, rows, R = (681, 765, 850), (469, 585, 692), 39
colors = ((olive, red, orange), (brown, olive, violet), (red, orange, grey))
for r, cy in enumerate(rows):
    for c, cx in enumerate(cols):
        disc('SCHM banner icon %d%d' % (r, c), cx, cy, R, colors[r][c])

def I(name, pts): poly('SCHM banner glyph ' + name, pts, white, -.0078)
def B(name, a, b, c, d, m=white, y=-.0078): rect('SCHM banner glyph ' + name, a, b, c, d, m, y)
def D(name, cx, cy, r, m=white, y=-.0078): disc('SCHM banner glyph ' + name, cx, cy, r, m, y, 18)
# scales (small claims)
B('beam', 743, 453, 787, 457); B('post', 763, 450, 767, 487); B('foot', 751, 486, 779, 490)
for k, x in (('l', 745), ('r', 785)):
    I('pan' + k, [(x - 11, 473), (x + 11, 473), (x + 6, 480), (x - 6, 480)])
    I('wire' + k, [(x - 1, 456), (x + 1, 456), (x + 9, 473), (x + 7, 473), (x, 460), (x - 7, 473), (x - 9, 473)])
# house (landlord / tenant)
I('roof', [(826, 468), (850, 447), (874, 468)]); B('house', 833, 468, 867, 489); B('door', 845, 475, 855, 489, orange, -.0082)
# handcuffs (criminal)
for k, x, y in (('l', 750, 597), ('r', 778, 581)):
    D('cuff' + k, x, y, 15); D('hole' + k, x, y, 10, olive, -.0082)
for i, (x, y) in enumerate(((749, 567), (757, 564), (765, 567))):
    D('link%d' % i, x, y, 5)
# hand and coin (garnishment)
D('coin', 852, 570, 11); D('coin mark', 852, 570, 4, violet, -.0082)
I('hand', [(828, 592), (846, 588), (866, 592), (884, 582), (888, 588), (868, 606), (840, 606), (828, 602)])
B('cuffline', 816, 588, 826, 608)
# traffic light (tickets)
B('light', 672, 670, 690, 715)
for i, y in enumerate((679, 692, 705)):
    D('lamp%d' % i, 681, y, 5, red, -.0082)
# Hidden in the photo: plain document glyphs, inferred.
for k, cy, bg in (('a', 469, olive), ('b', 585, brown)):
    B('doc' + k, 668, cy - 20, 694, cy + 20)
    for i in range(3):
        B('doc%s%d' % (k, i), 673, cy - 10 + 9 * i, 689, cy - 7 + 9 * i, bg, -.0082)
# family
for i, (x, y, r) in enumerate(((750, 678, 7), (780, 678, 7), (765, 697, 5))):
    D('head%d' % i, x, y, r)
    B('body%d' % i, x - r - 1, y + r + 1, x + r + 1, y + r * 4)
# gavel (power of attorney)
I('gavel head', [(836, 678), (846, 668), (871, 693), (861, 703)])
I('gavel handle', [(853, 687), (858, 682), (836, 704), (830, 699)]); B('block', 848, 707, 876, 713)

for x, y, t, w in ((765, 517, 'SMALL CLAIMS', 74), (850, 517, 'LANDLORD/', 60), (850, 529, 'TENANT DISPUTES', 92),
                   (765, 630, 'CRIMINAL ISSUES', 82), (850, 636, 'GARNISHMENT &', 80), (850, 647, 'COLLECTION MATTERS', 100),
                   (684, 746, 'TRAFFIC TICKETS', 78), (765, 741, 'FAMILY', 40), (765, 752, 'LAW ISSUES', 58),
                   (850, 746, 'POWER OF ATTORNEY', 96)):
    text('SCHM banner label ' + t, t, x, y - 4, y + 4, w, bold, dark)
text('SCHM banner footer', 'FREE SERVICES: FOR UNDERGRADUATE & GRADUATE STUDENTS', 759, 775, 783, 218 * 1.0, bold, dark)
text('SCHM banner footer 2', 'CALL FOR AN APPOINTMENT', 759, 792, 800, 150, bold, dark)

# Merge all new face graphics into one child mesh to keep the export mesh count low.
kids = [c for c in banner.children if c.type == 'MESH']
bpy.ops.object.select_all(action='DESELECT')
for c in kids:
    c.select_set(True)
bpy.context.view_layer.objects.active = kids[0]
bpy.ops.object.join()
kids[0].name = kids[0].data.name = 'SCHM_207_SLS_banner_face'
