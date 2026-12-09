# Independent review_r01 - SAE (Sigma Alpha Epsilon), sigma_alpha_epsilon_fid849

**Exterior 8.0 / Interior 7.8 (overall 7.9) - not accepted.**
Asset sha256 `827c658b...4fbd4f5` verified (matches revision_r01). The .blend was opened read-only and never saved.

## What is strong
Footprint, orientation and layout match the references (south wing, central showcase, NE wing, west entry court). The east bluff has a brick arcade with five arched French doors, Juliet balconies, three pedimented dormers, chimneys, gold letters, and a west stone portico with 406 numerals and lanterns. All 3 floors are enclosed, furnished and lit: foyer with stair, great hall with fireplace and sofas, dining, commercial kitchen, library, baths, laundry, corridors, bedrooms and rear stair. I saw no unlit areas and no visible z-fighting in the probes.

## Findings (numbered, actionable)
1. **R1-E01** (major, exterior materials): Stucco upper walls render near-white (albedo ~0.78/0.74/0.65 linear, washes to white under sun). Real SAE lodge photos (sae_purdue_house.jpg, sae_fall_lodge.jpg) show warm tan/beige stucco. Darken/warm the stucco albedo (~0.55/0.45/0.32 linear) so it reads tan next to the brick base.
2. **R1-E02** (major, exterior roof): Hipped roofs read pale grey-beige in neutral-exposure renders; reference roof is dark charcoal asphalt shingle. Lower shingle albedo/tint and raise roughness so the roof reads dark charcoal.
3. **R1-E03** (minor, exterior brick): Brick base reads dark maroon/purple-ish; the reference is a warmer rose-red brick. Shift hue slightly toward red-orange.
4. **R1-E04** (minor, exterior dormers/roof): Thin white horizontal fascia bars sit at roof level between the three dormers (c03); the reference has one dominant central pedimented dormer with smaller flanking ones. Remove the stray bars and make the dormer hierarchy match the photo.
5. **R1-T01** (major, technical / z-fighting): The prior inspection_report.json SAT audit (reused, not independently re-run by me) reports 3189 diff-material and 1078 same-object same-material coplanar overlaps at 4 mm (diff_mat mostly Ext_Glass vs Ext_Shell SAE_Trim_White at exactly 6.0 mm, plus Int_Black_Metal at 5 mm). This contradicts the builder's 0-overlap claim. The reference gate (Sigma Chi r03) requires 0/0/0 at 4 mm and 6 mm. Resolve by offsetting glass panes and trim by >=8 mm or removing the duplicate faces, then re-run the SAT gate and attach the output.
6. **R1-T02** (minor, technical / lights): Prior inspection reports 2 direct sky-leak lights (L_1F_ChapterRm eye, L_3F_Corr_N ceiling). Move them inside their room volumes or confirm they are inside the ceiling void.
7. **R1-T03** (note, footprint): Ext_Shell/Ext_Roof extend beyond the 16-vertex GIS ring at the west entry portico (up to ~2.7 m, still within the facade plane of the recessed court) and at the eaves (~0.8 m). Acceptable architecturally; the builder should state the tolerance explicitly. Interior meshes are fully inside the ring.
8. **R1-I01** (major, interior floors): Floor material reads as a square tile/parquet grid with visible repeat seams in the hall, foyer and bedrooms, not continuous honey-oak strip hardwood as in sae_alumni_home.jpg. Use a long-plank strip texture, random per-board tone, and larger UV scale with no visible tile repeat.
9. **R1-I02** (major, interior furniture fidelity): Furniture is low-poly boxes: block sofas with cube cushions, slab coffee tables, plain box desks and chairs, plank beds. Needs bevels/rounded arms, tufted or segmented cushions, a proper headboard, bedding, and mattress thickness. Compare the Great Hall in sae_alumni_home.jpg.
10. **R1-I03** (major, interior layout): The 2F/3F NW room is about 9x9 m with a single bed and desk, which is oversized and sparse and has no dividing logic. Subdivide into two or three bedrooms, or turn it into a study/common room with proper furnishing.
11. **R1-I04** (minor, interior repetition): About 15 bedroom cells per floor use an identical template (bed, desk, blue chair, monitor). Vary layout, mirror, add closets, personal items and bedding colours so the rooms are not obvious clones.
12. **R1-I05** (minor, interior stairs): The open-string foyer stair treads and risers are white boxes cantilevered from the wall with thin black balusters, and the upper flight looks like floating slabs without a visible stringer or support. Add a stringer or carriage and newel posts, and give the underside a finished soffit.
13. **R1-I06** (minor, interior partitions): The 2F south-wing bedroom W5 appears open to the landing (partition missing or doorway too wide), as flagged in the builder's own partition check. Close it or add a door.
14. **R1-I07** (minor, interior lighting/exposure): Interiors are well lit and have no unlit pockets, but the window views show a flat horizon band and the ceiling cove reads orange-pink from the warm lights. Soften the light colour and consider a neutral ceiling tint.
15. **R1-I08** (note, attic): The attic is not modelled (closed black roof void in sections). Acceptable for a building-envelope asset, but note it for the complete-interior bar.

## Evidence
- Probe renders: `v2_renders/` (x = exterior, c = neutral close-ups, p = plan cutaways, s = sections, i = interior eye-level). i25 (3F main stair landing) was cancelled; i14 and i07 have a wall or partition close to the lens because of the camera placement, which is a probe artifact and not a model defect.
- Script and specs: `v2_render.py`, `v2_spec1.json`, `v2_spec3.json`.
- Reused, partial and not authoritative: `inspect_and_render.py`, `inspection_report.json`, `renders/`. The SAT and sky-leak numbers come from here and were not re-run by me.
