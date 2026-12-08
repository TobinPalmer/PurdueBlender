# Independent Visual Review: R. B. Wetherill Laboratory of Chemistry (`wetherill_laboratory_of_chemistry`, `r02`)

- **Reviewer:** `rev-w1-a` (independent visual review swarm)
- **Reviewed at:** `2026-12-08T16:07:00Z`
- **Mode:** `exterior_and_interior` (Wave 1, Rank 4)
- **Asset:** [wetherill_laboratory_of_chemistry.blend](file:///mnt/c/Users/Tobin/Documents/Blender/PurdueMap/modular/buildings/wetherill_laboratory_of_chemistry.blend) (14,104,180 bytes / 13.45 MiB, real `.blend` file — verified non-LFS pointer)
- **Asset SHA-256:** `6e18481186d414e33e2c3a72d99dd34ad7d0ff695dbd699e8d5016b1d18ce7af` (matches `status.json`, `HANDOFF.md`, `change_log.md`, `r02/fresh_open_check.json`, and `r02/renders/inspection.json`)
- **Exterior Score:** **8.95 / 10.0**
- **Interior Score:** **8.60 / 10.0**
- **Accepted (10.0/10 gate):** **No (`accepted: false`)**

## Summary Assessment

Wetherill `r02` is an impressive, high-craft second-pass build on both exterior and interior. The exterior matches the measured Purdue GIS ring and LiDAR elevation profile closely, capturing the classical Ionic portico (`WETHERILL CHEMISTRY LABORATORY`, 5 chemistry reliefs with Greek-key moldings, engraved scientist spandrel name panels `LEWIS`/`LAVOISIER`/`GOMBERG`/`BUNSEN`/`CURIE`/`DALTON`), patinated copper dentil cornice (`det_cornice_sw.jpg`), crisp 6/6 dark charcoal sashes with clean lit lab ceilings visible through Fresnel glass (`glz_south_wing.jpg`, `glz_east.jpg`), and a remarkably faithful north service elevation (`cmp_north_service.jpg` with drive-under dock, bollards, Row D panels, window AC units, and louvered vents). The interior showcases a rebuilt WTHR 200 tiered lecture hall with 4-row balcony, split-level red-marble entrance lobby with hanging caffeine-molecule sculpture, Leighty Commons, Mellon Library, and 189 fitted lab bays.

However, strict visual inspection against the side-by-side exterior/interior comparisons and the committed CAD floor plans (`wthr_floorplan_3.jpg`, `wthr_floorplan_5.jpg`) identifies clear remaining gaps that keep Wetherill below 10.0/10 — most notably the unimplemented per-floor CAD layouts on Floors 3–5 (explicitly deferred to r03 in `HANDOFF.md`), blocky rooftop exhaust duct bars visible above the tile ridge, pale salmon roof tile / flat brown brick tones, simplified portico reliefs/window AC fillers, and Leighty Commons/WTHR 200 lighting & material refinements.

## Exterior Rubric Breakdown (8.95 / 10.0)

| Criterion | Max | Awarded | Key Deductions |
| --- | ---: | ---: | --- |
| Windows / openings | 3.0 | 2.70 | `-0.15` slightly short Row D south ground-floor openings (`cmp_portico`) + oblique-only east/NE coverage (`coverage_matrix.md`); `-0.15` stark bright-white window AC filler blocks (`det_portico`, `glz_east`) + simplified Brown bridge curtain-wall mullions (`cmp_southeast`). |
| Signature architecture | 2.5 | 2.20 | `-0.20` flat line-extrusion chemistry reliefs, 2 blank SW name panels (`deviations.md` A9), missing intermediate south stair handrails/lantern detail (`cmp_portico`, `cmp_southwest`); `-0.10` simplified secondary door hoods (`1S02`, `1S05`/`1S06`) and connector stub cornice. |
| Proportions / wings / roof | 2.0 | 1.80 | `-0.20` oversized boxy grey rooftop duct bars looming as a wall above the hipped tile ridge (`south.png`, `southeast.png`, `cmp_roof_aerial.jpg`) + simplified central court roof membrane/light-well patterns. |
| Materials / color / depth | 1.5 | 1.35 | `-0.15` pale salmon-orange flat terracotta roof tile (`cmp_far_south`, `cmp_roof_aerial`), slightly flat milk-chocolate brick tone vs variegated reddish-crimson (`cmp_northwest`, `cmp_southwest`), uniform limestone without subtle joint lines. |
| Whole-building consistency | 1.0 | 0.90 | `-0.10` east facade/NE block oblique-only photo coverage and rooftop duct silhouette intrusion across long elevations. |
| **Total Exterior** | **10.0** | **8.95** | |

## Interior Rubric Breakdown (8.60 / 10.0)

| Criterion | Max | Awarded | Key Deductions |
| --- | ---: | ---: | --- |
| Floor levels / slabs | 3.0 | 2.85 | `-0.15` unmodeled basement (ground-plane constraint) and SE stair S7 open east wall cut rather than grade landing (`deviations.md` A3). |
| Layout / evidence | 3.0 | 2.35 | `-0.65` Floors 3, 4, and 5 still repeat a generic 2nd-floor corridor ring and uniform perimeter lab cubicles, contradicting `wthr_floorplan_3.jpg` (no north or NE corridor) and `wthr_floorplan_5.jpg` (open column-grid attic with only small TA/library rooms; deferred to r03 per `HANDOFF.md`). |
| Signature spaces | 2.0 | 1.70 | `-0.30` Leighty Commons (`cmp_commons.jpg`) caffeine-molecule rods too thin & spheres too pale pastel, pinkish-red marble vs dark mahogany-burgundy, coarse corrugated study-bar screen; WTHR 200 (`int_hall200.jpg`) heavy black under-balcony soffit band and blocky seating. |
| Materials / ceilings / lighting | 2.0 | 1.70 | `-0.30` under-lit WTHR 200 (`int_hall200.jpg`), stark flat walls/un-gridded ceilings/blocky equipment in labs and room 120 (`int_lab_n3.jpg`, `int_room120.jpg`), stretched marble UV on lobby balustrade (`int_lobby.jpg`), cool blue-grey ceiling cast in 2H01 (`int_2h01_east.jpg`). |
| **Total Interior** | **10.0** | **8.60** | |

## Gates

- **Correct identity:** PASS
- **Adequate reference coverage:** FAIL (east facade and NE block north face oblique-only; no public interior photos of labs/corridors/WTHR 200)
- **No unresolved material exterior discrepancies:** FAIL (oversized blocky rooftop ducts, pale salmon roof tile, stark white AC filler blocks, simplified portico reliefs)
- **Saved-file reopen (`r02/fresh_open_check.json`):** PASS (211 objects, 194 meshes, root at identity, zero null materials)
- **Expected collection/export (`Asset_wetherill_laboratory_of_chemistry`):** PASS
- **Portable dependencies:** PASS (`linked_libraries: []`, `external_images: []`)
- **No footprint/scale regression:** PASS (measured GIS ring with 0.38° CCW rotation, bounds `-39.325..39.373`, `-38.047..31.785`, `-0.620..22.300`)

## Priority Fixes for Next Revision

1. **Per-Floor CAD Interior Layouts (`WTHR-INT-01`):** Implement the true CAD floor plans on Floors 5 (open column-grid attic + rooms 501–506/535/537/560–565), 4, 3 (remove north and NE corridors; model large Biology/research suites), and 2 (NE block 216/217).
2. **Rooftop Ducts & Material Palette (`WTHR-EXT-01`, `WTHR-EXT-02`):** Slim and branch the rooftop exhaust duct manifolds so they don't read as a solid grey parapet wall above the ridge; deepen the terracotta roof tile to weathered crimson-terracotta with tile ribbing; enrich brick variegation; tone down bright-white window AC fillers; refine portico reliefs and south stair handrails.
3. **Leighty Commons & WTHR 200 Polish (`WTHR-INT-02`):** Thicken the caffeine-molecule black tubes and brighten its colored glass globes; deepen and fix UV scale on the burgundy marble; replace corrugated study screen with frosted glass; add under-balcony fill lighting in WTHR 200 and ceiling grids/trim in labs.
