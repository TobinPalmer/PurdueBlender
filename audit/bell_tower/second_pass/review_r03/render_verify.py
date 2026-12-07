import bpy
import os, sys, json, math
from mathutils import Vector

ASSET = "modular/buildings/bell_tower.blend"
OUT_DIR = os.path.abspath("audit/bell_tower/second_pass/review_r03/renders")
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_bell_tower")
objs = list(col.all_objects)

# Local aligned axes from GIS rotation 39.360982 deg east-CCW
ang = math.radians(39.36098161999598)
u_dir = Vector((math.cos(ang), math.sin(ang), 0.0))   # face normal +u
v_dir = Vector((-math.sin(ang), math.cos(ang), 0.0))  # face normal +v

def pt(u, v, z):
    return u_dir * u + v_dir * v + Vector((0.0, 0.0, z))

# Setup Cycles CPU neutral daylight
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 12
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 4
sc.cycles.transparent_max_bounces = 4
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.view_settings.exposure = -0.35

w = bpy.data.worlds.new('VR_BT_World')
w.use_nodes = True
nt = w.node_tree
nt.nodes.clear()
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = (0.62, 0.74, 0.90, 1.0)
bg.inputs[1].default_value = 0.65
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(bg.outputs[0], out.inputs[0])
sc.world = w

sun_d = bpy.data.lights.new('VR_BT_Sun', 'SUN')
sun_d.energy = 2.8
sun_d.angle = math.radians(1.5)
sun = bpy.data.objects.new('VR_BT_Sun', sun_d)
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(52), 0.0, math.radians(-125))

bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.02))
gnd = bpy.context.active_object
gnd.name = 'VR_BT_Ground'
gm = bpy.data.materials.new('VR_BT_GroundMat')
gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.33, 0.30, 1.0)
gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
gnd.data.materials.append(gm)

cam_d = bpy.data.cameras.new('VR_BT_Cam')
cam_d.clip_start = 0.05
cam_d.clip_end = 1000.0
cam = bpy.data.objects.new('VR_BT_Cam', cam_d)
sc.collection.objects.link(cam)
sc.camera = cam

def render_view(name, loc, target, lens=35, ortho=None, exposure=-0.35, sun_rot=None, res=(720, 900), clip_start=0.05):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.exposure = exposure
    cam_d.clip_start = clip_start
    if sun_rot:
        sun.rotation_euler = sun_rot
    else:
        sun.rotation_euler = (math.radians(52), 0.0, math.radians(-125))
    if ortho:
        cam_d.type = 'ORTHO'
        cam_d.ortho_scale = ortho
    else:
        cam_d.type = 'PERSP'
        cam_d.lens = lens
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT_DIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", name)

sun_ob = (math.radians(52), 0.0, math.radians(-110))
sun_fr = (math.radians(48), 0.0, math.radians(-145))

# === EXTERIOR INDEPENDENT VIEWS ===
# 1. Full oblique silhouette
render_view("ext_01_full_oblique", pt(36, 32, 8.0), pt(0, 0, 24.5), lens=38, res=(600, 960), sun_rot=sun_ob)
# 2. Ground base arch frontal (matched to purdue_base_arch.webp)
render_view("ext_02_base_arch_frontal", pt(11.5, 0.0, 1.8), pt(0, 0, 3.2), lens=34, res=(840, 560), sun_rot=sun_fr)
# 3. Dramatic upward base vault & all 4 brick shaft tiers (matched to official_base_crop + official_shaft_crop)
render_view("ext_03_base_upward_vault", pt(5.6, 0.0, 1.3), pt(0, 0, 10.5), lens=22, res=(640, 900), sun_rot=sun_fr)
# 4. Upper shaft, clock box, belfry, roof & finial oblique (matched to ref2016_belfry_crop + commons_belfry_crop)
render_view("ext_04_belfry_clock_oblique", pt(16.5, 15.5, 30.0), pt(0, 0, 39.2), lens=50, res=(600, 960), sun_rot=sun_ob)
# 5. Clock dial, bezel, numerals, hands, hood & louver close-up (matched to reference_clock.jpg)
render_view("ext_05_clock_closeup", pt(8.5, 2.5, 33.0), pt(2.4, 0.0, 33.4), lens=58, res=(800, 640), sun_rot=sun_ob)
# 6. Four bells & belfry framing close-up (matched to alumnus_four_bells.jpg)
render_view("ext_06_four_bells_close", pt(7.8, 0.4, 37.8), pt(0, 0, 39.2), lens=65, res=(720, 720), sun_rot=sun_ob)
# 7. Top-down ortho verifying orientation & 4-way symmetry
render_view("ext_07_roof_top_ortho", pt(0, 0, 80.0), pt(0, 0, 0.0), ortho=12.0, res=(640, 640), sun_rot=sun_ob)

# === INTERIOR INDEPENDENT VIEWS ===
# 8. Ground Vaulted Pavilion + Time Capsule Plaque + Wall Plaques
render_view("int_01_pavilion_plaque", pt(3.2, -0.4, 1.65), pt(-0.8, 0.3, 1.1), lens=24, exposure=0.4, res=(800, 560), sun_rot=sun_fr)
# 9. Floor Time Capsule Plaque top-down closeup
render_view("int_02_plaque_closeup", pt(0.0, -0.3, 2.2), pt(0.0, 0.0, 0.03), lens=45, exposure=0.5, res=(640, 640), sun_rot=sun_fr)
# 10. Level 1 Lower Service & Carillon Amplifier Deck (Z ~ 7.5m)
render_view("int_03_lower_service_deck", pt(1.5, -1.5, 9.1), pt(-1.2, 1.2, 8.6), lens=18, exposure=1.4, res=(800, 560))
# 11. Hollow Brick Shaft & Steel Switchback Stairs (looking up from Z ~ 13.5m landing)
render_view("int_04_shaft_stairs", pt(1.6, 1.5, 14.8), pt(-0.8, -0.8, 19.5), lens=18, exposure=1.4, res=(720, 840))
# 12. Clock-Mechanism Chamber (Z ~ 31.4-35.9m): backlit dials, gearboxes, console, workbench, ladder
render_view("int_05_clock_chamber", pt(-1.7, -1.6, 33.1), pt(1.2, 1.1, 33.4), lens=18, exposure=1.2, res=(840, 560))
# 13. Clock-Mechanism Chamber reverse angle (checking opposite walls/ship's ladder/hatch)
render_view("int_06_clock_chamber_rev", pt(1.6, 1.5, 33.1), pt(-1.2, -1.2, 33.8), lens=18, exposure=1.2, res=(840, 560))
# 14. Open Carillon Belfry & Spire Roof Rafters interior (from belfry deck looking up)
render_view("int_07_belfry_interior", pt(1.65, 1.65, 36.8), pt(-0.6, -0.6, 40.6), lens=20, exposure=0.4, res=(720, 840), sun_rot=sun_ob)

# === ARCHITECTURAL CUTAWAYS (clean clip_start slicing, zero geometry edits) ===
# 15. Full-height vertical architectural section (slicing at u=0)
render_view("int_08_full_section", pt(35.0, 0.0, 24.4), pt(0.0, 0.0, 24.4), ortho=51.0, exposure=0.6, res=(540, 1080), clip_start=35.0, sun_rot=(math.radians(30), 0.0, math.radians(-110)))
# 16. Upper section close-up (Clock Chamber + Belfry + Spire, Z=28..49m)
render_view("int_09_upper_section", pt(25.0, 0.0, 38.5), pt(0.0, 0.0, 38.5), ortho=21.5, exposure=0.6, res=(640, 960), clip_start=25.0, sun_rot=(math.radians(30), 0.0, math.radians(-110)))

# 17-19. Cutaway Floor Plans (Level 0, Level 1, Level 5 Clock Chamber)
for pname, cz in [("plan_01_pavilion", 3.2), ("plan_02_service_deck", 10.2), ("plan_03_clock_chamber", 34.8)]:
    hidden = []
    for o in objs:
        if o.type == 'MESH':
            zs = [(o.matrix_world @ Vector(c)).z for c in o.bound_box]
            if min(zs) >= cz - 0.05:
                o.hide_render = True
                hidden.append(o)
    render_view(pname, pt(0, 0, 70.0), pt(0, 0, 0.0), ortho=7.5, exposure=0.9, res=(600, 600), clip_start=70.0 - cz, sun_rot=(math.radians(15), 0.0, math.radians(-120)))
    for o in hidden:
        o.hide_render = False

print("BELL TOWER INDEPENDENT VERIFICATION RENDERS COMPLETE!")
