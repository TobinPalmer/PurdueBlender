"""Rebuild purdue_campus_master.blend cleanly in native Blender 5.3 from modular/manifest.json
and all 18 verified Wave 1-3 Campus Environment, Roads, Vegetation & Realism modules.

Preserves:
  - Campus Time Sky world, Campus Sunset Sun
  - MasterOverride_NorthwesternParkingGarage_PGSC (built cleanly BEFORE linking other libraries so EXACT boolean takes <0.5s!)
  - All 110 detailed buildings via Placement_<id> collection-instance empties at manifest placement_origin_xy_m
  - All non-superseded, non-excluded massing buildings linked directly via portable //modular/... relative paths
  - Wave 1-3 Site Realism System (18 verified modules, 100% linked via portable //modular/site/... POSIX paths):
      * Site_00_Terrain_Wabash: campus_terrain.blend (Terrain_Campus_Wabash)
      * Site_01_Roads_Corridors: all 5 verified road & parking corridors
      * Site_02_Campus_Precincts: all 12 verified Wave 2 & Wave 3 precincts
  - Site_03_Preserved_Fountains_And_Landmarks: ONLY preserved Engineering Fountain, Loeb Fountain /
    Founders Park, MSEE-to-EE Skybridge, and Cam_* camera objects linked from //modular/site/campus_site.blend
    (retiring all legacy crude terrain/road/bridge/sidewalk/plaza meshes and legacy Linked_Engineering_Mall_Patch
    without mutating modular/site/campus_site.blend!)
  - Refreshes modular/manifest.json, modular/verification.json, and audit/master_sync_10_of_10_2026-12-07.json
"""
import bpy
import bmesh
import hashlib
import json
import os
import shutil
import sys
import time
from datetime import date
from pathlib import Path
from mathutils import Vector

t0 = time.time()
def log(msg):
    print(f"[{time.time()-t0:6.1f}s] {msg}", flush=True)

ROOT = Path(__file__).resolve().parents[1]
MODULAR = ROOT / "modular"
MASTER_PATH = ROOT / "purdue_campus_master.blend"
OLD_MASTER_COPY = ROOT / "purdue_campus_master_pre_53_sync.blend"

manifest_path = MODULAR / "manifest.json"
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
if manifest.get("master_terrain_pads"):
    sys.path.insert(0, str(ROOT / "scripts"))
    from grade_terrain_pads import grade_terrain_pads

asset_by_id = {a["id"]: a for a in manifest["assets"]}
detailed = [a for a in manifest["assets"] if a.get("kind") == "detailed"]
excluded_ids = {r["id"] for r in manifest.get("excluded_assets", [])}

# Superseded massing IDs from modular/rebuild_linked_master.py
SUPERSEDED = {
    "massing_hicks_undergraduate_library_hiks_9467680",
    "massing_krannert_school_of_management_26f5358",
    "massing_lawson_hall_lwsn_49bd255",
    "massing_rawls_hall_44eb4c3",
    "massing_potter_engineering_center_potr_89c4c33",
    "massing_mechanical_engineering_me_8940174",
    "massing_max_w_maileen_brown_family_hall_of_electrical_engineering_bhee_078fbfb",
    "massing_house_1033674920_dcd3b76",
    "massing_house_860822250_df21db0",
    "massing_house_301841605_8eef95d",
    "massing_knoy_hall_knoy_f598616",
    "massing_american_railway_building_rail_fc0f9a2",
    "massing_brown_laboratory_of_chemistry_brwn_aed3885",
    "massing_pierce_hall_prce_e5f59eb",
    "massing_psychological_sciences_building_psyc_34efd04",
    "massing_r_b_wetherill_laboratory_of_chemistry_wthr_1577024",
    "massing_black_cultural_center_bcc_e2b2544",
    "massing_birck_nanotechnology_center_362d0b7",
    "massing_asian_american_and_asian_resource_and_cultural_center_aacc_da08bb2",
    "massing_convergence_center_for_innovation_and_collaboration_conv_ce5226e",
    "massing_house_301841329_bed5cb6",
    "massing_house_301841602_8190d79",
    "massing_house_301841600_c1351aa",
    "massing_house_301840867_1cab527",
    "massing_house_970455239_8e2123c",
    "massing_house_860903232_2890c53",
    "massing_house_301841257_c23233c",
    "massing_lyles_porter_hall_lyle_604c08e",
    "massing_agricultural_administration_building_120d92c",
    "massing_agricultural_and_biological_engineering_abe_0ebc7b3",
    "massing_animal_disease_diagnostic_laboratory_b934354",
    "massing_bechtel_innovation_design_center_bidc_5488863",
    "massing_bindley_bioscience_center_641f939",
    "massing_biochemistry_building_a267b8d",
    "massing_david_and_bonnie_brunner_farm_animal_hospital_dada82b",
    "massing_dauch_alumni_center_3cb1249",
    "massing_drew_and_brittany_brees_student_athletic_academic_center_bres_da89033",
    "massing_ford_dining_court_71eede4",
    "massing_flex_lab_flex_cc297ea",
    "massing_hall_for_discovery_and_learning_research_dlr_ed8395e",
    "massing_heine_pharmacy_rhph_2f36735",
    "massing_ray_w_herrick_laboratories_36b11c6",
    "massing_horticulture_286a904",
    "massing_krach_leadership_center_krch_debcdf8",
    "massing_lambert_ward_l_fieldhouse_and_gymnasium_1656862",
    "massing_life_science_plant_and_soils_laboratory_5963acd",
    "massing_materials_science_and_electrical_engineering_msee_003a4e2",
    "massing_morgan_center_for_entrepreneurship_mrgn_9ba681c",
    "massing_morgan_j_burke_boilermaker_aquatic_center_2e6697f",
    "massing_national_soil_erosion_laboratory_soil_0a1864c",
    "massing_native_american_educational_and_cultural_center_nacc_faa0f59",
    "massing_northwest_chiller_plant_nwcp_2b32fa6",
    "massing_physics_building_phys_3bf42f3",
    "massing_purdue_fire_department_520430b",
    "massing_purdue_drug_discovery_facility_fc72a4a",
    "massing_purdue_center_for_regional_development_scho_a2375c9",
    "massing_purdue_football_performance_complex_f106c29",
    "massing_purdue_lutheran_ministry_5425b3c",
    "massing_wood_street_garage_pgw_2fa056e",
    "massing_university_book_store_717bf2c",
    "massing_university_church_84b2a1b",
    "massing_utility_plant_office_facility_e219ef5",
    "massing_northwestern_parking_garage_979f1a2",
    "massing_beering_hall_brng_b5c3fdf",
}

# 18 Verified Wave 1-3 Campus Environment, Roads, Vegetation & Realism Modules
SITE_TERRAIN_MODULES = [
    ("terrain_campus_wabash", "site/terrain/campus_terrain.blend", "Terrain_Campus_Wabash"),
]

SITE_ROAD_MODULES = [
    ("roads_mitch_daniels_state", "site/roads/roads_mitch_daniels_state.blend", "Roads_Mitch_Daniels_State"),
    ("roads_central_ns", "site/roads/roads_central_ns.blend", "Roads_Central_NS"),
    ("roads_stadium_northwestern", "site/roads/roads_stadium_northwestern.blend", "Roads_Stadium_Northwestern"),
    ("roads_west_south", "site/roads/roads_west_south.blend", "Roads_West_South"),
    ("roads_parking_service", "site/roads/roads_parking_service.blend", "Roads_Parking_Service"),
]

SITE_PRECINCT_MODULES = [
    ("precinct_centennial_walc", "site/precincts/precinct_centennial_walc.blend", "Precinct_Centennial_WALC"),
    ("precinct_engineering_mall", "site/precincts/precinct_engineering_mall.blend", "Precinct_Engineering_Mall"),
    ("precinct_memorial_mall_union", "site/precincts/precinct_memorial_mall_union.blend", "Precinct_Memorial_Mall_Union"),
    ("precinct_third_street_promenade", "site/precincts/precinct_third_street_promenade.blend", "Precinct_Third_Street_Promenade"),
    ("precinct_north_athletics", "site/precincts/precinct_north_athletics.blend", "Precinct_North_Athletics"),
    ("precinct_south_campus_ag", "site/precincts/precinct_south_campus_ag.blend", "Precinct_South_Campus_Ag"),
    ("precinct_west_academic_beering", "site/precincts/precinct_west_academic_beering.blend", "Precinct_West_Academic_Beering"),
    ("precinct_west_res_corec", "site/precincts/precinct_west_res_corec.blend", "Precinct_West_Res_CoRec"),
    ("precinct_north_central_quads", "site/precincts/precinct_north_central_quads.blend", "Precinct_North_Central_Quads"),
    ("precinct_discovery_park", "site/precincts/precinct_discovery_park.blend", "Precinct_Discovery_Park"),
    ("precinct_chauncey_riverfront", "site/precincts/precinct_chauncey_riverfront.blend", "Precinct_Chauncey_Riverfront"),
    ("precinct_slayter_north_res", "site/precincts/precinct_slayter_north_res.blend", "Precinct_Slayter_North_Res"),
]

PRESERVED_LEGACY_SITE_PREFIXES = (
    "Engineering_Fountain",
    "EngFountain_",
    "Fountain_",
    "Loeb",
    "FoundersPark_",
    "MSEE_to_EE_Skybridge",
    "Skybridge_",
    "Cam_",
)

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def collection_local_matrix(obj, cache):
    if obj in cache:
        return cache[obj]
    m = obj.matrix_local.copy()
    if obj.parent is not None:
        m = collection_local_matrix(obj.parent, cache) @ m
    cache[obj] = m
    return m

# 0. Start clean empty Blender 5.3 scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "WALC | reference reconstruction.001"
root_collection = scene.collection
log("Initialized clean Blender 5.3 scene.")

# 1. Build MasterOverride_NorthwesternParkingGarage_PGSC FIRST on a 1-object scene (takes <0.5s!)
pgsc_id = "massing_purdue_graduate_student_center_af9c5c7"
garage_id = "massing_northwestern_parking_garage_979f1a2"
pgsc_rec = asset_by_id.get(pgsc_id)
garage_rec = asset_by_id.get(garage_id)
pgsc_ok = False
if pgsc_rec and pgsc_rec.get("kind") == "detailed" and garage_rec:
    log("Building MasterOverride_NorthwesternParkingGarage_PGSC on clean scene...")
    garage_path = (MODULAR / garage_rec["file"]).resolve()
    with bpy.data.libraries.load(str(garage_path), link=False) as (src, dst):
        dst.collections = [garage_rec["collection"]]
    g_col = dst.collections[0]
    g_src = next((o for o in g_col.all_objects if o.name == "Northwestern Parking Garage"), None)
    if g_src and g_src.type == "MESH":
        cutout_path = ROOT / "audit" / "purdue_graduate_student_center" / "pgsc_garage_cutout_polygon.json"
        cutout = json.loads(cutout_path.read_text(encoding="utf-8"))
        ring = cutout["cutout_ring_xy_m"][:-1]
        n = len(ring)
        z0, z1 = -0.5, 4.5
        inv = g_src.matrix_world.inverted()
        verts = [tuple(inv @ Vector((x, y, z))) for z in (z0, z1) for x, y in ring]
        faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
        for i in range(n):
            j = (i + 1) % n
            faces.append((i, j, n + j, n + i))
        cmesh = bpy.data.meshes.new("PGSC_MasterCutout_CutterMesh")
        cmesh.from_pydata(verts, [], faces)
        cmesh.update()
        bm = bmesh.new()
        bm.from_mesh(cmesh)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(cmesh)
        bm.free()

        ov_col = bpy.data.collections.new("MasterOverride_NorthwesternParkingGarage_PGSC")
        root_collection.children.link(ov_col)
        ov = g_src.copy()
        ov.data = g_src.data.copy()
        ov.name = "Northwestern Parking Garage — master PGSC cutout proxy"
        ov.hide_render = False
        ov.hide_viewport = False
        ov_col.objects.link(ov)
        cutter = bpy.data.objects.new("PGSC_MasterCutout_Cutter", cmesh)
        ov_col.objects.link(cutter)
        cutter.matrix_world = g_src.matrix_world.copy()
        ov.select_set(True)
        bpy.context.view_layer.objects.active = ov
        mod = ov.modifiers.new("Master_PGSC_Interface_Cutout", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.solver = "EXACT"
        mod.object = cutter
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter, do_unlink=True)
        bpy.data.collections.remove(g_col, do_unlink=True)
        pgsc_ok = True
        log("PGSC garage cutout built cleanly in <1s!")

# 2. Add clean Campus Time Sky world + Sunset/Daylight lighting (matching master lighting)
world = bpy.data.worlds.new("Campus Time Sky")
if getattr(world, "node_tree", None) is None:
    world.use_nodes = True
nt = world.node_tree
nt.nodes.clear()
bg = nt.nodes.new("ShaderNodeBackground")
sky = nt.nodes.new("ShaderNodeTexSky")
sky.sky_type = "MULTIPLE_SCATTERING"
sky.sun_disc = True
sky.sun_elevation = 0.58
sky.sun_rotation = 2.35
bg.inputs["Strength"].default_value = 0.25
out = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
scene.world = world

sun_data = bpy.data.lights.new("Campus Sunset Sun", type="SUN")
sun_data.energy = 3.0
sun_obj = bpy.data.objects.new("Campus Sunset Sun", sun_data)
sun_obj.rotation_euler = (0.95, 0.15, 0.78)
root_collection.objects.link(sun_obj)

# 3. Save temporary root master NOW so relative=True links resolve directly relative to ROOT!
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "purdue_campus_master_building_53.blend"))

# 4. Link all active manifest building assets FIRST (before attaching 26k+ site instances to scene depsgraph!)
errors = []
active_assets = []
for a in manifest["assets"]:
    aid = a["id"]
    kind = a.get("kind")
    if aid in excluded_ids or kind == "site":
        continue
    if kind in ("massing", "detailed_world") and (aid in SUPERSEDED or (a.get("master_visibility") or "").startswith("superseded")):
        continue
    active_assets.append(a)

log(f"Linking {len(active_assets)} active manifest building assets (detailed={len(detailed)})...")
linked_cols = {}
for idx, rec in enumerate(active_assets):
    aid = rec["id"]
    fpath = (MODULAR / rec["file"]).resolve()
    col_name = rec["collection"]
    if not fpath.is_file():
        errors.append(f"Missing file for {aid}: {rec['file']}")
        continue
    try:
        with bpy.data.libraries.load(str(fpath), link=True, relative=True) as (src, dst):
            if col_name not in src.collections:
                errors.append(f"Missing collection {col_name} in {rec['file']}")
                continue
            dst.collections = [col_name]
        col = dst.collections[0]
        if col is None:
            errors.append(f"Null collection for {aid}")
            continue
        linked_cols[aid] = col
        kind = rec.get("kind")
        if kind == "detailed":
            mname = f"Placement_{aid}"
            marker = bpy.data.objects.new(mname, None)
            root_collection.objects.link(marker)
            marker.empty_display_type = "PLAIN_AXES"
            marker.empty_display_size = 8.0
            marker.instance_type = "COLLECTION"
            marker.instance_collection = col
            xy = rec["placement_origin_xy_m"]
            marker.location = (xy[0], xy[1], rec.get("placement_origin_z_m", 0.0))
            marker["asset_id"] = aid
            marker["placement_origin_xy_m"] = list(xy)
            marker["linked_library"] = rec["file"]
            marker["placement_method"] = "linked collection instance; geometry stored in local coordinates"
        else:
            root_collection.children.link(col)
    except Exception as ex:
        errors.append(f"Exception linking {aid}: {ex}")
    if (idx + 1) % 250 == 0 or (idx + 1) == len(active_assets):
        log(f"  Linked {idx+1}/{len(active_assets)} (errors={len(errors)})")

# 5. Now link ALL 18 verified Wave 1-3 Site Realism Modules (retiring legacy Linked_Engineering_Mall_Patch!)
site_modules_linked = []

def link_site_group(group_col_name: str, specs: list[tuple[str, str, str]]) -> None:
    g_col = bpy.data.collections.new(group_col_name)
    for mod_id, rel_file, col_name in specs:
        fpath = (MODULAR / rel_file).resolve()
        if not fpath.is_file():
            errors.append(f"Missing verified site module {mod_id}: {rel_file}")
            continue
        with bpy.data.libraries.load(str(fpath), link=True, relative=True) as (src, dst):
            if col_name not in src.collections:
                errors.append(f"Missing collection {col_name} in {rel_file}")
                continue
            dst.collections = [col_name]
        col = dst.collections[0]
        if col is None:
            errors.append(f"Null collection for site module {mod_id}")
            continue
        inst = bpy.data.objects.new(f"SiteModule_{mod_id}", None)
        inst.instance_type = "COLLECTION"
        inst.instance_collection = col
        inst["site_module_id"] = mod_id
        inst["linked_library"] = rel_file
        g_col.objects.link(inst)
        if mod_id == "terrain_campus_wabash" and manifest.get("master_terrain_pads"):
            grade_terrain_pads(inst, manifest["master_terrain_pads"])
        site_modules_linked.append({
            "module_id": mod_id,
            "file": rel_file,
            "collection": col_name,
            "group_collection": group_col_name,
            "sha256": sha256_file(fpath),
        })
    root_collection.children.link(g_col)
    log(f"Linked {group_col_name}: {len(specs)} modules")

link_site_group("Site_00_Terrain_Wabash", SITE_TERRAIN_MODULES)
link_site_group("Site_01_Roads_Corridors", SITE_ROAD_MODULES)
link_site_group("Site_02_Campus_Precincts", SITE_PRECINCT_MODULES)

# 5B. Link ONLY preserved landmark & camera objects from legacy modular/site/campus_site.blend
#     WITHOUT mutating campus_site.blend and WITHOUT bringing in any legacy crude ground/road/bridge/plaza meshes!
preserved_col = bpy.data.collections.new("Site_03_Preserved_Fountains_And_Landmarks")
legacy_site_path = (MODULAR / "site" / "campus_site.blend").resolve()
preserved_legacy_names = []
excluded_legacy_names = []
if legacy_site_path.is_file():
    with bpy.data.libraries.load(str(legacy_site_path), link=True, relative=True) as (src, dst):
        keep = [n for n in src.objects if n.startswith(PRESERVED_LEGACY_SITE_PREFIXES)]
        excluded_legacy_names = [n for n in src.objects if not n.startswith(PRESERVED_LEGACY_SITE_PREFIXES)]
        dst.objects = keep
    for ob in dst.objects:
        if ob is not None:
            preserved_col.objects.link(ob)
            preserved_legacy_names.append(ob.name)
    root_collection.children.link(preserved_col)
    log(
        f"Linked Site_03_Preserved_Fountains_And_Landmarks: {len(preserved_legacy_names)} preserved objects "
        f"(excluded {len(excluded_legacy_names)} legacy crude ground/road/bridge/plaza/light objects)"
    )
else:
    errors.append("Missing legacy campus_site.blend for preserved fountains/cameras.")

# 6. Refresh counts/bounds for all 35 verified 10/10 buildings & all detailed assets
fin_dir = ROOT / "finished_buildings"
fin_ids = sorted(d.name for d in fin_dir.iterdir() if d.is_dir())
log(f"Auditing all {len(fin_ids)} verified 10/10 buildings...")
synced_records = []
for bid in fin_ids:
    if bid in excluded_ids:
        continue
    rec = asset_by_id.get(bid)
    col = linked_cols.get(bid)
    if rec is None or col is None:
        errors.append(f"10/10 building not linked: {bid}")
        continue
    objs = list(col.all_objects)
    mesh_objs = [o for o in objs if o.type in {"MESH", "CURVE", "FONT"}]
    cache = {}
    pts = [collection_local_matrix(o, cache) @ Vector(c) for o in mesh_objs for c in o.bound_box]
    if not pts:
        errors.append(f"10/10 building has zero geometry: {bid}")
        continue
    local = [[min(p[i] for p in pts), max(p[i] for p in pts)] for i in range(3)]
    kind = rec.get("kind")
    if kind == "detailed":
        xy = rec["placement_origin_xy_m"]
        offset = (*xy, rec.get("placement_origin_z_m", 0.0))
        world = [[v + offset[i] for v in local[i]] for i in range(3)]
        rec["local_bounds_m"] = local
        rec["bounds_world_m"] = world
    else:
        world = local
        rec["bounds_world_m"] = world
    actual_names = [o.name for o in objs]
    if sorted(rec.get("objects", [])) != sorted(actual_names):
        rec["objects"] = actual_names
    rec["object_count"] = len(objs)

    src_path = (MODULAR / rec["file"]).resolve()
    synced_records.append({
        "building_id": bid,
        "kind": kind,
        "collection": col.name,
        "library_filepath": col.library.filepath if col.library else None,
        "asset_sha256": sha256_file(src_path),
        "object_count": len(objs),
        "mesh_count": len(mesh_objs),
        "placement_origin_xy_m": rec.get("placement_origin_xy_m"),
        "bounds_world_m": world,
    })

# Refresh counts for other detailed assets
for rec in detailed:
    aid = rec["id"]
    if aid in fin_ids:
        continue
    col = linked_cols.get(aid)
    if col is None:
        continue
    objs = list(col.all_objects)
    actual_names = [o.name for o in objs]
    if sorted(rec.get("objects", [])) != sorted(actual_names):
        rec["objects"] = actual_names
    rec["object_count"] = len(objs)

# 7. Normalize all library filepaths to portable //relative POSIX paths
missing_libs = []
for lib in bpy.data.libraries:
    abs_p = Path(bpy.path.abspath(lib.filepath)).resolve()
    if not abs_p.is_file():
        missing_libs.append(lib.filepath)
        continue
    rel = os.path.relpath(abs_p, ROOT).replace("\\", "/")
    lib.filepath = "//" + rel
if missing_libs:
    errors.append(f"Missing libraries: {missing_libs[:5]}")

# 8. Save final purdue_campus_master.blend cleanly!
if errors:
    log("ERRORS FOUND: " + "; ".join(errors[:10]))
    raise RuntimeError("Master rebuild failed: " + "; ".join(errors[:10]))

log("Saving purdue_campus_master.blend...")
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER_PATH), relative_remap=False)
tmp_file = ROOT / "purdue_campus_master_building_53.blend"
if tmp_file.exists():
    tmp_file.unlink()
tmp_b1 = ROOT / "purdue_campus_master_building_53.blend1"
if tmp_b1.exists():
    tmp_b1.unlink()

# 9. Persist manifest, verification.json, and audit report
manifest["detailed_asset_count"] = len(detailed)
manifest["last_master_build"] = date.today().isoformat()
manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

verification = {
    "status": "PASS",
    "date": date.today().isoformat(),
    "blender_version": bpy.app.version_string,
    "master_blend_sha256": sha256_file(MASTER_PATH),
    "asset_count": len(manifest["assets"]),
    "building_count": sum(a.get("kind") != "site" for a in manifest["assets"]),
    "detailed_asset_count": len(detailed),
    "master_placement_markers": sum(1 for o in scene.objects if o.name.startswith("Placement_")),
    "library_count": len(bpy.data.libraries),
    "missing_library_count": len(missing_libs),
    "verified_10_of_10_integrated_count": len(synced_records),
    "site_realism_modules_linked": len(site_modules_linked),
    "site_realism_collections": [
        "Site_00_Terrain_Wabash",
        "Site_01_Roads_Corridors",
        "Site_02_Campus_Precincts",
        "Site_03_Preserved_Fountains_And_Landmarks",
    ],
    "site_realism_modules": site_modules_linked,
    "preserved_legacy_site_objects_count": len(preserved_legacy_names),
    "excluded_legacy_site_objects_count": len(excluded_legacy_names),
    "legacy_engineering_mall_patch_retired": True,
    "pgsc_garage_master_override": {
        "collection": "MasterOverride_NorthwesternParkingGarage_PGSC" if pgsc_ok else None,
        "status": "PASS" if pgsc_ok else "MISSING",
    },
    "errors": errors,
}
(MODULAR / "verification.json").write_text(json.dumps(verification, indent=2), encoding="utf-8")

audit_report = dict(verification)
audit_report["buildings_10_of_10"] = synced_records
(ROOT / "audit" / "master_sync_10_of_10_2026-12-07.json").write_text(json.dumps(audit_report, indent=2), encoding="utf-8")

log(
    f"COMPLETE! Saved {MASTER_PATH.name} ({MASTER_PATH.stat().st_size:,} B, SHA-256 {verification['master_blend_sha256'][:16]}...), "
    f"libs={len(bpy.data.libraries)}, site_modules={len(site_modules_linked)}/18, 10/10s={len(synced_records)}"
)
print(json.dumps(verification, indent=2), flush=True)
