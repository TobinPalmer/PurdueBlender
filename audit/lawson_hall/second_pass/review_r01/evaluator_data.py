# evaluator_data.py - data for evaluator.py (lawson_hall r01, PRIMARY, exterior-only mode). Part 1: criteria and gates.
# Deduction points are exact decimal strings (summed with Fractions by evaluator.py).
R = 'audit/lawson_hall/second_pass/review_r01/'          # review folder (comparison sheets)
O = 'audit/lawson_hall/second_pass/r01/renders/'         # official sp_render set (verified pixel-identical on the reviewer's copy, see EVIDENCE)
S = 'audit/lawson_hall/second_pass/sources/'             # committed reference images
C = CACHE + '/own/'                                       # reviewer's own renders of the cache copy

THRESHOLD_APPROVAL = ("User (Rossen) /goal instruction, 2026-12-07: 'Follow the guidance of the agent.md file to figure out how to grade models ... "
                      "Don't stop until every Rossen assigned building gets a 10 out of 10, or the highest you can make, including the interior.' "
                      "Target 10/10; the AGENT.md user direction of 2026-11-03 sets 9.5/10 as the acceptance bar for this upgrade run; a building that "
                      "plateaus below 9.5 is finished as 'best achievable' (not accepted) per the same instruction.")

COV = 'Coverage gap: '
CRITERIA = {
 'windows_openings': {'label': 'Windows and openings', 'max': '3.0',
  'supported_by': ['GD-3-2 (gibraltar_design_se_2017.jpg)', 'cs_2006_movie_south_frontal.jpg', 'w23_commons + crops a-f', 'purdue_news_2006_lawson-ext.jpg',
                   'flickr_tim1522 2018', 'purdue_science_2024_entrance.jpg', 'cs_2006_dedication_terrace_door.jpg', 'lawson_1-3.PDF window marks'],
  'deductions': [
   {'points': '0.30', 'reason': 'South brick face L2 has 7 punched windows where every reference shows 6, and the rhythm is wrong: a ray scan of the model at z 7.2 finds 7 openings, each 1.0 m wide, centred at x -14.45, -12.25, -9.30, -6.35, -3.40, -0.45, +2.50 (2.2 m between the first two, then 2.95 m; the westernmost edge at x -14.95 is only ~0.6 m from the SW corner at -15.55). The references show 6 windows at x -13.42, -10.05, -6.73, -3.33, +0.08, +3.49 (3.38 m module, 1.58 m SW and 2.15 m SE corner piers).',
    'evidence': [S + 'gibraltar_design_se_2017.jpg', S + 'cs_2006_movie_south_frontal.jpg', S + 'w23_crop_b_south_L2L3.jpg', 'lawson_2.PDF offices 2116N-2116H (one window each)'],
    'view': [C + 'o_south_elev.png', R + 'cmp_06_south_face_movie.jpg', R + 'cmp_07_south_L2L3_w23.jpg', O + 'south.png', CACHE + '/rays2_out.json (ray scan S_z7.2)']},
   {'points': '0.10', 'reason': 'SE stone tower L3 opening is a 6-light window with a transom row and a sill at about z 11.06. The references show the Tolopka Terrace door: a glazed door with sidelights and a 6-light transom whose bottom sits on the terrace deck (about z 10.05), flanked by 2 sconces.',
    'evidence': [S + 'w23_crop_c_se_tower_terrace.jpg', S + 'cs_2006_dedication_terrace_door.jpg', S + 'gibraltar_design_se_2017.jpg'],
    'view': [C + 'o_south_elev.png', R + 'cmp_10_tower_opening.jpg', R + 'cmp_09_gd_tower_terrace.jpg']},
   {'points': '0.10', 'reason': 'SE main entrance is a flat, continuous ~10-bay storefront with a light transom row. The references show a central vestibule box projecting about 0.65 m [sidelight | double door | centre bay | double door | sidelight] with 4 transom lights above a door-head rail, flanked by 2 recessed wide single-pane windows with knee rails. The steps carry 4 full-flight rails plus a short centre loop (model: 2 centre rails).',
    'evidence': [S + 'purdue_news_2006_lawson-ext.jpg', S + 'purdue_science_2024_entrance.jpg', S + 'w23_crop_e_se_storefront_steps.jpg'],
    'view': [C + 'm_lawson_ext_fit.png', R + 'cmp_11_entrance_storefront.jpg', R + 'cmp_05_science_entrance.jpg']},
   {'points': '0.10', 'reason': 'East Commons curtain-wall grid: the model has 13 columns x 6 rows, 2 opaque spandrel strips and a 0.95 m sill on a stone base. The references show 10 curved bays (9 mullions) x 6 rows (5 thin transoms), no spandrel bands, and glass from a ~0.20 m grade curb.',
    'evidence': [S + 'purdue_news_2006_lawson-ext.jpg', S + 'gibraltar_design_se_2017.jpg', S + 'cs_2006_movie_se_wide.jpg', S + 'w23_crop_f_commons_edge.jpg', 'lawson_1-3.PDF east strip (9 mullion ticks)'],
    'view': [O + 'east.png', C + 'm_lawson_ext_fit.png', R + 'cmp_12_commons_curtain_wall.jpg', R + 'cmp_12b_commons_gd.jpg', C + 'o_east_elev.png', C + 'c_commons.png']},
   {'points': '0.15', 'reason': 'North face openings contradict the plans. L1 has 5 windows plus a door: the plan has 4 punched windows at x -5.45, -2.41, +0.57, +3.54 and no door, and NW corner office 1179 has no north window (model adds a window at x ~ -10.9 and a door at x ~ -0.9). L3 has 2 windows: the plan has only the wide 2-light corridor window at x +1.0..+4.2 (model adds a pair at x ~ -9.9). L2 (1 window) matches.',
    'evidence': ['lawson_1.PDF and lawson_3.PDF north strips (reviewer raster, cache plan_north.jpg)', 'facade_schedule.md North face (corrected counts)'],
    'view': [O + 'north.png', O + 'eye_north.png', C + 'o_north_elev.png', C + 'c_north.png']},
   {'points': '0.05', 'reason': 'West face: a full-height vertical slot window on the SW stair (about Y -23). The plans draw that stair wall solid with zero window marks on all three floors, unlike the NE stair.',
    'evidence': ['lawson_1-3.PDF west strip (reviewer raster, cache plan_west_S.jpg)', 'facade_schedule.md SW block west face'],
    'view': [O + 'west.png', C + 'o_west_elev.png']},
   {'points': '0.05', 'reason': 'NE stair tower east face: the full-height slot window is only ~0.5 m wide (ray scans E_z2.5, E_z7.2 and E_z12: glass at y 37.75..38.25 on all three levels) and almost disappears in the solved GD-3-2 camera. The reference shows a distinct dark slot about 1.0-1.3 m wide (dossier facade_schedule: ~1.3 m, z ~1.0-13.5).',
    'evidence': [S + 'gibraltar_design_se_2017.jpg', 'facade_schedule.md NE stair tower'],
    'view': [C + 'm_gd_fit.png', R + 'cmp_16_ne_corner_gd.jpg', C + 'o_east_elev.png', CACHE + '/rays2_out.json (ray scans E_z2.5, E_z7.2, E_z12)']},
   {'points': '0.25', 'reason': COV + 'the west elevation (~62 m + 23 m SW block) and the north elevation (~28 m) have no photograph. The model matches the plan counts on the west (L2 19, L3 19, L1 8 + blank core + porch doors + 7), but window type, sill/head heights, frames and porch/vestibule glazing cannot be confirmed, so those points are not supported.',
    'evidence': ['viewpoint_coverage.json faces.west_face_incl_porch_and_sw_entrance / north_face_incl_north_vestibule'],
    'view': [O + 'west.png', O + 'north.png', C + 'o_west_elev.png']},
  ]},
 'signature_architecture': {'label': 'Signature architecture', 'max': '2.5',
  'supported_by': ['purdue_news_2006_lawson-ext.jpg (matched camera)', 'GD-3-2 (matched camera)', 'w23_commons crops', 'cs_2006_movie_se_wide.jpg', 'cs_2006_dedication_terrace_rail.jpg'],
  'deductions': [
   {'points': '0.10', 'reason': 'Commons curtain wall: above the glass cap (z 15.30) the model carries a ~0.35 m brick parapet band (z 15.35-15.70) and a stone coping (15.75-15.85), about 0.55 m of masonry in all (ray scans V_y-10.4 and V_y-12.4). The references show the glass rising to a thin silver cap at about 15.45 m with no brick parapet, so the defining all-glass drum is lost at the top. (The spandrel strips and the grid are deducted under windows and openings, the glass colour under materials.)',
    'evidence': [S + 'purdue_news_2006_lawson-ext.jpg', S + 'gibraltar_design_se_2017.jpg', S + 'cs_2006_movie_se_wide.jpg', S + 'w23_crop_f_commons_edge.jpg'],
    'view': [C + 'm_lawson_ext_fit.png', O + 'east.png', R + 'cmp_12_commons_curtain_wall.jpg', C + 'c_commons.png', C + 'o_east_elev.png', CACHE + '/rays2_out.json (ray scans V_y-10.4, V_y-12.4)']},
   {'points': '0.15', 'reason': 'SE pavilion cornice and terrace parapet profile too heavy, and the guard rail is missing: a stepped multi-fascia stone crown (z 10.25-11.05, projecting ~0.2 m beyond the ashlar face) about twice the depth of the reference, which shows a slim moulded cornice with a flat coping (10.75 m) and a thin 2-rail silver tubular guard (11.15 m). The model has no guard at all (ray scan G finds nothing between the cornice top at 11.05 m and 11.7 m along the terrace diagonal). The pavilion therefore reads as a massive cream crown, and in the matched GD view it hides the tower L3 door band and sconces, which the reference shows fully above it. (The height datum error is deducted separately under proportions.)',
    'evidence': [S + 'gibraltar_design_se_2017.jpg', S + 'purdue_news_2006_lawson-ext.jpg', S + 'flickr_tim1522_49472634441_b.jpg', S + 'cs_2006_dedication_terrace_rail.jpg'],
    'view': [C + 'm_gd_fit.png', C + 'm_lawson_ext_fit.png', R + 'cmp_09_gd_tower_terrace.jpg', R + 'cmp_01_lawson_ext.jpg', R + 'cmp_15_pavilion_cornice_lounge.jpg', C + 'c_tower_terrace.png', CACHE + '/rays2_out.json (ray scan G)']},
   {'points': '0.05', 'reason': 'North entrance area invented: a ~0.9 m raised brick landing with steps and rails sits at x -3..+1 in front of a wall door. The LiDAR (24 returns at -0.08..+0.11 m) and the L1 plan (no exit door in the north wall) show a flush concrete-curbed areaway grate there. (The grey plates beside the L2/L3 corridor windows are interior floor slabs poking through the wall and are deducted under consistency, rule 7; the door itself is deducted under windows and openings.)',
    'evidence': ['indiana_lidar_2018 (dossier facade_schedule North L1)', 'lawson_1.PDF north strip', S + 'indiana_gio_2023_ortho_3in.jpg'],
    'view': [O + 'north.png', O + 'eye_north.png', C + 'o_north_elev.png', C + 'c_north.png']},
   {'points': '0.05', 'reason': 'L3 bow bay framed by a thick cream surround on the top and sides. The references show thin silver frames with the brick running directly above the bay (20 courses to the coping).',
    'evidence': [S + 'purdue_news_2006_lawson-ext.jpg', S + 'w23_crop_b_south_L2L3.jpg', S + 'gibraltar_design_se_2017.jpg'],
    'view': [C + 'm_lawson_ext_fit.png', C + 'o_south_elev.png', R + 'cmp_01_lawson_ext.jpg', R + 'cmp_07_south_L2L3_w23.jpg']},
   {'points': '0.10', 'reason': COV + 'no photograph of the west porch, the SW and north vestibules, the NE stair tower north wall or the north elevation, so their defining details are unsupported.',
    'evidence': ['viewpoint_coverage.json'], 'view': [O + 'northwest.png', O + 'west.png', O + 'north.png']},
  ]},
 'proportions_massing_roof': {'label': 'Proportions, massing and roof', 'max': '2.0',
  'supported_by': ['GIS footprint ring', 'indiana_lidar_2018 heights', 'indiana_gio_2023_ortho_3in.jpg', 'matched views m_lawson_ext_fit / m_gd_fit'],
  'deductions': [
   {'points': '0.05', 'reason': 'Roof detail: the 4 diamond drainage crickets on the east half of the main roof are not modelled (uniform flat deck).',
    'evidence': [S + 'indiana_gio_2023_ortho_3in.jpg'],
    'view': [O + 'roof.png', C + 'o_roof_top.png', R + 'cmp_13_roof.jpg', R + 'cmp_14_roof_footprint_overlay.jpg']},
   {'points': '0.05', 'reason': 'SE pavilion top datum too high against the L3 lounge window and the terrace: in the solved lawson-ext camera (rms 7.2 px) the model cornice top crosses the lounge 3114 4x2 window at about mid-height and hides its lower row, while the reference cornice top sits just below the window sill; on the orthographic south view the cornice top is about z 11.0 against the 10.75 m coping datum.',
    'evidence': [S + 'purdue_news_2006_lawson-ext.jpg', S + 'gibraltar_design_se_2017.jpg', 'facade_schedule.md SE pavilion (coping 10.75, guard 11.15)'],
    'view': [C + 'm_lawson_ext_fit.png', R + 'cmp_15_pavilion_cornice_lounge.jpg', C + 'o_south_elev.png']},
   {'points': '0.05', 'reason': COV + 'west and north wall heights, parapets and the vestibule/porch massing rest on LiDAR, plans and the vertical ortho only.',
    'evidence': ['viewpoint_coverage.json'], 'view': [O + 'west.png', O + 'north.png']},
  ]},
 'materials_colour': {'label': 'Materials and colour', 'max': '1.5',
  'supported_by': ['purdue_news_2006_lawson-ext.jpg (sun)', 'cs_2006_movie_se_wide.jpg (overcast)', 'w23_commons (winter sun)', 'indiana_gio_2023_ortho_3in.jpg (roof)'],
  'deductions': [
   {'points': '0.20', 'reason': 'Roof membrane is light grey and the penthouse roof near-white. The 3-inch ortho shows charcoal/black membrane over the main roof, penthouse and vestibule roofs, with white copings.',
    'evidence': [S + 'indiana_gio_2023_ortho_3in.jpg', 'esri_world_imagery_2023'],
    'view': [O + 'roof.png', C + 'o_roof_top.png', R + 'cmp_13_roof.jpg', R + 'cmp_14_roof_footprint_overlay.jpg']},
   {'points': '0.15', 'reason': 'Commons vision glass is light blue-grey and reads transparent. The references show very dark, near-black reflective glass in silver mullions, in both sun and overcast light.',
    'evidence': [S + 'purdue_news_2006_lawson-ext.jpg', S + 'cs_2006_movie_se_wide.jpg', S + 'gibraltar_design_se_2017.jpg'],
    'view': [C + 'm_lawson_ext_fit.png', O + 'southeast.png', R + 'cmp_12_commons_curtain_wall.jpg', C + 'c_commons.png']},
   {'points': '0.05', 'reason': 'Frames: SE storefront framing is white and the L2 punched-window frames dark grey; the references show uniform clear-anodized silver aluminium.',
    'evidence': [S + 'purdue_news_2006_lawson-ext.jpg', S + 'cs_2006_movie_se_wide.jpg', S + 'w23_crop_b_south_L2L3.jpg'],
    'view': [C + 'm_lawson_ext_fit.png', C + 'o_south_elev.png', R + 'cmp_11_entrance_storefront.jpg']},
   {'points': '0.05', 'reason': 'Brick reads mauve/pink-brown in neutral light; the references show warm russet-brown brick (dossier calibration targets G/B ~1.7-1.8).',
    'evidence': [S + 'w23_commons_CC_BY_SA_2048.jpg', S + 'cs_2006_movie_se_wide.jpg', S + 'purdue_news_2006_lawson-ext.jpg'],
    'view': [O + 'west.png', O + 'southeast.png', C + 'm_lawson_ext_fit.png']},
   {'points': '0.05', 'reason': COV + 'west/north wall materials (banding, stone at the vestibules and porch) cannot be confirmed from photographs.',
    'evidence': ['viewpoint_coverage.json'], 'view': [O + 'west.png', O + 'north.png']},
  ]},
 'consistency_across_views': {'label': 'Consistency across views', 'max': '1.0',
  'supported_by': ['official 13-view set', 'own matched and orthographic views'],
  'deductions': [
   {'points': '0.05', 'reason': 'Four hidden below-grade furniture objects (LWSN_Table_Leg, .001, .003, LWSN_Chair_Base.063; z min -0.345) set the asset bounds, so the sp_render ground drops to about -0.365 and the site apron reads as a raised white tray edge in the official obliques.',
    'evidence': [CACHE + '/own/gates_reopen.json (lowest_objects)', CACHE + '/official/inspection.json (bounds z -0.345)'],
    'view': [O + 'southeast.png', O + 'southwest.png', O + 'northeast.png']},
   {'points': '0.10', 'reason': 'Interior floor slabs poke through the north wall and read as invented exterior plates (rule 7). LWSN_R8_Floor_2_GIS_Outline_Slab (z 4.9-5.1) and LWSN_R8_Floor_3_GIS_Outline_Slab (z 9.8-10.0) follow the GIS ring into the north areaway bump, so both reach y 42.3 while the north wall face is at y 40.61: about 1.7 m of each slab sticks out of the brick at x -3.0..+0.96 and shows as two grey sunshade-like plates beside the L2 and L3 corridor windows in the north views. The vertical ray grid confirms it (24 first hits on the Floor_3 slab at z 10.000 over x -3.0..+0.5, y 41.0..42.0, outside the wall). No source shows any projection there: the plans draw a plain wall, and the LiDAR returns and the 3-inch ortho show only the flush grate at grade.',
    'evidence': ['lawson_2.PDF and lawson_3.PDF north strips (plain wall, no projection)', 'indiana_lidar_2018 (dossier facade_schedule North L1: 24 returns at -0.08..+0.11 m)', S + 'indiana_gio_2023_ortho_3in.jpg',
                 CACHE + '/objects_groups.txt (slab bounds y -42.5..42.3)', CACHE + '/rays3_out.json (24 Floor_3 first hits north of y 40.65)'],
    'view': [O + 'north.png', O + 'eye_north.png', C + 'c_north.png', C + 'c_nw_eye.png', C + 'c_ne_eye.png', C + 'o_north_elev.png', R + 'cmp_17_north_slabs_terrace_deck.jpg']},
   {'points': '0.05', 'reason': 'The Tolopka Terrace deck (SE pavilion roof) renders as a black patch in the top view, where the 3-inch ortho shows light paving with furniture. The paving and the Floor_3 slab are coplanar at z 10.000 (vertical ray grid over x 5..14, y -41.5..-33: 136 first hits on LWSN_R8_Floor_3_GIS_Outline_Slab and 115 on LWSN_SP_paving, all at z 10.000); coincident faces like these z-fight and shade each other, the likely cause. The lower lounge and terrace-door panes also read black in the close tower view, consistent with them reflecting the deck. The parapet hides the deck in all 13 official views, so the deduction is kept small.',
    'evidence': [S + 'indiana_gio_2023_ortho_3in.jpg', CACHE + '/rays3_out.json (terrace window: 136 slab and 115 paving first hits at z 10.000)'],
    'view': [C + 'o_roof_top.png', C + 'c_tower_terrace.png', R + 'cmp_17_north_slabs_terrace_deck.jpg', R + 'cmp_14_roof_footprint_overlay.jpg']},
  ]},
}

# ---------------- Part 2: gates ----------------
GATES = {
 'identity': {'result': 'pass', 'evidence': 'The asset is Lawson Hall on its own site and orientation: the floor-slab object LWSN_SP_floor spans x -15.553..16.962, y -42.543..40.611, which equals the GIS LWSN ring bounds (x -15.55..16.96, y -42.54..42.27, the north bump being the flush grate). Matched cameras solved on two photographs (rms 6.8 px GD-3-2, 7.2 px lawson-ext) line up the massing, and the signature elements (curved east Commons, SE limestone pavilion with convex lettered canopy, stone tower, L3 bow bay, NE stone stair tower) are all present.'},
 'reference_coverage': {'result': 'fail', 'evidence': 'modular/AGENTS.md requires adequate exterior-reference coverage. The whole west elevation (~62 m), the SW block west wall (~23 m) and the north elevation (~28 m), about 45-50 % of the perimeter, have no photograph in any public source found by the dossier or the reviewer (Wikimedia Commons, Flickr, KartaView, Purdue CS/news/archives, architect portfolio). Plans, LiDAR and the 3-inch ortho constrain counts and massing only. See viewpoint_coverage.json.'},
 'no_unresolved_material_discrepancy': {'result': 'fail', 'evidence': 'Several model-vs-reference contradictions are unresolved in r01 and are listed as corrections in the dossier itself (facade_schedule.md, updated 2026-12-07 13:58): south L2 has 7 windows against 6 in GD-3-2, the 2006 movie frontal still, W23 and the L2 plan; the Commons has a brick parapet, spandrels and a 13x6 grid against glass-to-cap 10x6 in four photographs; the roof is light grey against charcoal in the 3-inch ortho; north L1/L3 have 3 openings the plans do not show, plus a raised landing where LiDAR shows a flush grate; and the L2/L3 floor slabs run ~1.7 m through the north wall as plates that no source shows.'},
 'reopen': {'result': 'pass', 'evidence': 'Reviewer re-opened the cache copy in Blender 5.2.3 (own/gates_reopen.json): 1 scene Building_lawson_hall, collection Asset_lawson_hall in the scene, AssetRoot_lawson_hall parent None with matrix deviation 0.0 from identity, 584 asset objects all under the root (582 meshes, 1 light, 1 empty); the official sp_render run on the copy also loaded cleanly (official/inspection.json).'},
 'collection': {'result': 'pass', 'evidence': 'Asset_lawson_hall exists and holds all 584 objects under AssetRoot_lawson_hall at identity (loc 0, rot 0, scale 1).'},
 'portability': {'result': 'pass', 'evidence': 'bpy.data.libraries = [], images = [] (no external or packed images), fonts = [] (lettering is mesh), checked on the reviewer copy (own/gates_reopen.json).'},
 'no_footprint_regression': {'result': 'pass', 'evidence': 'Building shell bounds match the GIS ring: floors x -15.553..16.962 / y -42.543..40.611, brick to y -42.553..42.268 (GIS -42.54..42.27). The asset bounds (x -19.6..19.0, y -45.09..44.3) exceed the ring only by the site apron, the west porch (x -18.0, proven by LiDAR/ortho), the SW and north vestibules, the SE canopy/steps and paving, which the dossier documents as outside the GIS ring. Overlay ' + R + 'cmp_14_roof_footprint_overlay.jpg: the roof shell sits inside the GIS ring, and the penthouse outline from the reviewer heightmap (13,300 vertical rays) matches the dossier. The L2/L3 slab edges that run ~1.7 m past the north wall into the areaway bump stay within the GIS ring (y 42.3); they are interior geometry showing through the wall and are deducted under consistency, not counted as a shell footprint regression.'},
}

# ---------------- Part 3: findings, window counts ----------------
FINDINGS = [
 {'facade_or_feature': 'South brick face, L2 punched windows', 'priority': 'high',
  'problem': '7 windows (centres x -14.45, -12.25, -9.30, -6.35, -3.40, -0.45, +2.50; westernmost edge ~0.6 m from the SW corner); references show 6.',
  'required_correction': 'Model 6 punched windows (1.09 x 1.64 m frames, z 6.43-8.07 on a 6.06-6.43 stone sill) centred at x -13.42, -10.05, -6.73, -3.33, +0.08, +3.49 (3.38 m module; 1.58 m SW and 2.15 m SE corner piers).'},
 {'facade_or_feature': 'East Commons curtain wall', 'priority': 'high',
  'problem': 'Brick parapet band above the glass, 2 opaque spandrel strips, 13 x 6 grid, 0.95 m sill on a stone base, light blue-grey glass.',
  'required_correction': 'Run the glass from a ~0.20 m grade curb to a ~0.18 m silver cap at 15.45 m with no brick parapet; 10 curved bays (9 mullions) x 6 rows (transoms at 2.40, 4.70, 7.50, 10.10, 12.75 m); no spandrel bands; very dark slate glass (base ~0.04, 0.065, 0.075) in clear-anodized mullions. Before removing the spandrel strips, cut the L2 slab (LWSN_R8_Floor_2_GIS_Outline_Slab, top z 5.10) back out of the two-storey Commons 1130 volume (dossier: upper Commons atrium void at L2). Today the slab spans the whole Commons, and only the 4.85-5.20 spandrel hides its edge.'},
 {'facade_or_feature': 'Roof membrane (main roof, penthouse, vestibules)', 'priority': 'high',
  'problem': 'Light grey main roof and near-white penthouse roof; the 4 east drainage crickets are missing.',
  'required_correction': 'Charcoal EPDM (~0.025, 0.026, 0.028, roughness 0.75) on the main roof, penthouse and vestibule/porch roofs with light metal copings; add the 4 diamond crickets on the east half (indiana_gio_2023_ortho_3in.jpg).'},
 {'facade_or_feature': 'SE stone tower, L3 opening', 'priority': 'medium',
  'problem': '6-light window with a transom row, sill ~11.06; no door.',
  'required_correction': 'Glazed terrace door with sidelights (~3.6 m wide, silver frame) under a 6-light transom, bottom on the terrace deck (~10.05), flanked by 2 silver sconces (w23_crop_c, cs_2006_dedication_terrace_door).'},
 {'facade_or_feature': 'SE pavilion cornice / Tolopka Terrace parapet', 'priority': 'medium',
  'problem': 'Cornice top ~11.0 m with a heavy stepped profile; hides the tower door band in the matched GD view.',
  'required_correction': 'Moulded cornice at z ~10.1-10.75 with about half the current projection/depth, brick inner parapet with flat stone coping at 10.75 and a 2-rail silver tubular guard to 11.15 (cs_2006_dedication_terrace_rail); re-check against m_gd_fit.'},
 {'facade_or_feature': 'SE main entrance storefront and steps', 'priority': 'medium',
  'problem': 'Flat continuous ~10-bay storefront with a light transom row and white frames; 2 step rails.',
  'required_correction': 'Central vestibule box projecting ~0.65 m: [sidelight | double door | centre bay | double door | sidelight], door-head rail ~3.05 m, 4 transom lights to ~4.15 m; 2 recessed wide single-pane flanking windows with knee rails; clear-anodized silver framing; 4 full-flight rails + 1 short centre loop on 7 risers.'},
 {'facade_or_feature': 'North face openings', 'priority': 'medium',
  'problem': 'L1 has 5 windows + a door (extra window at x ~ -10.9, door at x ~ -0.9); L3 has an extra 2-light pair at x ~ -9.9.',
  'required_correction': 'L1: 4 punched windows at x -5.45, -2.41, +0.57, +3.54, no door, solid wall at office 1179; L3: only the wide 2-light corridor window at x +1.0..+4.2 (lawson_1/3.PDF).'},
 {'facade_or_feature': 'North wall, L2/L3 floor slabs (the north plates)', 'priority': 'medium',
  'problem': 'LWSN_R8_Floor_2_GIS_Outline_Slab (z 4.9-5.1) and LWSN_R8_Floor_3_GIS_Outline_Slab (z 9.8-10.0) follow the GIS ring into the north areaway bump (to y 42.3), so ~1.7 m of each sticks out of the brick (wall face y 40.61) at x -3.0..+0.96 and reads as two grey exterior plates.',
  'required_correction': 'Trim both slabs back to the inside face of the north wall (follow the wall line, not the GIS bump; no slab edge outside y 40.61), then re-check north.png and eye_north.png for any remaining plate.'},
 {'facade_or_feature': 'North entrance area (areaway)', 'priority': 'low',
  'problem': '~0.9 m raised brick landing with steps and rails in front of a wall door at x -3..+1.',
  'required_correction': 'Replace the landing, steps and rails with a flush (z ~0.05) concrete-curbed steel areaway grate at x -3.0..+0.96, y 40.6..42.27 (LiDAR: 24 returns at -0.08..+0.11 m); remove the door (see North face openings).'},
 {'facade_or_feature': 'Tolopka Terrace deck (SE pavilion roof)', 'priority': 'low',
  'problem': 'LWSN_SP_paving and the Floor_3 slab are coplanar at z 10.000 over the terrace; the deck renders as a black patch from above.',
  'required_correction': 'Raise the terrace paving to ~10.05 (the terrace door sill datum) or cut the Floor_3 slab out under the terrace, and give the deck the light paving colour seen in indiana_gio_2023_ortho_3in.jpg; re-check in a top view.'},
 {'facade_or_feature': 'West face, SW stair wall', 'priority': 'low',
  'problem': 'Full-height vertical slot window on the SW stair (Y ~ -23).',
  'required_correction': 'Solid brick on L1-L3 with the water table, belt course and coping continuing (plans show zero window marks).'},
 {'facade_or_feature': 'NE stair tower east slot', 'priority': 'low',
  'problem': 'Full-height slot only ~0.5 m wide (y 37.75..38.25); it almost vanishes in the matched GD-3-2 view.',
  'required_correction': 'Widen the slot to ~1.3 m (dossier facade_schedule NE stair tower), dark glass in a silver frame, z ~1.0-13.5, centred on the stair; re-check against cmp_16 (GD-3-2 right edge).'},
 {'facade_or_feature': 'L3 bow bay surround', 'priority': 'low',
  'problem': 'Thick cream surround on the top and sides of the bay.',
  'required_correction': 'Thin clear-anodized frames; brick directly above the bay head (about 20 courses to the 15.85 m coping); keep the stone sill ledge (9.95-10.45).'},
 {'facade_or_feature': 'Frames and brick colour', 'priority': 'low',
  'problem': 'White storefront frames, dark grey L2 punched-window frames; brick slightly mauve/pink.',
  'required_correction': 'Uniform clear-anodized silver (~0.56, 0.58, 0.58) for all frames; brick median ~(0.22, 0.115, 0.068) warm russet with buff mortar (facade_schedule section 3).'},
 {'facade_or_feature': 'Asset hygiene / ground and scene lights', 'priority': 'low',
  'problem': 'Four hidden below-grade furniture objects set z min -0.345, dropping the sp_render ground and showing the apron as a raised tray. Two visible scene lights outside the asset (LWSN_Sun, LWSN_Sky_Fill) also light every sp_render view.',
  'required_correction': 'Delete LWSN_Table_Leg, LWSN_Table_Leg.001, LWSN_Table_Leg.003 and LWSN_Chair_Base.063 (or move them into the interior at their proper height) so the asset bounds start at z 0; remove LWSN_Sun and LWSN_Sky_Fill so the official set uses only the sp_render lighting.'},
 {'facade_or_feature': 'Reference coverage (west and north)', 'priority': 'medium',
  'problem': 'No photograph of the west, SW block west or north elevations; the reference_coverage gate cannot pass.',
  'required_correction': 'Obtain documented public photographs of the west and north elevations (e.g. a new CC photo walk or a Purdue archive image); until then these faces stay plan/LiDAR-supported only.'},
]

WINDOW_COUNTS = [
 # facade, floor, reference count/description, model count/description, match, reference source
 {'facade': 'South brick face', 'floor': 'L1', 'reference': '2 storefronts (3 col x 3 row) in cast-stone zone x -10.21..+0.03', 'model': '2 storefronts (3 col)', 'match': True, 'source': 'w23_crop_a, GD-3-2, movie frontal'},
 {'facade': 'South brick face', 'floor': 'L2', 'reference': '6 punched windows', 'model': '7 punched windows', 'match': False, 'source': 'GD-3-2, movie frontal, w23_crop_b, lawson_2.PDF'},
 {'facade': 'South brick face', 'floor': 'L3', 'reference': 'bow bay 8 panels x 3 rows', 'model': 'bow bay 8 x 3', 'match': True, 'source': 'w23_crop_b, GD-3-2, lawson-ext'},
 {'facade': 'SE pavilion', 'floor': 'L1', 'reference': 'projecting box: 2 double doors + 2 sidelights + centre bay; 2 flanking recessed windows', 'model': 'flat ~10-bay storefront incl. 2 door pairs', 'match': False, 'source': 'lawson-ext, science 2024, w23_crop_e'},
 {'facade': 'SE pavilion', 'floor': 'L2', 'reference': '8-light band + 1 narrow window per cheek', 'model': '8-light band + 1 per cheek', 'match': True, 'source': 'lawson-ext, science 2024'},
 {'facade': 'SE tower', 'floor': 'L3', 'reference': 'terrace door + sidelights + 6-light transom', 'model': '6-light window + transom row, no door', 'match': False, 'source': 'w23_crop_c, dedication terrace door'},
 {'facade': 'L3 lounge 3114 east wall', 'floor': 'L3', 'reference': '4 col x 2 row window', 'model': 'corner window present (see m_lawson_ext_fit)', 'match': True, 'source': 'lawson-ext, GD-3-2'},
 {'facade': 'SE brick block east face', 'floor': 'L1-L3', 'reference': '0 windows, 3 stone bars', 'model': '0 windows, 3 bars', 'match': True, 'source': 'lawson-ext, GD-3-2, movie se_wide'},
 {'facade': 'East Commons', 'floor': 'L1-roof', 'reference': '10 bays x 6 rows, no spandrels', 'model': '13 columns x 6 rows + 2 spandrel strips', 'match': False, 'source': 'lawson-ext, GD-3-2, movie se_wide, plan mullion ticks'},
 {'facade': 'East face north part', 'floor': 'L3', 'reference': '11', 'model': '11 at y 1.6 + 3.1k (ray scans E_z12 / E_z7.2)', 'match': True, 'source': 'flickr 2018, GD-3-2, lawson_3.PDF'},
 {'facade': 'East face north part', 'floor': 'L2', 'reference': '11', 'model': '11 at y 1.6 + 3.1k (ray scans E_z12 / E_z7.2)', 'match': True, 'source': 'flickr 2018, GD-3-2, lawson_2.PDF'},
 {'facade': 'East face north part', 'floor': 'L1', 'reference': '8 storefront bays (dossier: 7 wide + 1 narrower northernmost, ~1.8 m)', 'model': '8 storefront bays on the 4.57 m module (y 1.03..33.00), all ~2.85 m wide', 'match': True, 'note': 'Count matches. The narrower northernmost bay is not confirmed by a photograph (plan ambiguous at 200 dpi, photos foreshortened), so its width is not deducted (see UNCERTAINTIES).', 'source': 'flickr 2018, lawson_1.PDF'},
 {'facade': 'NE stair tower east face', 'floor': 'L1-L3', 'reference': '1 full-height slot, ~1.0-1.3 m wide', 'model': '1 full-height slot, ~0.5 m wide (y 37.75..38.25)', 'match': True, 'note': 'Count matches; the width is deducted under windows and openings (0.05).', 'source': 'lawson_1-3.PDF, GD-3-2 right edge (cmp_16), Flickr frame edge'},
 {'facade': 'North face', 'floor': 'L1', 'reference': '4 punched windows + north vestibule (1 door pair); no door in the wall', 'model': '5 windows + 1 door with raised landing + vestibule', 'match': False, 'source': 'lawson_1.PDF (plan only)'},
 {'facade': 'North face', 'floor': 'L2', 'reference': '1 wide 2-light window', 'model': '1 2-light window', 'match': True, 'source': 'lawson_2.PDF (plan only)'},
 {'facade': 'North face', 'floor': 'L3', 'reference': '1 wide 2-light window', 'model': '2 windows (2-light at x +1..+4.2 and a pair at x ~ -9.9)', 'match': False, 'source': 'lawson_3.PDF (plan only)'},
 {'facade': 'West face (main wall)', 'floor': 'L3', 'reference': '19', 'model': '19', 'match': True, 'source': 'lawson_3.PDF (plan only)'},
 {'facade': 'West face (main wall)', 'floor': 'L2', 'reference': '19', 'model': '19', 'match': True, 'source': 'lawson_2.PDF (plan only)'},
 {'facade': 'West face (main wall)', 'floor': 'L1', 'reference': '8 (north run) + blank core + porch double door + 7 (south run)', 'model': '8 + blank core + porch door + 7', 'match': True, 'source': 'lawson_1.PDF (plan only)'},
 {'facade': 'SW block west face', 'floor': 'L1-L3', 'reference': 'SW stair and SW classroom wall solid (0 openings); SW vestibule with 2 door pairs', 'model': 'full-height slot window on the SW stair; glazed SW vestibule', 'match': False, 'source': 'lawson_1-3.PDF (plan only)'},
]

# ---------------- Part 4: evidence, views, uncertainties, interior, separates, hygiene ----------------
EVIDENCE = {
 'references_inspected': [S + f for f in ['purdue_news_2006_lawson-ext.jpg', 'gibraltar_design_se_2017.jpg', 'flickr_tim1522_49472634441_b.jpg',
     'w23_commons_CC_BY_SA_2048.jpg', 'w23_crop_a_south_L1.jpg', 'w23_crop_b_south_L2L3.jpg', 'w23_crop_c_se_tower_terrace.jpg',
     'w23_crop_d_se_drum_canopy.jpg', 'w23_crop_e_se_storefront_steps.jpg', 'w23_crop_f_commons_edge.jpg', 'cs_2006_movie_south_frontal.jpg',
     'cs_2006_movie_se_wide.jpg', 'cs_2006_dedication_terrace_door.jpg', 'cs_2006_dedication_terrace_rail.jpg', 'cs_2005_movie_steel_slabs.jpg',
     'purdue_science_2024_entrance.jpg', 'indiana_gio_2023_ortho_3in.jpg', 'cs_2006_lawson-dedication4.jpg', 'cs_2006_building-update-march1.jpg']]
     + ['research/second_pass/buildings/lawson_hall/sources/plans/lawson_1_first_floor.pdf, lawson_2_second_floor.pdf, lawson_3_third_floor.pdf (rasterised at 200 dpi by the reviewer)',
        'research/second_pass/buildings/lawson_hall/facade_schedule.md, discrepancy_checklist.md, coverage_matrix.md, research_report.md (dossier, updated 2026-12-07 13:58, commit 0337e88c)',
        'Gibraltar Design GD-3-2 full-resolution copy in the cache (refs_gd/Purdue-Lawson-Computer-Science-3-2.jpg)'],
 'comparison_sheets': [R + f for f in ['cmp_01_lawson_ext.jpg', 'cmp_02_gd_se.jpg', 'cmp_03_flickr_se.jpg', 'cmp_04_w23_se_high.jpg',
     'cmp_05_science_entrance.jpg', 'cmp_06_south_face_movie.jpg', 'cmp_07_south_L2L3_w23.jpg', 'cmp_08_south_L1_w23.jpg',
     'cmp_09_gd_tower_terrace.jpg', 'cmp_10_tower_opening.jpg', 'cmp_11_entrance_storefront.jpg', 'cmp_12_commons_curtain_wall.jpg',
     'cmp_12b_commons_gd.jpg', 'cmp_13_roof.jpg', 'cmp_14_roof_footprint_overlay.jpg', 'cmp_15_pavilion_cornice_lounge.jpg', 'cmp_16_ne_corner_gd.jpg',
      'cmp_17_north_slabs_terrace_deck.jpg', 'own_views_sheet.jpg', 'interior_presence_cutaways.jpg']],
 'camera_solves': {'m_gd_fit': 'GD-3-2: camera local (36.03,-77.71,1.6), heading 323.3 deg, 36.7 mm-eq, rms 6.8 px (tools/camfit.py)',
                   'm_lawson_ext_fit': 'lawson-ext 2006: camera local (24.12,-57.14,1.6), heading 316.9 deg, 29.2 mm-eq, rms 7.2 px'},
 'official_render_verification': 'The reviewer ran scripts/second_pass/sp_render.py on the cache copy (SHA d403c2ca...); its north.png is pixel-identical to the modeler\'s audit/lawson_hall/second_pass/r01/renders/north.png (mean absolute difference 0.0, tools/pixcmp.py). The sp_render pipeline is deterministic for a given SHA, so the 13-view official set is cited as verified evidence for this SHA. official/inspection.json: 584 objects, bounds [-19.6,-45.087,-0.345]..[19.0,44.3,19.25], Blender 5.2.3.',
 'measurements': 'Window centres and datums on the south face measured on own o_south_elev.png (orthographic, 31.82 px/m at full resolution, centre x -1.5, z 9). Counts on the north, west and east faces read on the verified official north/west/east renders at 3-4x crops (cache v_north_off3.jpg, v_west_L/R.jpg, v_east_commons4.jpg) and on own orthographic elevations where produced. Every facade count and the key datums were then re-measured with read-only ray probes on the cache copy (express lane, tools/probe_rays_lawson.py). rays2_out.json holds 14,670 rays: 0.05 m horizontal scans S z2.5/7.2, N z2.5/7.2/12, W and E z2.5/7.2/12, vertical Commons scans V_y-10.4/-12.4 and the terrace-guard scan G. rays1_out.json holds 182 rays: Commons slab points A_void, Commons wall B_cw, pavilion cornice C_*, floor plates D_*, south L2 E_s_L2. Object inventory: objects_dump.json (584 objects, 56 materials; grouped in objects_groups.txt). Key probe results: south L2 has 7 openings 1.0 m wide; the Commons has 13 bays (2 jambs plus 12 mullions at y -18.25, -16.83, -15.38, -13.88, -12.43, -10.93, -9.43, -7.93, -6.43, -4.95, -3.50, -2.08), 6 glass rows, spandrels at z 4.85-5.20 and 9.80-10.15, a 0.95 sill on a 0-0.90 cast-stone base, glass cap 15.30, brick band 15.35-15.70, coping to 15.85; the east north part has 11 each on L3 and L2 at y 1.6 + 3.1k; east L1 has 8 storefronts ~2.85 m wide on the 4.57 m module; west has L3 19, L2 19, L1 7 + porch door (y 5.35-7.40) + 8, with the SW stair slot 1.1 m wide at y -22.70 on all levels; the NE stair slot is ~0.5 m (y 37.75..38.25); north L1 has openings at x -10.95, -5.45, -2.40, -0.92 (door), +0.58, +3.55 plus the vestibule at +4.9..+7.45, and north L3 has a pair at x -10.5/-9.3 plus the wide window at +1.05..+4.15; the pavilion cornice runs z 10.25-11.05 with no guard rail up to 11.7; the L2 slab (top 5.10) is hit at all 12 Commons points (x 8-15.8, y -1.5..-18.5). rays3_out.json holds 13,300 vertical rays on a 0.5 m grid over the whole site, cast down from z 40 (tools/make_rays3.py; heightmap v_heightmap.png): main roof 15.08, copings 15.88-16.13, tower top 17.08-17.10, penthouse at x -11.5..+2.5 for y -18..+26 with the L-leg to x -15.5 for y -30..-20 and the north overrun (18.0) at x -7.5..-1.0, y 28-31.5, all matching the dossier; over the Tolopka Terrace (x 5..14, y -41.5..-33) the first hits at z 10.000 split between the Floor_3 slab (136) and LWSN_SP_paving (115), so the two are coplanar; north of the north wall (y > 40.65) 24 rays first hit the Floor_3 slab at z 10.000 over x -3.0..+0.5, y 41.0..42.0 (tools/final_counts.py).',
 'probe_files': [CACHE + '/' + f for f in ['objects_dump.json', 'objects_groups.txt', 'rays1_out.json', 'rays2_out.json', 'tools/inspect_objects_lawson.py',
     'tools/probe_rays_lawson.py', 'tools/make_rays.py', 'tools/make_rays2.py', 'tools/openings.py',
      'rays3.json', 'rays3_out.json', 'scene_extras.json', 'v_heightmap.png', 'tools/make_rays3.py', 'tools/heightmap.py', 'tools/hm_regions.py',
      'tools/hm_cells.py', 'tools/final_counts.py', 'tools/inspect_scene_extras_lawson.py']],
 'asset_sha256_start': 'd403c2ca0d69d88a21b8f9228255b28947a4f2c899e916310119d6557a25e23e (matched expected; the cache copy hashes the same)',
}

REVIEWED_VIEWS = (
 [C + f for f in ['m_lawson_ext_fit.png', 'm_gd_fit.png', 'm_flickr.png', 'm_w23.png', 'm_science_2024.png', 'o_south_elev.png',
                   'o_north_elev.png', 'o_east_elev.png', 'o_west_elev.png', 'o_roof_top.png', 'c_sw_eye.png', 'c_nw_eye.png', 'c_ne_eye.png',
                   'c_north.png', 'c_tower_terrace.png', 'c_commons.png', 'c_base_se_block.png', 'g_commons.png', 'g_storefront.png',
                   'x_cut_x8.png', 'y_cut_m20.png', 'z_cut_L2.png']]
 + [O + f for f in ['north.png', 'south.png', 'east.png', 'west.png', 'northeast.png', 'northwest.png', 'southeast.png', 'southwest.png',
                    'eye_north.png', 'eye_south.png', 'eye_east.png', 'eye_west.png', 'roof.png']]
 + [CACHE + '/official/north.png (reviewer sp_render run on the copy)']
)

UNCERTAINTIES = [
 'West (~62 m + 23 m SW block) and north (~28 m) faces are plan/LiDAR/ortho-only; their scores rest on plan marks, and a photograph could reveal further differences (or confirm the model).',
 'm_w23 and m_science_2024 cameras were not solved (positioned by eye), so those comparisons are used qualitatively; the Flickr camera is approximate. The two key matched views (GD-3-2, lawson-ext) are solved at 6.8-7.2 px rms.',
 'Pavilion cornice height: the ~0.3 m (ortho) to ~0.8 m (matched-view apparent, includes the larger projection) excess is an estimate; the deduction rests on the visible effect (it hides the lounge window and tower door band that the references show).',
 'Brick hue judged across different lighting (official grey-sky set vs sunlit photos); the deduction is kept small.',
 'Only north.png of the official set was re-rendered by the reviewer; the other 12 official views are accepted on the pixel-identity check plus the same SHA and deterministic pipeline.',
 'East L1 northernmost storefront: the dossier reads it as narrower (~1.8 m), while the model makes all 8 bays ~2.85 m wide. lawson_1.PDF is ambiguous at 200 dpi and the Flickr and lawson-ext photos are too foreshortened to measure, so no deduction is made.',
 'NE stair slot width (~1.0-1.3 m) is estimated from the right edge of GD-3-2, a foreshortened view. The 0.05 deduction rests on the slot reading clearly in the photograph but almost vanishing in the solved model view.',
 'The two-storey Commons void (L2 slab cut back) comes from the dossier and plans, not from an exterior photograph. In r01 it is a prerequisite for the Commons correction (so that no slab edge shows once the spandrels go), not a scored defect.',
 'The reviewer rendered 16 of the 18 planned own views (a server restart cut the job). The modeler agreed to skip the 2 optional ones (c_bow_south, c_west_south); their faces are covered by o_south_elev, m_lawson_ext_fit, o_west_elev and the official south, southwest and west views.',
 'Two visible scene lights outside the asset (LWSN_Sun 4.2, LWSN_Sky_Fill 1.2) stay on during sp_render, so the official set and the reviewer renders are lit by them on top of the standard rig. The colour deductions therefore rest on material base values plus the references, not on rendered pixel colour alone.',
 'Tolopka Terrace deck: the black patch shows only in the top view (the parapet hides it in all 13 official views), so it costs only 0.05. That the coplanar faces cause it is an inference from the ray grid.',
]

INTERIOR = {'scored': False, 'presence': 'complete',
 'summary': ('Unscored presence note (exterior-only mode, brief 1.6, rule 8). Level: complete, with caveats. The asset holds floor plates at L1 (0.90), '
             'L2 (LWSN_R8_Floor_2_GIS_Outline_Slab, top 5.10) and L3 (LWSN_R8_Floor_3_GIS_Outline_Slab, top 10.00), a plan-derived partition layout on all '
             'three floors (59 LWSN_Plan_Partition walls on L1, LWSN_R8_Floor_2/3_Plan_Derived_Partitions), 2 door leaves, restroom fixtures, 8 L1 office desks, '
             'ceilings, stairs with landings and rails, and the signature spaces: Commons 1130 with the Harris video wall, LCD frames, 4 tables and 8 chairs; '
             'lecture hall 1142 with 7 tiers and 63 seats; the SE lobby with the Echo spiral sculpture, the Kurz display case and kiosks. '
             'Caveats (not scored): the L2 slab spans the two-storey Commons (no atrium void); the 57 stair-flight objects all lie between z 0.8 and 4.2, '
             'so no stair reaches L2 (5.10) or L3; partitions are only 2.5-2.8 m tall; L2 and L3 have no furniture; the L2 slab top (5.10) is below '
             'the dossier L2 datum (5.40 +/- 0.15); ceilings were not checked floor by floor. Through the glazing (g_commons, g_storefront, c_commons) '
             'no void, clipping or slab across a window was seen; the only interior geometry that shows outside is the pair of north slab edges '
             'through the wall, deducted under exterior consistency.'),
 'reviewed_views': [C + f for f in ['x_cut_x8.png', 'y_cut_m20.png', 'z_cut_L2.png', 'g_commons.png', 'g_storefront.png', 'c_commons.png', 'c_tower_terrace.png']]
                   + [R + 'interior_presence_cutaways.jpg'],
 'scope_exclusions': ['Basement (fully below grade: labs, 2 lecture rooms, south mechanical room) is not modelled; dossier facade_schedule.md: out of scope under the sp_render ground rule.',
                      'Old interior meshes LWSN_Interior_Public_Core and LWSN_Interior_Glass_Partitions sit outside the asset in the render-hidden collection LWSN_Previous_Interior_Reference (world x -281..-265) and were not counted.']}

SEPARATES = {
 'exterior': [
  'Windows/openings: fix the south L2 count (6 at the measured centres), the tower terrace door band, the SE vestibule-box storefront, the 10x6 Commons grid without spandrels from a grade curb, the north L1/L3 counts and the SW stair slot; west/north photos are needed to support the rest.',
  'Signature: remove the Commons brick parapet (glass to a silver cap), slim and lower the pavilion cornice so the tower door band and lounge window read as in GD-3-2 and lawson-ext, replace the raised north landing with the flush areaway grate, thin the bow surround.',
  'Proportions/roof: add the 4 roof crickets; correct the pavilion top height; west/north massing rests on LiDAR only.',
  'Materials: charcoal roof membrane, very dark Commons glass, clear-anodized frames throughout, warmer russet brick.',
  'Consistency: trim the L2/L3 GIS slabs back inside the north wall (they form the north plates), separate the terrace paving from the Floor_3 slab, and delete the hidden below-grade objects so the ground sits at z 0.',
  'Gates: reference_coverage needs west/north photographs; no_unresolved_material_discrepancy clears once the corrections above are made.'],
 'interior': 'Not scored (exterior-only review mode, AGENT_BRIEF section 1.6).',
}

HYGIENE = [
 'Hidden below-grade objects inside the asset: LWSN_Table_Leg, LWSN_Table_Leg.001, LWSN_Table_Leg.003, LWSN_Chair_Base.063 (hide_render/hide_viewport true, at the origin, z -0.345..0.345); the change log says they were hidden, not deleted.',
 'Scene objects outside the asset collection: LWSN_Interior_Public_Core and LWSN_Interior_Glass_Partitions (old interior meshes in the render-hidden collection LWSN_Previous_Interior_Reference, world x -281..-265), plus 4 cameras (Cam_LWSN_TopDown, Cam_LWSN_SE_University, Cam_LWSN_NE_Aerial, Cam_LWSN_SW_WestWing).',
 'Two visible scene lights outside the asset, LWSN_Sun (energy 4.2) and LWSN_Sky_Fill (1.2), stay enabled in sp_render, so every official and reviewer render is lit by them on top of the standard rig; remove them so the official set uses only the sp_render lighting (scene_extras.json).',
 'LWSN_Lobby_Glow (450 W area light, in the asset) sits inside the Commons at local (10.5, -10.0, 9.4); the change-log location "(-272, 34, 9.4) far west" is wrong or a world coordinate.',
]
