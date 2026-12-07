import bpy, bmesh, os, json, math, hashlib
from mathutils import Vector

ASSET = "modular/buildings/physics_building_phys_3bf42f3.blend"
REV_DIR = os.path.abspath("audit/physics_building/second_pass/review_r04")
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

digest = sha256_file(ASSET)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_physics_building")
objs = list(col.all_objects) if col else []
stray = [o.name for o in bpy.data.objects if col is None or o.name not in col.all_objects]
dg = bpy.context.evaluated_depsgraph_get()

mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
mesh_objs = []; non_mesh = []; cams_lights = []; missing_mat = []; mats_used = set()
total_verts = 0; total_faces = 0; obj_bounds = []

for o in objs:
    if o.type == 'MESH':
        mesh_objs.append(o)
        oe = o.evaluated_get(dg); me = oe.to_mesh()
        nv = len(me.vertices); nf = len(me.polygons)
        total_verts += nv; total_faces += nf
        omn = Vector((1e9, 1e9, 1e9)); omx = Vector((-1e9, -1e9, -1e9))
        for v in me.vertices:
            w = oe.matrix_world @ v.co
            omn = Vector(map(min, omn, w)); omx = Vector(map(max, omx, w))
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
        oe.to_mesh_clear()
        ms = [m.name for m in o.data.materials if m]
        if not ms: missing_mat.append(o.name)
        mats_used.update(ms)
        obj_bounds.append((o.name, [round(x,3) for x in omn], [round(x,3) for x in omx], nf))
    else:
        non_mesh.append({"name": o.name, "type": o.type})
        if o.type in {'CAMERA', 'LIGHT'}:
            cams_lights.append({"name": o.name, "type": o.type})

dup_bounds = []
for i in range(len(obj_bounds)):
    for j in range(i + 1, len(obj_bounds)):
        if obj_bounds[i][1] == obj_bounds[j][1] and obj_bounds[i][2] == obj_bounds[j][2] and obj_bounds[i][3] == obj_bounds[j][3]:
            dup_bounds.append((obj_bounds[i][0], obj_bounds[j][0]))

unpacked = [i.name for i in bpy.data.images if i.source in {'FILE','SEQUENCE','MOVIE'} and i.packed_file is None]
ext_libs = [l.filepath for l in bpy.data.libraries]
text_scripts = [t.name for t in bpy.data.texts]
ext_fonts = [f.filepath for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>" and not f.packed_file]
root = bpy.data.objects.get("AssetRoot_physics_building")

manifest = json.load(open("modular/manifest.json"))
m_entry = [x for x in manifest["assets"] if x["id"] == "physics_building"][0]
ox, oy = m_entry["placement_origin_xy_m"]

fp = json.load(open("research/second_pass/buildings/physics_building/sources/purdue_footprint.json"))
gis_pts = []
for feat in fp.get("features", []):
    r = feat["geometry"].get("rings", feat["geometry"].get("coordinates"))[0]
    for lon, lat in r:
        x = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)) - ox
        y = (lat - 40.4274) * 111040.0 - oy
        gis_pts.append((round(x, 3), round(y, 3)))

insp = {
    "asset_path": ASSET,
    "asset_sha256": digest,
    "scenes": [s.name for s in bpy.data.scenes],
    "active_scene": sc.name,
    "collections": [c.name for c in bpy.data.collections],
    "expected_collection_present": col is not None,
    "stray_objects_outside_collection": stray,
    "asset_root": {
        "name": root.name, "loc": [round(x,4) for x in root.location],
        "rot_deg": [round(math.degrees(x),4) for x in root.rotation_euler],
        "scale": [round(x,4) for x in root.scale]
    } if root else None,
    "object_count": len(objs),
    "mesh_object_count": len(mesh_objs),
    "non_mesh_objects": non_mesh,
    "cameras_or_lights_in_asset": cams_lights,
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x,4) for x in mn],
    "bounds_max": [round(x,4) for x in mx],
    "size_m": [round(x,4) for x in (mx - mn)],
    "manifest_local_bounds": m_entry["local_bounds_m"],
    "gis_fid273_bounds": [[min(p[0] for p in gis_pts), max(p[0] for p in gis_pts)], [min(p[1] for p in gis_pts), max(p[1] for p in gis_pts)]],
    "unpacked_images": unpacked,
    "external_libraries": ext_libs,
    "external_fonts": ext_fonts,
    "text_scripts": text_scripts,
    "missing_material_objs": missing_mat,
    "materials_count": len(mats_used),
    "exact_duplicate_bounds_count": len(dup_bounds),
    "exact_duplicate_bounds_sample": dup_bounds[:15],
}
with open(os.path.join(REV_DIR, "inspection_report.json"), "w") as f:
    json.dump(insp, f, indent=2)
print("PHYS r04 INSPECTION:", json.dumps(insp, indent=2))

# Building frame (-50.80 deg)
ANG_U = math.radians(-50.80)
UX, UY = math.cos(ANG_U), math.sin(ANG_U)
VX, VY = -UY, UX
def uvz(u, v, z):
    return Vector((u * UX + v * VX, u * UY + v * VY, z))

def setup_render(is_int=False):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = 12; sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 6
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    w = bpy.data.worlds.new('VR_PHYS_W'); w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    bg = nt.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value = (0.64, 0.74, 0.88, 1.0)
    bg.inputs[1].default_value = 0.80 if is_int else 0.65
    out = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w
    sd = bpy.data.lights.new('VR_PHYS_Sun', 'SUN'); sd.energy = 2.8; sd.angle = math.radians(1.8)
    sun = bpy.data.objects.new('VR_PHYS_Sun', sd); sc.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=480, location=(0, 0, -0.08))
    g = bpy.context.active_object; g.name = 'VR_PHYS_Ground'
    gm = bpy.data.materials.new('VR_PHYS_GM'); gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.31, 0.32, 0.29, 1.0)
    gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
    g.data.materials.append(gm)
    cd = bpy.data.cameras.new('VR_PHYS_Cam'); cd.clip_start = 0.08; cd.clip_end = 5000.0
    cam = bpy.data.objects.new('VR_PHYS_Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    return sc, sun, cam, cd

sc, sun, cam, cd = setup_render(is_int=False)

def rview(name, loc, tgt, lens=28, ortho=None, exp=-0.35, sun_rot=None, res=(800, 500)):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.exposure = exp
    sun.rotation_euler = sun_rot if sun_rot else (math.radians(48), 0.0, math.radians(-25))
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else:
        cd.type = 'PERSP'; cd.lens = lens
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT_DIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", name)

sun_ne = (math.radians(48), 0.0, math.radians(-25))
sun_sw = (math.radians(48), 0.0, math.radians(155))

# 9 Exterior views
rview("ext_01_ne_portal_closeup", uvz(19.2, 56.0, 5.2), uvz(19.2, 25.2, 7.6), lens=34, sun_rot=sun_ne)
rview("ext_02_ne_front_full", uvz(18.0, 82.0, 5.0), uvz(18.0, 25.2, 7.8), lens=28, sun_rot=sun_ne)
rview("ext_03_se_skybridge_hero", uvz(82.0, 52.0, 3.8), uvz(32.0, 12.0, 7.2), lens=26, sun_rot=sun_ne)
rview("ext_04_se_full", uvz(104.0, -2.0, 4.5), uvz(53.1, -2.0, 7.5), lens=28, sun_rot=sun_ne)
rview("ext_05_nw_corner", uvz(-92.0, 56.0, 4.2), uvz(-38.0, 5.0, 8.0), lens=28, sun_rot=sun_sw)
rview("ext_06_sw_mall_full", uvz(-2.0, -88.0, 10.0), uvz(0.0, -10.0, 7.0), lens=26, sun_rot=sun_sw)
rview("ext_07_hero_oblique_ne", uvz(82.0, 96.0, 50.0), uvz(-2.0, -2.0, 7.5), lens=32, sun_rot=sun_ne)
rview("ext_08_hero_oblique_sw", uvz(-62.0, -98.0, 50.0), uvz(-2.0, -2.0, 7.5), lens=32, sun_rot=sun_sw)
rview("ext_09_aerial_roof", uvz(2.0, -2.0, 160.0), uvz(2.0, -2.0, 0.0), ortho=152.0, sun_rot=sun_ne, res=(720, 720))

# 9 Interior views (100% NATIVE LIGHTING!)
rview("int_01_grand_lobby", uvz(15.2, 13.8, 4.35), uvz(20.5, 24.5, 5.20), lens=21, exp=1.25, sun_rot=sun_ne)
rview("int_02_phys112_hall", uvz(17.5, -1.5, 7.35), uvz(22.2, -23.0, 4.40), lens=21, exp=1.30, sun_rot=sun_ne)
rview("int_03_primelab", uvz(-29.5, 1.8, 1.48), uvz(-42.0, -4.2, 1.15), lens=21, exp=1.35, sun_rot=sun_ne)
rview("int_04_1f_commons_display", uvz(25.2, 13.8, 4.30), uvz(18.6, 8.2, 4.10), lens=21, exp=1.25, sun_rot=sun_ne)
rview("int_05_2f_msee_skybridge", uvz(53.2, 5.1, 8.40), uvz(68.5, 5.1, 8.30), lens=22, exp=1.15, sun_rot=sun_ne)
rview("int_06_2f_help_center", uvz(11.8, 18.2, 8.40), uvz(-1.8, 21.5, 8.20), lens=22, exp=1.25, sun_rot=sun_ne)
rview("int_07_1f_nw_optics_lab", uvz(-52.8, 12.2, 4.30), uvz(-46.5, 16.5, 4.10), lens=22, exp=1.25, sun_rot=sun_sw)
rview("int_08_3f_cms_mural", uvz(-3.2, 11.4, 12.75), uvz(3.2, 16.2, 12.75), lens=22, exp=1.20, sun_rot=sun_ne)

# 4 Bisected cutaway floor plans
for pname, z_cut in [("plan_01_ground", 2.05), ("plan_02_first", 5.95), ("plan_03_second", 9.85), ("plan_04_third", 13.65)]:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
    sc, sun, cam, cd = setup_render(is_int=False)
    col2 = bpy.data.collections["Asset_physics_building"]
    plane_co = Vector((0, 0, z_cut)); plane_no = Vector((0, 0, 1))
    for ob in list(col2.all_objects):
        if ob.type != 'MESH': continue
        bm = bmesh.new(); bm.from_mesh(ob.data)
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=plane_co, plane_no=plane_no, clear_outer=True, clear_inner=False)
        bm.to_mesh(ob.data); bm.free(); ob.data.update()
    rview(pname, uvz(2.0, -2.0, 160.0), uvz(2.0, -2.0, 0.0), ortho=152.0, exp=-0.15, sun_rot=sun_ne, res=(720, 720))

print("PHYSICS BUILDING r04 INDEPENDENT VERIFICATION RENDERS COMPLETE!")
