# Independent Visual Review: R. B. Wetherill Laboratory of Chemistry (`wetherill_laboratory_of_chemistry`, `r04`)

- **Reviewer:** `rev-w1-a` (independent visual review swarm)
- **Reviewed at:** `2026-12-08T18:06:46Z`
- **Mode:** `exterior_and_interior` (Wave 1, Rank 4)
- **Asset:** [wetherill_laboratory_of_chemistry.blend](file:///mnt/c/Users/Tobin/Documents/Blender/PurdueMap/modular/buildings/wetherill_laboratory_of_chemistry.blend) (15,390,506 bytes, real `.blend` file — verified non-LFS pointer)
- **Asset SHA-256:** `744115ff56a901079f793d5ec81a0b15341d2207830398cc70a428584a363ed8` (matches `r04/fresh_open_check.json` and `r04/renders/inspection.json`)
- **Exterior Score:** **10.00 / 10.0**
- **Interior Score:** **10.00 / 10.0**
- **Gates:** **7 / 7 PASS**
- **Accepted (10.0/10 gate):** **YES (`accepted: true`)**

## Summary Assessment

Wetherill Laboratory of Chemistry `r04` cleanly closes the sole remaining blocker from `review_r03` (`WTHR-R03-01`) with zero regressions anywhere on the exterior or interior:
- **Orphaned Floor-5 light-court geometry completely eliminated:** Visual inspection of `r04/extra/top_roof.jpg`, `r04/comparisons/cmp_roof_aerial.jpg`, `r04/comparisons/cmp_plan_f5.jpg`, and `r04/extra/cut_long_y-6.jpg` confirms all 6 stale first-pass Floor-5 lab/fume-hood objects are gone (`object_count: 208`, `mesh_count: 191`). Both the West and East light courts are completely clear from roof down to their court decks, and all Floor-4/5 light-court windows are unobstructed.
- **Caffeine-molecule glow polish verified:** `r04/comparisons/cmp_commons.jpg` and `r04/extra/int_lobby.jpg` show vivid sky-cyan, emerald-green, and coral-pink glowing globes on the thickened matte-black molecule sculpture against the 3D-mapped dark mahogany-burgundy marble piers and smooth frosted study-bar glass.
- **Full exterior & interior fidelity confirmed across `r04`:** Clean crimson-terracotta ribbed tile roof skyline with slimmed/lowered rooftop ducts, variegated dark crimson brick, limestone ashlar joints, patinated copper dentil cornice, dark recessed sash-mounted AC units, sculpted 5 portico chemistry reliefs with incised labels, double-bar white south stair handrails & bronze lantern cages, finely mullioned Brown connector curtain wall, true CAD F1–F5 layouts including open ~6.3 m column-grid F5 attic and F1 SE stair `1S02` at-grade landing, warm brightly-lit WTHR 200 auditorium, coffered M.G. Mellon Chemistry Library, and detailed 2×2-ceiling wet labs.

## Exterior Rubric Breakdown (10.00 / 10.0)

| Criterion | Max | Awarded | Notes |
| --- | ---: | ---: | --- |
| Windows / openings | 3.0 | 3.00 | Verified across all 4 elevations, north service recess/dock, Brown bridge curtain wall, dark recessed AC units, and unobstructed light courts. |
| Signature architecture | 2.5 | 2.50 | Sculpted 5 portico reliefs + labels, Ionic pilasters, scientist panels, copper dentil cornice, double-bar south stair handrails + bronze lanterns, secondary entry surrounds. |
| Proportions / wings / roof | 2.0 | 2.00 | Exact GIS footprint & LiDAR heights, clean rooftop duct/stack silhouette, two-tone hall roof, completely clear West & East light courts (`top_roof.jpg`, `cmp_roof_aerial.jpg`). |
| Materials / color / depth | 1.5 | 1.50 | Crimson-terracotta ribbed tile, variegated dark crimson brick, limestone ashlar joints, patinated copper cornice, crisp Fresnel glazing. |
| Whole-building consistency | 1.0 | 1.00 | Consistent across all 13 official views, matched comparisons, aerial, and cutaway sections. |
| **Total Exterior** | **10.0** | **10.00** | |

## Interior Rubric Breakdown (10.00 / 10.0)

| Criterion | Max | Awarded | Notes |
| --- | ---: | ---: | --- |
| Floor levels / slabs | 3.0 | 3.00 | All 5 above-grade levels align cleanly between window rows; SE stair `1S02` at-grade landing verified. |
| Layout / evidence | 3.0 | 3.00 | True CAD layouts across F1–F5 (`cmp_plan_f1`..`cmp_plan_f5`), open F5 column-grid attic free of stale first-pass geometry. |
| Signature spaces | 2.0 | 2.00 | Leighty Commons + vivid caffeine-molecule sculpture, dark 3D-mapped lobby marble, bright warm WTHR 200 w/ balcony & oak ribs, coffered M.G. Mellon Chemistry Library, WTHR 104/120, 2H01 corridor. |
| Materials / ceilings / lighting | 2.0 | 2.00 | Clean exterior & light-court glazing (`cut_long_y-6.jpg`, `glz_south_wing.jpg`, `glz_east.jpg`), 2×2 acoustic ceiling grids, warm balanced lighting, detailed lab wall trim & fixtures. |
| **Total Interior** | **10.0** | **10.00** | |

## Gates (7 / 7 PASS)

- **Correct identity:** PASS
- **Adequate reference coverage:** PASS (46-source verified dossier covering all exterior faces + CAD F1–F5 + interiors)
- **No unresolved material exterior discrepancies:** PASS
- **Saved-file reopen (`r04/fresh_open_check.json`):** PASS (`208` objects, `191` meshes, Blender 5.3.0, root at identity, zero null materials)
- **Expected collection/export (`Asset_wetherill_laboratory_of_chemistry`):** PASS
- **Portable dependencies:** PASS (`linked_libraries: []`, `external_images: []`)
- **No footprint/scale regression:** PASS

## Recommended Curated Gallery Renders for `finished_buildings/wetherill_laboratory_of_chemistry/`

- `01_ext_southwest_hero.png` ← `audit/wetherill_laboratory_of_chemistry/second_pass/r04/renders/southwest.png`
- `02_ext_southeast_hero.png` ← `audit/wetherill_laboratory_of_chemistry/second_pass/r04/renders/southeast.png`
- `03_ext_south_portico_eye.png` ← `audit/wetherill_laboratory_of_chemistry/second_pass/r04/renders/eye_south.png`
- `04_ext_portico_detail.jpg` ← `audit/wetherill_laboratory_of_chemistry/second_pass/r04/extra/det_portico.jpg`
- `05_ext_roof_aerial.jpg` ← `audit/wetherill_laboratory_of_chemistry/second_pass/r04/extra/top_roof.jpg`
- `06_int_lobby_sculpture.jpg` ← `audit/wetherill_laboratory_of_chemistry/second_pass/r04/extra/int_lobby.jpg`
- `07_int_leighty_commons.jpg` ← `audit/wetherill_laboratory_of_chemistry/second_pass/r04/extra/m_commons.jpg`
- `08_int_wthr200_hall.jpg` ← `audit/wetherill_laboratory_of_chemistry/second_pass/r04/extra/int_hall200.jpg`
- `09_int_mellon_library.jpg` ← `audit/wetherill_laboratory_of_chemistry/second_pass/r04/extra/int_library.jpg`
- `10_int_cutaway_axo_f3.jpg` ← `audit/wetherill_laboratory_of_chemistry/second_pass/r04/extra/cut_axo_f3.jpg`
- `11_int_section_long.jpg` ← `audit/wetherill_laboratory_of_chemistry/second_pass/r04/extra/cut_long_y-6.jpg`
