# Revision `r02` Changelog — Shoemaker Cooperative House (SOSH, 351 Northwestern Avenue)

- **Building ID:** `massing_shoemaker_cooperative_2159ea4` (Purdue GIS FID 800, Rank 53)
- **Asset Path:** `modular/buildings/massing_shoemaker_cooperative_2159ea4.blend`
- **Asset SHA-256:** `20cb5684390605fffc98e29108122d779d7ceefb082f969404bab4cbf390aafb`
- **Export Scene / Collection / Root:** `Building_massing_shoemaker_cooperative_2159ea4` / `Asset_massing_shoemaker_cooperative_2159ea4` / `AssetRoot_massing_shoemaker_cooperative_2159ea4` (identity `(0,0,0)` in campus world space, exact 10-vertex GIS FID 800 footprint `24.7098 × 28.1267 × 13.7600 m`)
- **Reopened Verification (`reopen_verification.json` & `coplanar_sat_audit.json`):**
  - `47` objects (`13` portable procedural PBR meshes, `33` invisible-to-camera/glossy/transmission native Cycles area lights, `1` root empty)
  - `0` leaked/stray objects, `0` cameras, `0` bad visible lights, `0` materialless meshes
  - `3` self-contained packed graphic textures (`SOSH_Sign_Monument_Tex`, `SOSH_Composite_Tex`, `SOSH_Monogram_S_Tex`), `0` unpacked external images, `0` external libraries, **`0` external fonts**
  - **`0` non-ground true-2D SAT different-material coplanar overlaps** (down from `43` in `r01`!)
  - Review suite rendered under physical Cycles Nishita daylight (`ShaderNodeTexSky MULTIPLE_SCATTERING`, `strength=0.16`, `AgX`, `exposure=0.0`) + 100% native interior illumination (`23` PNGs: `8` exteriors + `9` interiors + `3` stairwell/bathroom probes + `3` orthographic cutaway floor plans).

---

## Complete Resolution of All 7 `review_r01` Findings

### 1. `EXT-1` — Physical-Daylight Exterior Albedo Calibration (`matched_nw_hero_color`, `ext_nw_elevation`, `ext_ne_full_elevation`, `matched_ne_portal_steps`, `matched_sign_closeup`, `ext_roof_aerial`)
- Deepened `SOSH_Roof_Shingle` (`0.062/0.036/0.016`, Roughness `0.90`, Bump `0.38`) so roof slopes read as rich weathered dark charcoal-gray asphalt shingles under physical Nishita sunlight (zero silver washout).
- Calibrated `SOSH_Indiana_Limestone` (`0.44, 0.38, 0.30`) and `SOSH_Limestone_Carved` (`0.33, 0.28, 0.21`) for warm buff Indiana limestone contrast against textured warm-white stucco (`SOSH_Stucco_White`, `0.61..0.69`).
- Deepened `SOSH_Slate_Gray_Wood` (`0.11, 0.14, 0.16`) & `SOSH_Slate_Dark` (`0.045, 0.055, 0.064`) for rich blue-gray shutters & 2F corner balcony woodwork; deepened `SOSH_Concrete` (`0.35`) & `SOSH_Sign_GrayBrick` (`0.12/0.085` w/ `0.52` mortar).
- Added Fresnel reflectivity/tint to `SOSH_Glass_Clear` and added `SOSH_Glass_Frosted` privacy glazing on the 1F and 2F SW bathroom windows (`v = 0.00`).

### 2. `EXT-2` — Architectural Joinery, Portal Door, Corner Balcony & Roof/Wing Seams
- **NE Tudor Entrance Portal (`matched_ne_portal_steps.png`):** Replaced the floating transom bar with a recessed paneled dark-slate 6-lite Tudor entry door (raised lower panels, brass kickplate & handle, crisp 6-lite upper muntin grid) topped by a framed 2-pane transom with vertical center mullion.
- **2F Corner Balcony (`matched_nw_hero_color.png`, `ext_nw_elevation.png`):** Raised upper header beams and added a sloped triangular white soffit/fascia infill seating flush up into the NW roof slope, completely sealing the top dark gap.
- **NW Gable Peak, NE Step Return & SW Rear Wing (`matched_se_rear_oblique.png`, `matched_sw_parking_wing.png`):** Tucked the NW ridge cap cleanly behind white rake trim (removing the protruding peak shingle tab); replaced the 1-sided NE roof-step triangle with a solid watertight 3D stucco cheek wall + sloped white rake return; lowered `Z_WING_WALL = Z_WING_EAVE - 0.20` and stopped SW horizontal drip bands cleanly clear of the SW wing eave (`V_WING_N + 0.36`, `V_WING_S - 0.36`), eliminating the vertical sliver above the SW wing.

### 3. `INT-1` — Stairwell Guardrails/Soffits & Complete 1F/2F Bathroom Rebuilds (`probe_1f_stairwell`, `probe_1f_bath`, `probe_2f_bath`)
- **Main Dog-Leg Stairwell (`probe_1f_stairwell.png`):** Added continuous **1.07 m tall** code-compliant walnut-rail, oak-curb, newel-post, and dense white-baluster safety guardrails enclosing the open stairwell drop on BOTH 1F and 2F; added twin closed white trim stringers (inner and outer hallway edges) and a thick full-width continuous smooth plastered sloped soffit slab (eliminating all sawtooth underside risers and hallway tread edges).
- **1F & 2F Bathrooms (`probe_1f_bath.png`, `probe_2f_bath.png`):**
  - Extended grouted ceramic floor tile (`SOSH_Tile_Bath`) wall-to-wall cleanly under baseboards (sealing all exposed hardwood subfloor edges) and added glossy white ceramic subway-tile wainscot (`SOSH_Subway_Tile`) with crisp bullnose cap.
  - Built a NE subway-tiled shower alcove enclosed with brushed chrome framing and **crystal-clear 6 mm tempered glass** (`SOSH_Glass_Shower` with shadow transparency so it never renders black), showerhead, mixing valve, towel bar, porcelain pan, and floor drain.
  - Built an East-wall multi-sink Shaker vanity (2 sinks on 1F, 3 sinks on 2F, clear of doorway and SE entry alcove) with speckled granite top, smooth 24-segment hollow recessed porcelain basins, chrome drains, curved gooseneck faucets, cabinet doors/pulls, walnut-framed mirror, and warm glowing brass sconces.
  - Positioned grounded floor-mounted pilaster + stainless floor-shoe + continuous overhead-headrail toilet stalls with hinged doors & latches strictly north of the frosted SW window (`v >= 0.85`), with physical recessed ceiling LED downlights.

### 4. `INT-2` — Basement Dining Hall & Commercial Kitchen Realism (`int_basement_dining`, `int_basement_kitchen`)
- **Dining Hall (`int_basement_dining.png`):** Replaced solid white floor-to-top table blocks with draped overhanging white linen tablecloth skirts (`Z_B_FLR + 0.44..0.77`) over recessed dark-walnut table legs for real hollow knee clearance around all 20 curved-back black Windsor chairs; replaced yellow mushroom cylinders with clear faceted glass bud vases holding slender green stems and multi-petal layered yellow/coral blooms; replaced the square-framed `'S'` art with an **unframed 28-segment cut-out oval `'S'` monogram plaque** matching `shoemaker_interior_dining.jpg`.
- **Commercial Kitchen (`int_basement_kitchen.png`):** Switched floor to native speckled gray commercial epoxy (`M["epoxy"]`), added glossy white ceramic subway-tile backsplash along SW & South walls, added white Shaker upper wall cabinets along SW (flanking garden windows) & NW walls, refined cabinet hardware to slim `8 mm` bar pulls, upgraded the double stainless commercial refrigerators with recessed center door reveals & tubular brushed-stainless bar handles, added slanted stainless baffle filter louvers underneath the exhaust hood, and mounted a walnut-framed dark chalkboard menu on the East wall.

### 5. `INT-3` — Bum Room, Living Room & Foyer Organic Sculpting + Cursive Neon (`int_1f_foyer`, `int_1f_bum_room`, `int_1f_bum_neon`, `int_1f_living_arches`)
- **Sofas & Rugs:** Upgraded `add_plush_sofa_segment` with solid capped rolled cylinder armrests, rounded front cushion bullnoses, multi-tier crowned seat cushions, 2-stage reclined backrests, and organically tilted puffy throw pillows; calibrated `SOSH_Sofa_Charcoal` to deep charcoal velvet/corduroy and replaced the zebra-wave rug shader with a subtle distressed vintage silver-gray/cream woven rug (`SOSH_Rug_BumRoom`).
- **Cursive 3D Neon Sign:** Converted `"Shoemaker"` and `"Est. 1938"` to beveled 3D cursive script mesh lettering (`BRUSHSCI.TTF` loaded temporarily and removed immediately after mesh conversion -> `external_fonts == []`) with crisp non-blooming warm-white neon emission.
- **Foyer Florals & Topiary (`int_1f_foyer.png`):** Replaced boxy yellow flowers and the 4-tier stacked-cone topiary with tapered ceramic/glass amphora vases, curved slender foliage sprays, multi-petal layered rose blooms, and a 20-cluster organic rounded evergreen bush.

### 6. `INT-4` — 1F Study, 2F Bedrooms & 2F Balcony Polish (`int_1f_study`, `int_2f_bedroom`, `int_2f_corner_balcony`)
- **1F Study (`int_1f_study.png`):** Extended `SOSH_Carpet_Bedroom` wall-to-wall cleanly under baseboards (zero exposed hardwood edge); populated the open-shelf oak bookcase with varied slim vertical volumes, horizontal stacked books, and ceramic accents; upgraded open laptops with dark keyboards and screens.
- **Chairs:** Upgraded `add_ergo_chair` to a 3-panel curved-wrap lumbar shell with crowned waterfall seat cushions, and added dedicated slatted dark-walnut outdoor porch bistro chairs (`add_patio_chair`) on the 2F Corner Balcony (`int_2f_corner_balcony.png`).
- **2F Bedrooms (`int_2f_bedroom.png`):** Added overhanging draped quilted duvets, multi-tier puffy pillows, 2-drawer bedside nightstands with brass knobs, framed wall art above beds/walls, and twin-panel white built-in closet doors.

### 7. `TECH-1` — Zero True-2D SAT Coplanar Overlaps (`coplanar_sat_audit.json`)
- Resolved ALL `43` non-ground different-material coplanar overlaps from `r01` (roof deck/fascia/flashing, exterior stucco/trim/shutters, balcony corbels/ceiling/infill, SW wing door casing, Bum Room furred niche baseboard conflict via `skip_sides=('+',)`, door kickplates & 3D tubular door knobs, bedroom carpets, stairwell treads/stringers, bookcase books, and basement dining mirror) -> **`non_ground_diff_mat_coplanar_overlaps: 0`** verified by exact independent SAT audit logic!
