# Lambertus Hall: interior layout (second pass, 2026-12-07)

Building: Lambertus Hall (`lambertus_hall`), Purdue Engineering and Polytechnic Gateway Complex, opened 2023. Architects: Ennead with BSA LifeStructures. It houses Polytechnic and Engineering teaching labs, the Bechtel "Build@Scale" high bay, active-learning classrooms, offices and Nuclear Engineering labs.

**Evidence.** The main source is the set of BSA project-story floor plans: PDF image objects 79–86, extracted in the cache, with downscaled copies in `audit/lambertus_hall/second_pass/sources/plan_*.jpg`. The plans give room outlines and colour-coded uses; they show no room numbers except the Nuclear Engineering suite 5281, which appears on the BEP list. Positions are scaled onto the GIS ring (calibration in the [dossier](README.md#plan-calibration-measured)) to ±0.3 m. Interior photos come from Ennead and BSA (`reference_index.json`).

**Confidence labels.**

| Label | Meaning |
| --- | --- |
| **plan** | measured from the BSA plans |
| **photo** | confirmed in an interior photo |
| **estimate** | inferred from building type, plan colour or convention |

All heights are estimates (see the levels table).

## Levels and floor-to-floor heights (estimate, ±0.5 m)

| Level | Floor z (m) | Floor-to-floor (m) | Notes |
| --- | --- | --- | --- |
| Basement | ≈ −4.5 | 4.5 | plan A (mechanical, labs); not modelled |
| L1 | 0.0 | 4.4 | high-bay floor; double height to the L3 slab in the high bay |
| L2 | 4.4 | 4.0 | slab only outside the high-bay and lobby voids |
| L3 | 8.4 | 4.0 | |
| L4 | 12.4 | 3.8 | |
| L5 | 16.2 | 4.1 | |
| Roof | 20.3 | | parapet top 21.5 |

The slab edges line up with the exterior transoms and spandrels: west bay transoms at 8.4 and 12.4, and the brick band 15.1–16.7 in front of the L5 slab. The L2 slab stops short of the west glazing because the high bay and the lobby are double height behind it. No slab crosses a window except where the real building does so: the L3 and L4 slab edges sit behind the spandrel transoms of the tall west bay, which is the real condition (a tall curtain-wall bay spanning L2–L4).

## Circulation (plan)

- **Corridor.** A north–south corridor at x ≈ 13.8..16.6 on L1–L5 separates the west zone (high bay, classrooms) from the east band of rooms (x 16.6..21.9).
- **NE stair.** An enclosed brick stair core at x 16.3..20.1, y 26.0..32.2 serves all levels.
- **Shafts.** Vertical shafts sit at x 17.4..18.4, y 7.6..8.6 and y −10..−9 (X-boxes on the plans). The west piers hold shafts too (dossier).
- **Main feature stair.** The yellow SAFTI fire-rated glass stair and the open yellow feature stair (BSA N286/N288, Ennead 0004, SAFTI photos) lie in the **hinge**, inside Dudley Hall's GIS polygon (FID 432) south of the party line. They belong to Dudley's asset and are **not modelled** in Lambertus. Lambertus uses the NE stair plus the hinge connections at the south end.
- **Elevators.** In the hinge and in Dudley (estimate from the plans). Not modelled.

## Level 1 (plan, with photo checks)

| Space | Extent (local m) | Label | Modelled as |
| --- | --- | --- | --- |
| **Build@Scale high bay** | x −3.4..12.6, y −27.6..26.3, double height to 8.4 | plan, photo (BSA N248/N266/N290, Ennead DSC_6866/6919) | polished concrete floor; yellow 5-ton bridge crane on runway beams; trolley; 4 machine cells with yellow safety bases; workbenches |
| Lab support rooms and workstations | x 9.7..12.6 along the bay; grey cores at x 10.6..12.4, y 4.5..8 and −9..−5.5 | plan | low partitions and benches |
| North lounge (orange) | x −3.4..2.7, y 26.8..32.5 (double height with L2) | plan, photo (BSA N283/N284) | lounge seating, wood-slat wall |
| North lobby | x 2.7..12.5, y 26.3..32.6, with benches | plan, photo (N277) | benches, wood wall |
| Vestibule and meeting room | NW projection | plan | glass vestibule; meeting-room table |
| South labs | x −3.4..12.6, y −34..−27.6 | plan | lab benches |
| East rooms | orange meeting rooms y 12..26; service/loading room y −10..8 (east door, canopy); rooms y −34..−15 | plan | partitions and tables |
| Glass corridor wall into the high bay | x ≈ 12.6–13.8 | photo (Ennead 0028, BSA N290) | glass partition with a wood-clad base |

## Level 2

| Space | Extent | Label | Modelled as |
| --- | --- | --- | --- |
| High-bay void | x −3.4..10.6, y −27.6..26.4 | plan | no slab |
| Lobby and lounge void | x −3.4..7.8, y 26.4..32.6 | plan | no slab; white rail at the overlook |
| Catwalk and mezzanine edge | along the east side of the high bay at L2 (x ≈ 10.6..12.6) | plan, photo (green grating and green rails in BSA N248/N266, Ennead DSC_6866) | green grating walkway with green rails |
| Offices | x 10.6..14 and the east band (partitions at y 23.3, 17.1, 5.2, −0.6, −6.6, −18.5, −24.8, −31.2) | plan | partitions, desks |
| Meeting rooms | x 7.8..16, y 26.5..32.6 | plan | tables |
| South lounge (orange) | x −2.6..10.6, y −34..−28 | plan, photo (BSA N299 lounge) | lounge chairs |

## Level 3: active learning

| Space | Extent | Label | Modelled as |
| --- | --- | --- | --- |
| Three large active-learning classrooms with operable partitions | N x −3.4..9.9, y 14.4..32.5; M y −9.7..8.6; S y −34..−15.8 | plan | grids of tables and chairs, white walls, LED panels |
| Classrooms across the notches (dark blue) | x −2.6..12.6, y 8.6..14 and −15.7..−9.7 | plan | tables |
| Lounge strip | x 10..12.5, soft seating | plan, photo (BSA N292 study nook) | lounge chairs |
| East classrooms and labs | east band | plan | tables |

## Level 4

| Space | Extent | Label | Modelled as |
| --- | --- | --- | --- |
| Offices, north | y 28.5..32.5 | plan | desks |
| Offices, west N segment | x −3.4..0.4 | plan | desks |
| Conference room | x 1.3..10.6, y 20.5..27.3 | plan, photo (BSA N298 meeting room) | long table |
| Open workstations | y 13.5..20.5 and 2.5..9 | plan | desk rows |
| Lounge | y 9..13.5 | plan | seating |
| Teaching labs | y −4..2.5 and −15..−4; dark-blue rooms x 6..12.5 | plan | benches |
| Large lab or classroom | y −27.3..−15.5 | plan | tables |
| Small labs | y −34..−27.5 | plan | benches |
| East offices; rooms in the notches | east band | plan | desks |

## Level 5

| Space | Extent | Label | Modelled as |
| --- | --- | --- | --- |
| Nuclear Engineering labs (suite 5281) | y 26..32.5, 20.5..26, 14..20.5 | plan, BEP listing | lab benches with fume hoods (estimate) |
| Lab | y 2.5..8.6 | plan | benches |
| Large classrooms | y −16..2.5 and −34..−16 | plan | tables |
| East offices and labs | east band | plan | desks, benches |

## Signature interior spaces

1. **Build@Scale high bay** (L1–L2 double height, about 930 m²). Yellow bridge crane, runway beams, green catwalk with rails, glass walls to the corridor, polished concrete floor, exposed ceiling, linear LEDs (photos).
2. **North double-height lobby and lounge.** Wood-slat volumes, benches, white overlook rail at L2 (BSA N277/N283/N284, Ennead DSC_4994).
3. **L3 active-learning classrooms.** Large rooms with group tables (plan).
4. **L4 conference room and offices** (plan, BSA N298).
5. **L5 Nuclear Engineering labs** (plan, BEP).
6. **NE stair** (plan).

## Materials and lighting (photo-based where possible)

| Surface | Finish |
| --- | --- |
| Floors | polished grey concrete (high bay, corridors, labs); carpet tile in offices and classrooms (estimate) |
| Walls | white gypsum; wood-slat and wood panels at the lobby and the corridor-to-high-bay walls (photo); glass partitions with dark frames (photo) |
| Ceilings | exposed structure and services painted white or grey in the high bay (photo); acoustic panels in classrooms (estimate) |
| Lights | linear LED pendants and recessed panels (photo); emissive panels kept at moderate strength so that exterior renders do not blow out |
| Steel | yellow crane, green catwalk grating and rails, white rails at overlooks (photo) |

## Estimates and uncertainties

- Furniture positions and counts are estimates following the plan room outlines and uses.
- Floor-to-floor heights are estimates (±0.5 m).
- The basement is not modelled; it is below grade and invisible.
- Room uses come from the plan colours: orange is lounge or meeting, blue is classroom or lab, grey is service. There is no legend in the PDF, so these readings are estimates checked against the photos.
