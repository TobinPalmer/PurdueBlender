"""Independent headless audit & studio contact-sheet renderer for campus_foliage_library.blend.

Links collections directly from modular/site/libraries/campus_foliage_library.blend
(testing clean Blender 5.3 reopen, packed textures, and collection instancing) and
renders neutral-daylight Cycles OPTIX studio contact sheets, LOD comparisons, macro
bark/leaf/grate close-ups, and a Purdue campus vignette into audit/site/lib_foliage/.
"""

import hashlib
import json
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

AUDIT_DIR = Path(__file__).resolve().parent
ROOT = AUDIT_DIR.parents[2]
LIB_PATH = ROOT / "modular" / "site" / "libraries" / "campus_foliage_library.blend"


def setup_cycles(samples: int = 48, res_x: int = 1920, res_y: int = 1080):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.refresh_devices()
    used_gpu = False
    for dev_type in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dev_type
            prefs.refresh_devices()
            gpus = [d for d in prefs.devices if d.type == dev_type]
            if gpus:
                for d in prefs.devices:
                    d.use = (d.type == dev_type)
                scene.cycles.device = "GPU"
                used_gpu = True
                break
        except Exception:
            pass
    if not used_gpu:
        scene.cycles.device = "CPU"

    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.transparent_max_bounces = 24
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Base Contrast"
    scene.view_settings.exposure = 0.15


def setup_neutral_daylight(sun_elev_deg: float = 40.0, sun_az_deg: float = 152.0, bg_strength: float = 0.16):
    scene = bpy.context.scene
    world = bpy.data.worlds.new("Studio_Daylight")
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_az_deg)
    sky.air_density = 1.0
    sky.aerosol_density = 0.8 if hasattr(sky, "aerosol_density") else 0.8
    sky.ozone_density = 1.3
    bg.inputs["Strength"].default_value = bg_strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = world


def add_studio_ground(size: float = 400.0, color=(0.38, 0.39, 0.37), rough=0.88):
    bm = bmesh.new()
    h = size * 0.5
    v0 = bm.verts.new((-h, -h, 0.0))
    v1 = bm.verts.new((h, -h, 0.0))
    v2 = bm.verts.new((h, h, 0.0))
    v3 = bm.verts.new((-h, h, 0.0))
    bm.faces.new((v0, v1, v2, v3))
    me = bpy.data.meshes.new("StudioGroundMesh")
    bm.to_mesh(me); bm.free()
    mat = bpy.data.materials.new("StudioGroundMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.20
    me.materials.append(mat)
    obj = bpy.data.objects.new("StudioGround", me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def add_human_scale_ref(location=(0.0, 0.0, 0.0), name="ScaleRef_Human_1p80m"):
    """Add a clean 1.80m architectural human scale silhouette figure (Purdue Gold/Black accent)."""
    bm = bmesh.new()
    # Legs (0..0.88m), torso (0.88..1.46m), neck/head (1.46..1.80m)
    def cyl(cx, cy, z0, z1, r0, r1, segs=12):
        b, t = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            b.append(bm.verts.new((cx + r0 * math.cos(a), cy + r0 * math.sin(a), z0)))
            t.append(bm.verts.new((cx + r1 * math.cos(a), cy + r1 * math.sin(a), z1)))
        for i in range(segs):
            n = (i + 1) % segs
            bm.faces.new((b[i], b[n], t[n], t[i]))
        bm.faces.new(list(reversed(b)))
        bm.faces.new(t)

    cyl(-0.10, 0.0, 0.0, 0.88, 0.065, 0.085)
    cyl(0.10, 0.0, 0.0, 0.88, 0.065, 0.085)
    cyl(0.0, 0.0, 0.86, 1.46, 0.17, 0.21)
    cyl(-0.24, 0.0, 0.85, 1.40, 0.045, 0.055)
    cyl(0.24, 0.0, 0.85, 1.40, 0.045, 0.055)
    cyl(0.0, 0.0, 1.46, 1.56, 0.06, 0.06)
    bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=0.12,
                              matrix=bpy.mathutils.Matrix.Translation((0.0, 0.0, 1.68))
                              if hasattr(bpy, "mathutils") else __import__("mathutils").Matrix.Translation((0.0, 0.0, 1.68)))
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me); bm.free()
    mat = bpy.data.materials.new(name + "_Mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.76, 0.56, 0.14, 1.0)  # Purdue Old Gold scale silhouette!
    bsdf.inputs["Roughness"].default_value = 0.45
    me.materials.append(mat)
    obj = bpy.data.objects.new(name, me)
    obj.location = Vector(location)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def link_collections(col_names):
    with bpy.data.libraries.load(str(LIB_PATH), link=True) as (src, dst):
        missing = [n for n in col_names if n not in src.collections]
        if missing:
            raise RuntimeError(f"Missing collections in library: {missing}")
        dst.collections = list(col_names)
    return {c.name: c for c in dst.collections}


def place_instance(col, loc=(0, 0, 0), rot_z=0.0, scale=1.0, name=None):
    empty = bpy.data.objects.new(name or f"Inst_{col.name}", None)
    empty.instance_type = "COLLECTION"
    empty.instance_collection = col
    empty.location = Vector(loc)
    empty.rotation_euler = (0.0, 0.0, rot_z)
    empty.scale = (scale, scale, scale)
    bpy.context.scene.collection.objects.link(empty)
    return empty


def make_camera(loc, target, lens=50.0, ortho_scale=None):
    cam_d = bpy.data.cameras.new("AuditCam")
    if ortho_scale is not None:
        cam_d.type = "ORTHO"
        cam_d.ortho_scale = ortho_scale
    else:
        cam_d.type = "PERSP"
        cam_d.lens = lens
    cam_d.clip_start = 0.05
    cam_d.clip_end = 1000.0
    cam = bpy.data.objects.new("AuditCam", cam_d)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    return cam


def render_to(out_path: Path):
    bpy.context.scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    print("RENDERED", out_path.name)


def new_stage(samples=48, res_x=1920, res_y=1080, sun_elev=40.0, sun_az=32.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_cycles(samples=samples, res_x=res_x, res_y=res_y)
    setup_neutral_daylight(sun_elev_deg=sun_elev, sun_az_deg=sun_az)
    add_studio_ground()


def verify_library_integrity():
    """Reopen campus_foliage_library.blend directly to verify every gate independently."""
    bpy.ops.wm.open_mainfile(filepath=str(LIB_PATH))
    asset_cols = [c for c in bpy.data.collections if c.asset_data is not None]
    missing_pack = [i.name for i in bpy.data.images if not i.packed_file]
    z_violations = []
    lod_violations = []
    table = []

    for c in sorted(asset_cols, key=lambda x: x.name):
        fc = sum(len(o.data.polygons) for o in c.all_objects if o.type == "MESH")
        corners = []
        for o in c.all_objects:
            if o.type == "MESH":
                corners.extend(o.matrix_world @ Vector(b) for b in o.bound_box)
        min_z = min(p.z for p in corners) if corners else 0.0
        max_z = max(p.z for p in corners) if corners else 0.0
        if abs(min_z) > 0.01:
            z_violations.append((c.name, round(min_z, 4)))
        if c.name.startswith("Tree_") and c.name.endswith(("_LOD0", "_LOD1", "_LOD2")):
            lod = c.name.rsplit("_", 1)[-1]
            lo, hi = {"LOD0": (20000, 45000), "LOD1": (5000, 15000), "LOD2": (1000, 3000)}[lod]
            if not (lo <= fc <= hi):
                lod_violations.append((c.name, fc, lo, hi))
        table.append({
            "name": c.name,
            "family": c.get("species_family", ""),
            "lod": c.get("lod", ""),
            "faces": fc,
            "min_z": round(min_z, 4),
            "height_m": round(max_z - min_z, 2),
            "bounds_xyz_m": c.get("asset_bounds_xyz_m", ""),
        })

    sha = hashlib.sha256(LIB_PATH.read_bytes()).hexdigest()
    qa = {
        "blend_path": str(LIB_PATH),
        "size_mb": round(LIB_PATH.stat().st_size / (1024 * 1024), 2),
        "sha256": sha,
        "asset_collections": len(asset_cols),
        "packed_images": sum(bool(i.packed_file) for i in bpy.data.images),
        "total_images": len(bpy.data.images),
        "missing_packed_images": missing_pack,
        "z_origin_violations": z_violations,
        "lod_budget_violations": lod_violations,
        "table": table,
    }
    (AUDIT_DIR / "qa_verification.json").write_text(json.dumps(qa, indent=2), encoding="utf-8")
    print(f"QA_SUMMARY assets={qa['asset_collections']} size={qa['size_mb']}MB "
          f"packed={qa['packed_images']}/{qa['total_images']} "
          f"z_err={len(z_violations)} lod_err={len(lod_violations)} sha256={sha[:16]}")
    if missing_pack or z_violations or lod_violations:
        raise RuntimeError(f"QA FAILED: pack={missing_pack} z={z_violations} lod={lod_violations}")
    return qa


def main():
    verify_library_integrity()

    # -------------------------------------------------------------------------
    # RENDER 1: Full 15-Species Lineup (LOD1) with 1.8m Human Scale Reference
    # -------------------------------------------------------------------------
    new_stage(samples=48, res_x=2400, res_y=1150, sun_elev=38.0, sun_az=148.0)
    back_row = [
        "Tree_Oak_Red_A_LOD1", "Tree_Oak_Red_B_LOD1",
        "Tree_Maple_Sugar_A_LOD1", "Tree_Maple_Sugar_B_LOD1",
        "Tree_Sycamore_LOD1", "Tree_Elm_LOD1",
        "Tree_Pine_White_LOD1", "Tree_Spruce_Norway_LOD1",
    ]
    front_row = [
        "Tree_HoneyLocust_A_LOD1", "Tree_HoneyLocust_B_LOD1",
        "Tree_Ginkgo_LOD1", "Tree_Crabapple_LOD1",
        "Tree_Redbud_LOD1", "Tree_Serviceberry_LOD1",
        "Tree_Arborvitae_LOD1",
    ]
    cols = link_collections(back_row + front_row)
    for i, n in enumerate(back_row):
        x = (i - 3.5) * 13.0
        place_instance(cols[n], loc=(x, 14.0, 0.0), rot_z=0.3 * i)
    for i, n in enumerate(front_row):
        x = (i - 3.0) * 12.0
        place_instance(cols[n], loc=(x, -4.0, 0.0), rot_z=0.4 * i)
    add_human_scale_ref(location=(0.0, -11.5, 0.0))
    make_camera(loc=(0.0, -118.0, 14.5), target=(0.0, 4.0, 7.6), lens=42.0)
    render_to(AUDIT_DIR / "01_full_species_lineup_lod1.png")

    # -------------------------------------------------------------------------
    # RENDER 2: LOD0 vs LOD1 vs LOD2 Side-by-Side Comparison (Oak, Sycamore, Spruce)
    # -------------------------------------------------------------------------
    new_stage(samples=52, res_x=2400, res_y=1100, sun_elev=38.0, sun_az=150.0)
    lod_trios = [
        ("Tree_Oak_Red_A", -18.0),
        ("Tree_Sycamore", 0.0),
        ("Tree_Spruce_Norway", 18.0),
    ]
    need = [f"{b}_{l}" for b, _ in lod_trios for l in ("LOD0", "LOD1", "LOD2")]
    cols = link_collections(need)
    x_positions = [-54, -41, -28,   -11, 3, 17,   32, 41, 50]
    idx = 0
    for base, _ in lod_trios:
        for lod in ("LOD0", "LOD1", "LOD2"):
            place_instance(cols[f"{base}_{lod}"], loc=(x_positions[idx], 0.0, 0.0), rot_z=0.15)
            idx += 1
    add_human_scale_ref(location=(-19.5, -6.5, 0.0))
    make_camera(loc=(-2.0, -132.0, 11.8), target=(-2.0, 0.0, 8.2), lens=38.0)
    render_to(AUDIT_DIR / "02_lod0_lod1_lod2_comparison.png")

    # -------------------------------------------------------------------------
    # RENDER 3: Broadleaf & Mall/Street Trees Hero Catalog (LOD0)
    # -------------------------------------------------------------------------
    new_stage(samples=52, res_x=2400, res_y=1150, sun_elev=40.0, sun_az=148.0)
    broadleaf_6 = [
        "Tree_Oak_Red_A_LOD0", "Tree_Maple_Sugar_A_LOD0", "Tree_Sycamore_LOD0",
        "Tree_Elm_LOD0", "Tree_HoneyLocust_A_LOD0", "Tree_Ginkgo_LOD0",
    ]
    cols = link_collections(broadleaf_6)
    xs = [-35.0, -21.5, -6.5, 8.5, 22.5, 34.0]
    for x, n in zip(xs, broadleaf_6):
        place_instance(cols[n], loc=(x, 0.0, 0.0), rot_z=0.2)
    add_human_scale_ref(location=(1.0, -7.5, 0.0))
    make_camera(loc=(0.0, -96.0, 10.5), target=(0.0, 0.0, 8.2), lens=40.0)
    render_to(AUDIT_DIR / "03_broadleaf_mall_hero_lod0.png")

    # -------------------------------------------------------------------------
    # RENDER 4: Ornamentals & Conifers Catalog (LOD0) with 1.8m Human Scale
    # -------------------------------------------------------------------------
    new_stage(samples=52, res_x=2400, res_y=1150, sun_elev=40.0, sun_az=148.0)
    orn_con = [
        "Tree_Crabapple_LOD0", "Tree_Redbud_LOD0", "Tree_Serviceberry_LOD0",
        "Tree_Arborvitae_LOD0", "Tree_Pine_White_LOD0", "Tree_Spruce_Norway_LOD0",
    ]
    cols = link_collections(orn_con)
    xs = [-21.0, -13.5, -6.5, -1.2, 6.2, 15.8]
    for x, n in zip(xs, orn_con):
        place_instance(cols[n], loc=(x, 0.0, 0.0), rot_z=0.25)
    add_human_scale_ref(location=(-3.6, -4.0, 0.0))
    make_camera(loc=(-2.5, -54.0, 7.6), target=(-2.5, 0.0, 6.8), lens=42.0)
    render_to(AUDIT_DIR / "04_ornamentals_conifers_lod0.png")

    # -------------------------------------------------------------------------
    # RENDER 5: Shrubs, Hedges, Bioswale Plantings & Urban Tree Details Catalog
    # -------------------------------------------------------------------------
    new_stage(samples=56, res_x=2400, res_y=1300, sun_elev=44.0, sun_az=146.0)
    non_trees = [
        "Shrub_Boxwood_Hedge", "Shrub_Deciduous_A", "Shrub_Deciduous_B",
        "Shrub_Deciduous_C", "Shrub_Evergreen_A", "Shrub_Evergreen_B",
        "Bioswale_OrnamentalGrass_A", "Bioswale_OrnamentalGrass_B", "Bioswale_OrnamentalGrass_C",
        "Bioswale_Perennial_A", "Bioswale_Perennial_B", "Fern_Cluster",
        "Tree_MulchRing", "Tree_Grate_CastIron",
    ]
    cols = link_collections(non_trees)
    # Back row: 6 Shrubs & Boxwood Hedge (shown as 2-segment seamless hedge!)
    place_instance(cols["Shrub_Boxwood_Hedge"], loc=(-6.0, 2.3, 0.0))
    place_instance(cols["Shrub_Boxwood_Hedge"], loc=(-4.8, 2.3, 0.0))
    for i, n in enumerate(["Shrub_Deciduous_A", "Shrub_Deciduous_B", "Shrub_Deciduous_C",
                           "Shrub_Evergreen_A", "Shrub_Evergreen_B"]):
        place_instance(cols[n], loc=(-2.6 + i * 2.15, 2.3, 0.0))
    # Mid row: 6 Bioswale / Rain-Garden Plantings
    for i, n in enumerate(["Bioswale_OrnamentalGrass_A", "Bioswale_OrnamentalGrass_B",
                           "Bioswale_OrnamentalGrass_C", "Bioswale_Perennial_A",
                           "Bioswale_Perennial_B", "Fern_Cluster"]):
        place_instance(cols[n], loc=(-4.8 + i * 1.90, -0.4, 0.0))
    # Front row: Urban Tree Base Details (Mulch Ring + 1.5m x 1.5m Cast-Iron Grate) + Human Ref
    place_instance(cols["Tree_MulchRing"], loc=(-2.2, -2.8, 0.0))
    place_instance(cols["Tree_Grate_CastIron"], loc=(1.4, -2.8, 0.0))
    add_human_scale_ref(location=(4.8, -2.5, 0.0))
    make_camera(loc=(0.0, -15.5, 6.2), target=(0.0, 0.2, 0.7), lens=42.0)
    render_to(AUDIT_DIR / "05_shrubs_bioswale_details_catalog.png")

    # -------------------------------------------------------------------------
    # RENDER 6: Macro Close-Up — Sycamore Mottled Bark + Grate + Mulch + Foliage Detail
    # -------------------------------------------------------------------------
    new_stage(samples=64, res_x=2200, res_y=1200, sun_elev=36.0, sun_az=144.0)
    cols = link_collections([
        "Tree_Sycamore_LOD0", "Tree_MulchRing", "Tree_Grate_CastIron",
        "Tree_HoneyLocust_A_LOD0", "Tree_Redbud_LOD0",
        "Bioswale_Perennial_A", "Bioswale_Perennial_B", "Fern_Cluster",
    ])
    place_instance(cols["Tree_Sycamore_LOD0"], loc=(-2.1, 1.4, 0.0), rot_z=0.6)
    place_instance(cols["Tree_MulchRing"], loc=(-2.1, 1.4, 0.0))
    place_instance(cols["Tree_HoneyLocust_A_LOD0"], loc=(1.9, 0.8, 0.0), rot_z=1.1)
    place_instance(cols["Tree_Grate_CastIron"], loc=(1.9, 0.8, 0.0))
    place_instance(cols["Tree_Redbud_LOD0"], loc=(0.0, 3.8, 0.0), rot_z=0.3)
    place_instance(cols["Bioswale_Perennial_A"], loc=(-0.9, -0.6, 0.0))
    place_instance(cols["Bioswale_Perennial_B"], loc=(0.0, -0.7, 0.0))
    place_instance(cols["Fern_Cluster"], loc=(0.8, -0.6, 0.0))
    make_camera(loc=(0.0, -6.8, 2.0), target=(0.0, 0.9, 1.5), lens=36.0)
    render_to(AUDIT_DIR / "06_macro_bark_grate_foliage_closeup.png")

    # -------------------------------------------------------------------------
    # RENDER 7: Canopy Macro Close-Up — Leaf Shapes, Venation & Sunlit Translucency
    # -------------------------------------------------------------------------
    new_stage(samples=64, res_x=2200, res_y=1200, sun_elev=32.0, sun_az=35.0)
    cols = link_collections([
        "Tree_Oak_Red_A_LOD0", "Tree_Maple_Sugar_A_LOD0",
        "Tree_HoneyLocust_A_LOD0", "Tree_Ginkgo_LOD0",
    ])
    place_instance(cols["Tree_Oak_Red_A_LOD0"], loc=(-5.8, 0.0, 0.0))
    place_instance(cols["Tree_Maple_Sugar_A_LOD0"], loc=(-1.6, 1.2, 0.0))
    place_instance(cols["Tree_HoneyLocust_A_LOD0"], loc=(2.4, 0.5, 0.0))
    place_instance(cols["Tree_Ginkgo_LOD0"], loc=(5.8, 0.2, 0.0))
    make_camera(loc=(0.0, -11.5, 5.8), target=(0.0, 0.5, 6.2), lens=50.0)
    render_to(AUDIT_DIR / "07_canopy_leaf_translucency_closeup.png")

    # -------------------------------------------------------------------------
    # RENDER 8: Purdue Campus Mall & Bioswale Linked-Instance Vignette
    # -------------------------------------------------------------------------
    new_stage(samples=60, res_x=2200, res_y=1200, sun_elev=38.0, sun_az=145.0)
    # Replace studio gray ground with calibrated Midwest lawn + Purdue architectural walkway strip!
    bpy.data.objects.remove(bpy.data.objects["StudioGround"], do_unlink=True)
    add_studio_ground(size=300.0, color=(0.11, 0.23, 0.055), rough=0.92)  # lush Midwest campus turf
    # Clean concrete promenade strip + red brick accent edge
    def add_pad(name, x0, x1, y0, y1, z, col, rough=0.80):
        bm = bmesh.new()
        bm.faces.new([bm.verts.new((x0, y0, z)), bm.verts.new((x1, y0, z)),
                      bm.verts.new((x1, y1, z)), bm.verts.new((x0, y1, z))])
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        m = bpy.data.materials.new(name + "_M"); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1.0); b.inputs["Roughness"].default_value = rough
        me.materials.append(m)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    add_pad("PlazaConcrete", -3.2, 3.2, -30.0, 60.0, 0.004, (0.44, 0.42, 0.39), 0.84)
    add_pad("BrickBorderL", -3.8, -3.2, -30.0, 60.0, 0.005, (0.28, 0.11, 0.08), 0.82)
    add_pad("BrickBorderR", 3.2, 3.8, -30.0, 60.0, 0.005, (0.28, 0.11, 0.08), 0.82)

    vig_cols = link_collections([
        "Tree_Oak_Red_A_LOD1", "Tree_Oak_Red_B_LOD1", "Tree_Maple_Sugar_A_LOD1",
        "Tree_Sycamore_LOD0", "Tree_Elm_LOD1", "Tree_HoneyLocust_A_LOD0", "Tree_Ginkgo_LOD1",
        "Tree_Redbud_LOD1", "Tree_Serviceberry_LOD1", "Tree_Pine_White_LOD1", "Tree_Spruce_Norway_LOD1",
        "Shrub_Boxwood_Hedge", "Shrub_Deciduous_B", "Shrub_Deciduous_C",
        "Bioswale_OrnamentalGrass_A", "Bioswale_OrnamentalGrass_B", "Bioswale_Perennial_A",
        "Bioswale_Perennial_B", "Fern_Cluster", "Tree_MulchRing", "Tree_Grate_CastIron",
    ])
    # Mall promenade Honey Locusts in cast-iron grates
    for y in (2.0, 14.0):
        place_instance(vig_cols["Tree_HoneyLocust_A_LOD0"], loc=(-2.2, y, 0.0), rot_z=y * 0.4)
        place_instance(vig_cols["Tree_Grate_CastIron"], loc=(-2.2, y, 0.006))
        place_instance(vig_cols["Tree_Ginkgo_LOD1"], loc=(2.2, y + 4.0, 0.0), rot_z=y * 0.7)
        place_instance(vig_cols["Tree_Grate_CastIron"], loc=(2.2, y + 4.0, 0.006))
    # Mature campus lawn canopy trees in mulch rings
    for cname, xy, sc, rz in [
        ("Tree_Sycamore_LOD0", (-11.5, 16.0), 1.0, 0.5),
        ("Tree_Oak_Red_A_LOD1", (11.0, 12.0), 1.0, 1.2),
        ("Tree_Maple_Sugar_A_LOD1", (-14.0, 30.0), 0.96, 2.1),
        ("Tree_Elm_LOD1", (13.0, 28.0), 1.0, 0.8),
        ("Tree_Oak_Red_B_LOD1", (-4.5, 34.0), 1.04, 1.9),
        ("Tree_Pine_White_LOD1", (19.0, 22.0), 1.0, 0.4),
        ("Tree_Spruce_Norway_LOD1", (-20.0, 24.0), 1.0, 1.0),
        ("Tree_Redbud_LOD1", (-7.2, 6.5), 0.95, 0.9),
        ("Tree_Serviceberry_LOD1", (6.8, 5.0), 1.0, 1.6),
    ]:
        place_instance(vig_cols[cname], loc=(xy[0], xy[1], 0.0), rot_z=rz, scale=sc)
        place_instance(vig_cols["Tree_MulchRing"], loc=(xy[0], xy[1], 0.002))
    # Boxwood hedge border & flowering rain-garden bioswale bed along walkway
    for k in range(5):
        place_instance(vig_cols["Shrub_Boxwood_Hedge"], loc=(4.8, 0.0 + k * 1.18, 0.0), rot_z=math.pi * 0.5)
    for cname, xy in [
        ("Bioswale_OrnamentalGrass_A", (-5.0, 1.0)), ("Bioswale_Perennial_A", (-4.6, 2.1)),
        ("Bioswale_Perennial_B", (-5.4, 3.0)), ("Bioswale_OrnamentalGrass_B", (-4.7, 4.1)),
        ("Fern_Cluster", (-5.5, 5.2)), ("Bioswale_Perennial_A", (-4.6, 6.2)),
        ("Shrub_Deciduous_C", (-6.2, 3.4)), ("Shrub_Deciduous_B", (6.2, 1.8)),
    ]:
        place_instance(vig_cols[cname], loc=(xy[0], xy[1], 0.0), rot_z=xy[1] * 0.8)
    add_human_scale_ref(location=(0.6, 3.5, 0.0))
    make_camera(loc=(0.0, -18.0, 4.4), target=(0.0, 14.0, 5.4), lens=32.0)
    render_to(AUDIT_DIR / "08_purdue_campus_grove_vignette.png")

    print("ALL_AUDIT_RENDERS_COMPLETE")


if __name__ == "__main__":
    main()
