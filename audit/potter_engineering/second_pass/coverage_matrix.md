# Potter Engineering (potter_engineering): coverage matrix (second pass, 2026-12-07)

Reference ids are those in [reference_index.json](reference_index.json). Coordinates are asset-local metres (+X east, +Y north, origin = manifest placement origin campus (77.4, -10.0); z = 0 at grade).

Legend: **P** = primary evidence (dimensions or counts taken from it), **S** = supporting (confirms presence/material/colour), **-** = not covered.

## Exterior faces and features

| Face / feature (local extent) | sv_north_entry_2017 | sv_north_panels_2017 | sv_northwest_loading_2017 | sv_southeast_entry_2017 | sv_south_distant_2017 | archives_166 | purdue_exterior | study photos (terrace, ramp, dock) | plans_2016 (wall strips) | lidar_2018 | esri_aerial / gis_footprint | Coverage verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| North precast face y 51.75, x 18.3-48.2 | S | P (module, window rows, hood, F1 brick + small windows) | S | - | - | S | - | - | P (fin ticks, F1 piers/windows) | P (parapet 14.3) | P | good |
| NE entrance bay + canopy, x 48.2-58.3, y 51.2-54 | P (doors, canopy, fascia) | - | - | - | - | P (canopy, doors, brick bay) | - | - | P (vestibule 1H03) | P (canopy top ~3.5-4 m; uncertain) | P | good |
| NE "D" stair tower x 48.2-52.7, y 51.75-59.4 | P | S | - | - | - | P | - | - | P (1S02/BS02) | P (13.5 roof, 14.3 coping) | P | good |
| East precast face x 58.3, y 2.67-51.19 | S (oblique) | - | - | S (oblique) | - | S | P (oblique, module + rows) | - | P (fin ticks: ~30 modules) | P | P | moderate (obliques only) |
| SE entrance bay, canopy, steps, x 52.7-59, y -2..2.67 | - | - | - | P (doors, posts, steps, rails) | S | - | P | S (ramp) | P (vestibule 1H02) | P | P | good |
| SE "D" stair tower x 48.35-52.7, y -5.46..2.15 | - | - | - | P (slots, coping) | P | - | P | - | P (1S01/BS01) | P | P | good |
| South precast face y 2.15, x 25.4-48.35 + 7 storefront bays | - | - | - | S | P (storefront bays, 2 window rows) | - | S | P (terrace photo: panels, storefront) | P (piers, fins: ~14 modules) | P | P | good |
| South terrace (raised, retaining walls) x 41-55, y -10..-2 | - | - | - | P | S | - | S | P (terrace) | - | P (+0.4-1.6 m) | P | good |
| South projection x 8.7-25.4, y -7.5..2.15 (brick S/E faces, precast strip 18.4-22.0) | - | - | - | - | P | - | - | S (terrace photo looks NE) | P (fins 18.4/20.25/22.0) | P (parapet dip x 18-20) | P | good |
| West face x 8.7, y -7.5..42 (precast y -4.76..19.28, brick elsewhere) | - | - | - | - | S (SW corner, distant) | - | - | - | P (fin ticks per floor; band_west) | P | P | **plans + LiDAR only; no photo** |
| West plaza deck x 0.4-8.7, y 19.3-45.4 (basement rooms B047-B049 below it are documented, not modelled) | - | - | S (edge) | - | - | - | - | - | P (basement rooms, F1 outline) | P (+0.5-1.0 deck, rail 1.6-3 m) | P | weak (no close photo) |
| Rounded SW stair 1S05 x 3.4-8.7, y -0.6..2.6 | - | - | - | - | S (trees) | - | - | - | P (1S05/MS05/BS05 outline) | S (trees obscure) | P | weak (height estimated) |
| NW loading dock canopy x 6-18.3, y 42-46.5 | - | S | P (fascia, open dock, bollards) | - | - | - | - | P (dock photo) | P (1H04 doors) | P (roof 4.8-4.9, parapet 5.3) | P | good |
| Red sloped metal enclosure x 18.5-22.5, y 51.75-55.1 | - | P | P | - | - | - | - | S | P (outline) | P (2.4 -> 1.2 m) | P | good |
| Brick wall north of west part (y 42, x 8.7-18.3), 3 small windows F2/F3 | - | S | P | - | - | - | - | S | P | P | P | moderate |
| Penthouse "T" (strip x 27.3-39.9, y 11-43; west arm x 15-27.3, y 31-39) | - | S (top edge) | S | - | P (precast, small window row) | - | S | - | P (rooms 401/401A/4S04 outlines, offset) | P (roof 18.3/17.2, parapet 18.9/18.0) | P | good (LiDAR heights) |
| Main roof, parapets, roof equipment | - | - | - | - | S | - | - | - | - | P (13.41 membrane, 14.3 parapet; equipment blobs) | P | good |
| Materials and colours (brick red-brown, cream precast, dark bronze frames) | P | P | P | P | P | P (colour photo) | P | P | P (study text: precast + brick cavity veneer) | - | S | good |

## Interior spaces and levels

| Space / item | plans_2016 (registered pages 51-56) | study_text | lidar_2018 / photos | Coverage verdict |
| --- | --- | --- | --- | --- |
| Floor levels F1 +0.61, F2 +4.88, F3 +9.14, roof +13.41 (modelled); basement -4.06, mezzanine -1.72 (documented, not modelled: below grade, brief 1.5) | S (level count; stair flights) | P (study p. 57 floor-to-floor: basement-F1 15'-4", basement-mezzanine 7'-8", F1-F2-F3-roof 14'-0"; waffle slab) | P (entrance steps, window rows, parapet) | good (F1 offset +/-0.15 m) |
| Basement rooms, corridors BH01/BH02, high-bay B060/B060A, west rooms B047-B049 (below grade: documented in interior_layout.md, not modelled from r02) | P | S | - | good (documentation) |
| Mezzanine M060 + MS04/ME02 (steel stack deck at -1.72 inside basement room B060A; below grade: documented, not modelled from r02) | P | P (p. 57 area 3,712 sf and 7'-8" floor-to-floor; p. 61 steel stack framing, head about 7'-5") | - | good (documentation) |
| First floor: room 141 (3,278 sf), 160 open area (7,789 sf), offices 151-158, corridor 1H01, vestibules 1H02/1H03/1H04, stairs 1S01-1S03 and the 1S05 enclosure (1S04 below grade only), elevators 1E01/1E02 (stops F1 and above) | P | P (141 = Siegesmund Engineering Library in 2016) | S (SMART Lab page: "POTR lab", POTR #141, 12 workstations, post-2017) | good |
| Malott Commons | - (not labelled) | P (exists, shared common area) | - | **location estimated** (1H01 east lobby) |
| Second floor ring corridor 2H01, labs, offices 204-228, K.S. Fu Room 234 (1,469 sf) | P | P (K.S. Fu Room seats 50) | - | good |
| Third floor rooms 333-376 | P | - | - | good |
| Penthouse 401 mechanical, 401A, 4S04 | P (outline offset vs LiDAR) | - | P (LiDAR massing) | good (LiDAR preferred for massing) |
| Finishes: terrazzo corridors (F1), acoustic dropped ceilings, waffle slab | - | P | - | good (text only; colours estimated) |
| Furniture and fixtures | - | partial (Fu Room 50 seats; SMART lab 12 workstations) | - | **estimate** |

## Gaps that limit confidence

1. **West face**: no ground photo. The opening schedule comes from the 2016 plan wall ticks (`sources/plan2016_*_wall_strips.jpg`), with LiDAR for heights and the aerial for the plaza. The six small library windows on F1 (study text) are placed by plan marks; their exact positions are estimated.
2. **East face**: seen only obliquely (purdue_exterior, sv_north_entry, sv_southeast_entry); module count comes from the plan fin ticks.
3. **Window head and sill heights**: measured from street-view obliques (+/-0.3 m) and constrained by the study text (5.4 sf windows, 1'-4" precast hood).
4. **Rounded SW stair 1S05 height** and the plaza rail height: LiDAR is partly hidden by trees; estimated.
5. **Interior photos**: none found for public rooms (Malott Commons, K.S. Fu Room). Furniture is an estimate.
