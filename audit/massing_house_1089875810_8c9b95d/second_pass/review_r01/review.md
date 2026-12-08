# Independent Visual Review — Stewart Cooperative House (`massing_house_1089875810_8c9b95d`, R139) — `r01`

- **Reviewer:** `v-2` (Independent Visual Reviewer 2)
- **Reviewed Asset:** `modular/buildings/massing_house_1089875810_8c9b95d.blend`
- **Verified Asset SHA-256:** `6f2d701ac819f7ba374559aaf6ccf41a7a50dcacbd51d1930e144318d4e1f753` (verified on disk via `sha256sum`, matching `fresh_open_check.json`)
- **Exterior Score:** **8.60 / 10.0**
- **Interior Score:** **8.35 / 10.0**
- **Acceptance Status:** **NOT ACCEPTED (`accepted: false`)** — Threshold is `10.0 / 10.0` on BOTH exterior and interior with all 7 gates passing.

---

## Summary of Strengths in `r01`

This is an exceptionally strong first revision for a complex 4-level Tudor Revival Indiana-limestone house:
- **Technical Audit (`fresh_open_check.json`):** `0 / 0` strict 2D-clipped SAT (`<= 6.0 mm` across `48,863` faces), `0 / 118` blocked glazing, `0 / 42` bad visible lights, `9 / 9` packed RGBA textures, `0` external libraries/fonts/cameras, exact manifest scene/collection/root in campus world space, exact GIS `FID 802` 16-vertex footprint & LiDAR heights (`11.80 m` ridge/deck, `13.20 m` S chimney, `13.45 m` N chimney).
- **Exterior:** Authentic buff-tan coursed Indiana limestone ashlar, dramatic curved South bell-cast catslide roof over the 3-bay segmental-arched Sun Porch, monumental chimneys, twin semi-octagonal castellated West bay towers, East 4-window Tudor half-timbered dormer, 3-story black steel zigzag exterior fire escape, and crisp herringbone `STEWART` lawn sign.
- **Interior:** Complete 4-level house matching official tour photos across 1F Sun Porch Great Room, 1F Grand Foyer w/ column-framed U-shaped window seat, 1F Dining Hall, 1F Commercial Kitchen (`Meal Plan` + fork + Calendar), 2F SW Terracotta & NW Sage Bay Lounges, 2F Loft Bedrooms & Community Bath, 3F Psalm 3:5 mountain mural door & attic suites, and Basement Blue-Bubble Laundry & Chapter Room.

---

## Rubric Breakdown

### Exterior (`8.60 / 10.0`)
| Criterion | Awarded | Max | Key Deductions |
|---|---:|---:|---|
| Windows/openings | 2.65 | 3.00 | `-0.20`: NW Bay 1F flat rectangular transom door (showing kitchen range inside) & oversized SE facet window vs segmental-arched doorway & small compact accent window (`sv_02`, `sv_04`); `-0.10`: North 1F West window narrow vs wide horizontal double window (`sv_04`, `sv_08_north_nw_far`); `-0.05`: Exterior glass lacks subtle Fresnel sky reflectance. |
| Signature architecture | 2.15 | 2.50 | `-0.20`: Twin North 3F Tudor gabled dormers lack continuous half-timbered stucco linking shed-dormer bridge (`ext_04` vs `sv_04`, `sv_08_north_nw_far`); `-0.15`: Pointy teardrop/gumdrop shrubs on flat rectangular slab beds (`ext_01`, `ext_02`, `ext_05`, `ext_09` vs `official_about_stewart_sign.jpg`). |
| Proportions/wings/roof | 1.95 | 2.00 | `-0.05`: Missing continuous North dormer linking roof bridge (`ext_04`, `ext_08`). |
| Materials/color/depth | 1.15 | 1.50 | `-0.35`: **90°-rotated vertical slate shingle courses on ALL East & West roof planes** (`ext_02`, `ext_07`, `ext_08`, `ext_10`, `plan_03`). |
| Whole-building consistency | 0.70 | 1.00 | `-0.15`: Horizontal vs. vertical shingle mismatch at corners; `-0.15`: 7 of 10 exterior PNGs (`13:35-13:37`) pre-date final `.blend` save (`13:54:10`). |

### Interior (`8.35 / 10.0`)
| Criterion | Awarded | Max | Key Deductions |
|---|---:|---:|---|
| Floor levels/slabs | 2.55 | 3.00 | `-0.25`: 1F→2F grand stair hollow open cutouts beneath lower treads, uneven baluster landings, vertical ribbed landing fascia & seam (`int_15`), plus gray tile strip bleeding on 3F stairwell wall (`int_10`); `-0.10`: Stepped top-right header notch on right 2F bay casing (`int_05`, `int_06`), bay floor seam & vertical chase seam (`int_05`); `-0.10`: Disjointed short floating crown molding bars in 1F Dining (`int_03`). |
| Layout/evidence | 2.70 | 3.00 | `-0.15`: Chunky floating white horizontal wall box above washers, random flat blue wall slab, & solid tan floor disc in Basement Laundry (`int_11`); `-0.15`: 9 interior/plan renders pre-date saved `.blend` (`13:54:10`) + missing clear views of Kitchen double sink & Foyer bookcase/trophy. |
| Signature spaces | 1.50 | 2.00 | `-0.15`: Pinched 4-corner star-ear throw pillows (`int_01`, `int_02`, `int_05`, `int_10`) & notched Chapter chair backs (`int_12`); `-0.15`: Low-poly 10-sided Kitchen barstools, solid octagonal cylinder "bowls", bare cube coffee maker (`int_04`), flat-square non-porthole dryer doors (`int_11`) & 20 identical blocky detergent bricks (`int_14`); `-0.10`: Great Room fireplace logs on bright flat orange wedge w/o wrought-iron grate (`int_01`); `-0.10`: Copy-paste `STW_RugBlue_Tex` in 7+ rooms. |
| Materials/ceilings/lighting | 1.60 | 2.00 | `-0.20`: Repetitive identical blue rug & detergent bricks; `-0.10`: Plain square Foyer columns w/o capitals/plinths (`int_02` vs `tour_03`) & flat plaster vs subtle 12-inch ceiling tile in 2F rooms (`tour_01`, `tour_09`); `-0.10`: Stale renders pre-dating saved `.blend`. |

---

## Gates (`5 / 7` Passed)
1. **Correct identity:** PASS
2. **Reference coverage:** PASS
3. **No unresolved material discrepancies:** **FAIL**
4. **Fresh-open check:** **FAIL** (`fresh_open_check.json` matches SHA-256 & passes `0/0` SAT/`0/118` glazing/`0/42` lights, **but** 16 of 29 review PNGs were rendered `13:35–13:49` before the `.blend` save at `13:54:10` — all review renders must come strictly from the exact saved `.blend`!)
5. **Expected collection/export:** PASS
6. **Portable dependencies:** PASS (`9/9` packed textures, `0` external libs/fonts)
7. **No footprint/orientation/scale regression:** PASS

---

## Concrete Fixes Required for `r02` (Path to `10.0 / 10.0`)

1. **`GATE-R1-1` — Fresh Full Render Pass After Final `.blend` Save:** Render ALL exterior, interior, and floorplan views strictly AFTER saving the final `r02` `.blend` so 100% of PNGs match the exact audited SHA-256.
2. **`EXT-R1-1` — Horizontal Slope-Aligned Slate Roof UVs (`ext_02`, `ext_07`, `ext_08`, `ext_10`, `plan_03`):** Fix the 90°-rotated vertical shingle bricks on ALL East-facing and West-facing roof planes using slope-aligned horizontal UVs (`U` along eave, `V` up-slope).
3. **`EXT-R1-2` — Continuous North 3F Tudor Dormer Bridge & Wide North 1F West Window (`ext_03`, `ext_04` vs `sv_04`, `sv_08_north_nw_far.jpg`):** Connect the twin North 3F gabled dormers with a continuous tan stucco + dark-brown vertical half-timbered shed-dormer bridge in front of the North chimney, and widen the West-most North 1F window (`right` in `ext_04`) to match the horizontal double window in `sv_04`/`sv_08`.
4. **`EXT-R1-3` — NW Bay 1F Arched Entry Portal, Compact SE Accent Window & Glass Fresnel (`ext_02`, `ext_03`, `ext_10` vs `sv_02`, `sv_04`):** Give the NW Bay 1F entry door a segmental-arched limestone opening (removing the square transom showing the stove directly inside the front door), resize the adjacent angled SE window to a compact mid-height accent window, and add subtle Fresnel exterior sky reflectance to window glass.
5. **`EXT-R1-4` — Organic Shrubs & Contoured Mulch Beds (`ext_01`, `ext_02`, `ext_05`, `ext_09` vs `official_about_stewart_sign.jpg`):** Replace pointy teardrop/gumdrop blobs and flat rectangular mulch boxes with organic multi-clump boxwoods, ornamental grass tufts, and softly sloped mulch mounds.
6. **`INT-R1-1` — Grand Stair Closure, 3F Tile Bleed, 2F Bay Casing Notch & Continuous Dining Crown (`int_15`, `int_10`, `int_05`, `int_06`, `int_03`):** Close the hollow open cutouts under the 1F→2F stair treads, clean up balusters and mid-landing fascia/seam (`int_15`), remove the stray gray tile strip along the 3F stairwell wall base (`int_10`), fix the stepped top-right header notch on the right 2F bay window casing (`int_05`, `int_06`), flush the bay floor seam & vertical chase seam (`int_05`), and make 1F Dining Hall crown molding continuous around all 4 walls (`int_03`).
7. **`INT-R1-2` — Basement Laundry Floating Boxes, Dryer Portholes & Cubby Variety (`int_11`, `int_14` vs `tour_12`):** Remove/replace the chunky floating white horizontal box beam above the washers, flat blue corner rectangle, and solid floor disc (`int_11`), give Speed Queen dryers recessed dark circular glass porthole doors with chrome trim, and vary the 20 cubby detergent jugs/bottles/boxes plus replace the solid white brick on the folding table with a hollow rimmed laundry basket & folded towels (`int_14`).
8. **`INT-R1-3` — Pillows, Chapter Chairs, Kitchen Craft, Fireplace Grate & Rug/Ceiling Variety (`int_01`, `int_02`, `int_04`, `int_05`, `int_10`, `int_12`):** Replace pinched 4-corner star-ear throw pillows with smooth rounded plush pillows; smooth notched top corners on Basement Chapter chairs (`int_12`); upgrade Kitchen 10-sided barstools and solid octagonal cylinder "bowls" to smooth 32-seg stools & hollow bowls/pots, detail the coffee maker, and show the 3D double sink (`int_04`); add wrought-iron grate bars & charred logs to Great Room fireplace (`int_01`); diversify area rugs across floors (not 7× identical `STW_RugBlue_Tex`), add molded plinths/capitals to 1F Foyer columns & show the bookcase/trophy (`int_02`), and add subtle 12-inch ceiling tile texture in 2F rooms (`tour_01`, `tour_09`).
