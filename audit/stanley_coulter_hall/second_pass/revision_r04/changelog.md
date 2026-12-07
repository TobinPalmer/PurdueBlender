# Stanley Coulter Hall (`stanley_coulter_hall`) — Second-Pass Changelog (`r04`)

- **Asset Path:** `modular/buildings/stanley_coulter_hall.blend`
- **Exported Collection:** `Asset_stanley_coulter_hall` (`AssetRoot_stanley_coulter_hall` identity root)
- **Builder Script:** `modular/buildings/build_stanley_coulter_hall_second_pass.py`
- **Review Renderer:** `audit/stanley_coulter_hall/second_pass/render_sc_review.py`
- **Asset SHA-256 (`r04`):** `77f72253583fa7fa1f0219a63f8c95c21d63ceb1b16fd4cd2b350103e5795d75`
- **Local Bounds (`r04`):** `X ∈ [-29.1778, 29.2910]`, `Y ∈ [-25.8965, 31.5346]`, `Z ∈ [-0.2000, 16.2500]` (`58.47 × 57.43 × 16.45 m`)
- **Portability:** 69 objects (14 portable procedural PBR meshes, 1 3D inscription font, 53 camera/glossy-invisible native interior area lights, 1 identity root), 48 materials, 0 materialless meshes, 0 external/unpacked images.

## Every Finding from `review_r03` Fixed in `r04`
1. **EXT-1 (Cleanly Mitered Roof Eave Fascia Corners):** Removed overlapping per-wall fascia boxes and built 3 mathematically mitered 45° continuous eave soffit & fascia perimeter loops (1917 outer U, 1994 north U, and inner courtyard rectangle) with recessed corner-clear rafter corbels — zero dark diagonal corner bumps or z-fighting at NE corner, 1917 step-in, or inner South pavilion corners.
2. **EXT-2 (South 2F Segmental Arches, Flush Portico Panel, Crystal-Clear Glass & Textured Courtyard Beds):**
   - Sculpted smooth 16-segment curved segmental-arch top transom heads & curved arch ribs across all 5 monumental 2F South Gallery windows (`purdue_english_front.jpg`).
   - Made the upper limestone panel above `STANLEY COULTER HALL` flush between the corner blocks, eliminating both vertical dark edge slits.
   - Upgraded `SC_Architectural_Glass` to a crystal-clear Fresnel `Transparent + Glossy` shader (zero milky diffuse haze on exterior windows or interior door vision lites).
   - Upgraded courtyard beds with multi-scale procedural turf shader, mulch border, and clustered ornamental boxwood shrubs.
3. **INT-1 (Complete Basement Layout & Smooth Sealed Rotunda Drum):**
   - Partitioned, doored, furnished, and natively lit ALL previously empty Basement zones per BOT Exhibit C p.12: West Wing (`G002–G015`), East Wing (`G050–G064`), SW Suite (`G020–G025`, `GH02`), Inner South Courtyard Rooms (`G027–G041`), Central Hallway (`GH05`), and flanking study/archive bays around the Rotunda (eliminating the open dark cavern).
   - Upgraded the Rotunda limestone drum to 48 smooth-shaded segments and sealed the courtyard terrace slab collar tightly onto the circular drum radius (`r = 3.15 m`) with zero triangular ceiling light-leak corners.
4. **INT-2 (Lobby `1H02` Sloped Wainscoting, Finished Interior Window Reveals & Restrooms):**
   - Built continuous sloped oak wainscoting following the exact staircase pitch in South Lobby `1H02` (zero floating gap) and sealed the upper vestibule bulkhead header flush to the limestone arch lintel (zero jagged dark step).
   - Added painted-plaster interior reveal liners (left/right jambs + head) and projecting finished limestone interior window stools to EVERY window in the building (zero exposed exterior red brick inside any room).
   - Populated Floor 1 (`127A/129A`) and Floor 2 (`227A/243A`) restrooms with tile floors, 3 toilet stalls w/ doors, porcelain toilets, limestone vanities, mirrors, and corridor doors.
5. **INT-3 (Invisible Native Area Lights, Bright Corridors/Labs & Sculpted Furniture):**
   - Set `visible_camera = False`, `visible_glossy = False`, `visible_transmission = False` on ALL 53 native `SC_Light_*` area lights (zero floating white rectangles on ceilings or in glass reflections).
   - Added balanced native area lights throughout East/West/North side corridors, Basement wings, restrooms, and dual balanced lights in all 6 North computer labs (`179/183/189`, `277/283/289`).
   - Upgraded all computer lab & office chairs to 5-caster ergonomic swivel chairs with armrests & contoured backs; added sleek thin monitor stands, keyboards & mice to every workstation; upgraded Basement Rotunda stools to 4-legged splayed tubular stools with circular footrest rings & 24-seg cushions; sculpted SC 136 3-cushion Purdue-gold sofa (arms, cushions, walnut legs) and varied organic bookcase books; sculpted SC 239 slanted oak/walnut podium w/ brass lip & gooseneck mic, contoured theater seats w/ armrests, and enclosed walnut desk row end-panels (zero stray legs).
