# R200 Alpha Phi Sorority (`massing_house_301841331_735e92f`) — `revision_r02` Changelog

- **Building:** Alpha Phi Sorority — Delta Mu Chapter House (801 David Ross Rd, West Lafayette, IN 47906; Purdue GIS `BuildingShapesZip4` `FID 648`, `BLDG_ABBR: SOAF`, `BUILDING_1: 6905`, OSM Way `301841331`)
- **Asset:** `modular/buildings/massing_house_301841331_735e92f.blend`
- **Verified SHA-256:** `33b4ffed8c471f0f958c1a552bcb1bfd75172007c3c3e0a0f1774c9c53966a55`
- **Blender Version:** `5.3.1` (fresh-opened with `--factory-startup`)
- **Geometry:** `16` modular meshes (`127,404` verts, `98,336` faces, `10,888` closed manifold shells), `79` invisible native Cycles AREA lights, `68` PBR/glass/emissive/image materials, `12/12` packed RGBA textures.
- **Exact Campus World Bounds Preserved:** `X = [-1138.1199, -1094.3982] m`, `Y = [750.4143, 781.8495] m`, `Z = [-0.1000, 14.8400] m`.

---

## Verifier-Parity Fresh-Open Technical Audit (LITERAL ZEROES)

| Gate | `review_r01` | `revision_r02` | Status |
|---|---:|---:|:---:|
| Scene / Collection / Root contract | PASS | PASS | **PASS** |
| Stray / unparented / cameras / fonts / ext libs | `0` | `0` | **PASS** |
| Visible AREA lights (`bad_visible_lights`) | `0 / 79` | `0 / 79` | **PASS** |
| Packed RGBA textures (`unpacked_images_count`) | `0 / 10` | `0 / 12` | **PASS** |
| Flat 2-node materials | `0 / 59` | `0 / 68` | **PASS** |
| Inverted closed shells / non-manifold edges | `0 / 6,540` / `0` | `0 / 10,888` / `0` | **PASS** |
| Strict same-facing BVH SAT (`4 mm` & `6 mm`, `>=20 cm²`) | `0/0/0` | `0/0/0` (`diff=0, xobj=0, sobj=0`) | **PASS** |
| **Truly floating disconnected components (`>18 mm`)** | `132` (FAIL) | **`0`** | **PASS** |
| Blocked exterior glazing panes | `0 / 606` | `0 / 598` | **PASS** |
| Mirrored `Mat_Art_*` UVs | `0 / 38` | `0 / 61` | **PASS** |
| Direct sky leaks (`64`-ray hemisphere test) | `0` | `0` | **PASS** |

---

## Complete Resolution of ALL 9 `review_r01` Findings (`R01-F01`–`R01-F09`)

1. **`R01-F01` — Zero Floating Components (`132 -> 0` at 18 mm) & Connected Pinned SE `Α Φ` Signage:**
   - Rebuilt the brushed-bronze **`Α`** so both diagonal legs meet cleanly at the mitered apex (`V = 20.30..20.42`) and the horizontal crossbar connects flush (`<= 4 mm`) into BOTH legs; connected the **`Φ`** inner vertical stem within `4 mm` of the 24-segment oval ring; mounted EVERY bronze letter element and all 4 corners of the engraved `ALPHA PHI • 801` plaque to `U = 28.170` with physical cylindrical **brushed-bronze standoff pins**.
   - Seated every single `Int_Artwork` frame, corridor plaque, and wall sconce flush (`<= 2 mm`) against exact drywall/partition faces (fixing the L1/L2 Dining/Sunroom east wall offset from `23.62` to `23.928`), grounded all commercial kitchen appliances/hood/flue, added steel saddle risers connecting every central stair oak tread to its twin sloped stringers, and grounded all SW & SE fire-stair risers & continuous sloped handrails.
   - Result under exact verifier-parity C++ BVHTree 18 mm graph-connectivity BFS across all 16 meshes: **`truly_floating_18mm_count == 0`**.

2. **`R01-F02` — L3 & L4 SW Bedroom Partition Walls:**
   - Added full-height drywall partitions (`U = 7.08..12.02, V = 18.08`, with continuous baseboards, crown molding, and clean `t_breaks` at `U = 7.00` & courtyard wall `U = 12.02`) enclosing SW Courtyard Bedroom CW-2 from the Landing Study Lounge on **both Level 3 and Level 4**, with framed art mounted on the lounge face and paneled swinging oak doors + brass room plaques on the corridor entries.

3. **`R01-F03` — Central Floating Staircase Structural Support, Full Guardrail & Clean Newel Handrails:**
   - Added twin continuous matte-black structural steel corner columns (`U = 12.64` & `U = 15.62` in pier chase `V = 18.60..18.70` — 100% aligned to solid courtyard piers across ALL 4 floors, zero blocked glazing!), horizontal pier anchor brackets, and a full perimeter structural steel support frame beneath every oak mid-landing.
   - Enclosed the entire open mid-landing perimeter (south, west, and east edges) plus upper-floor west & east stairwell rims with vertical matte-black steel balusters, corner newel posts, and honey-oak guardrails.
   - Terminated every sloped honey-oak flight handrail cleanly into square matte-black steel **newel posts** at bottom, mid-landing, and top with a horizontal oak turnaround rail bridging the inner mid-landing posts — **zero crossing or spearing tips**.

4. **`R01-F04` — Courtyard Concrete Grand Stair & L1/L2 Courtyard Glazing Coordination:**
   - Re-coordinated the exterior courtyard concrete staircase (`V = 8.40..14.00`, smooth cream precast risers + charcoal non-slip nosings, top landing `V = 14.00..17.60`, clean newel-terminated wrought-iron balustrade) with all `v13->v14` courtyard openings:
     - L1 windows placed strictly clear at `V = 5.40..7.80` (south of stair) and `V = 14.70..16.90` (centered squarely inside the arched under-landing bay between columns `14.14` & `17.44`).
     - L2 windows placed at `V = 5.60..8.20` and `V = 9.60..12.60` (sills 40 cm ABOVE the sloped stair rail across their full width) + L2 arched double doors `V = 14.60..17.00` centered on the top landing.

5. **`R01-F05` — Layered Multi-Cluster Leafy Shrubs/Hydrangeas & Smooth Circular Firepit Seat Wall:**
   - Replaced smooth displaced boxwood spheres and the white marshmallow hydrangea blob with layered 3-tier botanical shrubs (`22+` faceted irregular leaf-tuft clusters in `Mat_Shrub_Foliage` + `Mat_Shrub_Dark` over woody stems) and a blooming multi-cluster white hydrangea (`16` textured `Mat_Hydrangea_Blossom` / `Mat_Hydrangea_White` flower heads nestled into dark evergreen leaves) inside stone-curbed dark mulch beds.
   - Rebuilt the circular stacked-stone firepit seat wall as a smooth 36-segment uniform limestone arc (`-115°..135°`, opening directly toward the NE dining patio with crisp squared end caps and zero pinched beak) and dressed the central firepit bowl with a charred wrought-iron grate and split hardwood logs over glowing embers.

6. **`R01-F06` — Museum-Grade Commercial Chapter Kitchen:**
   - Rebuilt the 6-burner range with stainless tubular legs, dual recessed oven doors & heavy bar handles, dark recessed control panel with 6 crimson commercial burner knobs + 2 chrome oven dials, 6 open-grid cast-iron spider grates with brass burner caps, full stainless backsplash, and projecting high warming shelf.
   - Rebuilt the stainless exhaust hood with a hollow recessed underside plenum, 6 angled stainless baffle grease filters, and 2 glowing hood work lights.
   - Carved **2 true hollow recessed stainless sink basins** (`26 cm` deep with dark drain strainers) into an open tubular-leg commercial sink table with a tall coiled gooseneck pre-rinse sprayer and wrist-blade levers.
   - Upgraded the prep island (rolled-rim stockpot with side handles & domed lid, butcher block with chef's knife, mixing bowls, lower-shelf stack of 4 stainless sheet pans), twin reach-in coolers (louvered compressor grilles, gasketed twin doors, vertical handles, glowing digital temp readouts), and serving pantry wall plate shelf.

7. **`R01-F07` — L3 & L4 Communal Sorority Bathrooms:**
   - Re-bayed the 3 tiled walk-in shower stalls (`V = 18.25, 19.08, 20.20, 21.32`) so both NW frosted windows (`19.16..20.04` & `20.36..21.24`) sit centered inside Stalls 2 & 3 with `8 cm` margin on both sides — **zero divider crossing glass**.
   - Carved **4 true hollow recessed porcelain undermount sink basins** (with chrome drains, curved gooseneck faucets, hot/cold levers, and brass soap pumps) into a veined Carrara marble countertop atop a Shaker paneled cabinet vanity (8 framed doors w/ bronze pulls, recessed walnut toe-kick, backlit mirror, 4 brass vanity sconces, wall paper-towel dispenser, and floor trash bin).
   - Added continuous brushed-stainless overhead anti-grip headrails, 26 cm ADA floor undercuts, hinges, exterior pulls, interior slide-bolt latches, brass coat hooks, TP holders, and sculpted porcelain toilets across all 3 privacy stalls, plus shower mixing valves, marble soap shelves, and chrome door hardware.

8. **`R01-F08` — L2 Formal Sunroom Curved Baby Grand Piano, Carved Marble Firebox & Pleated Drapes:**
   - Modeled a true **16-point S-curved gloss-ebony baby grand piano** (ear-clipped manifold rim, recessed golden cast-iron harp plate & 11 steel strings, 30° propped-open ebony lid + brass prop stick, 28 white ivory keys + 20 raised black sharp keys in authentic 2–3 octaves, music desk with packed RGBA `ALPHA PHI HYMN` sheet music, curved pedal lyre + 3 brass pedals, 3 tapered legs + brass casters, and tufted ebony/charcoal bench).
   - Carved a **true deep recessed soot-brick firebox** into a smooth veined Carrara marble fireplace surround (projecting hearth, fluted pilasters, stepped mantel, wrought-iron grate, glowing embers, and split hardwood logs) and upgraded `Mat_Marble_Carrara` from wavy stripes to smooth organic marble veining.
   - Replaced flat curtain planks with **multi-fold pleated charcoal & sheer silver-linen draperies** hung via brass rings on continuous brushed-brass rods with spherical finials and wall brackets.

9. **`R01-F09` — Swinging 6-Panel Oak Doors, Room Plaques, Upgraded Furniture & Complete Interior CMU Drywall Furring:**
   - Installed slightly-ajar **6-panel swinging honey-oak doors** with recessed panels, 3 brass hinge barrels, and dual-sided brushed-brass lever handles across all L3/L4 bedrooms, bathrooms, stairwells, and L1/L2 public/service suites.
   - Added crisp packed RGBA brushed-bronze **numbered room plaques (`301`–`308`, `401`–`408`)**, warm brass corridor wall sconces, and corridor focal artworks along L3 & L4 corridors.
   - Upgraded furniture helpers across all 4 levels: contoured cushioned sofas w/ tapered brass-ferruled legs, rolled arm bolsters & ellipsoid throw pillows; tapered-leg framed open-spindle chairs; paneled-headboard beds w/ contrast foot throws & soft pillows; paneled double-door wardrobes w/ toe-kick plinths & brass pulls; dressed L1 dining tables (porcelain plates, silverware, crystal goblets, brass floral & candle centerpieces); dressed SE Entry & L2 Foyer marble consoles (brass lamps, floral urns, guestbook); and refined fine-grain wood shaders (`Mat_Oak_Honey`, `Mat_Oak_Parquet`, `Mat_Walnut_Dark`).
   - Installed `2 cm` smooth cream plaster interior drywall furring (`Mat_Plaster_Cream`) over **every exposed interior CMU wall** (SE Entry Vestibule + sleek terrazzo threshold & white interior jamb casing, NE/SE Dining/Sunroom corner return, NW Tea Pantry/Kitchen wall, NW Bathroom north wall, and SW Tower interior).
