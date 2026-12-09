# Independent Second-Pass Visual Review — R200 Alpha Phi (`massing_house_301841331_735e92f`) `review_r01`

- **Reviewer:** `verifier-2` (Independent Visual Reviewer #2, Gemini)
- **Asset:** `modular/buildings/massing_house_301841331_735e92f.blend`
- **Verified SHA-256:** `c4dd392a7a4af3cb8ebbc3f56ca3e75595282e4acee80d75f039d62df20c00d2` (matches `revision_r01/metadata.json`)
- **Blender Version:** `5.3.1` (fresh-opened with `--factory-startup`)
- **Scores:** **Exterior `8.4 / 10.0`** · **Interior `5.4 / 10.0`** · **Overall `6.9 / 10.0`**
- **Verdict:** **`accepted = false`** (strict `10.0 / 10.0` exterior + interior acceptance standard; **9 findings `R01-F01`–`R01-F09`** require fixes in `revision_r02`)

---

## 1. Executive Summary

`revision_r01` makes a strong structural leap over the erroneous 2-story red-brick baseline, faithfully recreating the real 4-story Mid-Century Collegiate Modern / New Formalist white-masonry L-shaped Alpha Phi chapter house at 801 David Ross Rd (Purdue GIS FID 648 `SOAF`, verified against HP Legacy exterior photography, Panhellenic photos, and Bing Bird's Eye z21). The `4-4-2` / `4-2` / `2-4-2` recessed L3–L4 waffle-grid bays, scored cream CMU stair towers with dark bronze crown bands, NE 5-bay arched dining arcade with cantilevered Level-2 terrace, SE porte-cochere, and charcoal EPDM roof with `4+3` condensers and central RTU all read accurately. Clean technical hygiene is achieved on BVH SAT overlaps (`0/0/0` at `4 mm` & `6 mm`), normals (`0 / 6,540` inverted closed shells), non-manifold edges (`0`), blocked exterior glazing (`0 / 606`), mirrored art UVs (`0 / 38`), sky leaks (`0`), flat 2-node shaders (`0 / 59`), visible lights (`0 / 79`), and packed textures (`10 / 10`).

However, fresh-open inspection and 6 independent Cycles verification probes (`review_r01/renders/r01_v_*.png`) uncover **1 failed technical gate (`132` truly floating disconnected components >18 mm)** plus **major exterior and critical interior architectural/furnishing defects** that prevent acceptance:

1. **Floating components (`132` at 18 mm) & detached SE `Α` crossbar (`R01-F01`)**
2. **Missing partition wall & door on BOTH L3 and L4 between the Landing Study Lounge and SW 2-bed bedroom (`R01-F02`)**
3. **Unsupported floating central stair mid-landing across courtyard glazing with ZERO guardrail and spearing/crossing handrails (`R01-F03`)**
4. **Exterior courtyard concrete staircase slashing diagonally across Level-1 glazing (`R01-F04`)**
5. **Cartoonish smooth-blob shrubs/marshmallow hydrangea & pinched triangular notch on circular firepit seat wall (`R01-F05`)**
6. **Featureless placeholder commercial kitchen blocks, un-hollowed flat sink slabs, bare hood & bare cylinder stockpot (`R01-F06`)**
7. **L3/L4 communal bathroom un-hollowed flat white puck sinks, blank monolith vanity, bare stalls & stall-window clash (`R01-F07`)**
8. **L2 sunroom blocky L-box piano, solid firebox-less corrugated fireplace block & rigid flat-plank drapes (`R01-F08`)**
9. **Doorless L3/L4 corridors & bedrooms, rigid cube/2-plank/doorless-box furniture across L1–L4 & exposed raw CMU strip in SE Entry Vestibule (`R01-F09`)**

---

## 2. Technical Audit Gates (Fresh-Open Blender 5.3.1)

| Gate | Measured | Status |
|---|---:|:---:|
| SHA-256 verification | `c4dd392a...20c00d2` (exact match) | PASS |
| Scene / Collection / Root contract | `Scene` / `massing_house_301841331_735e92f` / identity world bounds `[-1138.12,-1094.40] × [750.41,781.85] × [-0.10,14.84] m` | PASS |
| Stray / unparented / cameras / fonts | `0` / `0` / `0` / `0` | PASS |
| External libraries / unpacked images | `0` / `0` (`10 / 10` packed RGBA PNGs) | PASS |
| Visible AREA lights (`bad_visible_lights`) | `0 / 79` | PASS |
| Flat 2-node shaders | `0 / 59` | PASS |
| Inverted closed shells / non-manifold edges | `0 / 6,540` / `0` across all `16` meshes (`63,186` verts, `46,540` faces) | PASS |
| Strict same-facing BVH SAT overlaps (`>=20 cm²`) | `diff=0, xobj=0, sobj=0` at both `4 mm` & `6 mm` | PASS |
| **Truly floating disconnected components (`>18 mm`)** | **`132` floating** (`Ext_Signage`, `Int_Artwork`, `Int_Furnishings`, `Int_Stairs_Railings`) | **FAIL** |
| Blocked exterior glazing panes | `0 / 606` | PASS |
| Mirrored `Mat_Art_*` UVs | `0 / 38` | PASS |
| Direct sky leaks | `0` | PASS |

---

## 3. Scoring Breakdown

### Exterior — `8.4 / 10.0`
| Criterion | Score | Max | Summary |
|---|---:|---:|---|
| Windows / openings / fenestration | `2.3` | `3.0` | Faithful waffle bays & 5-bay dining arcade (`0` blocked panes), but courtyard stair wall/column/railing slashes across L1 & lower L2 courtyard windows (`r01_v_ext_02`), and L3/L4 bath stalls cross exterior windows (`r01_v_int_04`). |
| Signature architecture / ornament | `2.0` | `2.5` | Authentic 4-story Mid-Century Modern identity, but detached floating `Α` crossbar + unpinned letters (`r01_v_ext_01`), pinched firepit seat-wall notch (`r01_ext_10`), and smooth-ball boxwoods / marshmallow hydrangea (`r01_ext_02`, `08`). |
| Proportions / roof / silhouette | `1.9` | `2.0` | Crisp 4-story L-massing and accurate EPDM roof (`4+3` condensers + RTU); minor pinch at firepit seat wall and stair/fenestration clash. |
| Materials / color / depth | `1.3` | `1.5` | Clean 59-material PBR library (`0` flat shaders); plasticky smooth foliage blobs & chalky courtyard stair concrete up close. |
| Whole-building consistency | `0.9` | `1.0` | Strong 4-sided consistency and `0/0/0` SAT; floating signage & courtyard stair clash. |

### Interior — `5.4 / 10.0`
| Criterion | Score | Max | Summary |
|---|---:|---:|---|
| Architectural layout / circulation / fidelity | `1.3` | `2.5` | Good 4-level zoning, but missing L3 & L4 SW bedroom partition walls (`r01_cut_03`, `04`), zero L3/L4 bedroom doors (`r01_int_10`, `r01_v_int_03`), guardrail-less unsupported central stair mid-landing (`r01_v_int_01`), and bath stalls crossing windows (`r01_v_int_04`). |
| Furnishings / fixtures / equipment realism | `1.1` | `2.5` | Placeholder commercial kitchen blocks (`r01_v_int_02`), un-hollowed flat puck bath sinks & blank vanity (`r01_v_int_04`), blocky L-box piano & firebox-less corrugated fireplace & flat-plank drapes (`r01_int_05`, `06`), cube sofas/brick pillows, 2-plank stick chairs, doorless box wardrobes, bare dining tables. |
| Materials / lighting / trim / signage | `1.3` | `2.0` | Good lighting (`79` invisible AREA lights), `0` flat shaders, `0` mirrored art; raw exterior CMU exposed at SE Entry Vestibule threshold (`r01_int_04`) and background rooms/mirrors, blank L3/L4 corridors without room plaques/sconces, coarse wood striping. |
| Zero clipping / floating / geometry errors | `0.7` | `1.5` | `0/0/0` SAT & `0` inverted shells, but **`132` floating components (>18 mm)** plus crossing/spearing central stair handrails and unsupported mid-landing (`r01_v_int_01`). |
| Cutaway & room-by-room visual polish | `1.0` | `1.5` | Legible 4-level cutaways expose the missing L3/L4 bedroom partitions; close-up rooms read sparse/blocky. |

---

## 4. Actionable Findings (`R01-F01`–`R01-F09`)

- **`R01-F01` [Critical — Technical / Ext+Int] 132 truly floating components (`>18 mm`) & detached SE `Α` crossbar:**
  - *Evidence:* `inspection_report.json` (`truly_floating_18mm_count = 132`), `r01_v_ext_01_se_sign_shrubs.png`.
  - *Fix:* Connect the `Α` horizontal crossbar cleanly to both legs, miter the apex cleanly, and mount all `ΑΦ` bronze letters & `ALPHA PHI • 801` plaque onto the masonry with physical bronze standoff pins. Seat all `Int_Artwork` frames/panels flush to drywall (`<=2 mm`), and ground/attach floating `Int_Furnishings` (L1 kitchen) and `Int_Stairs_Railings` (SW tower) components so `truly_floating_18mm_count == 0`.
- **`R01-F02` [Critical — Interior Layout] Missing partition wall & door between L3 & L4 Landing Study Lounge and SW corner 2-bed bedroom:**
  - *Evidence:* `r01_cut_03_level3_full_plan.png`, `r01_cut_04_level4_full_plan.png`.
  - *Fix:* Build full-height drywall partitions with baseboards, crown molding, and framed swinging oak doors separating both L3 and L4 SW 2-bed bedrooms from the public stair/study lounges.
- **`R01-F03` [Critical — Interior Staircase] Unsupported central stair mid-landing across courtyard window, missing guardrail, and spearing/crossing handrails:**
  - *Evidence:* `r01_v_int_01_floating_stair_landing.png`, `r01_int_07_l2_grand_floating_stair.png`.
  - *Fix:* Add structural steel header beams/wall-mounted support brackets tying the mid-landing into the side piers/floor framing (so it never hovers loosely across glazing), enclose the entire open landing perimeter with a continuous wrought-iron/oak guardrail, and smoothly miter/return all sloped handrails into vertical posts with zero protruding spear tips or handrail crossings.
- **`R01-F04` [Major — Exterior Fenestration] Courtyard concrete grand stair cuts diagonally across Level-1 glazing:**
  - *Evidence:* `r01_v_ext_02_courtyard_stair_window.png`, `r01_ext_05_courtyard_stairs_closeup.png`.
  - *Fix:* Re-coordinate the exterior courtyard staircase footprint, under-landing column, and adjacent L1/L2 courtyard window bays so the solid concrete stair wall and railing never bisect any window opening.
- **`R01-F05` [Major — Exterior Site/Patio] Smooth-blob shrubs/hydrangea & pinched firepit seat-wall notch:**
  - *Evidence:* `r01_ext_01`, `r01_ext_02`, `r01_ext_08`, `r01_ext_10_topdown_roof_plan.png`.
  - *Fix:* Replace smooth boxwood spheres and the pure-white marshmallow hydrangea blob with layered multi-cluster leafy foliage shrubs and textured blossom clusters in dark mulch beds. Rebuild the circular firepit seat wall as a smooth uniform-thickness limestone arc with crisp squared end caps (removing the inward triangular beak).
- **`R01-F06` [Major — Interior Kitchen] Commercial kitchen placeholder blocks:**
  - *Evidence:* `r01_v_int_02_kitchen_blocks.png`, `r01_int_03_l1_commercial_kitchen.png`.
  - *Fix:* Rebuild the 6-burner range with stainless oven doors/handles, recessed control panel with red/chrome knobs, cast-iron spider grates, and backsplash/high-shelf; add angled stainless baffle grease filters & lights inside the exhaust hood; carve true recessed stainless double/3-comp sink basins into the counter with gooseneck pre-rinse faucet and open under-shelf legs; upgrade the stockpot with rolled rim, side handles, and lid plus prep props and commercial wall shelving/cooler detail.
- **`R01-F07` [Major — Interior Bathrooms] L3/L4 communal bathroom un-hollowed puck sinks, blank vanity, bare stalls & stall-window clash:**
  - *Evidence:* `r01_v_int_04_l3_bath_stalls_sinks.png`, `r01_int_12_l3_communal_bathroom.png`.
  - *Fix:* Carve recessed undermount porcelain sink basins with drains/faucets/soap dispensers into a detailed cabinet vanity (framed panels, toe-kick, vanity sconces, paper-towel dispenser, trash); add metal headrails, hinges, latches, coat hooks, and ADA floor undercuts to stalls; re-bay stalls/windows so no stall partition sits across an exterior window.
- **`R01-F08` [Major — Interior L2 Sunroom/Living] Blocky L-box piano, solid firebox-less fireplace & rigid flat-plank drapes:**
  - *Evidence:* `r01_int_05_l2_formal_living.png`, `r01_int_06_l2_piano_sunroom.png`.
  - *Fix:* Model a curved-rim baby grand piano (propped lid + stick, music desk + sheet music, individual white & raised black sharp keys, curved lyre + 3 brass pedals, padded bench); carve a real dark recessed firebox with stone hearth, grate, glowing logs/embers, and carved marble surround/mantel; replace rigid flat drape planks with pleated/gathered curtain panels on brass rods with finials.
- **`R01-F09` [Major — Interior Residential Polish & SE Vestibule Trim] Doorless L3/L4 corridors, blocky furniture & exposed interior CMU strip:**
  - *Evidence:* `r01_int_01`, `02`, `04`, `08`, `10`, `11`, `r01_v_int_03_l3_open_bedroom_lounge.png`.
  - *Fix:* Add paneled swinging oak doors, lever handles, and numbered room plaques (`301`–`308`, `401`–`408`) + corridor sconces/framed art along L3 & L4; upgrade cube sofas/brick pillows, flat 2-plank stick chairs, slab beds, and doorless box wardrobes to contoured cushioned furniture, tapered-leg chairs, paneled wardrobes with hardware/plinths, layered bedding, and dressed dining tables; furr/trim over the raw exterior CMU masonry strip at the SE Entry Vestibule interior glass threshold (and interior CMU exposed in background rooms/mirrors) and dress the entry console.
