import bpy, bmesh, os, json, math, hashlib
from mathutils import Vector

ASSET = "modular/buildings/massing_st_thomas_aquinas_5535390.blend"
REV_DIR = os.path.abspath("audit/massing_st_thomas_aquinas_5535390/second_pass/review_r04")
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

h = hashlib.sha256()
with open(ASSET, "rb") as f:
    for chunk in iter(lambda: f.read(1 << 20), b""):
        h.update(chunk)
digest = h.hexdigest()

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_massing_st_thomas_aquinas_5535390")
objs = list(col.all_objects) if col else []
stray = [o.name for o in bpy.data.objects if o not in objs]
root = bpy.data.objects.get("AssetRoot_massing_st_thomas_aquinas_5535390")

dg = bpy.context.evaluated_depsgraph_get()
mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
mesh_cnt = 0
font_cnt = 0
total_verts = 0
total_faces = 0
lights = []
cams = []
missing_mat = []
mats_used = set()

for o in objs:
    if o.type == 'MESH':
        mesh_cnt += 1
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        if not o.data.materials:
            missing_mat.append(o.name)
        for m in o.data.materials:
            if m:
                mats_used.add(m.name)
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            wc = oe.matrix_world @ Vector(c)
            mn = Vector((min(mn.x, wc.x), min(mn.y, wc.y), min(mn.z, wc.z)))
            mx = Vector((max(mx.x, wc.x), max(mx.y, wc.y), max(mx.z, wc.z)))
    elif o.type == 'FONT':
        font_cnt += 1
    elif o.type == 'LIGHT':
        lights.append(o.name)
    elif o.type == 'CAMERA':
        cams.append(o.name)

packed = [i.name for i in bpy.data.images if i.packed_file]
unpacked = [i.name for i in bpy.data.images if not i.packed_file and i.filepath]
ext_libs = [l.filepath for l in bpy.data.libraries]
ext_fonts = [f.filepath for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>" and not f.packed_file]
text_scripts = [t.name for t in bpy.data.texts]

manifest = json.load(open("modular/manifest.json"))
m_entry = [x for x in manifest["assets"] if x["id"] == "massing_st_thomas_aquinas_5535390"][0]

insp = {
    "asset_path": ASSET,
    "asset_sha256": digest,
    "scenes": [s.name for s in bpy.data.scenes],
    "active_scene": sc.name,
    "collections": [c.name for c in bpy.data.collections],
    "expected_collection_present": col is not None,
    "stray_objects_outside_collection": stray,
    "asset_root": {
        "name": root.name,
        "loc": [round(x, 4) for x in root.location],
        "rot_deg": [round(math.degrees(x), 4) for x in root.rotation_euler],
        "scale": [round(x, 4) for x in root.scale],
    } if root else None,
    "object_count": len(objs),
    "mesh_object_count": mesh_cnt,
    "font_object_count": font_cnt,
    "lights_in_asset": lights,
    "cameras_in_asset": cams,
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in mn],
    "bounds_max": [round(x, 4) for x in mx],
    "size_m": [round(x, 4) for x in (mx - mn)],
    "manifest_local_bounds": m_entry.get("local_bounds_m"),
    "manifest_placement_origin": m_entry.get("placement_origin_xy_m"),
    "packed_images": packed,
    "unpacked_images": unpacked,
    "external_libraries": ext_libs,
    "external_fonts": ext_fonts,
    "text_scripts": text_scripts,
    "missing_material_objs": missing_mat,
    "materials_count": len(mats_used),
}
with open(os.path.join(REV_DIR, "inspection_report.json"), "w") as f:
    json.dump(insp, f, indent=2)
print("STTOM r04 INSPECTION:", json.dumps(insp, indent=2))

def setup_world(sc, elev=34.0, rot=35.0, strength=0.16):
    w = bpy.data.worlds.new("VR_STTOM_W")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(elev)
    sky.sun_rotation = math.radians(rot)
    sky.air_density = 1.0
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.world = w

def setup_scene(sc, rx=860, ry=620, samples=12):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0
    bpy.ops.mesh.primitive_plane_add(size=220.0, location=(1.5, -1.0, -0.02))
    g = bpy.context.active_object
    g.name = "VR_STTOM_Ground"
    gm = bpy.data.materials.new("VR_STTOM_GM")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.31, 0.33, 0.28, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.88
    g.data.materials.append(gm)

def add_cam(sc, loc, tgt, lens=28, ortho=None, clip_start=0.05):
    for o in list(sc.collection.objects):
        if o.type == 'CAMERA':
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VR_STTOM_Cam")
    cd.lens = lens
    cd.clip_start = clip_start
    cd.clip_end = 500.0
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    co = bpy.data.objects.new("VR_STTOM_Cam", cd)
    sc.collection.objects.link(co)
    co.location = Vector(loc)
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    return co

setup_scene(sc, rx=860, ry=620, samples=12)
setup_world(sc, elev=34.0, rot=35.0, strength=0.16)

ext_views = [
    ("ext_01_north_homeofpurdue", (32.0, 56.0, 4.2), (-2.0, 26.5, 6.8), 32.0, None),
    ("ext_02_north_wbaa_closeup", (16.5, 44.0, 2.2), (0.5, 29.0, 5.2), 34.0, None),
    ("ext_03_nw_pinola_corner", (-42.0, 44.0, 3.8), (-15.5, 19.0, 7.5), 34.0, None),
    ("ext_04_east_sanctuary_apse", (48.0, 14.0, 8.5), (14.5, 11.35, 5.8), 36.0, None),
    ("ext_05_south_wing", (-34.0, -56.0, 7.2), (1.5, -22.0, 4.4), 34.0, None),
    ("ext_06_roof_aerial", (1.8, -1.0, 96.0), (1.8, -1.0, 4.0), 42.0, None),
]
for nm, loc, tgt, lens, ortho in ext_views:
    add_cam(sc, loc, tgt, lens=lens, ortho=ortho)
    sc.render.filepath = os.path.join(OUT_DIR, nm + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", nm)

# 100%-Native-Lighting Interior Perspectives
setup_world(sc, elev=30.0, rot=240.0, strength=0.11)
int_views = [
    ("int_01_sanctuary_east_altar", (1.2, 11.35, 1.95), (17.5, 11.35, 2.35), 24.0, 0.10),
    ("int_02_nave_from_altar", (15.0, 11.35, 2.10), (-11.0, 11.35, 3.20), 22.0, 0.12),
    ("int_03_west_nave_organ", (-5.5, 6.2, 1.85), (-14.8, 17.6, 3.40), 22.0, 0.12),
    ("int_04_baptistry_chapel", (-3.5, 3.8, 1.75), (-13.5, -1.2, 1.25), 24.0, 0.15),
    ("int_05_north_gather_space", (-7.0, 26.8, 1.75), (4.5, 25.8, 2.15), 22.0, 0.15),
    ("int_06_newman_hall", (-11.8, -30.5, 1.75), (3.8, -23.2, 1.50), 22.0, 0.18),
    ("int_07_library_study", (7.2, -31.8, 1.70), (14.2, -25.8, 1.35), 22.0, 0.18),
    ("int_08_l1_restroom", (12.8, -22.2, 1.65), (8.2, -22.4, 1.25), 22.0, 0.18),
    ("int_09_l2_classroom", (-13.2, -31.8, 5.45), (-7.2, -26.4, 5.15), 22.0, 0.18),
    ("int_10_south_stairwell", (-11.0, -22.6, 5.55), (-13.0, -17.5, 3.30), 22.0, 0.20),
    ("int_11_l2_conference", (14.2, -32.2, 5.45), (7.0, -27.2, 5.05), 22.0, 0.18),
]
for nm, loc, tgt, lens, exp in int_views:
    sc.view_settings.exposure = exp
    add_cam(sc, loc, tgt, lens=lens)
    sc.render.filepath = os.path.join(OUT_DIR, nm + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", nm)

# 3 Exact Bisected Cutaway Plans / Section
cuts = [
    ("plan_01_level1_all", (0.0, 0.0, 2.65), (0.0, 0.0, 1.0), (1.6, -1.0, 62.0), (1.6, -1.0, 0.0), 72.0, 820, 960),
    ("plan_02_level2_south", (0.0, 0.0, 6.60), (0.0, 0.0, 1.0), (1.6, -24.2, 52.0), (1.6, -24.2, 4.0), 42.0, 860, 680),
    ("plan_03_section_ew", (0.0, 11.35, 0.0), (0.0, -1.0, 0.0), (1.5, -26.0, 7.6), (1.5, 11.35, 7.6), 48.0, 960, 560),
]
for nm, pco, pno, loc, tgt, ortho, rx, ry in cuts:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
    sc = bpy.context.scene
    col = bpy.data.collections["Asset_massing_st_thomas_aquinas_5535390"]
    for o in list(col.all_objects):
        if o.type == 'MESH':
            bm = bmesh.new()
            bm.from_mesh(o.data)
            mw = o.matrix_world
            mw_inv = mw.inverted()
            bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            if geom:
                bmesh.ops.bisect_plane(bm, geom=geom, plane_co=Vector(pco), plane_no=Vector(pno), clear_outer=True, clear_inner=False)
            bmesh.ops.transform(bm, matrix=mw_inv, verts=bm.verts)
            bm.to_mesh(o.data)
            bm.free()
            o.data.update()
        elif o.type == 'FONT':
            o.hide_render = True
    setup_scene(sc, rx=rx, ry=ry, samples=10)
    setup_world(sc, elev=55.0, rot=145.0, strength=0.14)
    sc.view_settings.exposure = 0.10
    add_cam(sc, loc, tgt, ortho=ortho)
    sc.render.filepath = os.path.join(OUT_DIR, nm + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", nm)

print("ST THOMAS AQUINAS r04 INDEPENDENT VERIFICATION RENDERS COMPLETE!")
