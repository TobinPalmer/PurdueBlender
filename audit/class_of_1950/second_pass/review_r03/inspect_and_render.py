import bpy, bmesh, os, json, math, hashlib
from mathutils import Vector

ASSET = "modular/buildings/class_of_1950.blend"
REV_DIR = os.path.abspath("audit/class_of_1950/second_pass/review_r03")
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
col = bpy.data.collections.get("Asset_class_of_1950")
objs = list(col.all_objects) if col else []
stray = [o.name for o in bpy.data.objects if col is None or o.name not in col.all_objects]
dg = bpy.context.evaluated_depsgraph_get()

mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
mesh_cnt = 0; font_cnt = 0; cams_lights = []; missing_mat = []; mats_used = set()
total_verts = 0; total_faces = 0

for o in objs:
    if o.type in {'MESH', 'FONT', 'CURVE'}:
        if o.type == 'MESH': mesh_cnt += 1
        elif o.type == 'FONT': font_cnt += 1
        oe = o.evaluated_get(dg)
        if o.type == 'MESH':
            me = oe.to_mesh()
            total_verts += len(me.vertices); total_faces += len(me.polygons)
            for v in me.vertices:
                w = oe.matrix_world @ v.co
                mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
            oe.to_mesh_clear()
        else:
            for c in oe.bound_box:
                w = oe.matrix_world @ Vector(c)
                mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
        ms = [m.name for m in o.data.materials if m]
        if not ms: missing_mat.append(o.name)
        mats_used.update(ms)
    elif o.type in {'CAMERA', 'LIGHT'}:
        cams_lights.append({"name": o.name, "type": o.type})

unpacked = [i.name for i in bpy.data.images if i.source in {'FILE','SEQUENCE','MOVIE'} and i.packed_file is None]
ext_libs = [l.filepath for l in bpy.data.libraries]
ext_fonts = [f.filepath for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>" and not f.packed_file]
text_scripts = [t.name for t in bpy.data.texts]
root = bpy.data.objects.get("AssetRoot_class_of_1950")

manifest = json.load(open("modular/manifest.json"))
m_entry = [x for x in manifest["assets"] if x["id"] == "class_of_1950"][0]
ox, oy = m_entry["placement_origin_xy_m"]

fp = json.load(open("research/second_pass/buildings/class_of_1950/sources/purdue_footprint.json"))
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
    "mesh_object_count": mesh_cnt,
    "font_object_count": font_cnt,
    "cameras_or_lights_in_asset": cams_lights,
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x,4) for x in mn],
    "bounds_max": [round(x,4) for x in mx],
    "size_m": [round(x,4) for x in (mx - mn)],
    "manifest_local_bounds": m_entry["local_bounds_m"],
    "gis_fid230_bounds": [[min(p[0] for p in gis_pts), max(p[0] for p in gis_pts)], [min(p[1] for p in gis_pts), max(p[1] for p in gis_pts)]],
    "unpacked_images": unpacked,
    "external_libraries": ext_libs,
    "external_fonts": ext_fonts,
    "text_scripts": text_scripts,
    "missing_material_objs": missing_mat,
    "materials_count": len(mats_used),
}
with open(os.path.join(REV_DIR, "inspection_report.json"), "w") as f:
    json.dump(insp, f, indent=2)
print("CL50 r03 INSPECTION:", json.dumps(insp, indent=2))

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 14; sc.cycles.use_denoising = True
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 6
sc.render.film_transparent = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'None'

def set_world(elev=34.0, rot=155.0, strength=0.16):
    w = bpy.data.worlds.new('VR_CL50_W'); w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    bg = nt.nodes.new('ShaderNodeBackground'); sky = nt.nodes.new('ShaderNodeTexSky')
    sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = True
    sky.sun_elevation = math.radians(elev); sky.sun_rotation = math.radians(rot)
    bg.inputs['Strength'].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
    nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    sc.world = w

set_world(34.0, 155.0, 0.16)
bpy.ops.mesh.primitive_plane_add(size=180.0, location=(-8.66, 0.0, -0.02))
gnd = bpy.context.active_object; gnd.name = 'VR_CL50_Ground'
gm = bpy.data.materials.new('VR_CL50_GM'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.30, 0.32, 0.27, 1.0)
gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.88
gnd.data.materials.append(gm)

cd = bpy.data.cameras.new('VR_CL50_Cam'); cd.clip_start = 0.05; cd.clip_end = 500.0
cam = bpy.data.objects.new('VR_CL50_Cam', cd); sc.collection.objects.link(cam); sc.camera = cam

def rview(name, loc, tgt, lens=30.0, ortho=None, exp=0.0, res=(800, 560)):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.exposure = exp
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else:
        cd.type = 'PERSP'; cd.lens = lens
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT_DIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", name)

# 8 Exterior views (covering all 4 sides + closeups + aerial)
rview("ext_01_south_colonnade_sw", (-42.0, -40.0, 4.2), (-9.0, -10.5, 5.2), lens=34.0)
rview("ext_02_south_colonnade_se", (26.0, -40.0, 4.2), (-8.5, -10.5, 5.2), lens=34.0)
rview("ext_03_south_full", (-8.66, -54.0, 5.0), (-8.66, -12.0, 5.2), lens=40.0)
rview("ext_04_sw_column_1992", (-33.0, -21.5, 1.85), (-26.5, -12.5, 2.0), lens=42.0)
set_world(34.0, -35.0, 0.16)
rview("ext_05_ne_stepped_wings", (38.0, 38.0, 12.0), (-8.66, 4.0, 4.8), lens=35.0)
rview("ext_06_nw_oblique", (-52.0, 34.0, 9.0), (-8.66, 4.0, 4.8), lens=34.0)
rview("ext_07_west_flank", (-62.0, 0.0, 5.0), (-20.0, 0.0, 4.8), lens=36.0)
set_world(48.0, 155.0, 0.16)
rview("ext_08_roof_ortho", (-8.66, 0.5, 65.0), (-8.66, 0.5, 0.0), ortho=48.0, res=(680, 680))

# 10 Interior views (100% NATIVE ASSET LIGHTING!)
set_world(30.0, 155.0, 0.11)
rview("int_01_auditorium_rear", (-8.66, -4.55, 6.20), (-8.66, 10.50, 2.25), lens=22.0, exp=0.0)
rview("int_02_auditorium_stage", (-4.80, 12.20, 2.10), (-10.20, -2.50, 4.10), lens=24.0, exp=0.0)
rview("int_03_l2_statue", (-13.20, -13.20, 5.65), (-8.50, -15.10, 5.15), lens=26.0, exp=0.0)
rview("int_04_l2_concourse_benches", (-21.80, -11.40, 5.85), (-2.00, -14.20, 5.60), lens=24.0, exp=0.0)
rview("int_05_l1_corridor_plaques", (-15.50, -7.25, 1.65), (-7.50, -6.10, 1.75), lens=22.0, exp=0.15)
rview("int_06_l1_donors_closeup", (-10.60, -8.10, 1.75), (-9.80, -5.68, 1.85), lens=24.0, exp=0.15)
rview("int_07_l1_seminar_125", (-11.20, -9.20, 1.65), (-8.20, -12.60, 1.35), lens=22.0, exp=0.10)
rview("int_08_sw_grand_stairwell", (-26.55, -8.85, 1.65), (-27.85, -4.80, 4.30), lens=22.0, exp=0.10)
rview("int_09_l1_restroom", (7.10, 5.65, 1.55), (10.50, 6.20, 1.15), lens=22.0, exp=0.15)
rview("int_10_projection_booth", (-7.10, -7.45, 5.75), (-9.50, 3.50, 4.30), lens=22.0, exp=0.10)

# 3 Bisected cutaways (L1, L2, N-S Section)
set_world(58.0, 150.0, 0.14)
gnd.hide_render = True
def bisect_render(name, pco, pno, loc, tgt, ortho, exp, res):
    saved = {}
    for ob in list(col.all_objects):
        if ob.type == 'MESH':
            orig = ob.data; saved[ob] = orig
            tmp = orig.copy(); bm = bmesh.new(); bm.from_mesh(tmp)
            mw = ob.matrix_world; mwi = mw.inverted()
            bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            if geom:
                bmesh.ops.bisect_plane(bm, geom=geom, plane_co=Vector(pco), plane_no=Vector(pno), clear_outer=True, clear_inner=False)
            bmesh.ops.transform(bm, matrix=mwi, verts=bm.verts)
            bm.to_mesh(tmp); bm.free(); ob.data = tmp
        elif ob.type == 'FONT':
            ob.hide_render = True
    rview(name, loc, tgt, ortho=ortho, exp=exp, res=res)
    for ob, orig in saved.items():
        tmp = ob.data; ob.data = orig; bpy.data.meshes.remove(tmp)
    for ob in col.all_objects:
        if ob.type == 'FONT': ob.hide_render = False

bisect_render("plan_01_level1", (0, 0, 2.65), (0, 0, 1), (-8.66, 0.3, 45.0), (-8.66, 0.3, 0.0), 47.0, 0.10, (720, 640))
bisect_render("plan_02_level2", (0, 0, 7.10), (0, 0, 1), (-8.66, 0.3, 45.0), (-8.66, 0.3, 4.25), 47.0, 0.10, (720, 640))
bisect_render("section_ns_auditorium", (-8.66, 0, 0), (-1, 0, 0), (-46.0, 0.3, 5.2), (-8.66, 0.3, 5.0), 43.0, 0.15, (800, 400))

print("CLASS OF 1950 r03 INDEPENDENT VERIFICATION RENDERS COMPLETE!")
