# Black Cultural Center (`black_cultural_center`) — Second-Pass Revision `r02` Changelog

- **Asset Path:** `modular/buildings/black_cultural_center.blend`
- **Asset SHA-256:** `4551848346f067ab7eb3ead29593b1bc470125020690f38eea9d2009539e93f6`
- **Builder Script:** `modular/buildings/build_black_cultural_center_second_pass.py`
- **Texture Generator:** `audit/black_cultural_center/second_pass/generate_bcc_textures.py`
- **Audit / Render Script:** `audit/black_cultural_center/second_pass/audit_and_render.py`
- **Manifest Contract Preserved:** `Scene: Scene`, `Collection: Asset_black_cultural_center`, `Root: AssetRoot_black_cultural_center` at `(0, 0, 0)`, `local_coordinates: true`, `placement_origin_xy_m: [-493.868, 14.068]`, exact 61-vertex Purdue GIS FID 645 footprint (`THETA = -0.017151 rad` = `-0.9827°`).

## Strict Reopened Hygiene, Glazing & SAT Audit (`self_audit.json`)
- **Objects:** `31` total (`3` portable procedural PBR meshes [`74,732` verts / `53,687` faces], `27` native invisible Cycles `AREA` lights, `1` root empty)
- **Leaked / Stray Objects:** `0` (`0` cameras)
- **Bad Visible Lights:** `0 / 27` (all native lights set `visible_camera = visible_glossy = visible_transmission = False`)
- **Self-Contained Packed RGBA Textures:** `11` (`BCC_Brick_Pattern`, `BCC_Medallion_Carved`, `BCC_Banner_Gold`, `BCC_Banner_Art`, `BCC_Sign_North`, `BCC_Gallery_Header`, `BCC_Gallery_Mural`, `BCC_Artwork_Kente`, `BCC_Artwork_Diaspora`, `BCC_IT_Screen`, `BCC_ADA_Restroom`; `0` external image links / libraries / fonts)
- **Exact Local Bounds:** `min = [-17.8421, -15.6690, 0.0000]`, `max = [17.7834, 14.8062, 12.1500]` (`35.6256 × 30.4752 × 12.1500 m`)
- **Exact 2D-Clipped SAT Coplanar Overlaps (`<= 5.0 mm`):**
  - `diff_mat_coplanar_overlaps`: **`0`** (`area >= 0.0004 m²`, including glazing)
  - `same_mat_coplanar_overlaps`: **`0`** (`area >= 0.005 m²`, down from `1`)
- **Blocked Exterior Glazing Panes:** **`0 / 55`** (4-quadrant BVH raycast)

## All 4 `review_r01` Findings (`#243`) Completely Resolved
1. **`EXT-1` (Sunlit Material Calibration, Keyhole Arch Pinch Cracks, Planters, 1F Scoring, West Service Door & `0/0` SAT):**
   - Deepened sunlit `BCC_Limestone_Ashlar` & `BCC_Limestone_Trim` to authentic warm golden-ochre Indiana limestone (`ext_visit_indiana.jpg`, `sv_2026-04_se_rotunda_corner.jpg`) and deepened both `BCC_Brick_Red` & `BCC_Brick_Pattern` to rich variegated Purdue red-brown masonry (`sv_2026-04_east_russell_mid.jpg`, zero salmon washout).
   - Rebuilt `add_keyhole_portal` lower horseshoe spandrels as strictly non-degenerate horizontal quad strips meeting the beveled springer blocks cleanly — completely eliminating both dark triangulation pinch cracks on the South (`ext_02`) and North (`ext_04`) portals.
   - Replaced smooth pastel spheres in both round concrete South entry planters with 38 layered phyllotaxis ruffled leafy foliage blades (deep forest green & burgundy coleus) plus delicate cream-white blossom tufts around the dark-bronze uplight bollards (`int_matterport_lobby_thumb.jpg`).
   - Added crisp dark-recessed horizontal (`z = 1.02, 2.78, 3.68`) & vertical (`6` bays) architectural grid scoring channels across the 1F SW limestone facade (`sv_2019-08_south_west_wing.jpg`).
   - Detailed the West stair core service door (`sv_2019-08_sw_west_oblique.jpg`): dark-bronze steel frame, warm cream/buff flush steel leaf, dark-bronze upper vision lite, stainless kickplate, chrome pull bar & concrete stoop.
   - Cleared the `1` residual same-material limestone overlap (`Z_ROT_PAR - 0.156`) -> **`diff_mat: 0, same_mat: 0, blocked_glass: 0`**.

2. **`INT-1` (Enclosed Code-Compliant West Switchback Stairwell, Sealed 2F Sky Holes & Grounded 2F Octagonal Balcony Railings):**
   - Rebuilt the **West Switchback Stairwell** inside a full-height (`Z_F1..Z_C2`) continuous cream-plaster fire-rated shaft (`u = -17.30..-13.18, v = -5.76..-1.24`) with cased oak corridor entry doors on F1 & F2, stopping the SW Lounge/Library North partition cleanly at `u = -13.16` (zero stairs crashing into any wall and zero stairs poking through the NW Rehearsal Studio ceiling!). Inside: 8-riser lower flight running West + full-width mid-landing anchored into the West tower walls & steel support columns + 8-riser upper return flight running East, continuous smooth white sloped plaster soffits under BOTH flights, grounded steel corner newel posts, sloped black-steel closed stringers grounding 100% of vertical balusters on both flights, and a 2F safety landing guardrail with bottom shoe rail.
   - Sealed **BOTH** rooftop sky slits (`probe_06` West Stair Tower sky hole AND `int_f2_mezzanine_balcony` back-left North Core ceiling gap) airtight with extended tower TPO roofs tucked inside parapets + solid finished `BCC_Ceiling_White` interior ceilings at `Z_C2`.
   - Extended all 4 surrounding 2F mezzanine floor & 1F ceiling slabs + 4 exact triangular balcony corner wedges flush against all 8 sides of the Octagonal Atrium balcony (`probe_05` far-left unguarded drop-off 100% eliminated!), grounded ALL 8 wrought-iron balcony railings onto solid steel mounting stanchions anchored into `Z_F2`, and seated the walnut top handrails flush atop the black iron top rails.

3. **`INT-2` (Restroom Stall Headrail + Paneled Vanity & Rotunda Gallery Anti-Aliased TrueType Typography + Sconces + Floor Seal):**
   - Trimmed the 1F & 2F ADA Restroom overhead stainless stall headrail cleanly to the exact pilaster span (`v0 + 0.15 .. v0 + 2.77`, zero floating cantilever!) and added 4 recessed Shaker paneled oak vanity doors with dark-bronze vertical bar pulls.
   - Upgraded `BCC_Gallery_Header`, `BCC_Gallery_Mural`, `BCC_Sign_North`, `BCC_Banner_Gold`, `BCC_Banner_Art`, `BCC_IT_Screen`, and `BCC_ADA_Restroom` to high-resolution anti-aliased TrueType sans-serif/serif PNG textures (100% packed inside `.blend`, `0` external links), reading **`A JOURNEY THROUGH BLACK EXCELLENCE / The Black Cultural Center: A 50 Year Retrospective`** and **`1969 — THE DAWN / PURDUE BLACK CULTURAL CENTER`** (`int_rotunda_exhibition_gallery.jpg`).
   - Added twin flanking dark slatted wooden African archway light sconces on the 2 Rotunda entry piers, expanded the Rotunda dark carpet cylinder to `R_ROT_IN + 0.015`, and added a continuous curved dark-charcoal gallery baseboard sealing the floor-wall rim.

4. **`INT-3` (Brightly Furnished 1F NW Rehearsal Studio, Detailed Central-West Gallery, Clean 2F Wall Seams & Library Stacks):**
   - Furnished & brightened the **1F NW Rehearsal Studio** (`int_f1_nw_rehearsal_studio.png`): 3 ceiling troffers/native lights, 2-tier walnut choral rehearsal risers w/ 10 burgundy choir chairs, 4 steel music stands, 3 framed burgundy/ochre acoustic wall panels, 2-door oak sheet-music storage cabinet, upright mahogany rehearsal piano & bench, centered Kente art strictly between North windows, and continuous dark-walnut baseboards.
   - Upgraded the **1F Central-West Gallery** (`int_f1_central_west_gallery.png`) with a detailed 4-door walnut/oak museum credenza w/ brass pulls, plinth, terracotta vase & stacked exhibition catalogs, 2 framed Kente/Diaspora murals, second ceiling troffer/light & continuous baseboards.
   - Added continuous dark-walnut baseboards & clean walnut chair-rail molding masking the `Z = 7.25` exterior brick/frieze joint across 2F Library & Computer Lab; pulled the far-left 2F Library bookstack cleanly clear of South windows (`sv = -12.00`, `u = -15.10..-10.20`); and added full-height solid walnut center spine panels inside all 4 double-sided bookstacks eliminating horizontal shelf light bleed lines.

## Complete Visual Review Set (24 Cycles Renders — All Inspected)
- `renders_matched/` (8 neutral-daylight exterior/aerial views): `match_se_rotunda_hero.png`, `match_south_portal_close.png`, `match_south_west_wing.png`, `match_sw_west_oblique.png`, `match_east_russell_mid.png`, `match_ne_north_rear.png`, `match_nw_oblique.png`, `match_aerial_roof.png`
- `renders_interior/` (14 100%-native-lit eye-level views incl. all 5 `@verifier-1` probe angles + 2 orthographic floor-plan cutaways): `int_f1_octagonal_lobby.png`, `int_f1_rotunda_gallery.png`, `int_f1_multipurpose_hall.png`, `int_f1_formal_lounge.png`, `int_f1_restroom.png`, `int_f1_nw_rehearsal_studio.png`, `int_f1_central_west_gallery.png`, `int_f1_west_stairwell.png`, `int_f2_mezzanine_balcony.png`, `int_f2_mezzanine_study.png`, `int_f2_rotunda_reading.png`, `int_f2_bcc_library.png`, `int_f2_computer_lab.png`, `int_f2_west_stair_top.png`, `cutaway_f1.png`, `cutaway_f2.png`
