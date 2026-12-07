# Dudley Hall (`dudley_hall`) — Second-Pass Revision `r03` Changelog

- **Building:** Dudley Hall (`DUDL`, GIS FID `432`, Rank 15)
- **Asset Path:** `modular/buildings/dudley_hall.blend`
- **Exported Collection:** `Asset_dudley_hall` (`23` portable procedural PBR mesh objects [121,486 polys] + `18` calibrated native Cycles architectural area lights = `41` objects; `0` external/unpacked images, `0` linked libraries)
- **World-Space Bounds (GIS FID 432 identity frame):**
  - `X`: `[159.0552, 256.5550]` (`97.50 m`)
  - `Y`: `[-42.9764, -10.7800]` (`32.20 m`)
  - `Z`: `[0.0000, 26.2500]` (`26.25 m`)
- **Final `r03` Asset SHA-256:** `055770dc84c600ef16271f233c5fecb25ec327aa054796b18994efece559aea0`
- **Exterior Score (locked from `review_r02`):** **10.0 / 10.0** (unchanged exterior shell; verified in `revision_r03/renders/`).

---

## Resolution of Both Final `@verifier-2` `review_r02` Findings (`INT-R02-1` & `INT-R02-2`)

1. **`INT-R02-1` (Eliminated Same-Material Coplanar Z-Fighting on All F4 Smart Learning Factory 5-Axis CNC Enclosures):**
   - Rebuilt `add_cnc_machine()` in `modular/buildings/build_dudley_hall_second_pass.py` so every CNC enclosure panel (`rear`, `east`, `front lower apron`, `front upper canopy`, `west lower apron`, `west upper canopy`, and both vertical steel corner mullions) uses strictly disjoint `add_box_minmax()` bounds separated by `5 mm` clearances (`0` same-material or diff-material coplanar overlaps on any corner).
   - Eliminated all 4 black coplanar corner patches on every CNC machining center (`int_f4_learning_factory.png`, `int_f4_cnc_closeup.png`).

2. **`INT-R02-2` (Painted White Drywall 4-Sided Window Reveal Liners on All North Brick Windows):**
   - Added `_add_north_reveal()` inside `add_perimeter_drywall_linings()` lining the interior brick depth (`Y = y_dw1 + 0.004 .. Y_NORTH_WALL - 0.278`) of EVERY punched North brick window across all 5 floors with crisp 4-sided painted-white drywall returns (left jamb, right jamb, painted sill stool, and head reveal), cleanly clear of both the exterior brick opening and the dark-bronze aluminum curtainwall frames.
   - Eliminated the hairline raw red brick reveal strips visible in `probe_f4_learning_factory.png` and `int_construction_lab.png`.
