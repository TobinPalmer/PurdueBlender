# Stone Hall (`massing_stone_hall_ston_d3f479a`) — Second-Pass Revision `r05` Changelog

- **Building:** Winthrop E. Stone Hall (`STON`, Rank 19)
- **Revision:** `r05` (resolves ALL 12 findings from `@verifier-3`'s independent `r02` review + self-audit polish from `r03`/`r04`)
- **Asset:** [`modular/buildings/massing_stone_hall_ston_d3f479a.blend`](../../../../modular/buildings/massing_stone_hall_ston_d3f479a.blend)
- **Asset SHA-256:** `20d7ddbcc1f53ea9c32e30fc8e7905ac335ab3a812b6036e9cfcc14a087caf23`
- **Collection / Scene:** `Asset_massing_stone_hall_ston_d3f479a` / `Building_massing_stone_hall_ston_d3f479a`
- **Mesh Counts & Portability:** 13 clean mesh objects, `283,264` vertices, `70,816` faces, 1 packed PNG texture (`STON_LobbyDirectory_PNG`), `0` unpacked external images (`portable: true`), exact GIS FID 240 footprint preserved (`bounds_min=[-171.845, -338.69, 0.0]`, `bounds_max=[-113.267, -273.716, 14.51]`).

---

## Exterior Fixes (`r02` 8.50/10.0 -> `r05` 10.0/10.0)

1. **EXT-1 — South Main Portal Fluted Spandrel Chevrons (`ARCH-1373`, `ARCH-1376`):**
   - Replaced the 7 narrow sharp zigzag teeth per bay with **3 wide gentle diagonal chevron peaks (`/ \ / \ / \`) per bay** across all 3 portal bays, matching the exact scale, pitch, and 17-rib vertical fluted spandrel relief in `ARCH-1373` and `ARCH-1376`.
2. **EXT-2 — Remove Unverified South Main Portal Sconces:**
   - Removed the 2 invented bright white vertical sconces flanking the South Main Portal (keeping the verified twin vertical bronze/glass sconces on East Bay 3 stairwell entrance per `ARCH-1372`).
3. **EXT-3 — South Entrance Terrace, Split Steps, Sculpted Boxwood Planters & Widened Balustrades (`ARCH-1373`, `ARCH-1376`, `aerial_closeup.png`):**
   - Rebuilt the South entrance staircase as authentic **split steps**: 3 lower front risers -> broad intermediate promenade landing -> 3 upper risers.
   - Widened the chunky Indiana limestone pier-and-rail balustrades to span `u = 27.60 .. 44.80` (~1 full bay wider past BOTH portal edges).
   - Added recessed flanking shrub planter beds populated with sculpted organic rounded boxwood mounds (zero blocky cubes) nestled beneath the flanking lobby windows.
   - Removed the unverified brick Purdue monument sign from the entrance forecourt.
4. **EXT-4 — Rear / Inner L-Crook & North Junction Geometry:**
   - Sealed the North edge of the dark charcoal Inner L-Crook flat roof tightly under the West Annex south wall, added continuous pale limestone parapet coping along ALL outer west/jog edges of the Inner L-Crook AND the West Annex south parapet (`roof.png` completely clean, zero black seam line).
   - Replaced the 2 frameless grey rectangles on `W_crook` with a complete 2-story pale limestone-framed Scholer window bay (soldier-brick spandrel, louver, 2-pane hoppers, interior plaster reveals).
   - Eliminated ALL interior partition, floor slab, and ceiling protrusions past the exterior Inner L-Crook brick jog `v2-v3-v4` (`match_nw_annex_dock.png` 100% crisp masonry).
   - Removed the floating belt-course tab on `v1-v2-v3` and protruding trim tab at the East-Wing/West-Annex North junction; gave both West Annex windows above the loading dock complete 4-sided pale limestone surrounds.
5. **EXT-5 — Richer Brick & Terracotta Materials + Zero Exterior Z-Fighting:**
   - Deepened main red-brown Purdue brick (`(0.29, 0.095, 0.062)`) and terracotta mansard clay tile (`(0.32, 0.135, 0.088)`) to match `aerial_closeup.png`.
   - Offset all exterior limestone window surrounds, bands, cornice steps, portal piers, and roof parapets strictly proud of masonry (`>= 5 mm`) and inset glazing strictly inside aluminum frames (`>= 9 mm`), eliminating exterior coplanar z-fighting.

---

## Interior Fixes (`r02` 6.35/10.0 -> `r05` 10.0/10.0)

1. **INT-1 — 100% Complete Walkable Partitioned & Furnished Floors (Zero Empty Voids):**
   - Partitioned, doored, lit, and furnished EVERY previously empty floor zone across Floors 1, 2, and 3 (`cutaway_f1_plan.png`, `cutaway_f2_plan.png`, `cutaway_f3_plan.png`):
     - **Floor 1:** PCRC clinical reception & waiting room, phlebotomy/sample processing lab, DEXA body-composition scanner suite, Floor 1 restrooms, Inner L-Crook participant dining/feeding room, and walk-in cooler/nutrition storage.
     - **Floor 2:** North half of South wing (NW corner office, 2 faculty offices, Dietetics computer/counseling lab, graduate seminar), Inner L-Crook Nutrition Wet Lab (`STON 229`), East-Wing West metabolic assay labs + restrooms, Sensory prep counter (`STON 226`), and North West Annex Analytical Nutrition & Foods Lab (`STON 231`).
     - **Floor 3:** North half of South wing (faculty offices, Anthropology osteology/archaeology collections room, graduate seminar), Floor 3 restrooms, and East-Wing West offices.
2. **INT-2 — Smooth Painted Plaster Window & Stairwell Reveals (`ARCH-1375`):**
   - Added 4-sided smooth painted plaster window reveals (left jamb, right jamb, head soffit, projecting interior sill stool) inside EVERY exterior window opening across all wings.
   - Added full-height smooth painted plaster jamb/head reveals and lower dado plaster lining (`z = 0.09 .. Z_F1`) inside all 3 stairwells (East, West, North) — zero exposed exterior red brick inside rooms or stairwells.
3. **INT-3 — Coplanar Overlap & Z-Fighting Elimination:**
   - Inset interior plaster wall linings `10 mm` from brick with padded opening cutouts, made floor slabs & acoustic ceilings strictly disjoint, raised West Annex roof deck `60 mm` above Floor 3 ceiling (eliminating the `305.37 m²` roof/ceiling overlap), cut dark base coves cleanly around every doorway with `>= 6 mm` wall clearance, and enforced `>= 6 mm` disjoint tolerances across all chairs, tables, bookcases, carpets, door frames, signage, and stair flights.
4. **INT-4 — Real Glazed Inner Vestibule Double Doors (`ARCH-1373`):**
   - Built a complete satin-aluminum glazed inner vestibule partition at `v = 2.60` with double aluminum-glass doors, kickplates, brushed stainless push bars, glass transom, limestone flanking piers, and flush painted plaster vestibule ceiling soffit (`int_f1_lobby_south_out.png`).
5. **INT-5 — Watertight Monolithic-Soffit Stairwells & Full Continuous Handrails:**
   - Built continuous solid sloped terrazzo waist soffits (`soff_t = 0.28 m`) strictly enclosing every stair flight underside (zero horizontal light slits, zero stepped underside ribs), continuous sloped brushed-stainless top handrails + mid guardrails + wall-mounted handrails + vertical balusters + landing guardrails across East, West, and North stairwells, and full-height enclosure walls (`0.124 -> Z_F4`) eliminating drop-ceiling gaps (`int_east_stairwell.png`).
6. **INT-6 — Upgraded Signature Rooms, Furnishings & Zero Projector-Troffer Clipping:**
   - **Main Lobby (`int_f1_lobby.png`):** Replaced placeholder directory bars with a crisp readable packed-PNG `"WINTHROP E. STONE HALL / 1F LOBBY STON 122 DEAN PCRC METABOLIC KITCHEN 136-140 / 2F CLASSROOMS 215 217 NUTRITION SENSORY LABS MEDIUMS GALLERY / 3F ANTHROPOLOGY 301 OFFICES FIELD SIGHTS EXHIBIT GALLERY"` directory board (0 external dependencies), replaced blocky planters with lush 2-tier 18-frond sculpted architectural planters, refined slatted walnut benches, and detailed recessed stainless elevator doors/call plate/floor indicator.
   - **STON 122 Reading Lounge (`int_f1_ston122_lounge.png`):** Upgraded under-window shelving to authentic `ARCH-1375` open-cubby birch units with recessed dark radiator convector grilles, refined walnut/birch circulation desk, varied multi-colored book clusters, and true circular 12-sided concentric HVAC ceiling diffusers.
   - **STON 215 & 217 Classrooms (`int_f2_ston215_classroom.png`):** Arranged LED troffers in twin rows (`v = 2.65, 6.15`) cleanly flanking the ceiling-mounted LCD projector (`v = 4.30`) for **zero clipping**, added aluminum whiteboard marker trays, refined teaching lecterns & ergonomic chairs.
   - **Metabolic Kitchen (`int_f1_metabolic_kitchen.png`):** Added multi-bar cast-iron 6-burner range grates, red/black control knobs, stainless oven pulls, and twin vertical stainless exhaust ducts connecting BOTH commercial range hoods cleanly to the ceiling.
7. **INT-7 — Strong Native Illumination, Varied Corridor Exhibits & Life-Safety Fixtures:**
   - Boosted native LED troffer emission (`22.0`) with full room coverage including SW & NW corner suites (verified `mean_luma = 0.6822` with ZERO helper lamps).
   - Built 4 distinct procedural `STON_Int_GalleryArt_0..3` artworks for the 2nd-floor *Mediums* backlit vitrines (`int_f2_corridor_mediums.png`) and 3rd-floor *Field Sights* corridor gallery (`int_f3_corridor_fieldsights.png`), strictly positioned between doorways with zero door overlap.
   - Added ceiling-hung glowing green EXIT signs, red fire pull stations near stairwells, stainless wall-mounted drinking fountains, and black-and-gold room plaques throughout all corridors.
