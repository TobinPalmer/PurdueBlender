import bpy, os, math
from mathutils import Vector

ASSET = "modular/buildings/stanley_coulter_hall.blend"
OUT_DIR = os.path.abspath("audit/stanley_coulter_hall/second_pass/review_r05/renders")
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
sc = bpy.context.scene

ang = math.radians(0.8904531075037848)
ux = Vector((math.cos(ang), math.sin(ang), 0.0))
uy = Vector((-math.sin(ang), math.cos(ang), 0.0))
def pt(x, y, z):
    return ux * x + uy * y + Vector((0.0, 0.0, z))

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 12; sc.cycles.use_denoising = True
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 4
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'

w = bpy.data.worlds.new('VR_SC5F_World'); w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (0.62, 0.74, 0.90, 1.0); bg.inputs[1].default_value = 0.65
out = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0], out.inputs[0]); sc.world = w

sun_d = bpy.data.lights.new('VR_SC5F_Sun', 'SUN'); sun_d.energy = 2.7; sun_d.angle = math.radians(1.8)
sun = bpy.data.objects.new('VR_SC5F_Sun', sun_d); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(46), 0.0, math.radians(-35))

cam_d = bpy.data.cameras.new('VR_SC5F_Cam'); cam_d.clip_start = 0.05; cam_d.clip_end = 1000.0
cam = bpy.data.objects.new('VR_SC5F_Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam

def render_view(name, loc, target, lens=22, exposure=0.45):
    sc.render.resolution_x, sc.render.resolution_y = (800, 500)
    sc.view_settings.exposure = exposure
    cam_d.lens = lens; cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT_DIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", name)

render_view("int_09_sc239_inside", pt(1.2, -14.8, 8.70), pt(5.5, -3.5, 7.55), lens=22, exposure=0.45)
render_view("int_10_sc231_inside", pt(-8.8, -16.8, 7.95), pt(-2.5, -4.0, 7.45), lens=22, exposure=0.45)
render_view("int_11_basement_rotunda_inside", pt(0.0, 2.1, 1.45), pt(0.0, 6.6, 1.25), lens=20, exposure=0.45)
render_view("int_12_e01_corridor_f1", pt(21.2, -11.5, 4.15), pt(24.5, -7.2, 4.0), lens=22, exposure=0.45)
print("SC r05 FOLLOWUP COMPLETE!")
