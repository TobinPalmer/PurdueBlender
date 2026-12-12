"""psychological_sciences (PSYC, Psychological Sciences Building, 703 Third Street): second-pass builder.

Exterior-only mode (AGENT_BRIEF 1.6). Starts from the first-pass asset (base SHA checked below), keeps
the 71 first-pass interior objects (floors, corridor walls, furniture, room labels), rebuilds the exterior,
and fixes interior objects only where they would show outside the new massing (logged in the report).

Evidence (see audit/psychological_sciences/second_pass/reference_index.json and coverage_matrix.md):
  * Footprint: Purdue GIS building ring (FID 239), local metres, used unchanged.
  * Heights: Indiana 3DEP LiDAR 2018 (tile in2018_29951885_12), z0 = 189.80 m:
      west wing deck 4.4 / parapet ~4.95; SW bump parapet ~5.35; main block + stem deck 12.6 /
      coping ~13.0-13.3; 4th floor (animal facility) deck 17.0 / parapet 17.4-17.9, set back;
      NE strip deck ~16.0 / parapet ~16.4; penthouse ~20.0-20.3; vestibules ~3.3-3.5.
  * OEP floor-plan notes: 4 storeys + basement; F1 two wings, F2-F3 one wing, F4 animal facility.
  * Facade vocabulary (department web photos via the Wayback Machine, SLA 1995 page, Clinical 2003 page):
      w004 (2001 'Building2.jpg', north face from the NE at eye level): F1 red-brown brick with tall narrow
        slot windows (~13 even spacings along the face); buff precast upper wall, solid below the lower
        window row; bronze wall lanterns on the precast just above the brick (two, ten slot spacings
        apart); full-height brick NE corner with recessed horizontal bands (its east face seen frontally).
      w001/w022 (1999/2000 psychmap, north face west part from the north): two continuous window rows of
        alternating wide and narrow panes with white mullions; plain brick 4th floor set back above.
      k7_006 (2003 'buildfr.jpg'): the same two-row precast type.  k7_005 (1997 cartoon, from the north):
        brick NE mass with two small windows, two window rows, lanterns on the lower precast.
      s7_001 (1995 QuickTake, from the WSW): main block + stem west elevation brick and essentially
        windowless above the 1-storey west wing.
    Commons 2014 (Mickrine) door photo: dark bronze storefront entrance in red-brown brick (east vestibule).
  * Entrances: OSM entrance nodes (west vestibule W face, east vestibule E face, north main, NE).
Counts, spacings, sill/head heights and rooftop equipment are ESTIMATES scaled from the photos
(see change_log.md and the opening schedule in research/second_pass/buildings/psychological_sciences/).

r02 (review_r01 findings + EVENTS-PSYC-2022 = Purdue Events place photo of the main-block east face, 2022):
  * East face MEASURED by a camera solve on hand-read pixels (audit/psychological_sciences/second_pass/tools/
    measure_events_e.py: least-squares pinhole + k1; free, k1=0 and Z=1.6 variants agree within 0.05 m;
    audit/psychological_sciences/second_pass/research/events_e_solve*.json): precast skin from z 2.49 over the
    F1 brick (dark shadow line under it = overhang); two recess rows 4.71-6.45 and 8.87-10.62; six narrow deep
    windows (0.70 wide, glass 1.50 tall above a sloped light sill) alternating with wide BLANK recessed precast
    panels (2.09 wide) on a 3.27 m module; vertical panel joints at the mid-piers; one F1 window 0.47 x 1.29 at
    z 0.98 under the north window; grey utility box; light, almost neutral grey precast and the NE-strip brick
    colour sampled from the photo (tools/sample_colors.py); light band on top of the 4th floor (seen over the
    main coping).
  * North, south and stem-east rows reuse the measured module and row heights with BLANK recessed wide bays (the r02
    draft had glass in the north wide bays from the grey wide panes of w001; w004, k7_006 and the k7_005 cartoon show
    light coffers between dark narrow windows, and research answer 4 reads w001 the same way; the w001 rhythm 60/18/6 px
    of 84 = (2.09+0.24)/0.70/0.24 of 3.27 m is kept); F1 windows under each narrow window (w004 even slot rhythm; the
    measured E-face F1 window sits under its narrow window). These faces are ESTIMATES by analogy.
  * Kept from the first r02 draft: merged base + stem parapet ring; stem east wall at x=-3.06 (LiDAR deck edge,
    inside the 1 m DSM ring tolerance) with the east vestibule; 4th floor at the LiDAR extents (W -13.02 as in
    w001/k7_006); penthouse re-fit (x -7.75..-2.94, y -1.0..7.6); stem shaft + F4 roof unit (LiDAR stacks);
    NW returns precast above the brick (w001); projecting lower spandrel with a dark shadow joint (w004);
    reflective tinted glass; main north door 3 leaves (estimate, top kept under the precast), recessed 0.75 m between
    brick jambs without a stone surround (research answer 4); V1 lettering on its west leaf (research answer 3 registers
    PSYC-V1 to the north main entrance; the r02 draft had it on the east vestibule; size ESTIMATE).
  * PEIRCE-P1 (Purdue Events Peirce Hall photo, 2022, registered by the research lead): the stem west face carries the
    same narrow windows + blank wide recesses over the F1 brick (was windowless brick from s7_001); the 4th floor is
    brick to a light metal cap (no precast band). The north-face NW corner (w001: partial wide pane + short corner
    pier) uses the measured east-face corner condition; the south and stem-east faces get blank wide recesses by
    analogy (estimates). The NE-strip south face slot is removed (plain brick in EVENTS-PSYC-2022).
  * Research lead, RESEARCH ANSWER 1 (independent check of the EVENTS-PSYC-2022 reading: window centres agree within
    0.02 m): precast overhang ~0.15 m proud of the F1 brick; 3-course dark brick band on the NE strip at that line;
    F4 = brick + ~0.15 m metal coping (kept for the F4 west part; see the next item for the east part).
  * 2007 aerial obliques (EARCH-2617/2618 from the south, EARCH-2621 from the NE; the research lead's crops in
    sources/), read by the modeler: south courtyard face 11 narrow windows per row on a ~3.27 m pitch with blank wide
    coffers, last window ~2.2 m from the SE corner (tools/measure_aerial_s_face.py on EARCH-2618; supports the south
    layout below); the 4th-floor east part over the main block (x -3..28.6) is light like the precast, with one dark
    door in its south wall (~1.4 x 2.6 m centred at x ~6.5: ray through the door pixels with the EARCH-2618 camera fit
    of tools/fit_aerial_cams.py gives x ~6.4, research answer 8 gives ~6.5; size ESTIMATE); the west part over the stem
    and the penthouse are brick, with an orange roof door in the west-part south wall at x ~-10.6 (EARCH-2618 ray;
    research answer 8 ~-11; 1.0 x 2.2 m ESTIMATE).
  * Research lead D8/D9 and RESEARCH ANSWER 9/10 (commit ad513529): wall lanterns sized from the lead's w004
    measurement (glass 3.18-3.76, cap top 3.88; depths ESTIMATE); NE strip without F1 slots (answer 10b: windowless
    E and S faces, 2 stair windows on N); vestibule copings metal; narrow blank coffer at the north-face east end
    (answer 9a; width ESTIMATE); stem shaft top 16.27 under a dark hood (answer 9d); NE-strip roof hood and west-wing
    roof curbs (answer 10a/10c).
  * Roof edges at the NE strip (answer 10a + the lead's EARCH-2622 zoom, read by the modeler): the main parapet ring
    skips the edges the NE strip and its neck stand on (roof_parapet below; sp_kit.flat_roof has no edge skip); the NE
    strip proper and the neck get their own parapet rings with metal caps; a 0.9 x 2.1 m door in the neck south wall
    at x ~29.8 (answer 10a; size ESTIMATE); a metal step-over ladder at the strip's west end (sizes ESTIMATE);
    penthouse cap metal (coverage matrix). RESEARCH ANSWER 11 (lead commit b1b475e2, per-swath LiDAR + EARCH-2622
    projection + IND-ORT-2023): the 14.50 "NW neck shelf" was a LiDAR binning artifact (retracted, not modelled); neck
    north edge y 19.12 (was 19.6); the strip's upper west face at x ~31.5 over the main deck (was 32.384, the GIS
    F1-F3 wall line), with the ladder moved along; two white goosenecks on the neck deck at (29.0, 18.0) and
    (29.6, 17.8), tops ~16.9 / ~17.0 (pipe size and bend direction ESTIMATE).

Usage (absolute paths):
  run_blender.py --building psychological_sciences -- --python <this> -- <base.blend> <out.blend> [report.json]
"""
import hashlib
import json
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'scripts' / 'second_pass'))
import sp_kit as K  # noqa: E402

REV = 'r04'
BASE_SHA = 'd7ea1a71cb285196c42962bea253f90332fd42746cf13ab22402852267030909'
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
BASE, OUT = argv[0], argv[1]
REPORT = argv[2] if len(argv) > 2 else None


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 20), b''):
            h.update(blk)
    return h.hexdigest()


base_sha = sha256(BASE)
if base_sha != BASE_SHA:
    raise SystemExit(f'base asset SHA mismatch: {base_sha}')

# ----------------------------------------------------------------------------- levels (m)
F2 = 4.06            # F2 floor line, used only for the NE-strip stair windows (estimate)
F3 = 8.13
DECK = 12.6          # main block + stem roof deck (LiDAR)
PAR = 0.6            # parapet height above the deck (LiDAR coping 13.0-13.3)
F4_TOP = 17.0        # 4th floor deck (LiDAR)
NE_TOP = 16.0        # NE strip deck (LiDAR)
PH_TOP = 20.0        # penthouse (LiDAR)
WW_TOP = 4.4         # west wing deck (LiDAR)
SW_TOP = 4.8         # SW bump (LiDAR parapet 5.3-5.4)
VEST_TOP = 3.3       # vestibules (LiDAR)
PC_BOT = 2.49        # r02: bottom of the precast skin = top of the F1 brick (measured, EVENTS-PSYC-2022 solve)
SLOT = dict(zb=1.25, w=0.6, h=2.3, spacing=3.15)   # west wing / SW bump / NE strip slots (w004 scaling; estimate)
SLOT_PC = dict(zb=0.98, w=0.47, h=1.29)            # r02: F1 windows under the precast (measured, EVENTS east face)
ROW_Z = (4.71, 8.87)  # r02: recess bottoms of the two window rows (measured; upper via the measured 4.16 m pitch)
ROW_H = 1.74          # recess height (measured 4.71-6.45 / 8.87-10.62)
SILL_H = 0.24         # sloped light sill under the glass (measured glass bottoms 4.95 / 9.11)
BAY = dict(narrow=0.70, wide=2.09, pier=0.24)      # r02: measured east-face module 3.27 m
WIN_DEPTH = 0.45     # glazed recess depth (estimate; review_r01 finding 4 asks 0.4-0.6 m from the w004/w001 head shadows)
REC_DEPTH = 0.20     # blank recess depth (estimate; PEIRCE-P1 head shadow ~1/5 of the recess height)
SPAN_PROJ = 0.15     # lower precast projection over the brick (research-lead reading of EVENTS-PSYC-2022, RESEARCH
                     # ANSWER 1: ~0.15 m proud overhang; r02 draft had 0.06); depth ESTIMATE
LAMP_Z = PC_BOT + 0.25   # lantern base on the precast just above the brick (w004); estimate
X_STEM_E = -3.06     # r02: stem east wall (LiDAR deck edge; ring is -3.80..-3.94)
# measured east-face layout, metres from the SE corner (EVENTS-PSYC-2022 solve, mean of 3 variants). The S-end
# blank recess right edge uses the 0.24 m pier rule (the oblique S end read 1.85, i.e. a 0.03 m pier).
E_LAYOUT = {'narrow': [(1.88, 2.53), (4.99, 5.71), (8.27, 9.00), (11.64, 12.34), (14.95, 15.63), (18.19, 18.87)],
            'wide': [(0.50, 1.64), (2.78, 4.76), (5.92, 8.07), (9.23, 11.36), (12.53, 14.68), (15.90, 17.95),
                     (19.08, 19.72)],
            'joints': [1.76, 2.66, 4.88, 5.82, 8.20, 9.11, 11.51, 12.45, 14.74, 15.67, 18.02, 18.84]}

# ----------------------------------------------------------------------------- footprint (GIS ring)
BASE_POLY = [(-12.958, -3.25), (X_STEM_E, -3.2506), (35.357, -3.324), (35.395, 16.537), (28.1, 16.53),
             (28.1, 19.12), (31.5, 19.12), (31.5, 20.755), (32.384, 20.761), (32.391, 24.342), (31.629, 24.344),
             (31.629, 24.039), (-11.376, 24.121), (-11.382, 21.402), (-12.219, 21.404), (-12.22, 20.883),
             (-12.96, 20.885)]
BASE_ROOF = [(-12.958, -3.25), (35.357, -3.324), (35.395, 16.537), (28.1, 16.53), (28.1, 19.12),
             (31.5, 19.12), (31.5, 20.755), (32.386, 20.761), (32.39, 24.04), (-11.376, 24.121),
             (-11.382, 21.402), (-12.219, 21.404),
             (-12.22, 20.883), (-12.96, 20.885)]
STEM_POLY = [(-13.144, -24.327), (X_STEM_E, -24.3465), (X_STEM_E, -21.906), (X_STEM_E, -3.2506),
             (-12.958, -3.25), (-12.958, -6.573), (-12.976, -16.098), (-13.139, -21.889)]
# r02: one parapet ring over the main block and the stem (merged roofs)
MAIN_ROOF = [(-13.144, -24.327), (X_STEM_E, -24.3465), (X_STEM_E, -3.2506), (35.357, -3.324), (35.395, 16.537),
             (28.1, 16.53), (28.1, 19.12), (31.5, 19.12), (31.5, 20.755), (32.386, 20.761), (32.39, 24.04),
             (-11.376, 24.121), (-11.382, 21.402), (-12.219, 21.404), (-12.22, 20.883), (-12.96, 20.885),
             (-12.958, -6.573), (-12.976, -16.098), (-13.139, -21.889)]
# r02: MAIN_ROOF edges against the NE strip and its neck get no parapet (roof_parapet below)
SKIP_MAIN = (((35.395, 16.537), (28.1, 16.53)), ((28.1, 16.53), (28.1, 19.12)), ((28.1, 19.12), (31.5, 19.12)),
             ((31.5, 19.12), (31.5, 20.755)), ((31.5, 20.755), (32.386, 20.761)))
WW_POLY = [(-35.346, -3.203), (-31.802, -3.208), (-31.809, -6.665), (-31.047, -6.666), (-31.047, -6.361),
           (-14.024, -6.394), (-14.024, -6.571), (-12.958, -6.573), (-12.96, 20.885), (-35.309, 20.927),
           (-35.346, 0.962)]
WW_ROOF = [(-35.346, -3.203), (-31.802, -3.208), (-31.8, -6.38), (-12.958, -6.4), (-12.96, 20.885),
           (-35.309, 20.927), (-35.346, 0.962)]
SW_POLY = [(-38.858, -3.195), (-35.346, -3.203), (-35.346, 0.962), (-38.85, 0.969)]
VW_POLY = [(-15.829, -21.883), (-13.139, -21.889), (-12.976, -16.098), (-15.818, -16.092)]
VE_POLY = [(X_STEM_E, -16.115), (-0.2, -16.12), (-0.21, -21.912), (X_STEM_E, -21.906)]   # r02: moved with the stem wall
# research answer 11 (lead commit b1b475e2): neck north edge y 19.12 (EARCH-2622 solve + swath-0 coping returns; was
# 19.6) and the NE strip's upper west face at x ~31.5 over the main deck (per-point LiDAR, IND-ORT-2023, EARCH-2622;
# 32.384 is the GIS F1-F3 wall line north of the strip); the 14.50 'shelf' was a LiDAR binning artifact (retracted)
NE_POLY = [(28.1, 16.53), (35.395, 16.537), (38.85, 16.53), (38.858, 20.749), (32.384, 20.761),
           (31.5, 20.755), (31.5, 19.12), (28.1, 19.12)]
# 4th floor (r02: LiDAR extents; west/north-west faces just outside the main coping so it is buried, w001)
F4_POLY = [(-13.02, -7.6), (-3.0, -7.6), (-3.0, 0.4), (28.6, 0.4), (28.6, 19.95), (5.5, 19.95), (5.5, 19.3),
           (-3.0, 19.3), (-3.0, 20.94), (-13.02, 20.94)]
PH_POLY = [(-7.75, -1.0), (-2.94, -1.0), (-2.94, 7.6), (-7.75, 7.6)]   # r02: LiDAR rows -1..7, x -8..-3

report = {'revision': REV, 'base_sha256': base_sha, 'builder': 'modular/buildings/build_psychological_sciences_second_pass.py'}

# ----------------------------------------------------------------------------- open + keep interior
KEEP = r'(_S\d$)|(^Schematic_Room_Label_S\d_)'
A = K.Asset(BASE, 'psychological_sciences', keep_regex=KEEP, prefix='PSYC')
kept = [o for o in A.col.all_objects if not o.name.startswith('AssetRoot')]
kc = {}
for o in kept:
    kc[o.type] = kc.get(o.type, 0) + 1
report['kept_interior_objects'] = kc
for sc in bpy.data.scenes:
    sc.render.filepath = '//'
report['render_filepath_reset'] = '//'

root = bpy.data.objects.new('AssetRoot', None)
root.empty_display_type = 'PLAIN_AXES'
A.col.objects.link(root)
A.root = root
for o in kept:
    mw = o.matrix_world.copy()
    o.parent = root
    o.matrix_world = mw

# ----------------------------------------------------------------------------- materials


def mat_precast(name, rgb, var=0.045, rough=0.85):
    """r02 (EVENTS-PSYC-2022): light exposed-aggregate precast; slow tone variation, fine speckle and bump. No texture
    joints: the panel joints are geometry at the measured positions."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value = rough
    tc = nt.nodes.new('ShaderNodeTexCoord')
    coarse = nt.nodes.new('ShaderNodeTexNoise')
    coarse.inputs['Scale'].default_value = 0.5
    fine = nt.nodes.new('ShaderNodeTexNoise')
    fine.inputs['Scale'].default_value = 90.0
    mad = nt.nodes.new('ShaderNodeMath')
    mad.operation = 'MULTIPLY_ADD'
    mad.inputs[1].default_value = 0.35
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.45
    cr.color_ramp.elements[1].position = 0.85
    cr.color_ramp.elements[0].color = (*[c * (1 - var) for c in rgb], 1)
    cr.color_ramp.elements[1].color = (*[min(1.0, c * (1 + var)) for c in rgb], 1)
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.12
    for s in (coarse, fine):
        nt.links.new(tc.outputs['Object'], s.inputs['Vector'])
    nt.links.new(fine.outputs['Fac'], mad.inputs[0])
    nt.links.new(coarse.outputs['Fac'], mad.inputs[2])
    nt.links.new(mad.outputs['Value'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], p.inputs['Base Color'])
    nt.links.new(fine.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    m.diffuse_color = (*rgb, 1)
    return m


# colours: medians sampled from w004 / w001 (sRGB -> linear), normalised to plausible albedo
BRICK = (0.19, 0.076, 0.070)       # red-brown; r02: EVENTS-PSYC-2022 NE-strip brick 1 : 0.40 : 0.37 (sample_colors.py)
MORTAR = (0.40, 0.36, 0.31)        # light mortar
PRECAST = (0.48, 0.46, 0.42)       # r02: light grey precast (EVENTS-PSYC-2022 ~1 : 1 : 1, overcast) with a slight warm
                                   # cast kept from w001/w004 (1 : 0.73 : 0.5, older web JPEGs)
MULLION = (0.62, 0.60, 0.55)       # white/light window mullions (w001)
M = K.standard_materials(A, brick=BRICK, stone=PRECAST, frame=(0.04, 0.03, 0.022), glass=(0.03, 0.035, 0.04),
                         membrane=(0.40, 0.40, 0.39))
bt = [n for n in M['brick'].node_tree.nodes if n.bl_idname == 'ShaderNodeTexBrick'][0]
bt.inputs['Brick Width'].default_value = 0.203     # modular brick
bt.inputs['Row Height'].default_value = 0.0677
bt.inputs['Mortar'].default_value = (*MORTAR, 1)
A.mats['stone'] = mat_precast('PSYC_SP_Precast', PRECAST)
A.mats['sealant'] = K.mat_plain('PSYC_SP_PanelJoint', (0.13, 0.125, 0.12), 0.7)
A.mats['mullion'] = K.mat_plain('PSYC_SP_Mullion', MULLION, 0.45)
A.mats['reveal'] = K.mat_plain('PSYC_SP_BrickReveal', (0.07, 0.025, 0.018), 0.9)
A.mats['bronze'] = K.mat_plain('PSYC_SP_Bronze', (0.07, 0.05, 0.032), 0.4, 0.6)
A.mats['lamp'] = K.mat_plain('PSYC_SP_LampGlass', (0.78, 0.74, 0.62), 0.35)
A.mats['equip'] = K.mat_plain('PSYC_SP_RoofEquipment', (0.36, 0.37, 0.38), 0.5, 0.3)
A.mats['joint'] = K.mat_plain('PSYC_SP_ShadowJoint', (0.022, 0.018, 0.015), 0.9)
A.mats['vinyl'] = K.mat_plain('PSYC_SP_SignWhite', (0.85, 0.85, 0.83), 0.5)
A.mats['gold'] = K.mat_plain('PSYC_SP_SignGold', (0.62, 0.42, 0.16), 0.45)
A.mats['capmetal'] = K.mat_plain('PSYC_SP_MetalCoping', (0.55, 0.55, 0.56), 0.4, 0.5)   # r02: F4 cap (estimate)
A.mats['darkbrick'] = K.mat_plain('PSYC_SP_DarkBrickBand', (0.07, 0.03, 0.026), 0.85)   # r02: NE-strip band (estimate)
A.mats['orangedoor'] = K.mat_plain('PSYC_SP_RoofDoorOrange', (0.50, 0.20, 0.05), 0.55)   # r02: F4 roof door (estimate)


def mat_glass_var(name, rgb, rough=(0.03, 0.10)):
    """r02: reflective dark blue-grey glass; tint and roughness vary slowly across a facade (Object noise)."""
    m = K.mat_glass(name, rgb, rough[0])
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.35
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.38
    cr.color_ramp.elements[1].position = 0.62
    cr.color_ramp.elements[0].color = (*rgb, 1)
    cr.color_ramp.elements[1].color = (*[c * 1.7 for c in rgb], 1)
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = rough[0]
    mr.inputs['To Max'].default_value = rough[1]
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], p.inputs['Base Color'])
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], p.inputs['Roughness'])
    return m


_old_glass = A.mats.get('glass')
if _old_glass is not None:
    _old_glass.name = _old_glass.name + '_unused'      # replaced below; purged at save (no users)
A.mats['glass'] = mat_glass_var('PSYC_SP_Glass', (0.040, 0.050, 0.062))

# ----------------------------------------------------------------------------- helpers


def eidx(W, p, q):
    best, bd = None, 1e9
    n = len(W.P)
    for i in range(n):
        a, b = Vector(W.P[i]), Vector(W.P[(i + 1) % n])
        d = min((a - Vector(p)).length + (b - Vector(q)).length, (a - Vector(q)).length + (b - Vector(p)).length)
        if d < bd:
            bd, best = d, i
    assert bd < 0.05, (W.name, p, q, bd)
    return best


def u_at(W, i, x, y):
    a, t, n, L = W.edge(i)
    return (Vector((x, y)) - a).dot(t)


COUNTS = {}


def note(key, k):
    COUNTS[key] = COUNTS.get(key, 0) + k


def slots(W, p, q, key, spacing=SLOT['spacing'], margin=1.2, skip=(), slot=SLOT):
    """F1 slot windows evenly spaced on the edge p-q; skip: (x, y, half-width) keep-clear zones."""
    i = eidx(W, p, q)
    a, t, n, L = W.edge(i)
    span = L - 2 * margin
    if span < slot['w']:
        return []
    k = max(1, int(round(span / spacing)) + 1)
    pos = [margin + span * j / (k - 1) for j in range(k)] if k > 1 else [L / 2]
    zones = [(u_at(W, i, x, y) - hw, u_at(W, i, x, y) + hw) for x, y, hw in skip]
    pos = [u for u in pos if not any(lo <= u <= hi for lo, hi in zones)]
    for u in pos:
        W.opening(i, u, slot['zb'], slot['w'], slot['h'], depth=0.2, sill=False, frame_w=0.04)
    note(key, len(pos))
    return [(a + t * u) for u in pos]


def xy_at(W, face, u):
    a, t, n, L = W.edge(eidx(W, *face))
    q = a + t * u
    return q.x, q.y


def bay_layout(L, m_min=0.6):
    """Row layout for faces without a measured one: the BAY module centred on the face, narrow windows at both
    ends and wide bays between. Returns {'narrow': [(u0, u1)], 'wide': [(u0, u1)], 'joints': [u]}."""
    nw, ww, pr = BAY['narrow'], BAY['wide'], BAY['pier']
    mod = nw + ww + 2 * pr
    k = max(0, int((L - nw - 2 * m_min) // mod))
    u0 = (L - nw - k * mod) / 2
    narrow = [(u0 + j * mod, u0 + j * mod + nw) for j in range(k + 1)]
    wide = [(u0 + nw + pr + j * mod, u0 + nw + pr + ww + j * mod) for j in range(k)]
    joints = [x for a0, a1 in narrow for x in (a0 - pr / 2, a1 + pr / 2) if 0.1 < x < L - 0.1]
    return {'narrow': narrow, 'wide': wide, 'joints': joints}


def module_layout(L, n0, partial=None, lead=False, m_end=0.6):
    """r02: the BAY module from a given first narrow-window start n0 (u): narrow windows while they fit (m_end from the
    far end), wide bays between. partial: extra end bay (u0, u1) (measured east-face corner bay; w001 NW corner);
    lead: add a full wide bay before the first narrow window if it fits."""
    nw, ww, pr = BAY['narrow'], BAY['wide'], BAY['pier']
    mod = nw + ww + 2 * pr
    narrow, a0 = [], n0
    while a0 + nw <= L - m_end:
        narrow.append((a0, a0 + nw))
        a0 += mod
    wide = [(p[1] + pr, q[0] - pr) for p, q in zip(narrow, narrow[1:])]
    if lead and n0 - pr - ww >= m_end:
        wide.insert(0, (n0 - pr - ww, n0 - pr))
    if partial:
        wide.append(partial)
    joints = sorted(x for a, b in narrow for x in (a - pr / 2, b + pr / 2) if 0.1 < x < L - 0.1)
    return {'narrow': narrow, 'wide': wide, 'joints': joints}


def split_layout(lay, breaks):
    """Cut a layout along a slightly kinked face (consecutive polygon edges) into per-edge layouts; u restarts at each
    edge. Elements may not straddle a break."""
    out = []
    for lo, hi in zip([0.0] + list(breaks), list(breaks) + [1e9]):
        e = {'narrow': [], 'wide': [], 'joints': [u - lo for u in lay['joints'] if lo + 0.05 < u < hi - 0.05]}
        for k in ('narrow', 'wide'):
            for u0, u1 in lay[k]:
                if lo <= u0 and u1 <= hi:
                    e[k].append((u0 - lo, u1 - lo))
                else:
                    assert u1 <= lo or u0 >= hi, ('layout element straddles an edge break', k, u0, u1, lo, hi)
        out.append(e)
    return out


def wedge(bm, a, t, n, u0, u1, zb, h, d_back, d_front=0.0):
    """Sloped sill along a face: z = zb at the front (d_front), rising to zb + h at d_back inside the recess."""
    def P(u, z, d):
        q = a + t * u + n * d
        return bm.verts.new((q.x, q.y, z))
    s0 = (P(u0, zb, d_front), P(u0, zb, d_back), P(u0, zb + h, d_back))
    s1 = (P(u1, zb, d_front), P(u1, zb, d_back), P(u1, zb + h, d_back))
    for f in ((s0[0], s0[2], s0[1]), (s1[0], s1[1], s1[2]), (s0[0], s0[1], s1[1], s1[0]),
              (s0[1], s0[2], s1[2], s1[1]), (s0[2], s0[0], s1[0], s1[2])):
        bm.faces.new(f)


def glazed(W, i, a, t, n, u0, u1, zb, key):
    """Deep glazed recess (EVENTS-PSYC-2022): full-height cut, glass above a sloped light sill, dark frame."""
    W.opening(i, (u0 + u1) / 2, zb, u1 - u0, ROW_H, depth=WIN_DEPTH, sill=False, frame_w=0.05)
    gd = -WIN_DEPTH + 0.03
    wedge(W.part('stone'), a, t, n, u0, u1, zb, SILL_H, gd - 0.01)
    K.bm_box_oriented(W.part('frame'), a, t, n, u0, u1, zb + SILL_H, zb + SILL_H + 0.05, gd - 0.005, gd + 0.05)
    note(key, 1)


def bay_face(Wu, Wf, face, key, layout=None, blank_wide=False, skip=(), m_min=0.6):
    """r02 window rows (EVENTS-PSYC-2022 east face, camera-solved): narrow deep windows, wide bays (glass, or blank
    recessed precast with a sloped sill on the east face), vertical panel joints at the mid-piers (sealant), and an
    F1 window (SLOT_PC) under each narrow window outside the skip zones. Returns the narrow-window centres (u)."""
    i = eidx(Wu, *face)
    a, t, n, L = Wu.edge(i)
    lay = layout or bay_layout(L, m_min)
    for zb in ROW_Z:
        for u0, u1 in lay['narrow']:
            glazed(Wu, i, a, t, n, u0, u1, zb, key + '_narrow')
        for u0, u1 in lay['wide']:
            if blank_wide:
                Wu.opening(i, (u0 + u1) / 2, zb, u1 - u0, ROW_H, depth=REC_DEPTH, sill=False, frame_w=0.02,
                           glass_mat='stone', frame_mat='stone')
                wedge(Wu.part('stone'), a, t, n, u0, u1, zb, 0.12, -REC_DEPTH + 0.02)
                note(key + '_blank', 1)
            else:
                glazed(Wu, i, a, t, n, u0, u1, zb, key + '_wide')
    jt = Wu.part('sealant')
    for u in lay['joints']:
        K.bm_box_oriented(jt, a, t, n, u - 0.012, u + 0.012, PC_BOT, ROW_Z[0], SPAN_PROJ - 0.01, SPAN_PROJ + 0.004)
        K.bm_box_oriented(jt, a, t, n, u - 0.012, u + 0.012, ROW_Z[0], DECK + PAR, -0.01, 0.004)
    note(key + '_joints', len(lay['joints']))
    iF = eidx(Wf, *face)
    zones = [(u_at(Wf, iF, x, y) - hw, u_at(Wf, iF, x, y) + hw) for x, y, hw in skip]
    cs = [(u0 + u1) / 2 for u0, u1 in lay['narrow']]
    f1 = [u for u in cs if not any(lo <= u <= hi for lo, hi in zones)]
    for u in f1:
        Wf.opening(iF, u, SLOT_PC['zb'], SLOT_PC['w'], SLOT_PC['h'], depth=0.2, sill=False, frame_w=0.04)
    note(key + '_f1', len(f1))
    return cs


def spandrel(W, face, ext0=0.0, ext1=0.0, proj=SPAN_PROJ):
    """r02: lower precast spandrel PC_BOT..first row standing proud of the brick (EVENTS-PSYC-2022 shadow line under
    the precast; w004), dark shadow joint below. ext0/ext1: extension past the face ends given as (p, q)."""
    i = eidx(W, *face)
    a, t, n, L = W.edge(i)
    if (Vector(a) - Vector(face[0])).length > 0.05:
        ext0, ext1 = ext1, ext0
    K.bm_box_oriented(W.part('stone'), a, t, n, -ext0, L + ext1, PC_BOT, ROW_Z[0], -0.02, proj)
    K.bm_box_oriented(W.part('joint'), a, t, n, -ext0, L + ext1, PC_BOT - 0.04, PC_BOT, -0.02, 0.006)
    note('spandrel_faces', 1)


def brick_face(W, p, q, z0, z1, u0=None, u1=None, bands=True, key='brick_faces'):
    """Brick cladding over a precast-wing face (west elevation, NE corner), optional recessed bands."""
    i = eidx(W, p, q)
    a, t, n, L = W.edge(i)
    lo = 0.0 if u0 is None else u0
    hi = L if u1 is None else u1
    W.panel(i, lo, hi, z0, z1, proj=0.03, mat='brick')
    if bands:
        rv = W.part('reveal')
        z = 1.35
        while z < z1 - 0.2:
            if z > z0:
                K.bm_box_oriented(rv, a, t, n, lo, hi, z, z + 0.05, 0.03, 0.036)
            z += 1.354
    note(key, 1)


def roof_parapet(name, poly, z, h, thick, coping, skip, wall_mat='stone', coping_mat='stone'):
    """r02: K.flat_roof parapet + coping ring without the `skip` edges ((p, q) pairs). Where a roof meets a taller
    wall (NE strip, neck) there is flashing, not a parapet; a segment next to a skipped edge ends square against that
    wall. Same offsets as K.flat_roof (coping 0.05 out, thick + 0.03 in). Returns the number of segments built."""
    P = K.ccw(poly)
    k = len(P)

    def hit(p, q, a, b):
        return max(abs(p[0] - a[0]), abs(p[1] - a[1]), abs(q[0] - b[0]), abs(q[1] - b[1])) < 0.02

    def skipped(i):
        p, q = P[i % k], P[(i + 1) % k]
        return any(hit(p, q, a, b) or hit(p, q, b, a) for a, b in skip)

    inner, out2, in2 = K.offset_poly(P, -thick), K.offset_poly(P, 0.05), K.offset_poly(P, -thick - 0.03)
    wall, cap, nseg = bmesh.new(), bmesh.new(), 0
    for i in range(k):
        if skipped(i):
            continue
        j = (i + 1) % k
        nrm = K.edge_frame(P, i)[2]
        sq = {i: skipped(i - 1), j: skipped(j)}

        def c(ring, v, d):
            return (P[v][0] + nrm.x * d, P[v][1] + nrm.y * d) if sq[v] else tuple(ring[v])

        K.bm_prism(wall, [c(P, i, 0.0), c(P, j, 0.0), c(inner, j, -thick), c(inner, i, -thick)], z, z + h)
        K.bm_prism(cap, [c(out2, i, 0.05), c(out2, j, 0.05), c(in2, j, -thick - 0.03), c(in2, i, -thick - 0.03)],
                   z + h, z + h + coping)
        nseg += 1
    o = A.add_mesh(f'PSYC_{name}_Parapet', wall, [A.mat(wall_mat)])
    K.uv_walls(o)
    A.add_mesh(f'PSYC_{name}_Coping', cap, [A.mat(coping_mat)])
    return nseg


LAMP_BRONZE = bmesh.new()
LAMP_GLASS = bmesh.new()


def lantern(W, p, q, x, y, z, d0=0.0):
    """Bronze wall lantern (w004): short tail, wall plate, bracket arm, short post, pale-glass body, cap.
    d0: wall-face offset (the lanterns sit on the projecting spandrel). Sizes from the research lead's w004
    measurement (RESEARCH ANSWER 9c, ~24.2 px/m): tail from 2.67, plate 2.77-3.06, arm ~2.89 projecting ~0.38,
    glass 3.18-3.76 (0.58 tall x 0.33 wide), cap top 3.88, with z = LAMP_Z 2.74. Depths are ESTIMATES."""
    i = eidx(W, p, q)
    a, t, n, L = W.edge(i)
    u = u_at(W, i, x, y)
    c = d0 + 0.38   # lantern axis offset from the wall face (answer 9c: arm projects ~0.38)
    K.bm_box_oriented(LAMP_BRONZE, a, t, n, u - 0.02, u + 0.02, z - 0.07, z + 0.03, d0, d0 + 0.05)   # tail
    K.bm_box_oriented(LAMP_BRONZE, a, t, n, u - 0.08, u + 0.08, z + 0.03, z + 0.32, d0 - 0.02, d0 + 0.04)   # wall plate
    K.bm_box_oriented(LAMP_BRONZE, a, t, n, u - 0.03, u + 0.03, z + 0.12, z + 0.18, d0, c + 0.03)    # bracket arm
    K.bm_box_oriented(LAMP_BRONZE, a, t, n, u - 0.03, u + 0.03, z + 0.18, z + 0.36, c - 0.03, c + 0.03)   # post
    K.bm_box_oriented(LAMP_BRONZE, a, t, n, u - 0.13, u + 0.13, z + 0.36, z + 0.44, c - 0.13, c + 0.13)   # base
    K.bm_box_oriented(LAMP_GLASS, a, t, n, u - 0.165, u + 0.165, z + 0.44, z + 1.02, c - 0.165, c + 0.165)  # glass body
    K.bm_box_oriented(LAMP_BRONZE, a, t, n, u - 0.20, u + 0.20, z + 1.02, z + 1.14, c - 0.20, c + 0.20)   # cap
    note('wall_lanterns', 1)


def door_lettering(V, face, door_xy, door_depth=0.15, zb=1.72, size=0.09, leaf0=0.5, prefix='PSYC_Door'):
    """r02, PSYC-V1 (Commons 2014 door photo; research answer 3 registers it to the north main entrance): white
    three-line 'Psychological / Sciences / Building' lettering and a gold slash on the glass of the leaf that starts
    leaf0 m from the door centre along the face direction. Size and height are ESTIMATES."""
    from mathutils import Matrix
    i = eidx(V, *face)
    a, t, n, L = V.edge(i)
    u0 = u_at(V, i, *door_xy) + leaf0 + 0.21
    d = -door_depth + 0.03 + 0.002
    t3, n3, z3 = Vector((t.x, t.y, 0.0)), Vector((n.x, n.y, 0.0)), Vector((0.0, 0.0, 1.0))
    org = Vector((a.x, a.y, 0.0)) + t3 * u0 + n3 * d + z3 * zb
    m = Matrix.Identity(4)
    for r in range(3):
        m[r][0], m[r][1], m[r][2], m[r][3] = t3[r], z3[r], n3[r], org[r]
    cu = bpy.data.curves.new('PSYC_tmp_sign', 'FONT')
    cu.body = 'Psychological\nSciences\nBuilding'
    cu.size = size
    cu.space_line = 1.15
    ob = bpy.data.objects.new('PSYC_tmp_sign', cu)
    A.col.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    me.transform(m)
    me.materials.clear()
    me.materials.append(A.mat('vinyl'))
    me.name = prefix + '_DoorLettering'
    so = bpy.data.objects.new(prefix + '_DoorLettering', me)
    A.col.objects.link(so)
    so.parent = A.root
    gb = bmesh.new()
    s = size / 0.09
    vs = [gb.verts.new(org + t3 * (uu * s) + z3 * (zz * s)) for uu, zz in
          ((-0.065, 0.0), (-0.005, 0.0), (-0.09, 0.14), (-0.15, 0.14))]
    gb.faces.new(vs)
    A.add_mesh(prefix + '_DoorSlash', gb, [A.mat('gold')])
    note('door_lettering', 1)


# ----------------------------------------------------------------------------- main block (F1 brick, F2-F3 precast)
N_FACE = ((31.629, 24.039), (-11.376, 24.121))
S_FACE = ((X_STEM_E, -3.2506), (35.357, -3.324))
E_FACE = ((35.357, -3.324), (35.395, 16.537))
W_FACE = ((-12.96, 20.885), (-12.958, -3.25))
NW_RETURNS = (((-11.376, 24.121), (-11.382, 21.402)), ((-11.382, 21.402), (-12.219, 21.404)),
              ((-12.219, 21.404), (-12.22, 20.883)), ((-12.22, 20.883), (-12.96, 20.885)))
NE_CORNER_E = ((32.384, 20.761), (32.391, 24.342))
MAIN_DOOR_X = -8.0          # OSM north main entrance
B1 = K.Wing(A, 'Base_F1', BASE_POLY, 0.0, PC_BOT, 'brick')
B2 = K.Wing(A, 'Base_Upper', BASE_POLY, PC_BOT, DECK, 'stone')
# r02 window rows: east face as measured (blank wide recesses), north/south by analogy (blank wide recesses too: w004,
# k7_006, k7_005; research answer 4)
# the measured east-face corner condition (0.50 m corner pier, partial wide bay, first narrow window 1.88 m from the
# corner) is what w001 shows at the north-face NW corner; reused at the south-face SE corner (estimate)
MOD = BAY['narrow'] + BAY['wide'] + 2 * BAY['pier']
LN = B2.edge(eidx(B2, *N_FACE))[3]
LS = B2.edge(eidx(B2, *S_FACE))[3]
N_LAYOUT = module_layout(LN, (LN - 1.88 - BAY['narrow']) % MOD, partial=(LN - 1.64, LN - 0.50))
# research answer 9a (k7_005, w004): a narrow blank coffer sits between the first (east) narrow window and the NE pier,
# like the measured 0.64 m east-face north-end coffer; width 0.70 ESTIMATE (u 0.245..0.945 for n0 = 1.185)
N_LAYOUT['wide'].insert(0, (N_LAYOUT['narrow'][0][0] - BAY['pier'] - 0.70, N_LAYOUT['narrow'][0][0] - BAY['pier']))
S_LAYOUT = module_layout(LS, (LS - 1.88 - BAY['narrow']) % MOD, partial=(LS - 1.64, LS - 0.50), lead=True)
north_cs = bay_face(B2, B1, N_FACE, 'north', layout=N_LAYOUT, blank_wide=True, skip=[(MAIN_DOOR_X, 24.08, 2.7)])
# south (courtyard) face: blank wide recesses like the measured east face and the PEIRCE-P1 stem west face (estimate)
bay_face(B2, B1, S_FACE, 'south', layout=S_LAYOUT, blank_wide=True)
bay_face(B2, B1, E_FACE, 'east', layout=E_LAYOUT, blank_wide=True)
iN = eidx(B1, *N_FACE)
# main north door (OSM node; 3 leaves, size ESTIMATE): top kept under the precast skin (PC_BOT); recessed dark-bronze
# storefront between brick jambs, no surround (research answer 4); PSYC-V1 lettering on the west leaf (answer 3)
B1.opening(iN, u_at(B1, iN, MAIN_DOOR_X, 24.08), 0.0, 3.6, 2.4, depth=0.75, door=True, mull=(3, 1),
           transom=2.13, frame_w=0.07)
door_lettering(B1, N_FACE, (MAIN_DOOR_X, 24.08), door_depth=0.75, leaf0=0.6, prefix='PSYC_MainN')
iE = eidx(B1, *NE_CORNER_E)
B1.opening(iE, 0.9, 0.0, 1.5, 2.35, depth=0.3, door=True, mull=(2, 1), transom=2.05, frame_w=0.06)
note('entrances', 2)
# recessed band on the brick NE corner, F1 part (w004 left foreground); split around the NE door
rvb = B1.part('reveal')
aE, tE, nE, LE = B1.edge(iE)
for lo, hi in ((0.0, 0.08), (1.72, 1.84)):
    K.bm_box_oriented(rvb, aE, tE, nE, lo, hi, 1.35, 1.40, 0.0, 0.006)
# grey utility box on the east F1 brick near the NE corner (EVENTS-PSYC-2022: s 19.31-19.61, z 0.62-0.91)
aX, tX, nX, LX = B1.edge(eidx(B1, *E_FACE))
K.bm_box_oriented(B1.part('equip'), aX, tX, nX, 19.31, 19.61, 0.62, 0.91, 0.0, 0.14)
note('utility_box', 1)
# projecting lower spandrel + shadow joint; the NW returns are precast above the brick (w001)
spandrel(B2, N_FACE, SPAN_PROJ, SPAN_PROJ)
spandrel(B2, S_FACE, 0.0, SPAN_PROJ)
spandrel(B2, E_FACE, SPAN_PROJ, 0.0)
for f, e0, e1 in zip(NW_RETURNS, (SPAN_PROJ, 0.0, SPAN_PROJ, 0.0), (0.0, SPAN_PROJ, 0.0, 0.0)):
    spandrel(B2, f, e0, e1)
# CAPS-NW 2024: recessed upper precast bay behind the west wing. Estimate its
# width from the visible narrow/solid repeats, not the old all-brick assumption.
wi=eidx(B2,*W_FACE)
wa,wt,wn,wl=B2.edge(wi)
start=5.15 if wa[1]>0 else wl-5.15-11.2
end=start+11.2
lay=bay_layout(end-start,.15)
for key in ('narrow','wide'):
    lay[key]=[(a+start,b+start) for a,b in lay[key]]
lay['joints']=[a+start for a in lay['joints']]
bay_face(B2,B1,W_FACE,'west_inset',layout=lay,blank_wide=True,skip=[(-12.96,8.8,35)])
for lo,hi in ((0,start),(end,wl)):
    brick_face(B2,*W_FACE,WW_TOP,DECK,u0=lo,u1=hi,bands=False)
for u in (start,end):
    lo,hi=(u-1.35,u) if u==start else (u,u+1.35)
    south=(wa[1]+wt[1]*u)<10
    pier_top=F4_TOP+.28 if south else DECK+.12
    depth=1.02 if south else .64
    K.bm_box_oriented(B2.part('brick'),wa,wt,wn,lo,hi,WW_TOP,pier_top,.025,depth)
    K.bm_box_oriented(B2.part('stone'),wa,wt,wn,lo-.04,hi+.04,pier_top,pier_top+.07,.014,depth+.04)
# NE corner east face: full-height brick with recessed bands (w004); the pier below covers u > 1.84
brick_face(B2, *NE_CORNER_E, PC_BOT - 0.02, DECK + PAR, u0=0.0, u1=1.84, bands=True)
for j in (1, 11):           # two lanterns, ten bay spacings apart, above F1 windows 1 and 11 (w004)
    if j < len(north_cs):
        lantern(B2, *N_FACE, *xy_at(B2, N_FACE, north_cs[j]), LAMP_Z, d0=SPAN_PROJ)
B1.build()
B2.build()
# r02: the main-block roof is built once together with the stem (merged parapet ring, see below)

# NE brick corner pier with recessed bands (w004), full height to the coping
pier = bmesh.new()
K.bm_prism(pier, [(31.609, 22.6), (32.411, 22.6), (32.411, 24.364), (31.609, 24.364)], 0.0, DECK + PAR + 0.12)
A.add_mesh('PSYC_NE_CornerPier', pier, [A.mat('brick')])
rv = bmesh.new()
z = 1.35
while z < DECK + 0.5:
    K.bm_prism(rv, [(31.603, 22.6), (32.417, 22.6), (32.417, 24.37), (31.603, 24.37)], z, z + 0.05)
    z += 1.354
A.add_mesh('PSYC_NE_CornerPier_Reveals', rv, [A.mat('reveal')])
K.uv_walls(bpy.data.objects['PSYC_NE_CornerPier'])

# ----------------------------------------------------------------------------- stem (3 storeys, link to Peirce)
ST_E = ((X_STEM_E, -21.906), (X_STEM_E, -3.2506))
ST_ES = ((X_STEM_E, -24.3465), (X_STEM_E, -21.906))
ST_W0 = ((-12.958, -3.25), (-12.958, -6.573))
ST_W1 = ((-12.958, -6.573), (-12.976, -16.098))
ST_WV = ((-12.976, -16.098), (-13.139, -21.889))
ST_WS = ((-13.139, -21.889), (-13.144, -24.327))
S1 = K.Wing(A, 'Stem_F1', STEM_POLY, 0.0, PC_BOT, 'brick')
S2 = K.Wing(A, 'Stem_Upper', STEM_POLY, PC_BOT, DECK, 'stone')
# r02: PEIRCE-P1 (2022) shows the stem west face with the east-face vocabulary (narrow windows + blank wide recesses
# over the F1 brick); the stem east face follows it by analogy (estimate)
bay_face(S2, S1, ST_E, 'stem_east', blank_wide=True, skip=[(X_STEM_E, -19.01, 3.3)])   # vestibule kept clear
ST_WEST = (ST_W1, ST_WV, ST_WS)
LW = [S2.edge(eidx(S2, *f))[3] for f in ST_WEST]
W_LAYOUTS = split_layout(module_layout(sum(LW), 2.26, partial=(0.50, 2.02)), [LW[0], LW[0] + LW[1]])
for f, lay in zip(ST_WEST, W_LAYOUTS):
    bay_face(S2, S1, f, 'stem_west', layout=lay, blank_wide=True, skip=[(-13.0, -18.99, 3.0)])  # vestibule clear
    spandrel(S2, f)
spandrel(S2, ST_E)
spandrel(S2, ST_ES)
brick_face(S2, *ST_W0, WW_TOP, DECK, bands=False)        # main-block west wall above the west wing: brick (s7_001)
S1.build()
S2.build()
# r02: deck from K.flat_roof; parapet ring without the edges against the NE strip and its neck (roof_parapet)
K.flat_roof(A, 'Main', MAIN_ROOF, DECK, parapet=0, coping=0.08, wall_mat='stone', coping_mat='stone', thick=0.3)
note('main_parapet_segments', roof_parapet('Main', MAIN_ROOF, DECK, PAR, 0.3, 0.08, SKIP_MAIN, 'stone', 'stone'))

# ----------------------------------------------------------------------------- NE strip (brick stair / mechanical mass, 16 m)
NE_N = ((32.384, 20.761), (38.858, 20.749))
NE_E = ((38.858, 20.749), (38.85, 16.53))
NE_S = ((38.85, 16.53), (35.395, 16.537))
N1 = K.Wing(A, 'NE_Strip', NE_POLY, 0.0, NE_TOP, 'brick')
# r02: no F1 slots on the NE strip (r01 had 5, an estimate): EVENTS-PSYC-2022 shows the south face plain brick; the
# research lead's D9 (EARCH-2621/2622) reads the east and south faces windowless and only the 2 stair windows on the
# north face (the k7_005 cartoon shows the same 2 windows and no slots); the F1 zone is tree-hidden in EARCH-2621
ne_slots = {}
# r02: 3-course dark brick band at the precast-overhang line (research lead, RESEARCH ANSWER 1, EVENTS-PSYC-2022);
# left open at any slot window (none in r02)
for f in (NE_N, NE_E, NE_S):
    i = eidx(N1, *f)
    a, t, n, L = N1.edge(i)
    cuts = sorted((u_at(N1, i, p.x, p.y) - 0.36, u_at(N1, i, p.x, p.y) + 0.36) for p in ne_slots.get(f, []))
    lo = 0.0
    for c0, c1 in cuts + [(L, L)]:
        if c0 > lo + 0.01:
            K.bm_box_oriented(N1.part('darkbrick'), a, t, n, lo, c0, PC_BOT, PC_BOT + 0.203, -0.01, 0.008)
        lo = max(lo, c1)
note('ne_dark_band_faces', 3)
iNN = eidx(N1, *NE_N)
for zb in (F2 + 1.7, F3 + 1.7):          # two small stair windows (k7_005 cartoon; estimate)
    N1.opening(iNN, N1.edge_len(iNN) / 2, zb, 0.9, 1.5, depth=0.2, sill=True, sill_mat='stone', frame_w=0.05)
note('ne_small_windows', 2)
# research answer 10a (EARCH-2618/2621): door in the neck's south wall onto the 12.6 main deck, 0.9 x 2.1 at x 29.8
iNK = eidx(N1, (28.1, 16.53), (35.395, 16.537))
N1.opening(iNK, u_at(N1, iNK, 29.8, 16.53), DECK + 0.05, 0.9, 2.1, depth=0.1, door=True, mull=(1, 1), frame_w=0.04,
           sill=False, glass_mat='frame')
note('ne_neck_door', 1)
N1.build()
# research answer 10a / EARCH-2622: the NE strip proper has its own parapet ring, including its west end next to the
# neck; the neck gets its own ring; metal caps (research coverage matrix). Research answer 11: the strip's upper west
# face is at x ~31.5 (was 32.38); its west-end parapet is taken on the same line beside the neck (ESTIMATE)
NE_PROPER = [(31.5, 16.533), (38.85, 16.53), (38.858, 20.749), (31.5, 20.755)]
NE_NECK = [(28.1, 16.53), (31.5, 16.533), (31.5, 19.12), (28.1, 19.12)]
K.flat_roof(A, 'NE', NE_PROPER, NE_TOP, parapet=0.35, coping=0.08, wall_mat='brick', coping_mat='capmetal', thick=0.3)
K.flat_roof(A, 'NENeck', NE_NECK, NE_TOP, parapet=0.33, coping=0.08, wall_mat='brick', coping_mat='capmetal',
            thick=0.3)

# ----------------------------------------------------------------------------- 4th floor + penthouse (windowless)
# r02: east part (x -3..28.6, over the main block) light precast (EARCH-2617/2618/2621; the light strip over the main
# coping in EVENTS-PSYC-2022); west part over the stem (x -13.02..-3; PEIRCE-P1 west wall, w001 north wall) brick
# panels over the precast wall, parapet included; ~0.15 m silver metal coping; top 17.5 inside the LiDAR 17.4-17.9
W4 = K.Wing(A, 'F4', F4_POLY, DECK, F4_TOP, 'stone')
F4_BRICK = (((-13.02, -7.6), (-3.0, -7.6)), ((-3.0, -7.6), (-3.0, 0.4)), ((-3.0, 19.3), (-3.0, 20.94)),
            ((-3.0, 20.94), (-13.02, 20.94)), ((-13.02, 20.94), (-13.02, -7.6)))
iF4WS = eidx(W4, (-13.02, -7.6), (-3.0, -7.6))
UO, WO, HO = u_at(W4, iF4WS, -10.6, -7.6), 1.0, 2.2     # orange roof door, west-part south wall (EARCH-2618; estimate)
for f in F4_BRICK:
    i = eidx(W4, *f)
    L4 = W4.edge_len(i)
    if i == iF4WS:          # brick panels leave the door opening free (panels are not cut by openings)
        for u0, u1, z0, z1 in ((0.0, UO - WO / 2, DECK, F4_TOP + 0.35), (UO + WO / 2, L4, DECK, F4_TOP + 0.35),
                               (UO - WO / 2, UO + WO / 2, DECK + 0.15 + HO, F4_TOP + 0.35),
                               (UO - WO / 2, UO + WO / 2, DECK, DECK + 0.15)):
            W4.panel(i, u0, u1, z0, z1, proj=0.03, mat='brick')
    else:
        W4.panel(i, 0.0, L4, DECK, F4_TOP + 0.35, proj=0.03, mat='brick')
note('f4_brick_faces', len(F4_BRICK))
W4.opening(iF4WS, UO, DECK + 0.15, WO, HO, depth=0.08, door=True, mull=(1, 1), frame_w=0.04, glass_mat='orangedoor')
iF4S = eidx(W4, (-3.0, 0.4), (28.6, 0.4))
W4.opening(iF4S, u_at(W4, iF4S, 6.5, 0.4), DECK + 0.15, 1.4, 2.6, depth=0.12, door=True, mull=(2, 1), frame_w=0.05,
           glass_mat='frame')      # dark door in the light south wall (EARCH-2618 fit x 6.4, answer 8 x 6.5; size ESTIMATE)
note('f4_doors', 2)
W4.build()
K.flat_roof(A, 'F4', F4_POLY, F4_TOP, parapet=0.35, coping=0.15, wall_mat='stone', coping_mat='capmetal', thick=0.3)
WP = K.Wing(A, 'Penthouse', PH_POLY, F4_TOP, PH_TOP, 'brick')
WP.build()
K.flat_roof(A, 'Penthouse', PH_POLY, PH_TOP, parapet=0.25, coping=0.06, wall_mat='brick', coping_mat='capmetal',
            thick=0.25)      # r02: metal cap (research coverage matrix)

# ----------------------------------------------------------------------------- west wing + SW bump (1 storey)
WW_W = ((-35.309, 20.927), (-35.346, 0.962))
WW_N = ((-12.96, 20.885), (-35.309, 20.927))
WW_S = ((-14.024, -6.394), (-31.047, -6.361))
WW_S2 = ((-31.802, -3.208), (-35.346, -3.203))
WW = K.Wing(A, 'WestWing', WW_POLY, 0.0, WW_TOP, 'brick')
slots(WW, *WW_W, 'slots_westwing')
slots(WW, *WW_N, 'slots_westwing')
slots(WW, *WW_S, 'slots_westwing')
slots(WW, *WW_S2, 'slots_westwing', margin=1.0)
ww_edges = [i for i in range(len(WW.P)) if WW.edge_len(i) > 0.1 and
            i != eidx(WW, (-12.958, -6.573), (-12.96, 20.885)) and i != eidx(WW, (-35.346, 0.962), (-35.346, -3.203))]
WW.band(WW_TOP - 0.7, 0.7, proj=0.06, mat='stone', edges=ww_edges)       # light precast fascia (s7_001, w031)
WW.build()
K.flat_roof(A, 'WestWing', WW_ROOF, WW_TOP, parapet=0.47, coping=0.08, wall_mat='stone', coping_mat='stone', thick=0.3)
SB = K.Wing(A, 'SWBump', SW_POLY, 0.0, SW_TOP, 'brick')
SB_EDGES = (((-38.858, -3.195), (-38.85, 0.969)), ((-35.346, -3.203), (-38.858, -3.195)),
            ((-38.85, 0.969), (-35.346, 0.962)))
for f in SB_EDGES:
    slots(SB, *f, 'slots_swbump', margin=1.0)
SB.band(SW_TOP - 0.7, 0.7, proj=0.06, mat='stone', edges=[eidx(SB, *f) for f in SB_EDGES])
SB.build()
K.flat_roof(A, 'SWBump', SW_POLY, SW_TOP, parapet=0.47, coping=0.08, wall_mat='stone', coping_mat='stone', thick=0.3)

# ----------------------------------------------------------------------------- entrance vestibules (OSM entrances)
for nm, poly, face, door_xy, other in (
        ('VestW', VW_POLY, ((-15.818, -16.092), (-15.829, -21.883)), (-15.82, -18.2),
         (((-15.829, -21.883), (-13.139, -21.889)), ((-12.976, -16.098), (-15.818, -16.092)))),
        ('VestE', VE_POLY, ((-0.2, -16.12), (-0.21, -21.912)), (-0.2, -18.0),
         (((X_STEM_E, -16.115), (-0.2, -16.12)), ((-0.21, -21.912), (X_STEM_E, -21.906))))):
    V = K.Wing(A, nm, poly, 0.0, VEST_TOP, 'brick')
    i = eidx(V, *face)
    V.opening(i, u_at(V, i, *door_xy), 0.0, 3.0, 2.75, depth=0.15, door=True, mull=(3, 1), transom=2.2, frame_w=0.06)
    note('entrances', 1)
    V.band(VEST_TOP - 0.35, 0.35, proj=0.05, mat='stone', edges=[i] + [eidx(V, *f) for f in other])
    V.build()
    K.flat_roof(A, nm, poly, VEST_TOP, parapet=0.15, coping=0.05, wall_mat='stone', coping_mat='capmetal', thick=0.25)
    # r02: metal coping (research D8, IND-ORT-2023; r01 stone)

if len(LAMP_BRONZE.verts):
    A.add_mesh('PSYC_WallLanterns_Bronze', LAMP_BRONZE, [A.mat('bronze')])
    A.add_mesh('PSYC_WallLanterns_Glass', LAMP_GLASS, [A.mat('lamp')])

# ----------------------------------------------------------------------------- rooftop equipment (LiDAR, approximate)
# r02: brick shaft against the F4 south wall replaces the r01 exhaust box; research answer 9d (LiDAR, PEIRCE-P1,
# IND-ORT-2023; scaffolded in the 2007 obliques): x ~-9.0..-7.5, y ~-8.6..-7.55, top 16.27 under a dark overhanging
# hood/louver (hood size ESTIMATE)
K.box(A, 'Roof_StemShaft', [(-9.0, -8.6), (-7.5, -8.6), (-7.5, -7.55), (-9.0, -7.55)], DECK, 16.0, 'brick')
K.box(A, 'Roof_StemShaftHood', [(-9.12, -8.75), (-7.38, -8.75), (-7.38, -7.6), (-9.12, -7.6)], 16.0, 16.27, 'frame')
K.box(A, 'Roof_F4SmallUnit', [(7.05, 7.05), (7.95, 7.05), (7.95, 8.95), (7.05, 8.95)], F4_TOP, 19.4, 'equip')
K.box(A, 'Roof_StemAHU', [(-11.6, -11.6), (-6.2, -11.6), (-6.2, -9.4), (-11.6, -9.4)], DECK, 14.0, 'equip')
K.box(A, 'Roof_F4Unit', [(-7.5, 14.5), (-3.0, 14.5), (-3.0, 17.5), (-7.5, 17.5)], F4_TOP, 18.4, 'equip')
K.box(A, 'Roof_NorthDuct', [(6.0, 21.6), (9.0, 21.6), (9.0, 22.4), (6.0, 22.4)], DECK, 13.3, 'equip')
for k, (x, y) in enumerate(((13.5, 22.4), (15.2, 22.4))):
    K.box(A, f'Roof_ExhaustFan_{k}', [(x - 0.5, y - 0.5), (x + 0.5, y - 0.5), (x + 0.5, y + 0.5), (x - 0.5, y + 0.5)],
          DECK, 13.6, 'equip')
# research answer 10a: NE-strip roof hood, centre (35.2, 19.0), 1.2 x 1.2, sloped top to 16.53 (height split ESTIMATE)
hood = bmesh.new()
K.bm_prism(hood, [(34.6, 18.4), (35.8, 18.4), (35.8, 19.6), (34.6, 19.6)], NE_TOP, NE_TOP + 0.30)
wedge(hood, Vector((34.6, 18.4)), Vector((1.0, 0.0)), Vector((0.0, -1.0)), 0.0, 1.2, NE_TOP + 0.30, 0.23, -1.2)
A.add_mesh('PSYC_Roof_NE_Hood', hood, [A.mat('capmetal')])
note('ne_roof_hood', 1)
# research answer 10a (EARCH-2622, EVENTS-PSYC-2022): galvanized step-over ladder crossing the parapets at the strip's
# west end (x ~31.5 after research answer 11; was 32.38), y ~17.2..17.8, hand-rail top ~17.2 (member sizes ESTIMATE)
LAD_DX = 31.5 - 32.384
lad = bmesh.new()
for y in (17.22, 17.78):
    for x in (31.85 + LAD_DX, 32.95 + LAD_DX):
        K.bm_prism(lad, [(x - 0.025, y - 0.025), (x + 0.025, y - 0.025), (x + 0.025, y + 0.025), (x - 0.025, y + 0.025)],
                   NE_TOP, 17.2)
    K.bm_prism(lad, [(31.825 + LAD_DX, y - 0.025), (32.975 + LAD_DX, y - 0.025), (32.975 + LAD_DX, y + 0.025),
                     (31.825 + LAD_DX, y + 0.025)], 17.15, 17.2)
for x0, x1, zt in ((31.82, 32.08, 16.22), (32.08, 32.69, NE_TOP + 0.47), (32.69, 32.98, 16.22)):
    K.bm_prism(lad, [(x0 + LAD_DX, 17.22), (x1 + LAD_DX, 17.22), (x1 + LAD_DX, 17.78), (x0 + LAD_DX, 17.78)],
               zt - 0.04, zt)
A.add_mesh('PSYC_Roof_NE_StepOver', lad, [A.mat('capmetal')])
note('ne_stepover_ladder', 1)
# research answer 11 (EARCH-2622 projection, lead commit b1b475e2): two white gooseneck vents standing on the neck deck
# at (29.0, 18.0) top ~16.9 and (29.6, 17.8) top ~17.0 (positions +-0.25 m); 0.13 m pipe and bend direction ESTIMATE
A.mats['ventwhite'] = K.mat_plain('PSYC_SP_VentPipeWhite', (0.80, 0.80, 0.78), 0.5, 0.1)
OCT = [(0.065, -0.027), (0.065, 0.027), (0.027, 0.065), (-0.027, 0.065), (-0.065, 0.027), (-0.065, -0.027),
       (-0.027, -0.065), (0.027, -0.065)]
gn = bmesh.new()
for x, y, zt in ((29.0, 18.0, 16.9), (29.6, 17.8, 17.0)):
    K.bm_prism(gn, [(x + dx, y + dy) for dx, dy in OCT], NE_TOP, zt - 0.13)
    K.bm_prism(gn, [(x - 0.32, y - 0.065), (x + 0.065, y - 0.065), (x + 0.065, y + 0.065), (x - 0.32, y + 0.065)],
               zt - 0.13, zt)
    K.bm_prism(gn, [(x - 0.255 + dx, y + dy) for dx, dy in OCT], zt - 0.36, zt - 0.13)
A.add_mesh('PSYC_Roof_Neck_Goosenecks', gn, [A.mat('ventwhite')])
note('neck_goosenecks', 2)
# research answer 10c: west-wing roof curbs (IND-ORT-2023 / LiDAR positions; sizes and 0.25 m height ESTIMATES);
# the drains and the 0.08 m crickets are not modelled
curbs = bmesh.new()
for x, y, s in ((-24.8, 13.0, .75), (-24.8, 6.2, .75), (-24.8, -1.0, .75), (-15.4, 13.0, .75), (-15.4, 6.2, .75),
                (-15.4, -1.0, .75), (-31.2, -1.0, .75), (-34.4, 13.0, .45), (-34.4, 6.2, .45)):
    h = s / 2
    K.bm_prism(curbs, [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)], WW_TOP, WW_TOP + 0.25)
A.add_mesh('PSYC_Roof_WestWing_Curbs', curbs, [A.mat('capmetal')])
note('westwing_roof_curbs', 9)

# ----------------------------------------------------------------------------- interior fix (exterior-defect pass)
VOLS = [('Base', BASE_ROOF, 0.0, DECK), ('Stem', STEM_POLY, 0.0, DECK), ('NE', NE_POLY, 0.0, NE_TOP),
        ('WestWing', WW_ROOF, 0.0, WW_TOP), ('SWBump', SW_POLY, 0.0, SW_TOP), ('VestW', VW_POLY, 0.0, VEST_TOP),
        ('VestE', VE_POLY, 0.0, VEST_TOP), ('F4', F4_POLY, DECK, F4_TOP), ('Penthouse', PH_POLY, F4_TOP, PH_TOP)]
VOL_IN = [(nm, K.offset_poly(K.ccw(P), -0.25), z0, z1) for nm, P, z0, z1 in VOLS]
VOL_FLOOR = [(nm, K.offset_poly(K.ccw(P), -0.3), z0, z1) for nm, P, z0, z1 in VOLS]


def pip(x, y, P):
    inside = False
    j = len(P) - 1
    for i in range(len(P)):
        xi, yi = P[i]
        xj, yj = P[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def inside_any(co):
    for nm, P, z0, z1 in VOL_IN:
        if co.z>=4.1 and nm in ('WestWing','SWBump'):
            continue
        if z0 - 0.02 <= co.z <= z1 - 0.1 and pip(co.x, co.y, P):
            return True
    return False


fix = {'floors': {}, 'meshes': {}, 'fonts_hidden': [], 'hidden_objects': []}
# OEP floor counts and measured pitch. Retain furniture heights and re-level
# each group together. Retire the fifth above-grade level and schematic text.
levels=(.15,4.16,8.33,12.60)
for o in list(kept):
    if (o.type=="FONT" or o.name.endswith("_S4") or
        (o.name.endswith(("_S1","_S2")) and o.name.startswith("PSYC_Corridor_Wall_Return"))):
        kept.remove(o)
        bpy.data.objects.remove(o,do_unlink=True)
        continue
    if o.type=="MESH" and o.name[-3:-1]=="_S":
        k=int(o.name[-1])
        o.location.z += levels[k]-(.28+2.96*k)
bpy.context.view_layer.update()
for o in kept:
    if o.type == 'MESH' and o.name.startswith('PSYC_Interior_Floor_S') and len(o.data.vertices):
        mw = o.matrix_world
        zf = sum((mw @ v.co).z for v in o.data.vertices) / len(o.data.vertices)
        inv = mw.inverted()
        bm = bmesh.new()
        used = []
        for nm, P, z0, z1 in VOL_FLOOR:
            if nm in (('Base','Stem','NE','WestWing','SWBump','VestW','VestE'),
                      ('Base','Stem','NE'),('Base','Stem','NE'),('F4','NE'))[int(o.name[-1])] :
                K.bm_prism(bm,K.ccw(P),max(0,zf-.30),zf)
                used.append(nm)
        bm.transform(inv)
        bm.to_mesh(o.data)
        bm.free()
        fix['floors'][o.name] = {'z': round(zf, 3), 'rebuilt_in': used}
for o in kept:
    if o.type != 'MESH' or o.name.startswith('PSYC_Interior_Floor_S'):
        continue
    mw = o.matrix_world
    bm = bmesh.new()
    bm.from_mesh(o.data)
    seen = set()
    comps = []
    for v in bm.verts:
        if v.index in seen:
            continue
        seen.add(v.index)
        stack, comp = [v], []
        while stack:
            x = stack.pop()
            comp.append(x)
            for e in x.link_edges:
                w = e.other_vert(x)
                if w.index not in seen:
                    seen.add(w.index)
                    stack.append(w)
        comps.append(comp)
    bad = [c for c in comps if not all(inside_any(mw @ v.co) for v in c)]
    if o.name.endswith(("_S1","_S2")):
        def crosses_walk(c):
            xy=[mw@v.co for v in c]
            return any((-9.05<p.x<-6.3 or 27.5<p.x<30.2 or 1.60<p.y<4.25 or 16.53<p.y<19.18) for p in xy)
        bad=[c for c in comps if c in bad or crosses_walk(c)]
    rec = {'parts': len(comps), 'parts_removed_outside_massing': len(bad)}
    if comps and len(bad) == len(comps):
        o.hide_render = True
        o.hide_viewport = True
        o['psyc_hidden_reason'] = f'{REV}: every part lies outside the second-pass massing (would show outside)'
        rec['hidden'] = True
        fix['hidden_objects'].append(o.name)
    elif bad:
        bmesh.ops.delete(bm, geom=[v for c in bad for v in c], context='VERTS')
        bm.to_mesh(o.data)
    bm.free()
    fix['meshes'][o.name] = rec
for o in kept:
    if o.type == 'FONT':
        corners = [o.matrix_world @ Vector(c) for c in o.bound_box]
        if not all(inside_any(c) for c in corners):
            o.hide_render = True
            o.hide_viewport = True
            o['psyc_hidden_reason'] = f'{REV}: label lies outside the second-pass massing'
            fix['fonts_hidden'].append(o.name)
# OEP north cross-corridor and central core. Repeated bay spacing and room
# boundaries between documented circulation anchors are working estimates.
paint=K.mat_plain('PSYC_Eggshell',(.72,.64,.52),.65)
base=K.mat_plain('PSYC_Umber',(.043,.029,.022),.42)
oak=K.mat_plain('PSYC_DoorOak',(.28,.145,.067),.51)
tile=mat_precast('PSYC_Warm_VCT',(.66,.61,.49),.033,.31)
grid=K.mat_plain('PSYC_Grid',(.45,.44,.4),.69)
white=K.mat_plain('PSYC_Acoustic',(.78,.75,.67),.85)
panel=K.mat_plain('PSYC_Lens',(.98,.98,.94))
shader=panel.node_tree.nodes.get('Principled BSDF')
shader.inputs['Emission Color'].default_value=(1,.92,.78,1)
shader.inputs['Emission Strength'].default_value=3.5
steel=K.mat_plain('PSYC_Satin',(.48,.49,.50),.32,.67)
red=K.mat_plain('PSYC_Red',(.58,.024,.012))
navy=K.mat_plain('PSYC_Plaque',(.02,.043,.098))
mats=[paint,base,oak,tile,grid,white,panel,steel,red,navy]
def box(x0,x1,y0,y1,z0,z1,mi):
    K.bm_prism(bm,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],f+z0,f+z1,mat_index=mi)
def light(x,y,watts=48):
    d=bpy.data.lights.new('PSYC_Troffer','AREA')
    d.shape='RECTANGLE'
    d.size,d.size_y=1.12,.58
    d.energy=watts
    d.color=(1,.94,.84)
    ob=bpy.data.objects.new(d.name,d)
    A.col.objects.link(ob)
    ob.parent=root
    ob.location=(x,y,f+2.595)
def cross_wall(x0,x1,y,doors):
    x=x0
    for a in doors:
        box(x,a,y-.06,y+.06,0,2.69,0)
        box(x,a,y-.069,y+.069,0,.1,1)
        box(a,a+.97,y-.06,y+.06,2.12,2.69,0)
        box(a,a+.97,y-.048,y+.048,0,2.12,2)
        for v in (a,a+.94):
            box(v,v+.032,y-.074,y+.074,0,2.12,1)
        box(a,a+.97,y-.074,y+.074,2.09,2.14,1)
        box(a+.67,a+.84,y-.1,y+.1,.98,1.01,7)
        box(a+1.05,a+1.25,y-.08,y+.08,1.4,1.55,9)
        x=a+.97
    box(x,x1,y-.06,y+.06,0,2.69,0)
    box(x,x1,y-.068,y+.068,0,.10,1)
for k in (1,2):
    f=levels[k]
    bm=bmesh.new()
    # Measured corridor limits, estimated double-loaded offices and teaching core.
    cross_wall(-11,28,18.97,[-9.7,-4.5,.4,5.3,10.2,15.1,20,24.9])
    cross_wall(-6.54,27.74,16.73,[-5.6,3.2,9.5,16,22.8])
    cross_wall(-6.54,27.74,4.07,[-4.3,2.2,8.7,15.2,21.7])
    cross_wall(-6.54,30,1.83,[-5.3,.9,7.3,13.7,20.1,26.5])
    for x in (-6.53,27.73):
        box(x-.06,x+.06,4.13,16.67,0,2.69,0)
        box(x-.07,x+.07,4.13,16.67,0,.1,1)
    for x in (-6.7,-1.8,3.1,8.,12.9,17.8,22.7,27.6):
        box(x-.06,x+.06,19.03,23.50,0,2.7,0)
    for x in (-.4,6.1,12.6,19.1):
        box(x-.06,x+.06,4.13,16.67,0,2.7,0)
    # Connect the slab joints at the stem. Both floors have paired connector doors.
    box(-9,-6.4,-3.61,-2.89,-.285,-.002,3)
    for x in (-8.87,-6.53):
        for i in range(5):
            a=-23.94+5.07*i
            box(x-.06,x+.06,a,a+4,0,2.66,0)
            box(x-.06,x+.06,a+4,a+5.07,2.14,2.66,0)
            box(x-.04,x+.04,a+4,a+5.07,0,2.14,2)
        box(x-.06,x+.06,1.41,1.77,0,2.66,0)
    for x in (-8.8,-7.7):
        box(x,x+1.095,-23.94,-23.88,0,2.17,2)
        box(x+.25,x+.85,-23.88,-23.84,1.12,1.84,9)
        box(x+.08,x+1.01,-23.84,-23.80,.96,1,7)
    for x,y,w,h in [(-10.98,16.8,38.98,2.10),(-8.8,-23.92,2.2,40.72),(-6.6,1.9,36.56,2.10),(27.8,4,2.16,12.8)]:
        box(x,x+w,y,y+h,.002,.009,3)
        box(x,x+w,y,y+h,2.644,2.674,4)
        nx,ny=max(1,round(w/1.22)),max(1,round(h/.61))
        for i in range(nx):
            for j in range(ny):
                bx,by=x+i*w/nx,y+j*h/ny
                lit=(i%3==1 and j==ny//2) if w>h else (i==0 and j%6==2)
                box(bx+.009,bx+w/nx-.009,by+.009,by+h/ny-.009,2.628,2.644,6 if lit else 5)
                if lit:
                    light(bx+w/nx/2,by+h/ny/2)
    # Frame and bulletin field facing north.
    box(5,7.6,16.792,16.84,.88,2.08,1)
    box(5.04,7.56,16.84,16.854,.92,2.04,2)
    for x in (5.2,5.6,6.2,6.54,7.01):
        box(x,x+.27,16.854,16.858,1.43,1.79,5)
    if k==1:
        # White recessed cabinet, glazed aperture, red beacon and corner protector.
        box(-6.615,-6.55,16.68,16.81,0,2.632,1)
        box(-6.715,-6.589,15.53,16.04,.87,1.4,5)
        box(-6.725,-6.715,15.60,15.97,.94,1.30,9)
        box(-6.728,-6.725,15.69,15.88,.96,1.12,7)
        box(-6.679,-6.616,15.74,15.83,1.4,1.48,8)
        box(-6.86,-6.60,16.49,16.51,2.23,2.51,5)
        box(-6.79,-6.67,16.48,16.52,2.30,2.40,8)
    A.add_mesh('PSYC_CoreCorridors_S%d'%k,bm,mats)
# Bronze second screen and warm lobby, estimated from CAPS-FRONT.
f=.15
bm=bmesh.new()
for x in (-9.82,-8.2,-7.25,-6.3):
    box(x-.033,x+.033,21.15,21.25,0,2.57,1)
box(-9.86,-6.26,21.15,21.25,2.53,2.64,1)
box(-9.86,-6.26,21.15,21.25,2.10,2.17,1)
for x in (-7.39,-7.11):
    box(x-.016,x+.016,21.08,21.33,.86,1.37,7)
box(-10,-6.15,20.3,22,.004,.023,1)
light(-8,19,85)
A.add_mesh('PSYC_InnerEntry_S0',bm,mats)

report['interior_fix'] = fix
report['facade_counts'] = COUNTS

# ----------------------------------------------------------------------------- save
A.path = OUT
A.save()
objs = list(A.col.all_objects)
tc = {}
for o in objs:
    tc[o.type] = tc.get(o.type, 0) + 1
report['objects_total'] = len(objs)
report['objects_by_type'] = tc
report['out'] = OUT
if REPORT:
    Path(REPORT).parent.mkdir(parents=True, exist_ok=True)
    Path(REPORT).write_text(json.dumps(report, indent=1), encoding='utf-8')
print('PSYC_BUILD_OK', REV, json.dumps({'objects': len(objs), 'types': tc, 'counts': COUNTS,
                                        'hidden': len(fix['hidden_objects']), 'fonts_hidden': len(fix['fonts_hidden'])}))
