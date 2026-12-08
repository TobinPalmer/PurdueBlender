# Independent Visual Review: Mechanical Engineering (`mechanical_engineering`, `r04`)

- **Reviewer:** `rev-w1-a` (independent visual review swarm)
- **Reviewed at:** `2026-12-08T16:07:00Z`
- **Mode:** `exterior_and_interior` (Wave 1, Rank 2)
- **Asset:** [mechanical_engineering.blend](file:///mnt/c/Users/Tobin/Documents/Blender/PurdueMap/modular/buildings/mechanical_engineering.blend) (3,536,785 bytes, real `.blend` file — verified non-LFS pointer)
- **Asset SHA-256:** `bd651d9006e5c55939c5a9f9fd7900458cea290ab17d12b271deafbfa9d9a608` (matches `status.json`, `HANDOFF.md`, `r04/fresh_open_r04.json`, and `r04/inspection.json`)
- **Exterior Score:** **8.05 / 10.0**
- **Interior Score:** **8.70 / 10.0**
- **Accepted (10.0/10 gate):** **No (`accepted: false`)**

## Summary Assessment

`r04` is a major leap over the earlier Mechanical Engineering revisions (Tobin r02 `2.80`, Rossen local r1 `5.90`). The four-era complex (1932 north bar, 1929 central wing, 1942/1948 east wing, 2011 Gatewood Wing) reads immediately as Mechanical Engineering, with re-spaced ANSWER 10 piers, two-layer brick/interior wall reveals, Fresnel glazing showing lit interiors, five pyramid atrium skylights, and a genuinely rich multi-level interior highlighted by a standout Heavilon Hall clock (`match_I25_clock.jpg`), Hollander Atrium, classroom 1130, 1929 glass-walled pods (`1034`/`1044`), "ONE BRICK HIGHER" history wall, and donor wall.

However, direct side-by-side visual comparison against primary photographs (`M01`, `M02`, `M05`, `M11`, `M13`, `ren22_p01_portal_carving_closeup.jpg`, `scholer_0727-35_gatewood_exterior.jpg`, `gallery_10.jpg`, `msktd_06.jpg`, `I14`–`I40`) reveals concrete, visible discrepancies on both exterior and interior, plus missing current ground photography on rear/side elevations. It does not reach 10.0/10.

## Exterior Rubric Breakdown (8.05 / 10.0)

| Criterion | Max | Awarded | Key Deductions |
| --- | ---: | ---: | --- |
| Windows / openings | 3.0 | 2.40 | `-0.25` cramped/undersized 1932 portal F3 triple window (`match_M01`, `ren22_p01`); `-0.20` Gatewood F2/F3 2x3 historic-style window grids vs 3x3 slender modern aluminum frames (`scholer_0727-35`); `-0.15` 1932 NE ground-floor clear sashes vs glass-block (`match_M05`) + unphotographed rear/side elevations (`coverage_matrix.md`). |
| Signature architecture | 2.5 | 1.95 | `-0.25` 1932 portal crest tablet modeled as small high horizontal oval vs large chamfered octagonal relief tablet directly above keystone (`ren22_p01`); `-0.15` squatter 1932 portal lunette, rough carved blocks, missing shouldered door head (`gallery_10`, `msktd_06`); `-0.15` boxy Gatewood keystone notch, blank plaques (`2011`/Gatewood name), compressed right vestibule opening (`match_M02`, `scholer_0727-35`). |
| Proportions / wings / roof | 2.0 | 1.65 | `-0.20` 1929 wing roof modeled as narrow bright-red central strip flanked by wide grey decks vs full-width low-pitched dark reddish-brown gabled roof (`match_M13`); `-0.15` simplified 1932 flat crown/central penthouse and Gatewood SW mechanical penthouse (`match_M13`). |
| Materials / color / depth | 1.5 | 1.20 | `-0.15` washed-out pale salmon Gatewood brick vs variegated warm red-brown brick (`match_M02`, `scholer_0727-35`); `-0.15` overly bright pastel mint-green 1932 eave gutter vs dark oxidized copper (`ren22_p01`) and too-light grey 1932 flat roof crown (`match_M13`). |
| Whole-building consistency | 1.0 | 0.85 | `-0.15` unverified rear/side faces (Gatewood W/S, 1929 SE/SW, 1932 SE), unconfirmed 1942-to-1929 bridge detailing, minor junction/ramp proportion drift. |
| **Total Exterior** | **10.0** | **8.05** | |

## Interior Rubric Breakdown (8.70 / 10.0)

| Criterion | Max | Awarded | Key Deductions |
| --- | ---: | ---: | --- |
| Floor levels / slabs | 3.0 | 2.80 | `-0.20` unmodeled level step at connector 1023 (1929-to-bar), omitted basement (ground-plane constraint), thicker 0.60 m portal slab fascia, minor Gatewood F1 level uncertainty. |
| Layout / evidence | 3.0 | 2.70 | `-0.30` 1932 bar partitions shifted ~1.2–1.5 m onto exterior piers vs 2025 plans (`change_log.md`), shifted 1929 F1 corridor pier/storefront depth (`match_I28`), generic repeated lab/shop blocks in unphotographed rooms. |
| Signature spaces | 2.0 | 1.60 | `-0.25` 1932 portal stair (`match_I27`) renders as an enclosed dim tunnel instead of open bright stair landings with large exterior windows; `-0.15` Hollander Atrium bare ground storefront wall (`match_I18`) and classroom 1130 missing dark slate chalkboard/horizontal wall paneling (`match_I15`). |
| Materials / ceilings / lighting | 2.0 | 1.60 | `-0.25` dim interior lighting and overly dark/opaque oblique glass balustrades/partitions (`match_I14`, `match_I27`, `match_I31`); `-0.15` 6 persistent behind-glass drycheck hits (`change_log.md`), blocky furniture slabs, beige window wall / missing left whiteboard in room 1057 (`match_I32`). |
| **Total Interior** | **10.0** | **8.70** | |

## Gates

- **Correct identity:** PASS
- **Adequate reference coverage:** FAIL (missing current ground photography of Gatewood W/S, 1929 SE/SW, 1932 SE, courtyard light well)
- **No unresolved material exterior discrepancies:** FAIL (portal triple window/crest, 1929 roof form, Gatewood windows/portal/brick tone, mint cornice)
- **Saved-file reopen (`r04/fresh_open_r04.json`):** PASS (296 objects, 287 meshes, root at identity, zero null materials)
- **Expected collection/export (`Asset_mechanical_engineering`):** PASS
- **Portable dependencies:** PASS (`linked_libraries: []`, `external_images: []`)
- **No footprint/scale regression:** PASS (`z_min = 0.0`, `z_max = 23.3 m` LiDAR stacks; minor documented eave overhangs)

## Priority Fixes for Next Revision

1. **1932 NW Portal Pavilion (`ME-EXT-01`, `ME-EXT-04`):** Widen the Floor 3 triple windows with slender stone mullions/full-width sill; rebuild the crest as a large chamfered octagonal relief tablet directly above the keystone; enlarge the portal fanlight lunette with shouldered door-head profile; darken the copper gutter/fascia to oxidized bronze; switch NE ground-floor windows to glass block.
2. **1929 Wing Roof & Rooftop Volumes (`ME-EXT-02`):** Replace the narrow red strip on 1929 with a full-width low-pitched dark reddish-brown gabled roof reaching the side parapets; darken the 1932 flat crown membrane and detail the 1932 central and Gatewood SW mechanical penthouses.
3. **Gatewood Facade (`ME-EXT-03`):** Rebuild Floor 2/3 windows to 3-column × 3-row slender aluminum mullions; refine the portal arch keystone, add plaque/date lettering, open the recessed side vestibule glazing; deepen and variegate the Gatewood brick material.
4. **Interior Polish (`ME-INT-01`):** Open the 1932 portal stair hall to exterior landing daylight; increase interior lighting and clear-glass transmission on atrium/stair balustrades; add atrium ground storefront glazing and classroom 1130 chalkboard/wall panels; resolve the 6 behind-glass drycheck hits.
