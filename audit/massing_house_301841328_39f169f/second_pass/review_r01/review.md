# Independent Verification Review (`review_r01`) — R220 Theta Chi Fraternity — Alpha Delta Chapter (`800 David Ross Rd`)

- **Building ID:** `massing_house_301841328_39f169f` (Purdue GIS `FID 760`)
- **Revision Reviewed:** `revision_r01` (`d178089a`)
- **Asset:** `modular/buildings/massing_house_301841328_39f169f.blend` (`6,710,516` bytes)
- **Verified SHA-256:** `a47b46f38f6098e4a24cc9bf478531bbd5e9a359ee68d607d7e76da406021dea` (exact match)
- **Reviewer:** `verifier-4` (Independent Blender 5.3.1 Fresh-Open Forensic Audit + 7 Cycles Metal GPU Probes)
- **Verdict:** **NOT ACCEPTED (`accepted: false`) — Exterior `7.6 / 10.0` · Interior `5.4 / 10.0` · Overall `6.5 / 10.0`**

---

## 1. Executive Summary & Strengths

`revision_r01` nails the macro orientation and architectural concept of 800 David Ross Rd:
- **Verified Orientation & Massing:** Resolved South-Southwest front orientation toward Tower Drive (`esri_aerial_fid760_overlay.jpg`), preserved campus world-space contract (`Building_massing_house_301841328_39f169f` / sole `Asset_...` / identity `AssetRoot_...` at `(0,0,0)`), accurate two-tier interlocking hip roofs, projecting `ΘΧ` limestone risalit, 3-arch recessed porch loggia, massive East brick chimney w/ flared classical limestone crown, walkout West CMU lower level, and 14.34 m silver flagpole.
- **Clean Hard Forensic Gates Passed:** `0` non-manifold edges · `0 / 2,679` inverted closed shells · **`0 / 2,679` exact BVH BFS floating (`18 mm` & `25 mm`)** · `0 / 154` blocked vertical glazing panes · `0 / 21` mirrored or upside-down image UVs · `0` sky leaks across `16` probed zones (`1,280` rays) · `10/10` portable packed RGBA `//textures/TC_*.png` · `0` flat 2-node / Obj-`TexBrick` / `TEX_WAVE` wood shaders · `0 / 12` camera/glossy-visible AREA lights · `0` strays/cameras/fonts/curves/ext-libs/unparented.

However, our independent AABB-sweep SAT audit and `7` independent Cycles Metal GPU probes (`probe_01`–`probe_07`) uncovered **8 clear, actionable defects (`R01-F01`–`R01-F08`)** — including `7` exact `0.00 mm` SAT overlaps, raw exterior red brick & CMU blocks exposed inside Formal Living, 2F Grand Atrium & every interior window reveal, an unguarded dark `2F` center stair void w/ raw brick exposed in the 3F ceiling hole, `2F` bedroom partitions stopping ~40 cm short of the ceiling, `7`+ unlit/pitch-black rooms, stark doorless single-bed suites & empty `0F` side rooms, broken-dash `Θ` carving, protruding porch arch ears, shiny Play-Doh shrubs on concrete + detached green lawn ramp, unguarded `1.45 m` exterior stairs, and blocky placeholder props (cone flowers, Lego sofas, cylinder pool balls, giant cube library books) — that must be resolved in `revision_r02` before `10.0/10.0` acceptance.

---

## 2. Independent Forensic Gate Summary (`inspection_report.json`)

| Gate / Check | Independent Result (`r01`) | Status |
|---|---|---|
| Asset SHA-256 & Campus World-Space Contract (`Building_...` / `Asset_...` / identity `AssetRoot_...`) | Exact match (`a47b46f3...`), `29` objs (`16` meshes, `12` AREA lights, root) | PASS |
| Stray Audit (`cameras`, `fonts`, `curves`, `libs`, `unparented`) | `0 / 0 / 0 / 0 / 0` | PASS |
| Portable Packed Textures (`//textures/TC_*.png`, 4-ch RGBA) | `10 / 10` packed RGBA, `0` bad/host paths | PASS |
| Material Audit (`flat_2node`, `Obj TexBrick`, `TEX_WAVE wood`) | `0 / 0 / 0` across `52` PBR materials | PASS |
| Ray-Invisible AREA Lights (`visible_camera` / `visible_glossy`) | `0 / 12` camera-visible, `0 / 12` glossy-visible | PASS |
| Topology (`non_manifold_edges`, `inverted_closed_shells`) | `0` / `0 / 2,679` | PASS |
| Exact Surface-to-Surface BVH BFS Floating (`18 mm` & `25 mm`) | `0 / 2,679` at `18 mm` & `0 / 2,679` at `25 mm` | PASS |
| Blocked Vertical Glazing (`154` panes) & Image UVs (`21` faces) | `0 / 154` blocked · `0 / 21` mirrored · `0 / 21` upside-down | PASS |
| Interior-to-Sky Leak Raycast (`16` zones across `0F`/`1F`/`1F-W`/`2F`/`3F-W`, `1,280` rays) | `0` sky leaks | PASS |
| **True AABB-Sweep Exact 2D-Clipped SAT (`dot >= 0.994`, `>= 0.1 cm²`)** | **`4 mm = 7` (`6` limestone trim + `1` spruce) · `6 mm = 7`** | **FAIL** |
| **Polygon-Smooth `>65°` Edges** | **`20`** on `TC_Ext_Landscaping` | **FAIL** |
| **Interior Room Illumination & Enclosure (`probe_03`–`07`)** | `7`+ unlit rooms (`0F` NW, baths, `2F-E`, `2F` center, `3F-W`), short `2F` walls, raw brick inside rooms | **FAIL** |

---

## 3. Findings & Required Fixes (`R01-F01`–`R01-F08`)

| ID | Severity | Scope | Defect & Visual / Forensic Evidence | Required Fix for `revision_r02` |
|---|---|---|---|---|
| **`R01-F01`** | **HIGH** | Exterior | **`7` exact `0.00 mm` SAT overlaps (`4/6 mm`) & `20` smooth `>65°` edges:** `6` `same_obj_diff_shell` overlaps on `TC_Ext_LimestoneTrim` at `Z=5.02 & 5.66 m` (`[-1080.87, 672.9]`) + `1` `same_obj_same_shell` overlap on `TC_Ext_Landscaping` `TC_Foliage_Spruce` (`[-1082.55, 675.43, 0.44]`). | Miter/trim overlapping limestone belt courses & spruce base so true SAT = `0/0/0` at `4 mm` & `6 mm`, and fix all `20` smooth `>65°` edges. |
| **`R01-F02`** | **HIGH** | Exterior | **Broken dashed-segment `Θ` carving & protruding arch springing ears (`probe_01`, `03` vs `theta_chi_national_alpha_delta_house.jpg`):** `Θ` is built from disconnected jagged oval dash pieces with dark cracks; all 3 segmental porch arches have awkward triangular wing ears sticking past the jambs. | Replace with smooth welded extruded `ΘΧ` limestone relief (Blender `FONT`/curve) and flush monolithic arch-to-jamb surrounds with zero protruding ears. |
| **`R01-F03`** | **HIGH** | Exterior | **Glossy Play-Doh green bean shrubs on bare concrete & detached bright lime-green ramp wedge (`probe_01`, `probe_02`, `01`, `02`, `06`):** Smooth shiny green blobs sit straight on bare concrete with zero mulch beds; sharp-edged neon-green flat rectangle sticks out like a yoga mat on the South lawn. | Rebuild shrubs as textured organic multi-lobed evergreen clusters in curbed dark-bark mulch beds (`theta_chi_national_alpha_delta_house.jpg`); replace the bright lime-green wedge with a clean brick/limestone-edged planting terrace flush with `Z = 0.00 m`. |
| **`R01-F04`** | **HIGH** | Exterior | **Unguarded `1.45 m`-high SE & North entry stairs, SW roof eave protrusion & pale sunlit roof (`probe_02`, `01`, `04`, `05`):** 6-step SE terrace stairs (2 open sides) and 6-step North rear stairs have zero handrails/guardrails; dark roof corner protrudes past white soffit (`05` upper-right); West roof reads pale tan in sunlight. | Add stanchioned handrails & landing guardrails to SE & North stairs; trim SW roof corner flush with eave; deepen `TC_Roof_Shingle` charcoal albedo & roughness (`~0.80`). |
| **`R01-F05`** | **CRIT** | Interior | **Raw exterior red brick & CMU block exposed inside Formal Living (`probe_03`, `09`, `10`), 2F Grand Atrium (`probe_04`, `08`) & around EVERY interior window reveal (`08`, `12`, `16`, `probe_06`):** Bare red brick + CMU wall visible beside fireplace; vertical red brick column & horizontal brick ledge across 2F Atrium; zero interior window casings anywhere. | Line ALL interior faces of exterior walls full-height with finished drywall/plaster (`0` exposed exterior brick/CMU inside); frame EVERY interior window opening with painted wood casing/sill/jamb liners; close off/finish the dead porch-ceiling ledge (`probe_04`). |
| **`R01-F06`** | **CRIT** | Interior | **Unguarded dark `2F` center stair void w/ raw brick 3F hole (`probe_05`, `18`), short `2F` bedroom walls (`probe_06`), doorless suites (`17`, `18`) & `7`+ unlit rooms (`probe_05`–`07`, `14`):** `2F` center hall is dark/bare with an unguarded blocky stair & raw brick 3F ceiling opening; `2F-E` bedroom partition stops ~40 cm below ceiling; `0` suite/bath/0F doors; only `12` AREA lights total. | Guard all stairwell openings & add continuous handrails/balusters to all stairs; line 3F stair shaft in drywall; extend EVERY partition full-height to ceiling (`0` gaps); install framed hinged shaker wood doors on all suites/baths/0F rooms; add ceiling fixtures + ray-invisible AREA lights across ALL `0F`, `1F-W`, `2F` & `3F-W` rooms (`0` unlit zones). |
| **`R01-F07`** | **HIGH** | Interior | **Low-craft hero furnishings in Formal Living (`probe_03`, `09`–`11`) & Atrium polish (`07`, `08`, `probe_04`):** Lego-box sofas w/ 10-sided cylinder arms, 5 green dowels + inverted yellow cone "flowers", flat white glowing fireplace card, plain wood board "paddles" & uniform cone trophies, boxy Grandfather Clock; pasted thin-serif Atrium mural plate, coarse faceted curved handrail, blank white EXIT sign back & unfinished stepped block above Atrium parapet. | Resculpt contoured leather sofas (`profile=0.5`), organic floral centerpiece, sculpted fireplace logs/grate/louvered screen, contoured `ΘΧ` paddles & varied trophies, swan-neck Grandfather Clock w/ flanking certificates (`image1743`–`1749`); paint Old English Gothic `Theta Chi / Alpha Delta` flush on stairwell wall (`housing_IMG_0426_2021.jpg`), smooth curved handrail, double-sided EXIT sign, and cap Atrium parapet cleanly. |
| **`R01-F08`** | **HIGH** | Interior | **Stark empty single-bed suites (`16`, `probe_06`), empty `0F` side room (`probe_07`), cylinder pool balls (`14`), giant cube "books" (`15`) & untextured shiny beige plastic floors (`12`, `15`, `16`):** Suites hold 1 red box bed + solid brown cube wardrobe + chairless desk; empty `0F` room; 6-sided vertical cylinders as pool balls; giant pastel Rubik's-cube library books; sparse Kitchen missing lights/sink/knobs/shelves (`13`). | Furnish double suites (2 beds, desks/chairs/lamps, 2-door wardrobes, rugs, baseboards, lights) & communal tiled baths; replace cylinder pool balls w/ spheres & outfit `0F` Study/Laundry room; realistic varied library books & banker's lamps; textured oak plank floors (`12`, `15`, `16`), Dining wainscoting/composites, and fully outfitted Commercial Kitchen w/ ceiling lights, triple sink, range controls & framed rear door. |

---

## 4. Independent Verification Probes Inspected (`review_r01/renders/`)

1. `probe_01_ext_portico_theta_chi_shrubs.png` — Broken dashed-oval `Θ` carving, protruding arch springing ears, glossy Play-Doh shrubs on concrete & neon-green ramp edge.
2. `probe_02_ext_se_stairs_ramp.png` — Unguarded 6-step SE terrace stairs on both sides, Play-Doh shrubs & detached bright-green lawn ramp.
3. `probe_03_int_formal_raw_brick_sofas.png` — Raw exterior red brick over cream CMU inside Formal Living Room, Lego-box sofas w/ 10-sided arms & flat white fireplace card.
4. `probe_04_int_2f_atrium_brick_ledge.png` — Raw exterior red brick vertical column, horizontal brick ledge & window reveals inside 2F Atrium, dead porch-ceiling ledge & blank EXIT sign back.
5. `probe_05_int_2f_unguarded_stair_void.png` — Dark unlit bare `2F` center void, unguarded blocky stair to `3F` with raw exterior red brick inside the 3F ceiling hole & doorless rooms.
6. `probe_06_int_2f_east_suite_unlit.png` — Unlit `2F` East brother suite with left partition wall stopping ~40 cm short of ceiling, raw red brick window reveal, solid brown cube wardrobe, chairless desk & shiny plastic floor.
7. `probe_07_int_0f_game_room_dark_side.png` — Bare empty unlit `0F` side room lacking doors, baseboards, lighting & furnishings.
