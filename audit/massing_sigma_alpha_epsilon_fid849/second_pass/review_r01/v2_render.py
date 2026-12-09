# verifier-2 independent render pass (read-only on the asset; never saves the .blend)
import bpy, math, sys, os, json
from mathutils import Vector
ASSET="/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_sigma_alpha_epsilon_fid849.blend"
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"v2_renders")
SPEC=json.load(open(sys.argv[sys.argv.index("--")+1]))
bpy.ops.wm.open_mainfile(filepath=ASSET)
sc=bpy.context.scene
sc.render.engine="CYCLES"
prefs=bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type="METAL"; prefs.get_devices()
for d in prefs.devices: d.use=(d.type=="METAL")
sc.cycles.device="GPU"; sc.cycles.samples=SPEC.get("samples",40); sc.cycles.use_denoising=True
sc.cycles.max_bounces=8
sc.render.image_settings.file_format="PNG"
sc.view_settings.view_transform="AgX"
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True
nt=w.node_tree; nt.nodes.clear()
o=nt.nodes.new("ShaderNodeOutputWorld"); bg=nt.nodes.new("ShaderNodeBackground"); sk=nt.nodes.new("ShaderNodeTexSky")
sk.sun_elevation=math.radians(38); sk.sun_rotation=math.radians(SPEC.get("sun",110))
bg.inputs["Strength"].default_value=0.5
nt.links.new(sk.outputs["Color"],bg.inputs["Color"]); nt.links.new(bg.outputs["Background"],o.inputs["Surface"])
# temp ground (not saved)
bpy.ops.mesh.primitive_plane_add(size=300,location=(1000,74,-0.03)); g=bpy.context.active_object
m=bpy.data.materials.new("g"); m.use_nodes=True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.13,0.19,0.10,1); g.data.materials.append(m)
cd=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",cd); sc.collection.objects.link(cam); sc.camera=cam
def look(loc,tgt):
    cam.location=Vector(loc); cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
for p in SPEC["shots"]:
    sc.render.resolution_x=p.get("rx",1280); sc.render.resolution_y=p.get("ry",800)
    sc.view_settings.exposure=p.get("exp",0.0)
    cd.clip_start=p.get("clip",0.05); cd.clip_end=500
    if p.get("ortho"):
        cd.type="ORTHO"; cd.ortho_scale=p["scale"]; cam.location=Vector(p["loc"]); cam.rotation_euler=tuple(math.radians(a) for a in p["rot"])
    else:
        cd.type="PERSP"; cd.lens=p.get("lens",28); look(p["loc"],p["tgt"])
    sc.render.filepath=os.path.join(OUT,p["name"]+".png")
    bpy.ops.render.render(write_still=True); print("DONE",p["name"],flush=True)
