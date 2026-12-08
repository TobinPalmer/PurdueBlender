# Independent Visual Review — Rank 133: Duhme (Ophelia) Residence Hall (`r02`)

- **Building ID:** `massing_duhme_ophelia_residence_hall_1bb4e9c`
- **Asset:** `modular/buildings/massing_duhme_ophelia_residence_hall_1bb4e9c.blend`
- **Verified Disk SHA-256:** `b9f71b393087be68621b9704e05af1b88f0082d39d751f8230e195e61ca409ef` (3,829,076 bytes — exact match with `r02/fresh_open_check.json`)
- **Reviewer:** `v-1` (Independent Visual Reviewer)
- **Scores:** **Exterior `8.30 / 10.0`** · **Interior `7.85 / 10.0`** · **Gates: `6 / 7 PASS`** (`no_unresolved_material_discrepancy` FAIL) · **Accepted:** `false`

---

## Summary of `r02` Progress

`r02` represents a huge structural and technical leap over `r01`:
- **All `r01` technical/SAT blockers resolved:** Strict 6.2 mm 2D-clipped SAT dropped from 104 intra-object overlaps to **0 diff-mat / 0 same-mat**, 0/509 blocked glazing, 0/153 bad visible lights, 13/13 packed textures, 0 leaked objects, 0 cameras.
- **Exterior wins:** Brick UV smearing (`EXT-1`) is completely fixed with crisp running-bond brickwork across every orientation (`0°, ±45°, ±90°, ±135°, 180°`); the SE concave step-in corner seam and gable apex coping are sealed; the South entrance now features a smooth curved four-centered Tudor pointed-arch limestone portal and arched oak door; 3D diamond leaded cames appear cleanly on all 4 panes of both levels of the South Oriel Bay (`ext_02`).
- **Interior wins:** B1 floor sky slits and the F4 ceiling roof intrusion are gone; F4 wings are partitioned into a double-loaded corridor with private studios; B1 NE/NW wings are partitioned and furnished (Rec/Billiards, Fitness/Study, Mechanical, Music, Laundry, Study); Community Bath (`int_07`) and Kitchenette (`int_08`) saw huge upgrades; B1 laundry machines now have circular porthole drums (`int_12`).

---

## Score Breakdown

### Exterior Rubric (`8.30 / 10.0`)
| Criterion | Max | Awarded | Key Deductions |
|---|---:|---:|---|
| Windows & openings | 3.0 | **2.25** | `-0.35` daylight glazing blowout (`ext_02`, `ext_07..09`); `-0.25` missing 1F limestone mullions/transoms (`sv_08`, `sv_01`, `sv_02`) & wire-bar 2F/3F casements (`sv_09`); `-0.15` solid opaque blank white flanks on SE 3F limestone bay (`ext_05`, `ext_06`). |
| Signature architecture | 2.5 | **2.05** | `-0.25` SW/SE wing wall-dormers & cross-gables perched above unbroken horizontal eave instead of rising flush around 3F windows (`sv_02`, `sv_07`, `sv_08`); `-0.10` SE bay lacks steep limestone-coped gable roof & sits over blank brick ground cube; `-0.10` SW 1F polygonal bay plinth is flat white stone to grade instead of red brick w/ stone quoins (`sv_02`, `ppbuc01766`) + missing South gable corner downspouts (`sv_01`, `sv_09`). |
| Proportions, wings & roof | 2.0 | **1.80** | `-0.10` unbroken wing eaves flatten Tudor roofline (`sv_07`, `esri_z20`); `-0.10` South front stair rises overly tall with oversized white cheek blocks (`sv_01`, `purdue_duhme_sq.jpg`). |
| Materials, colour & depth | 1.5 | **1.30** | `-0.10` coarse faceted icosahedron shrub blobs in stark white planter troughs (`ext_01`, `ext_03`, `ext_05`); `-0.10` glass lacks Fresnel sky reflection/tint. |
| Whole-building consistency | 1.0 | **0.90** | `-0.10` North courtyard daylight interior aquarium glow (`ext_07..09`) & unexplained ground brick cube beneath SE bay (`ext_05`, `ext_06`). |

### Interior Rubric (`7.85 / 10.0`)
| Criterion | Max | Awarded | Key Deductions |
|---|---:|---:|---|
| Floor levels & slabs | 3.0 | **2.65** | `-0.15` bright door-header gaps (`int_01`, `int_02`, `int_03`, `int_12`, `int_14`) & small ceiling-corner slit (`int_09`); `-0.10` raw exterior red brick still visible inside left window jambs (`int_03`, `int_04`, `int_09`); `-0.10` floating B1 Rec left baseboard (`int_14`) & missing B1 Fitness left baseboard (`int_16`). |
| Layout & evidence | 3.0 | **2.25** | `-0.30` far NW & NE outer wing end pavilions on `F1`/`F2`/`F3` are large empty unfurnished wood-floored boxes (`cutaway_f1`, `cutaway_f2`); `-0.25` F4 attic dormer studios (`int_17`, `cutaway_f4`) have zero dormer windows/daylight; `-0.20` Central Stairwell (`int_11`) thin handrail stick / bare lower flight / landing double seam + no B1 Central Lobby/Tunnel Portal render. |
| Signature spaces | 2.0 | **1.55** | `-0.20` F1 Main Living Room (`int_02` vs `rgcollaborative_image1.jpg`) flat brown firebox blocker, thin brown ceiling strip instead of black plenum recess around white clouds, & cartoon barn art over mantel; `-0.15` sparse F1 Earhart Reading Room (`int_03`, clipart sunglasses portrait, no visible bookcases, blocky green lamp); `-0.10` Oriel Lounge bare cone vases & flat book slabs (`int_04`, `int_09`). |
| Materials, ceilings & lighting | 2.0 | **1.40** | `-0.25` angular wedge sofas, 2-plank L-slab chairs, blank cube wardrobes (`int_17`), brick-like laundry blocks (`int_12`), solid black coffin dumbbell box (`int_16`), blank Kitchenette upper cabinets + 24-gon table + missing ceiling luminaire (`int_08`); `-0.15` blank unnumbered gold corridor plaques (`int_05`, `int_15`), handle-less Kitchenette door, all corridor doors propped wide open; `-0.20` daylight through-glazing mismatch & raw brick jambs. |

---

## Concrete Fixes Required for `r03` -> `10.0 / 10.0`

### Exterior
1. **`EXT-R2-1` (Wall-Dormers, Cross-Gables, & SE Bay):**
   - Break the SW and SE eaves cleanly so every wall dormer and both chimney-crowned cross-gables rise **flush in continuous brickwork around the 3F windows** (`sv_02`, `sv_05`, `sv_07`, `sv_08`).
   - Add real glazed/mullioned angled flank windows AND the **steep limestone-coped gable roof** intersecting the main slate roof on the SE 3F limestone bay (`sv_08`, `esri_z20`).
   - Replace/resolve the unexplained blank brick ground cube beneath the SE bay (`ext_05`, `ext_06`).
2. **`EXT-R2-2` (Daylight Glazing & Limestone Window Mullions):**
   - Upgrade exterior glazing shader with realistic Fresnel sky reflection + subtle cool-dark exterior reflectance (using Cycles Light Path / Backfacing separation so daylight exteriors stop glowing like aquariums in `ext_02` and `ext_07..09` while interior outward views stay clean).
   - Rebuild the **SE 1F 4-light + 4-transom cream limestone-mullioned Living Room window** (`sv_08`), add cream limestone transom bars to the South flanking 1F windows (`sv_01`), give the **SW 1F polygonal bay** a **red-brick + staggered limestone corner quoin base** below the water-table (`sv_01`, `sv_02`, `ppbuc01766`), and replace thin wire crossbars on 2F/3F paired casements with bold dark paired vertical casement stiles (`sv_09`).
3. **`EXT-R2-3` (Foundation Plantings, South Stair Cheeks, & Downspouts):**
   - Replace coarse geometric icosahedron/sphere shrub blobs and stark bright-white planter troughs (`ext_01`, `ext_03`, `ext_05`) with organic layered evergreen juniper & perennial beds in warm-tan low stone curbing with dark mulch (`sv_01`, `purdue_duhme_sq.jpg`).
   - Refine South entry stair cheek walls to lower stepped limestone curbs and add the vertical dark-bronze downspouts in the South gable re-entrant brick corners (`sv_01`, `sv_09`).

### Interior
4. **`INT-R2-1` (Watertightness, Empty Wing Ends, F4 Dormer Daylight, & Stairwell):**
   - Partition and furnish **both far NW & NE outer wing end pavilions on F1, F2, and F3** (eliminating the empty end rooms in `cutaway_f1` & `cutaway_f2`).
   - Give F4 attic studios real gabled dormer/gable windows and sloped attic ceiling character (`int_17`, `cutaway_f4`).
   - Close all bright door-header light gaps (`int_01`, `int_02`, `int_03`, `int_12`, `int_14`) and the small ceiling-corner gap above the left pilaster in `int_09`.
   - Extend 4-sided interior white plaster window reveal liners deeper so **zero raw exterior red brick** shows inside window jambs (`int_03`, `int_04`, `int_09`).
   - Drop the B1 Rec Room left baseboard flush to the floor (`int_14`) and add baseboard to the left wall of B1 Fitness Lounge (`int_16`).
   - Rebuild Central Stairwell (`int_11`) with a proper wall-mounted handrail & multi-bracket returns, continuous lower-flight guardrail & clear treads/risers, and a seamless terrazzo top landing; add an interior render of the **B1 Central Lobby / Windsor Tunnel Portal** (`TO WINDSOR DINING & SHEALY HALL`) and one outer-end suite/lounge.
5. **`INT-R2-2` (Signature Room Fidelity):**
   - **F1 Main Living Room (`int_02` vs `rgcollaborative_image1.jpg`):** Carve a deep recessed dark firebox with 3D wrought-iron grate, charred oak logs, and warm glowing embers; model the dark-charcoal/black recessed ceiling plenum around dropped white acoustic clouds; replace the cartoon barn painting over the mantel with refined Purdue/Windsor art.
   - **F1 Amelia Earhart Reading Room (`int_03`):** Add tall stocked dark-oak bookcases, shaded brass banker lamps, armchairs, and a refined archival sepia/typographic Earhart tribute plaque (replacing the oval-sunglasses clipart).
   - **F2/F3 Oriel Bay Lounges (`int_04`, `int_09`):** Replace bare tapered-cone vases and flat slabs with detailed floral vase/books/table lamp.
6. **`INT-R2-3` (Furniture, Signage, & Fixture Craftsmanship):**
   - Soften/round sofa cushions/armrests and replace 2-plank L-slab chairs with contoured-back chairs across lounges, dining areas, music room, and suites.
   - Print legible room numbers on corridor brass plaques (`int_05`, `int_15`) and vary corridor door swing angles (mostly closed / slightly ajar with paneled faces & shaped levers).
   - Add paneled doors & brass handles to student wardrobes (`int_17`), layered duvets & twin pillows to beds, and pull `int_06` camera back to frame the full furnished suite including its exterior window.
   - Add Shaker doors/chrome pulls to Kitchenette upper cabinets, smooth 48-seg tabletop, ceiling luminaire, and door lever (`int_08`).
   - Replace brick-like white/pink blocks in B1 Laundry (`int_12`) with woven laundry baskets/folded towel stacks + utility sink & wall sign; upgrade B1 Fitness (`int_16`) to an angled 2-tier steel dumbbell rack w/ hex dumbbells + treadmill arms/consoles; angle B1 Music stand desks w/ printed sheet music & ribbed acoustic wall panels (`int_13`).
