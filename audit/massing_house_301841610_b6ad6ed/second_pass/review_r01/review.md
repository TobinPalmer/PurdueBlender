# Independent Second-Pass Visual Review (`review_r01`) — R216 Evans Scholars House (`massing_house_301841610_b6ad6ed`)

- **Building:** Purdue University Evans Scholars Chapter House (1001 Hilltop Drive, West Lafayette, IN 47906; Purdue GIS `FID 631` `SOES`, OSM Way `301841610`)
- **Asset Reviewed:** `modular/buildings/massing_house_301841610_b6ad6ed.blend` (`2,717,501` bytes)
- **Verified SHA-256:** `0bc7e3c374e1c7644d98de643f76c95bc768cc4277919afc595861105eb2d1a2`
- **Reviewer:** `verifier-3` (Independent Visual Reviewer #3, Gemini)
- **Blender Version:** `5.3.1` (fresh-open independent technical audit + 8 independent Cycles Metal GPU verification probe renders)
- **Scores:**
  - **Exterior:** **`7.90 / 10.0`**
  - **Interior:** **`7.40 / 10.0`**
  - **Overall:** **`7.65 / 10.0`**
  - **Accepted:** **`false`** (strict `10.0 / 10.0` exterior + interior acceptance threshold with all gates passing)

---

## 1. Executive Summary

`revision_r01` nails the **core geometry hygiene on the very first pass** — hitting literal zeroes across **every geometric technical gate** (`0/0/0` strict plane-bucketed BVH SAT at both `4 mm` & `6 mm`, `0/7,761` inverted closed shells, `0/4,355` floating islands at BOTH `18 mm` & `25 mm`, `0/312` blocked exterior glazing faces, `0/36` mirrored primary UVs, `0/61` flat 2-node shaders, `45/45` invisible Cycles AREA lights) while faithfully reconstructing the exact 18-vertex H-plan footprint (`θ = -21.801°`, `Z_RIDGE = 9.45 m` matching Purdue GIS `31 ft`), iconic East classical pedimented portico, East cross-ridge gold-domed cupola, tall NE brick chimney, South curved barrel awning, North terrace awning + NW concrete patio deck, and a rich two-story collegiate interior.

However, independent Blender 5.3.1 shader auditing and 8 targeted Cycles probe renders confirmed **6 crisp, actionable findings (`R01-F01`–`R01-F06`)** — expanding on the builder's own transparent self-check notes — that must be resolved in `revision_r02` for a locked `10.0 / 10.0`:
1. **Shader coordinate & palette defects (`R01-F01`):** 6 `ShaderNodeTexBrick` materials (`ES_RedBrick`, `ES_Firebrick`, `ES_SubwayTile`, `ES_ShingleRoof`, `ES_BathTile`, `ES_KitchenTile`) feed `Object` coordinates, creating **bright pink-and-white vertical pinstripes** across all exterior brick walls, chimney, firebox, kitchen backsplash, and 2F shower walls, plus a pale featureless light-gray roof, mint/sage awnings & shutters instead of deep dark Evans forest green, wavy diagonal ripples on `ES_OakFloor`, and `/tmp/` filepaths retained on all 6 packed images.
2. **Exterior details (`R01-F02`):** Square-panel pediment crest (text clipping top rim) instead of circular medallion, barely-legible faint monument sign lettering, featureless cube NE HVAC condensers lacking louvers/fan grilles, and tiny 3-ball shrubs.
3. **Interior doorway obstructions & wet rooms (`R01-F03`, `R01-F04`):** 1F Director's Suite queen bed headboard blocks the En-Suite Bath south door (`r01_probe_int_01`), bare Director En-Suite Bath lacks a shower/tub (`r01_probe_int_02`), 2F West Spa Bath ajar Stall #1 door swings across the entry doorway (`r01_probe_int_04`), 1F Guest Powder Room vanity is a blank monolithic white box (`int_07`), 2F East Spa Bath window is clear unfrosted glass (`r01_probe_int_05`), and the kitchen coffee station is a plain white/black cube (`int_05`).
4. **Props, trim & barren landings (`R01-F05`, `R01-F06`):** Faceted low-poly green sphere urns (`int_01`, `int_04`), puck-like pool pockets & blank TV console (`int_06`), basic cylinder golf bags & black laundry brackets (`int_09`), ~2.5 m crown gap above the NE fireplace crest (`int_02`), outside-corner trim cutbacks (`r01_probe_int_01`), and barren 2F East/West stairwell landings (`int_10`, `int_cut_02`).

---

## 2. Independent Blender 5.3.1 Technical Audit (`inspection_report.json`)

| Gate / Check | Result | Independent Measurement |
|---|---|---|
| Asset SHA-256 Match | **PASS** | `0bc7e3c374e1c7644d98de643f76c95bc768cc4277919afc595861105eb2d1a2` |
| Scene / Sole Collection / Identity Root | **PASS** | `Building_massing_house_301841610_b6ad6ed` / `Asset_massing_house_301841610_b6ad6ed` / `AssetRoot_massing_house_301841610_b6ad6ed` |
| Objects / Meshes / Stray / Cameras / Fonts | **PASS** | `53` objs (`7` meshes = `96,024` verts / `73,937` polys), `0` stray, `0` unparented, `0` cameras, `0` fonts |
| Invisible Lights (All Ray Types) | **PASS** | `45 / 45` invisible (`0` visible to camera/glossy/transmission) |
| Strict BVH SAT (`4 mm` & `6 mm`) | **PASS** | **`diff=0, cross=0, same=0`** at BOTH `4 mm` & `6 mm` (`160,878` tris) |
| Inverted Closed Shells | **PASS** | **`0 / 7,761`** inverted |
| Floating Components (`18 mm` & `25 mm`) | **PASS** | **`0 / 4,355`** floating at BOTH `18 mm` & `25 mm` |
| Exterior Glazing Blockage | **PASS** | **`0 / 312`** blocked |
| Mirrored Primary Textured UVs | **PASS** | **`0 / 36`** mirrored |
| Flat 2-Node Shaders | **PASS** | `0 / 61` (`59` bumped) |
| Portable Image Paths | **FAIL** | `6 / 6` packed RGBA textures retain `//../../../../../../../../tmp/Tex_ES_*.png` filepaths |
| Brick Shader Coordinate Orientation | **FAIL** | `6` `ShaderNodeTexBrick` materials fed by `Object` coords (`ES_RedBrick`, `ES_Firebrick`, `ES_SubwayTile`, `ES_ShingleRoof`, `ES_BathTile`, `ES_KitchenTile`) |

---

## 3. Actionable Findings for `revision_r02`

- **`R01-F01` (Critical, Ext+Int Materials):** Switch all 6 `ShaderNodeTexBrick` materials (`ES_RedBrick`, `ES_Firebrick`, `ES_SubwayTile`, `ES_ShingleRoof`, `ES_BathTile`, `ES_KitchenTile`) from `Object` to proper horizontal UV/box coordinates; deepen `ES_RedBrick` to rich warm Georgian red-russet horizontal running-bond brick; darken `ES_ShingleRoof` to medium-dark charcoal-slate architectural shingles with crisp horizontal course relief; deepen awnings & shutters to dark Evans forest green (`#103820`); replace wavy diagonal ripples on `ES_OakFloor` & wood grain with crisp straight plank/wood grain; and clear `/tmp/` paths from all 6 packed image datablocks (`img.filepath = ""`).
- **`R01-F02` (Major, Ext Details):** Mount the East pediment Evans Scholars crest on a circular medallion (insetting `"EVANS SCHOLARS / PURDUE 1967"` cleanly inside the green ring); darken `"EVANS SCHOLARS / 1001 HILLTOP DRIVE"` monument sign lettering for crisp legibility; add side intake louvers & top fan grilles to all 4 NE HVAC condensers; upgrade tiny 3-ball shrubs to fuller layered foundation boxwood hedges.
- **`R01-F03` (Critical, Int Layout/Doors):** Relocate the 1F House Director's Suite queen bed or En-Suite Bath door (`u=-19.34`) so the headboard no longer blocks the door (`r01_probe_int_01`); add a tiled walk-in shower + towel bar & baseboards inside the bare 1F Director's En-Suite Bath (`r01_probe_int_02`); and shift/flip 2F West Spa Bath stalls so ajar Stall #1 door no longer swings across the bathroom entry door (`r01_probe_int_04`).
- **`R01-F04` (Major, Int Fixtures):** Add paneled shaker cabinet doors, brass pulls & recessed toe-kick to the blank monolithic white 1F Guest Powder Room vanity (`int_07`); assign frosted privacy glass to the clear 2F East Spa Bath exterior window (`r01_probe_int_05`) & shift `int_14` camera clear of the stall edge; upgrade the plain white/black kitchen coffee station into a detailed stainless dual-carafe brewer on a counter w/ cabinets/shelving (`int_05`).
- **`R01-F05` (Major, Int Props):** Replace low-poly faceted mint-green spheres in East Foyer & Dining floral urns with multi-stem layered foliage & floral clusters (`int_01`, `int_04`); recess billiards table pockets flush into rail corners & add paneled doors + brass pulls to the blank TV lounge media console (`int_06`); add sculpted club heads/straps/pockets to the caddie locker golf bags & switch stark black laundry shelf brackets to white/wood (`int_09`).
- **`R01-F06` (Major, Int Trim & Landings):** Close the ~2.5 m crown molding gap above the NE Fireside Great Room fireplace crest (`int_02`) & outside-corner baseboard/crown cutbacks in Director's Suite (`r01_probe_int_01`); furnish the vast barren 2F East & West stairwell overlook landings (`int_10`, `int_cut_02`) with study tables/reading chairs, rugs, consoles & framed chapter art/composites.
