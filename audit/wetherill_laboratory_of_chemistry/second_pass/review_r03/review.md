# Independent Visual Review: R. B. Wetherill Laboratory of Chemistry (`wetherill_laboratory_of_chemistry`, `r03`)

- **Reviewer:** `rev-w1-a` (independent visual review swarm)
- **Reviewed at:** `2026-12-08T17:46:46Z`
- **Mode:** `exterior_and_interior` (Wave 1, Rank 4)
- **Asset:** [wetherill_laboratory_of_chemistry.blend](file:///mnt/c/Users/Tobin/Documents/Blender/PurdueMap/modular/buildings/wetherill_laboratory_of_chemistry.blend) (15,419,812 bytes, real `.blend` file — verified non-LFS pointer)
- **Asset SHA-256:** `40429da9215ca44d4c379af4f6403aaf4ce31e87d21979efa5f72f47531a4c0c` (matches `r03/fresh_open_check.json` and `r03/renders/inspection.json`)
- **Exterior Score:** **9.65 / 10.0**
- **Interior Score:** **9.25 / 10.0**
- **Accepted (10.0/10 gate):** **No (`accepted: false`) — ONE surgical bug blocking 10.0/10!**

## Summary Assessment

`r03` is an **extraordinary** upgrade that resolved **every single** visual finding from `review_r02` to 10/10 quality:
- **Exterior wins:** Oversized rooftop duct bars completely eliminated from the skyline (`south.png`, `southeast.png`, `cmp_far_south.jpg`); deep crimson-terracotta ribbed tile roof, variegated crimson-red brick, subtle limestone ashlar joints, patinated copper dentil cornice (`det_cornice_sw.jpg`); dark recessed sash-mounted AC units with zero white filler blocks (`det_portico.jpg`, `glz_east.jpg`); sculpted volumetric 5 portico chemistry reliefs + incised discipline labels (`ANALYTICAL / INORGANIC / GENERAL / ORGANIC / PHYSICAL`); double-bar white south stair handrails & bronze lantern cages (`eye_south.png`); finely mullioned Brown connector curtain wall (`eye_east.png`, `cmp_southeast.jpg`); 46-source verified exterior coverage (`coverage_matrix.md`).
- **Interior wins:** True CAD floor plans implemented across all 5 above-grade floors (`cmp_plan_f1.jpg`..`cmp_plan_f5.jpg`), including F1 SE stair `1S02` at-grade landing, F2 north corridor terminating at `x=17.9`, F3/F4 full-depth Biology/research suites with no north/NE corridor, and F5 open ~6.3 m column-grid attic; thickened matte-black caffeine-molecule sculpture, dark 3D-mapped mahogany-burgundy lobby marble with zero UV stretching, smooth frosted study-bar glass (`cmp_commons.jpg`, `int_lobby.jpg`), bright warm WTHR 200 auditorium (`int_hall200.jpg`), gorgeous coffered M.G. Mellon Chemistry Library (`int_library.jpg`), 2×2 acoustic ceiling grids, and richly detailed lab walls (`int_lab_n3.jpg`).

### The ONE Blocker Preventing 10.0/10 (`WTHR-R03-01`)

Direct visual inspection of `r03/extra/top_roof.jpg` (`cmp_roof_aerial.jpg`), `r03/extra/cut_long_y-6.jpg`, and `r03/comparisons/cmp_plan_f5.jpg` caught a **critical leftover-mesh bug**:
- When `r03` converted Floor 5 from fake lab suites to the true CAD open column-grid attic (0 `kind='lab'` rooms on Floor 5), the 6 Floor-5 lab accumulators (`WTHR_LabBaseCabinet_F5`, `WTHR_LabBenchTop_F5`, `WTHR_FumeHoodBody_F5`, `WTHR_FumeHoodSash_F5`, `WTHR_FumeHoodSill_F5`, `WTHR_FumeHoodMullion_F5`) received zero faces (`acc.f == []`).
- In `audit/wetherill_laboratory_of_chemistry/second_pass/tools/builder_src/p2_materials_mesh.py:472`, `Builder.flush()` has `if not acc.f: continue`, so those 6 **first-pass Floor-5 lab/fume-hood objects from `base_e94d053c69ce.blend` were never overwritten or deleted**!
- Because the first-pass model had no light courts, those stale first-pass Floor-5 benches and fume hoods now **float in mid-air inside BOTH the West and East exterior light courts**, clearly visible in `top_roof.jpg` (`cmp_roof_aerial.jpg`), `cmp_plan_f5.jpg`, and `cut_long_y-6.jpg` (where 4 white fume hoods protrude directly in front of Floor-4/5 exterior light-court windows).

Once `r04` clears/deletes any existing base mesh object when `not acc.f` (and confirms zero orphaned first-pass F5/ceiling objects survive), re-renders cleanly, and passes visual confirmation on `top_roof.jpg` / `cmp_roof_aerial.jpg` / `cmp_plan_f5.jpg` / `cut_long_y-6.jpg`, Wetherill will be on track for **10.0/10 exterior + 10.0/10 interior**!

## Exterior Rubric Breakdown (9.65 / 10.0)

| Criterion | Max | Awarded | Notes / Deductions |
| --- | ---: | ---: | --- |
| Windows / openings | 3.0 | 3.00 | All `r02` findings resolved (`det_portico.jpg`, `glz_east.jpg`, `glz_south_wing.jpg`, `eye_east.png`, `cmp_north_service.jpg`, `cmp_southeast.jpg`). |
| Signature architecture | 2.5 | 2.50 | Sculpted 5 portico reliefs + labels, Ionic pilasters, scientist panels, copper dentil cornice, double-bar south stair handrails + bronze lanterns, secondary entry surrounds. |
| Proportions / wings / roof | 2.0 | 1.75 | `-0.25`: Orphaned first-pass Floor-5 lab benches and fume hoods float in mid-air across both West and East exterior light courts (`top_roof.jpg`, `cmp_roof_aerial.jpg`, `cut_long_y-6.jpg`). Rooftop ducts & two-tone hall roof themselves are spotless. |
| Materials / color / depth | 1.5 | 1.50 | Deep crimson-terracotta ribbed tile, variegated dark crimson brick, limestone ashlar joints, patinated copper cornice, crisp Fresnel glazing. |
| Whole-building consistency | 1.0 | 0.90 | `-0.10`: Floating first-pass F5 objects inside both light courts break aerial/section consistency. |
| **Total Exterior** | **10.0** | **9.65** | |

## Interior Rubric Breakdown (9.25 / 10.0)

| Criterion | Max | Awarded | Notes / Deductions |
| --- | ---: | ---: | --- |
| Floor levels / slabs | 3.0 | 3.00 | All 5 above-grade levels align cleanly between window rows; SE stair `1S02` at-grade landing resolved. |
| Layout / evidence | 3.0 | 2.50 | `-0.50`: Floors 1–5 CAD partitions match `wthr_floorplan_1..5.jpg`, but 6 un-deleted first-pass Floor-5 lab/fume-hood objects leak into Floor 5 and float across both light courts (`cmp_plan_f5.jpg`, `cut_long_y-6.jpg`). |
| Signature spaces | 2.0 | 2.00 | Standout Leighty Commons + thickened caffeine sculpture, dark mahogany-burgundy 3D-mapped lobby marble, bright warm WTHR 200 with oak wall ribs & contoured seats, coffered M.G. Mellon Library, WTHR 104/120, 2H01 corridor. |
| Materials / ceilings / lighting | 2.0 | 1.75 | `-0.25`: Orphaned first-pass F5 fume hoods block four Floor-4/5 light-court windows in `cut_long_y-6.jpg`. All other glazing, ceiling grids, lab wall trim, and lighting are spotless. |
| **Total Interior** | **10.0** | **9.25** | |

## Gates

- **Correct identity:** PASS
- **Adequate reference coverage:** PASS (46-source verified dossier covering all exterior faces + CAD F1–F5 + interiors)
- **No unresolved material exterior discrepancies:** **FAIL** (`WTHR-R03-01`: orphaned first-pass F5 lab benches & fume hoods floating inside West & East exterior light courts)
- **Saved-file reopen (`r03/fresh_open_check.json`):** PASS (214 objects, 197 meshes, Blender 5.3.0, root at identity, zero null materials)
- **Expected collection/export (`Asset_wetherill_laboratory_of_chemistry`):** PASS
- **Portable dependencies:** PASS (`linked_libraries: []`, `external_images: []`)
- **No footprint/scale regression:** PASS

## Exact Surgical Fix for `r04`

1. **Delete/clear empty accumulators in `Builder.flush()` (`p2_materials_mesh.py:472`) & verify `check_kept` (`p7_cleanup_main.py`):** When `not acc.f`, if `bpy.data.objects.get(name)` exists from the base file (specifically `WTHR_LabBaseCabinet_F5`, `WTHR_LabBenchTop_F5`, `WTHR_FumeHoodBody_F5`, `WTHR_FumeHoodSash_F5`, `WTHR_FumeHoodSill_F5`, `WTHR_FumeHoodMullion_F5`, plus check if `WTHR_CeilingSlab_5` or any other untouched first-pass object overlaps the courts/attic), delete/unlink it cleanly (removing its mesh data block too).
2. *(Optional polish, non-blocking)* Slightly increase cyan/emerald saturation on the caffeine-molecule globes in `m_commons` so they glow even closer to `leighty_commons_1`.
3. Rebuild `r04`, fresh-open verify, re-render, visually confirm `top_roof.jpg`, `cmp_roof_aerial.jpg`, `cmp_plan_f5.jpg`, and `cut_long_y-6.jpg` have zero floating geometry in the light courts, and ping `@rev-w1-a [ready]`!
