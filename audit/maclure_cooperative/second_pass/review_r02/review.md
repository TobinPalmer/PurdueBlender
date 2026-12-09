# Independent Visual Review — Maclure Cooperative (`maclure_cooperative`, R137) — `r02`

- **Reviewer:** `v-2` (Independent Visual Reviewer 2)
- **Reviewed Asset:** `modular/buildings/maclure_cooperative.blend`
- **Verified Asset SHA-256:** `84a4448328c9e642531b159a0e3bcf3391b2418cdf5e309aee7deff950ce48ab` (matches disk `sha256sum`, `fresh_open_check.json`, `verify_r02.json`, and builder submission)
- **Exterior Score:** **8.80 / 10.0** (up from `7.60 / 10.0` in `r01`)
- **Interior Score:** **9.05 / 10.0** (up from `6.20 / 10.0` in `r01`)
- **Acceptance Status:** **NOT ACCEPTED (`accepted: false`)** — Threshold is `10.0 / 10.0` on BOTH exterior and interior with all 7 gates passing.

---

## Summary of Major Progress in `r02`

Every single critical structural/technical finding from `review_r01` was genuinely resolved:
- **Technical / Fresh-Open Verification:** Exact SHA-256 match, `Asset_maclure_cooperative` & `AssetRoot_maclure_cooperative` compliant, `38` objects (`11` meshes, `26` invisible Cycles AREA lights, `1` root empty), `0` stray objects/cameras/fonts, `8/8` packed textures, **`0 / 0` SAT overlaps (`<= 6.0 mm` incl. intra-object)**, **`0 / 64` blocked exterior glazing**, **`0 / 26` bad visible lights**.
- **Exterior:** All `r01` roof detachments, NE cliff-ear overhang, North gable diagonal slit, East cross-gable trench/fin/eave hole, West roof poke-through strip, and boulder SAT hits are 100% fixed; shutters now read authentic muted burgundy/oxblood and the boulder reads as mottled Indiana limestone.
- **Interior:** All `r01` envelope holes (3F CAD daylight/attic void, 2F hall wall slit, Basement floor hole, slanted-wall ceiling gaps, 2F bath oak floor bleed), missing stair guardrails, sawtooth stair undersides, kitchen range/cabinet window collisions, and laundry pipe/troffer collision are 100% resolved; hero fireplace, piano, recessed kitchen sink, CAD wire-ring fans/bunk ladders, and basement hopper windows/laundry fixtures are dramatically improved.

---

## Rubric Breakdown

### Exterior (`8.80 / 10.0`)
| Criterion | Awarded | Max | Key Deductions |
|---|---:|---:|---|
| Windows/openings | 2.80 | 3.00 | `-0.20`: West 1F bay window is a rectangular flat-capped box with undivided side glass (`ext_01`, `ext_05`, `ext_06`) instead of a 3-sided canted bay with hipped roof (`35_EXT`). |
| Signature architecture | 2.05 | 2.50 | `-0.20`: Missing horizontal closed-pediment eave-return cornices on SE front & West gables (`35_EXT`, `36_EXT`); `-0.15`: SE porch roof is shed with South white gable instead of hipped shingle roof (`35_EXT`, `36_EXT`); `-0.10`: Central chimney too short/squat with oversized pale cap (`35_EXT`). |
| Proportions/wings/roof | 1.90 | 2.00 | `-0.10`: Minor valley step/crease at East cross-gable junction (`ext_p02`) & West bay roof cap. |
| Materials/color/depth | 1.15 | 1.50 | `-0.25`: **90°-rotated vertical shingle courses on ALL East & West roof slopes** (`ext_05`, `ext_08`, `ext_09`, `ext_10`, `ext_p02`, `plan_02`, `plan_03`); `-0.10`: Grazing-angle specular washout on West roof slope (`ext_06`). |
| Whole-building consistency | 0.90 | 1.00 | `-0.10`: Horizontal vs. vertical shingle orientation mismatch on perpendicular slopes (`ext_09`, `ext_10`, `ext_p02`). |

### Interior (`9.05 / 10.0`)
| Criterion | Awarded | Max | Key Deductions |
|---|---:|---:|---|
| Floor levels/slabs | 2.80 | 3.00 | `-0.10`: Full-height vertical wall seam behind mirror/vanity on 2F Bath North wall (`int_09b`) + faint Yeehaw ceiling seam (`int_08`); `-0.05`: Missing ~8 cm baseboard corner segment in 1F Office (`int_06`) & SW notch stop (`int_03`); `-0.05`: Small dark notch where 2F→3F stair stringer meets 2F ceiling (`int_p02`). |
| Layout/evidence | 2.80 | 3.00 | `-0.10`: 1F Foyer radiator overlaps right edge of South window trim (`int_01` vs `01_1F`) & `M` floor inlay mostly cropped; `-0.10`: `int_09`/`int_p03` stare into solid bath end-walls instead of down the aisle (`26_2F`), `int_p05` duplicates `int_11` instead of showing BUM TV/Boiler, `int_08` hides Yeehaw dresser drawer faces. |
| Signature spaces | 1.70 | 2.00 | `-0.10`: Rigid 90° 1F Office chair & sparse office (`int_06` vs `11_1F`); `-0.10`: Boxy 1F Living parlor chairs/bare coffee table (`04_1F`) & colliding BUM corner sofa arms (`int_11` vs `30_BSM`); `-0.10`: Chunky raised rectangular white vanity sink blocks in 2F Bath (`int_09b`). |
| Materials/ceilings/lighting | 1.75 | 2.00 | `-0.15`: 2F Bath floor renders as flat smooth light-gray sheet instead of dark charcoal ceramic slate tile grid (`26_2F`); `-0.05`: Missing curtains/blinds in Foyer/Living/Kitchen; `-0.05`: Smooth untextured matte blue 3F CAD floor/ceiling vs painted plank/beadboard (`28_CAD`). |

---

## Gates (`6 / 7` Passed)
1. **Correct identity:** PASS
2. **Reference coverage:** PASS (39 official tour photos + GIS FID 822 + Esri Z20 + 2018 3DEP LiDAR NDHM)
3. **No unresolved material discrepancies:** **FAIL** (see concrete findings below)
4. **Fresh-open check:** PASS (`0/0` SAT `<= 6.0 mm`, `0/64` blocked glazing, `0/26` bad lights)
5. **Expected collection/export:** PASS (`Asset_maclure_cooperative`, `AssetRoot_maclure_cooperative`)
6. **Portable dependencies:** PASS (`8/8` packed textures, `0` external libs/fonts)
7. **No footprint/orientation/scale regression:** PASS

---

## Concrete Fixes Required for `r03` (Path to `10.0 / 10.0`)

### Exterior
1. **`EXT-R2-1` — Fix 90°-rotated roof shingles on E/W slopes & grazing specular washout (`ext_05`, `ext_06`, `ext_08`, `ext_09`, `ext_10`, `ext_p02`):** Orient roof shingle brick courses horizontally (parallel to eaves) on ALL East-facing and West-facing slopes (main East slope, SE porch roof, main West slope) using slope-aligned UVs or directional material axes; raise shingle roughness (`0.88–0.93`) and lower `Specular IOR Level` (`~0.20–0.25`) so the West slope never washes out to smooth beige in `ext_06`.
2. **`EXT-R2-2` — Add Queen Anne horizontal pediment eave-return cornices (`ext_01`, `ext_02`, `ext_05` vs `35_EXT`, `36_EXT`):** Add crisp horizontal white cornice/pent-eave returns across the base of BOTH the SE front South cross-gable and the SW West gable directly above the 2F windows.
3. **`EXT-R2-3` — Make SE covered porch roof hipped (`ext_02`, `ext_03` vs `35_EXT`, `36_EXT`):** Replace the flat-ended South-facing white triangular shed end with a hipped gray-shingle porch roof wrapping cleanly around the SE corner.
4. **`EXT-R2-4` — Refine central brick chimney height & cap (`ext_01`, `ext_02`, `ext_05` vs `35_EXT`, `36_EXT`):** Raise the slender red-brick chimney shaft to ~`1.7–1.9 m` above the main ridge (comparable to a 2F window height above flashing) and replace the wide pale overhanging cap with a flush brick top and slim dark metal flue cap.
5. **`EXT-R2-5` — Canted West dining bay window & East valley miter (`ext_01`, `ext_05`, `ext_06`, `ext_p02`):** Convert the West 1F bay into a 3-sided canted bay with framed angled sash windows and a sloped/hipped gray shingle roof (`35_EXT`), and tighten the minor valley step/crease on the East cross-gable South valley (`ext_p02`).

### Interior
6. **`INT-R2-1` — Close remaining subtle seams/gaps (`int_09b`, `int_06`, `int_03`, `int_p02`):** Eliminate the full-height vertical wall seam behind the 2F Bath mirror/vanity (`int_09b`) and faint Yeehaw ceiling seam (`int_08`), close the ~8 cm baseboard corner gap in 1F Office (`int_06`) and SW notch stop (`int_03`), and seal the small dark notch at the top of the 2F→3F stair stringer (`int_p02`).
7. **`INT-R2-2` — 2F Bath dark slate tile floor, recessed vanity sinks & clean verification angles (`int_09`, `int_09b`, `int_p03`, `int_p05`, `int_01`, `int_08`):** Texture `MC_Floor_Slate` as dark charcoal ceramic tile grid with grout lines (`26_2F`), replace chunky raised vanity sink blocks with recessed basins + curved chrome faucets (`int_09b`), aim `int_09`/`int_p03` down the 2F Bath aisle from the North end so patterned shower curtains & stall doors are clearly visible, aim `int_p05` at the BUM TV console/barn door & Boiler Room, pull `int_01` slightly back to show the full foyer `M` inlay, and angle `int_08` to show the Yeehaw dresser drawers/pulls.
8. **`INT-R2-3` — Radiator clearance, hero furniture polish & window/CAD finishes (`int_01`, `int_02`, `int_03`, `int_06`, `int_10`, `int_11`):** Shift the 1F Foyer radiator clear of the South window casing (`int_01`), soften the 1F Office chair & add printer stand/art (`int_06` vs `11_1F`), upgrade 1F Living parlor chairs to oval-back silhouettes & add coffee-table tray (`04_1F`), merge Basement BUM sofas into a continuous L-sectional without corner arm collision (`30_BSM`), add window curtains/blinds in Foyer/Living/Kitchen, and add subtle painted tongue-and-groove plank/beadboard texture to the 3F CAD navy floor and ceiling (`28_CAD`).
