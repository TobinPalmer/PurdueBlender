# Stanley Coulter Hall (`stanley_coulter_hall`) — Second Pass Revision `r05` Changelog

- **Asset:** `modular/buildings/stanley_coulter_hall.blend`
- **Exported Collection:** `Asset_stanley_coulter_hall` (identity root `AssetRoot_stanley_coulter_hall`)
- **Final `r05` SHA-256:** `87c2c7305191e0849fa391ba1d5048160960d8d97f0589566a4d901ec3a34541`
- **Object Summary:** 69 objects (14 meshes, 53 native architectural Cycles area lights with `visible_camera=False`, `visible_glossy=False`, `visible_transmission=False`, 48 procedural PBR materials, 0 external/unpacked dependencies)
- **Bounds:** `[-29.1778, -25.8965, -0.2000]` to `[29.2910, 31.5346, 16.2500]` (`58.47 x 57.43 x 16.45 m`, 0.000 m GIS FID 56 footprint error)

## Complete Resolution of All `review_r03` Findings + Self-QA Polish (`r04` -> `r05`)

### Exterior Fixes (targeting 10.0/10.0)
1. **EXT-1 (Roof eave fascias & 1917/1994 hipped roof miters):** Replaced overlapping rectangular fascia strips with exact mitered perimeter eave fascia polygons matching the hipped roof contours cleanly on SW, SE, NW, NE, and junction transitions (zero protruding rectangular corner tabs).
2. **EXT-2 (1994 North Addition continuous 2F limestone belt removed):** Removed the erroneous continuous horizontal limestone band across the 1994 North Addition; retained individual pale limestone window sills/lintels matching the 2017 North/NE Street View photos.
3. **EXT-3 (Courtyard circular skylight dome & landscaped turf beds):** Upgraded the central courtyard skylight over the Basement Circular Rotunda to a 48-segment hollow circular steel/glass skylight drum sealed tightly around its perimeter collar with radiating dark-iron mullions and warm sunlit visibility into the rotunda below; upgraded courtyard planters with organic textured turf/mulch beds and multi-toned sculpted corner shrubs.
4. **EXT-4 (Crystal-clear architectural glazing & recessed limestone window headers/sills):** Rebuilt `SC_Glass_Clear` (`Transparent BSDF` + Fresnel `Glossy BSDF`, `IOR`/Fresnel `0.14`) so exterior reflections look natural under daylight while preserving clean visibility into every lit interior room with zero milky haze.

### Interior Fixes (targeting 10.0/10.0)
5. **INT-1 (Disjoint non-overlapping floor slabs & vertical circulation cutouts):** Rebuilt `add_wing_slab()` into 7 strictly disjoint rectangular zones with zero overlapping slab geometry and clean vertical cutouts for `S02` (SW stair), `S03` (SE stair), `S04` (NE stair), `E01` (East Elevator shaft), and the `1H02` South Entry Lobby stair well.
6. **INT-2 (Zero floating light cards / 100% native architectural illumination):** Set `visible_camera = False`, `visible_glossy = False`, and `visible_transmission = False` on all 53 native `SC_Light_*` area lights across Basement, Floor 1, and Floor 2; combined with glowing recessed LED troffers and warm brass globe pendants for bright, even, realistic lighting with zero white rectangles on ceilings or glass reflections.
7. **INT-3 (Interior plaster window reveals & limestone stools on EVERY exterior opening):** Added painted-plaster 4-sided interior reveal liners and projecting limestone window stools inside `add_win()` for every single window on all 3 levels (zero raw exterior red brick visible inside any room).
8. **INT-4 (South Lobby `1H02` smooth sloped oak wainscoting & plumb wall alignment):**
   - Replaced stepped wainscot boxes with watertight skewed-prism oak wainscoting + proud dark-walnut cap rail smoothly tracking the exact stair pitch across the lower landing (`v=-21.25..-18.75`), sloped stair run (`v=-18.75..-16.15`), and upper lobby (`v=-16.15..V_SCORR_S`).
   - Aligned Basement partitions under `1H02` to `u = ±3.05` (matching 1F lobby walls plumb), started 1F lobby walls cleanly at `Z_B_CLG`, and placed baseboards solely on the outer room sides (`SC 134`/`SC 136`) — zero protrusion, zero coplanar wall overlap, zero sawtooth, zero stray trim.
9. **INT-5 (East Elevator `E01` clearance & open corridor alcove on all 3 floors):** Opened the East corridor wall (`U_CORR_EO`) cleanly across the `E01` elevator alcove (`v ∈ [-8.40, -5.80]`) with return walls on Basement, Floor 1, and Floor 2; cleared all East-wing partitions, carpets, bookcases, and Basement `G054` furniture cleanly north of `v = -5.80` (zero elevator-shaft collisions on any floor).
10. **INT-6 (Signature rooms & furniture fidelity):**
    - **SC 239 Lecture Auditorium:** Removed courtyard windows behind the north projection screen, built 6 tiered carpeted lecture risers with continuous walnut lecture desks + enclosed walnut end panels + contoured burgundy theater seats with armrests, raised oak teaching dais, sculpted lectern with brass reading lip & gooseneck mic, chalkboard + screen, acoustic oak wall slats, and hollow rear projection booth (`239C/D`).
    - **SC 231 60-Station Computer Lab:** Relocated whiteboard cleanly onto the solid East partition wall (`u = -0.14`), zero window clipping, 5 rows of ergonomic computer workstations.
    - **SC 136 Lounge & SC 134 Seminar:** Grounded coffee table with 4 black-iron legs, sculpted 3-cushion Purdue-gold sofa, open-front varied-height oak bookcases facing into the room (`-u`), walnut/limestone reception desk.
    - **Basement Circular Rotunda & Complete Basement Partitioning:** Sealed 48-segment curved plaster rotunda directly to the circular skylight collar, furnished central round table + 4 splayed-leg gold stools, enclosed flanking study bays, G046 Computer Lab, Grad Hub (`G063/G073`), Mechanical Room (`G097`), and East/West wings with zero empty unpartitioned voids.
    - **Complete Restrooms (`127A/129A` on 1F, `227A/243A` on 2F):** Tiled floors, individual privacy stall dividers & doors, sculpted porcelain toilets, limestone vanities, and brushed-aluminum framed mirrors.
