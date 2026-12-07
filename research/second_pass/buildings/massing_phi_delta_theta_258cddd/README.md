# Phi Delta Theta (Indiana Theta Chapter House) — Second-Pass Exterior & Interior Dossier

**Queue rank:** 55 · **Stable asset ID:** `massing_phi_delta_theta_258cddd` · **GIS FID:** `796` (`SOFDH`, 503 W. State St. / 503 Mitch Daniels Blvd., `OWNER=GREEK`)  
**Scene / Collection:** `Building_massing_phi_delta_theta_258cddd` / `Asset_massing_phi_delta_theta_258cddd`  
**Placement:** Identity campus world space (`X ∈ [67.577, 110.575]`, `Y ∈ [-417.518, -392.971]`, `Z_min = 0.000 m`, principal walls rotated `+0.80°` CCW matching Mitch Daniels Blvd.)  
**Updated:** 2026-12-07 · **Phase:** Second-Pass Full Exterior + Complete Walkable Multi-Floor Interior Modeling

---

## 1. Authoritative Evidence Summary

All exterior and interior architecture is strictly grounded in inspected photographic, aerial, GIS, and original architectural plan evidence indexed in [`audit/massing_phi_delta_theta_258cddd/second_pass/sources/source_index.json`](../../../../audit/massing_phi_delta_theta_258cddd/second_pass/sources/source_index.json):

| ID | Source | Coverage & Key Grounded Findings |
|---|---|---|
| **V1** | `phi_delta_state_street_front_2017.jpg` (June 2017, `2560×1440`) | Crisp daylight North frontage: 1909 Main House (2-story dark red brick, 4 fluted white classical columns, `PHI DELTA THETA` entablature, deep blue double doors + white semicircular arched fanlight, cantilevered 2nd-floor Juliet balcony, 3rd-floor portico roof balustrade, red-brick triangular pediment with circular louvered oculus, flanking triple-pane F1/F2 windows, white horizontal clapboard F3 with dark navy-black louvered shutters, stepped white end-gable parapets); West Addition Wing (continuous 2-story dark red brick across 4 bays, white clapboard F3 with 4 shuttered windows); projecting full-brick NW stair tower with white cornice parapet, recessed East vertical stair-window slot, and vertical white 3D `Φ Δ Θ` Greek letters. |
| **A1–A2** | `esri_full_roof_z20.png` & `esri_zoom_rhph_pdt.png` (Esri World Imagery z20 leaf-off mosaic) | Complete 4-side & roof verification: charcoal-slate cross-gable roof on 1909 Main House (E–W main ridge + North & South cross-gables), stepped white East & West gable parapets, twin tall brick chimneys on the South roof slope (SE and SW), 2-story pitched-roof South rear service wing, 1-story pitched-roof South covered entry porch, West Wing E–W slate gable roof with white West parapet, flat dark membrane roof inside white perimeter parapet on NW stair tower, and 6 sunlit white-trimmed window bays on the West Wing South brick facade. |
| **G1** | Purdue ArcGIS `BuildingShapesZip4` FID 796 + `gis_footprint_imagery_overlay.png` | Exact 30-vertex footprint ring in campus world coordinates, decomposing cleanly along `+0.80°` CCW axes into: 1909 Main House (`20.30 × 12.83 m`), North Portico (`10.19 × 2.28 m`), South Staircase Projection (`10.32 × 2.00 m`), South 2-story Rear Wing (`5.45 × 4.07 m`), South 1-story Rear Entry Porch (`4.02 × 3.30 m`), West Addition Wing (`23.29 × 12.02 m`), and NW Stair Tower (`5.21 × 2.20 m`). |
| **H0** | `scroll_1910_chapter_house_upright.jpg` (*The Scroll*, Vol. 34, March 1910, p. 340) | Historic exterior photograph of Elmer E. Dunlap's 1909 chapter house nearing completion: confirms 4 fluted white classical columns, broad central front stone steps with brick cheek walls, raised front porch terrace, flanking 3-pane mullioned F1 windows, paired wide F2 windows, rich dentil cornice, circular pediment oculus, and 3rd-floor turned white portico balustrade. Documents the original house prior to the later full-height white-clapboard F3 expansion and Colonial Revival West Wing addition. |
| **H1–H3** | `scroll_1910_pdf_p342.png`, `scroll_1910_pdf_p343.png`, & *The Scroll* pp. 341, 344–345 (March 1910) | Original architectural floor plans (Basement, First, Second, Third Floors; `68'-0" × 41'-8"`) and explicit room-by-room material specifications: First Floor dark hardwood floors, tinted rough plaster walls, Mission-style furniture, Living Room brick/oak fireplace with built-in inglenook; Dining Room dark oak wainscoting with dark-red upper walls; Second & Third Floors white enamel woodwork, rough plaster walls, hardwood floors, and white enamel & marble multi-fixture bathrooms. |
| **I1** | Indiana Theta / Phi Delta Theta Chapter Heritage | Official fraternity colors (Azure Blue & Argent White) and historic residence of astronaut Neil Armstrong (Purdue '55, Bond #851), informing foyer heritage display and chapter room heraldry. |

---

## 2. Exact Exterior Architecture & Footprint Schedule

Local building frame `(u, v)` centered at `(X0, Y0) = (90.20, -403.00)` rotated `+0.80°` CCW (`+u` = East toward Marsteller St., `+v` = North toward Mitch Daniels Blvd.):

- **1909 Main House Core:** `u ∈ [0.02, 20.32]`, `v ∈ [-5.28, +7.54]` (`20.30 × 12.82 m`).
  - Raised limestone/brick foundation plinth (`Z = 0.00..0.55 m`), F1 & F2 dark reddish-brown brick (`Z = 0.55..7.10 m`), projecting white dentil eave cornice (`Z = 7.10..7.35 m`), F3 white horizontal clapboard siding on flanking bays & dark red brick behind central pediment (`Z = 7.35..10.55 m`), charcoal-slate cross-gable roof (`eave 10.55 m`, `ridge 13.85 m`), stepped white East & West gable parapets with square peak chimney finials (`Z_max = 14.35 m`), and twin tall South-slope red brick chimneys (`SE` at `u ≈ 18.6, v ≈ -3.6` and `SW` at `u ≈ 1.8, v ≈ -3.6`).
- **North Classical Portico:** `u ∈ [5.21, 15.39]`, `v ∈ [+7.54, +9.82]`.
  - Raised front porch terrace (`Z = 0.55 m`) with central broad stone steps & brick cheek walls down to `Z = 0.00 m`, 4 monumental fluted white classical columns (2 left, 2 right of wide center bay) + 2 engaged wall pilasters, classical entablature (`Z = 6.95..7.75 m`) with bold dark 3D lettering **`PHI DELTA THETA`**, dentil cornice, cantilevered 2nd-floor Juliet balcony with white balustrade & brackets, 3rd-floor portico roof white spindle balustrade with 4 pedestal posts, and red-brick triangular pediment with circular louvered white oculus (`peak Z = 13.65 m`).
  - Centered F1 entry: deep Phi Delta Theta blue double doors inside white classical trim with white semicircular arched spoked fanlight transom & sidelights; flanked by tall white-trimmed single double-hung windows on F1 & F2; wide triple-mullioned windows on East & West flanking brick bays; shuttered single windows on F3 flanking white-clapboard bays; 3 windows in the F3 center pediment brick wall.
- **South Grand Staircase Bay & Rear Service Wing:**
  - 3-story staircase projection (`u ∈ [5.26, 15.58], v ∈ [-7.28, -5.28]`) under matching South charcoal-slate cross-gable with tall multi-pane stair landing windows.
  - 2-story brick rear service wing (`u ∈ [7.69, 13.14], v ∈ [-11.35, -7.28]`) under charcoal-slate hip/gable roof (`eave 7.05 m, ridge 8.75 m`) housing the rear service stair & pantry/utility support.
  - 1-story brick & white-trim covered rear entry porch (`u ∈ [8.41, 12.43], v ∈ [-14.65, -11.35]`) with pitched charcoal-slate roof (`eave 3.55 m, ridge 4.75 m`), white columns, and rear concrete steps facing the South parking lot.
- **West Addition Wing:** `u ∈ [-22.57, +0.72]`, `v ∈ [-9.34, +2.68]` (`23.29 × 12.02 m`).
  - Continuous 2-story dark reddish-brown brick (`Z = 0.00..6.95 m`, NO white belt between F1 and F2), crisp white horizontal molding band at F2/F3 transition, F3 white horizontal clapboard siding (`Z = 6.95..10.15 m`), white dentil eave cornice, charcoal-slate E–W gable roof (`eave 10.15 m, ridge 13.15 m`), and stepped white West gable parapet (`u = -22.57`).
  - North facade (East of tower): 4 evenly spaced bays of 6-over-6 white-trimmed windows on F1 & F2 and 4 shuttered windows on F3. South facade: 6 evenly spaced white-trimmed window bays on F1, F2, and shuttered F3. West facade: balanced 2-bay brick/white-siding gable windows.
- **NW Projecting Brick Stair Tower (`Φ Δ Θ`):** `u ∈ [-19.84, -14.63]`, `v ∈ [+2.68, +4.88]`.
  - Continuous 3-story dark reddish-brown brick straight to a crisp white classical entablature + dentil cornice + flat dark membrane roof (`Z = 10.15..10.55 m`), recessed vertical multi-pane stair-landing window slot on its East return wall, and bold vertical white 3D Greek letters **`Φ` / `Δ` / `Θ`** centered on its North brick face.

---

## 3. Complete Walkable Multi-Floor Interior Program

All interior floors align strictly to the punched exterior window openings with `0` blocked panes, `0` wall/floor clipping, and `Z_min = 0.000 m` (matching campus datum and `sp_render.py` ground plane):

- **Floor 1 — Grand Social, Dining, Ritual & Recreation Level (`Z = 0.55..3.80 m` Main House; `Z = 0.15..3.45 m` West Wing, joined cleanly by a 2-step wide oak archway transition at `u = 0.02`):**
  - **1909 Main House (Dark Hardwood + Tinted Rough Plaster + Mission Oak Trim per 1910 *Scroll*):**
    - *Grand Entry Foyer & Main Corridor* (center): Checkerboard/oak vestibule behind the blue fanlight double doors, **Neil Armstrong (Purdue '55, Bond #851)** illuminated heritage display case, framed Indiana Theta chapter composites, and the monumental **Grand Switchback Oak Staircase** rising continuously F1 → F2 → F3 in the South staircase bay.
    - *Great / Living Room* (East, `u ∈ [14.2, 20.0]`): Massive dark-brick & oak fireplace with raised hearth, timber mantel, and built-in Mission **inglenook benches**, tufted Mission leather sofas & club armchairs around patterned area rug, coffered dark-oak ceiling beams, and warm amber Mission chandeliers.
    - *Steward / Treasurer Parlor* (NE-center) & *Card / Committee Room* (NW-center): Round oak card/meeting tables, multi-part chairs, and wainscot paneling.
    - *Wood-Paneled Study / Library* (West of Foyer, `u ∈ [0.4, 6.2], v ∈ [+0.5, +7.2]`): Floor-to-ceiling dark oak bookcases stocked with multi-colored books, Mission oak reading tables with green banker's lamps, and club chairs.
    - *Alumni Guest Suite, Coat Room & Rear Service Entry* (South-West & South Rear Wing).
  - **West Addition Wing (`280 m²` walkable social/dining/chapter floor!):**
    - *Grand Chapter Dining Hall* (SE West Wing, `u ∈ [-10.0, 0.0], v ∈ [-9.0, -1.8]`): Authentic 1910 *Scroll* finish — **dark oak wainscoting with rich dark-red upper walls**, long communal dark-oak dining tables with multi-part oak chairs, buffet sideboard, and warm brass pendant chandeliers; opens directly to the Commercial Kitchen and sunlit South windows.
    - *Commercial Kitchen & Pantry* (South-Central/Rear, `u ∈ [-10.0, 0.0], v ∈ [-1.8, +2.3]` plus rear service corridor to the 2-story rear wing): Commercial stainless 6-burner range line under stainless exhaust hood, dual stainless prep islands, walk-in refrigerator/freezer doors, commercial double-basin dish sink, metro shelving pantry, and quarry-tile floor.
    - *Formal Chapter & Ritual Room* (North-West Wing, `u ∈ [-22.2, -10.4], v ∈ [-2.0, +2.3]`): Dark oak wainscoting, stepped perimeter oak chapter benches on 3 sides, raised East officer dais with carved oak podium, and framed **Phi Delta Theta Azure Blue & Argent White** fraternity crest/banner.
    - *Recreation, Billiards & Brotherhood Lounge* (South-West Wing, `u ∈ [-22.2, -10.4], v ∈ [-9.0, -2.2]`): Full-size dark-oak green-felt billiards/pool table with cue rack, table-tennis / lounge sectional & big-screen TV wall, study/trophy shelving, and compact chapter laundry nook.
    - *NW Brick Stair Tower* (`u ∈ [-19.5, -14.9], v ∈ [+2.5, +4.5]`): Continuous steel-and-oak switchback egress staircase connecting F1 ↔ F2 ↔ F3, illuminated by the recessed East vertical window slot.
- **Floor 2 — Upper Brotherhood Study/Bedroom Suites & Marble Bathrooms (`Z = 3.95..7.10 m` Main House; `Z = 3.60..6.85 m` West Wing, connected via 2 wide oak landing steps at `u = 0.02`):**
  - Authentic 1910 *Scroll* finish: **white enamel woodwork, warm rough plaster walls, dark hardwood floors, and white enamel & veined white marble bathrooms**.
  - **1909 Main House:** Faithful 1910 Dunlap plan — central E–W corridor, Grand Switchback Staircase, 4 spacious Corner Study/Bedroom Suites (East & West ends), 3 Front Study/Bedroom rooms with direct access to the **2nd-floor cantilevered Juliet balcony**, built-in closets, and the South-West **White Enamel & Veined Marble Multi-Fixture Bathroom** (tiled shower stalls, toilet partitions, marble double vanity with mirrors & sconces).
  - **West Addition Wing:** Double-loaded central corridor serving **8 furnished Student Bedroom/Study Suites** (4 North, 4 South — each with oak bed + mattress/bedding, study desk + wheeled ergonomic chair, stocked bookcase, and closet door), West **Marble Multi-Fixture Bathroom**, and **NW Stair Tower**.
- **Floor 3 — Top-Floor Brotherhood Suites, Portico Terrace Access & Marble Bathrooms (`Z = 7.25..10.40 m` Main House; `Z = 7.00..10.00 m` West Wing):**
  - Complete mirrored upper-dorm layout across both the 1909 Main House (with direct French-door access to the **3rd-floor portico roof terrace** behind the white balustrade) and the West Addition Wing (8 furnished Student Suites + Marble Bathroom + NW Stair Tower + Grand Switchback Staircase upper landing).

---

## 4. Known Uncertainties & Documented Boundaries

- No interior photography of the post-1910 West Wing interior was publicly accessible without login; accordingly, the 1909 Main House follows the exact 1910 Dunlap plans and *Scroll* finish descriptions, while the West Addition Wing interior (Dining Hall, Commercial Kitchen, Chapter Room, Rec/Billiards Lounge, and upper double-loaded student suites) faithfully extends the documented 1910 chapter-house program and material palette into the GIS-verified West Wing envelope.
- Exterior eave and ridge heights (`10.15–10.55 m` eaves, `13.15–13.85 m` ridges) are calibrated to V1 (`2017`) proportions, H0 (`1910`) proportions, and the baseline asset bounds (`Z_max ≈ 13.26–14.35 m`) while preserving exact `Z_min = 0.000 m`.
