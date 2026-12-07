# Interior status: Rossen second-pass batch

Generated 2026-12-07T11:34:07+00:00 by [tools/interior_report.py](tools/interior_report.py). Do not edit by hand; rerun the tool.

**Rule (user, 2026-12-07 01:15 EST):** every agent launched after wave 1 works only on the exterior ([AGENT_BRIEF.md](AGENT_BRIEF.md) section 1.6) and records which interior the building has. The ten wave-1 buildings started with interior scope (section 1.5) and are scored on it. Exterior-only buildings keep whatever interior objects they already had; nobody reviews or improves them.

**Levels:** `none` = no interior geometry. `placeholder` = slabs, backing planes or a few generic pieces. `partial` = some real rooms or furniture, but incomplete. `complete` = a full, source-backed interior. `scored` = wave-1 interior review score. `unknown` = not checked.

**Sources:** `inspected` = recorded by the building agent from cutaway renders (`provisional` until its final revision). `reviewed` = independent interior reviews (wave 1). `estimate` = interior-sounding object names in the master `modular/manifest.json` plus root README remarks. Estimates are not inspected and can be wrong.

## Summary

- Buildings listed: 115 (including 4 blocked).
- Sources: inspected 8, reviewed 0, estimate only 103.
- Levels: none 16, placeholder 19, partial 41, complete 1, unknown 38.
- Interior done (inspected `complete`, or wave-1 interior confirmed at the bar): 1. **Every other building below does not have a finished interior.**

## All buildings

| Rank | Building | Mode | Interior | Source | Notes |
| --- | --- | --- | --- | --- | --- |
| 2 | Mechanical Engineering | exterior + interior | partial | estimate | 37 of 55 objects have interior names (partition 37) |
| 4 | R. B. Wetherill Laboratory of Chemistry | exterior + interior | partial | estimate | 33 of 362 objects have interior names (corridor 10, partition 10, elevator 5, interior 5); 15 ambiguous (stair 10, chair 3, table 2) |
| 6 | Hovde Hall | exterior + interior | partial | estimate | 33 of 760 objects have interior names (room 14, desk 7, bookcase 5, ceiling 3); 116 ambiguous (chair 69, stair 36, seat 16) |
| 8 | Potter Engineering | exterior + interior | partial | estimate | 20 of 500 objects have interior names (cabinet 9, interior 4, partitions 4, room 3); 36 ambiguous (stair 34, seat 2) |
| 10 | Lambertus Hall | exterior + interior | partial | estimate | 73 of 102 objects have interior names (interior 73, office 4, partition 2) |
| 12 | Materials Science and Electrical Engineering | exterior + interior | **complete** | inspected (provisional) | Five levels (SB, B, 1F, 2F, 3F) with slabs between sill and head lines, double-loaded corridors, Max W. Brown atrium with feature stair, Rice Design Studio, cafe, lobby, tiered basement lecture hall, cores and end stairs. Layout is an estimate except the atrium, Rice studio and 1F corridor (photos). |
| 14 | Forney Hall of Chemical Engineering | exterior + interior | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 16 | Stewart Center | exterior + interior | partial | estimate | 20 of 2764 objects have interior names (ceiling 8, interior 8, desk 4, carpet 1); 617 ambiguous (seat 504, chair 96, stair 8) |
| 18 | Neil Armstrong Hall | exterior + interior | partial | estimate | 20 of 446 objects have interior names (ceiling 6, desk 5, atrium 3, partition 3); 91 ambiguous (chair 64, table 20, slab 4) |
| 20 | Knoy Hall | exterior + interior | partial | estimate | 48 of 158 objects have interior names (partition 45, interior 3, partitions 3); 13 ambiguous (slab 7, stair 6) |
| 22 | American Railway Building | exterior only | partial | inspected (provisional) | Provisional, from the first-pass asset (r00 baseline): two floor slabs, a 13-tread interior stair with landing and rails, open-plan worktables with chairs and monitors on both floors, low partitions, a cafe counter, lounge ottomans, a teaming table, a glass partition, a focus booth and pendant light |
| 24 | Psychological Sciences Building | exterior only | partial | inspected (provisional) | Provisional, from object inspection of the first-pass asset: five schematic floor slabs with corridor/room partition walls, simple furniture and 42 room-label text objects; no stairs and no evidence-based layout, and the five above-grade floors disagree with Purdue OEP's four stories plus basement ( |
| 26 | Lawson Hall | exterior only | partial | inspected (provisional) | Provisional (baseline, first-pass asset; object inventory only, no cutaway yet): floors 1-3 have slabs, plan-derived partitions (59 L1 partition boxes plus merged L2/L3 partition meshes), the tiered 1142 lecture hall with 63 seats, the two-storey Commons with the Harris video wall and Kurz display c |
| 28 | Hicks Library | exterior only | partial | inspected (provisional) | Provisional (first-pass asset): a subterranean interior exists - two below-grade slabs (z -5.65 m and -9.95 m), foundation walls, columns, book stacks, an atrium with bronze guardrails and a central spiral stair, a Stewart Center connector and about 311 furniture objects (2013 lounge interpretation) |
| 30 | Math Sciences | exterior only | partial | inspected (provisional) | Provisional, from the baseline (first-pass) object list only, before cutaways. Nine typical floor slabs (02-10) and a ground slab exist, plus three furnished spaces: a third-floor library (stacks, books, carrels, group rooms, testing room 352, core stairs and elevators), the MATH 175 tiered lecture  |
| 32 | Union Club Hotel | exterior only | none | inspected (provisional) | Provisional (baseline, first-pass asset 716e12ab): no interior geometry. The main mesh 'Union Club Hotel' is the GIS footprint extruded to 19.23 m as a single closed-top shell (8 rings x 53 vertices, no slabs, partitions or rooms); all other objects are facade attachments (glazing, sills, reveals, m |
| 34 | Peirce Hall | exterior only | partial | inspected (provisional) | Provisional, from the first-pass asset (SHA 2bdd1fd2981f): an 'Interior_Interpretive' sub-collection of 491 objects plus about 170 'Interpretive PRCE classroom' objects gives three floor plates (z 0.35, 3.95, 7.65), schematic corridor partitions, two stair cores, office and classroom furniture and a |
| 36 | Matthews Hall (MTHW) | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 38 | Agricultural Administration Building | exterior only | none | estimate | 0 of 6 objects have interior names |
| 40 | Yue-Kong Pao Hall | exterior only | partial | estimate | 34 of 363 objects have interior names (classroom 15, lobby 12, interior 6, ceiling 1); 47 ambiguous (seat 45, slab 2) |
| 42 | Purdue Graduate Student Center | exterior only | placeholder | estimate | 14 of 63 objects have interior names (lounge 7, desk 2, kitchen 2, lobby 2); 13 ambiguous (chair 12, table 1) |
| 44 | Ralph & Bettye Bailey Hall (BALY) | exterior only | placeholder | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior; README: facade direction, heights, and first-floor interior layout remain estimates or schematic |
| 46 | Triangle | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 48 | Native American Educational and Cultural Center | blocked | unknown | blocked | asset unavailable: README marks the asset unavailable; no source .blend in Git or in Rossen's local clones (checked 2026-12-07). Blocked until the source asset is restored. |
| 50 | Johnson Hall of Nursing (JNSN) | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 52 | University Church | exterior only | none | estimate | 0 of 821 objects have interior names |
| 54 | Zeta Tau Alpha | blocked | unknown | blocked | asset unavailable: README marks the asset unavailable; no source .blend in Git or in Rossen's local clones (checked 2026-12-07). Blocked until the source asset is restored. |
| 56 | Purdue Lutheran Ministry | exterior only | partial | estimate | 16 of 168 objects have interior names (sofa 11, lounge 6, interior 1); 21 ambiguous (table 13, chair 8, seat 4) |
| 58 | The Church of Jesus Christ of Latter-day Saints Institute of Religion | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 60 | Twin Pines Cooperative | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 62 | Kappa Delta | exterior only | partial | estimate | 162 of 1216 objects have interior names (partition 36, room 31, dining 28, kitchen 25); 49 ambiguous (stair 49); README: roof, height, facade proportions and photo-informed interior remain estimated or schematic |
| 64 | Glenwood Cooperative | exterior only | placeholder | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior; README: roof, level count and schematic interior remain estimated; facade orientation, roof/height/story count and schematic interior remain estimated |
| 66 | The Moosehead Lounge | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 68 | University Book Store | exterior only | partial | estimate | 426 of 538 objects have interior names (interior 426, partition 1) |
| 70 | Smith Hall | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 72 | Kappa Sigma | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 74 | Alpha Kappa Lambda | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 76 | Delta Gamma | exterior only | placeholder | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior; README: roof, height, facade and schematic interior remain estimates; height, roof, facade and schematic interior remain estimates |
| 78 | Roy L. Whistler Hall of Agricultural Research (WSLR) | exterior only | placeholder | estimate | 13 of 791 objects have interior names (partition 9, interior 4); README: roof, facade, and interior details remain estimates or schematic |
| 80 | Agricultural and Biological Engineering | exterior only | none | estimate | 0 of 956 objects have interior names |
| 82 | Biochemistry Building | exterior only | placeholder | estimate | 2 of 2049 objects have interior names (cabinet 2) |
| 84 | Bechtel Innovation Design Center | exterior only | none | estimate | 0 of 276 objects have interior names; 1 ambiguous (slab 1) |
| 86 | Sigma Pi | exterior only | none | estimate | 0 of 266 objects have interior names |
| 88 | Rawls Hall | exterior only | partial | estimate | 219 of 761 objects have interior names (desk 210, room 6, atrium 3, mezzanine 1); 286 ambiguous (chair 272, seat 20, stair 8) |
| 90 | Beta Sigma Psi | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 92 | Kappa Kappa Gamma | exterior only | placeholder | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior; README: roof proportions, height and current interior remain estimates/schematic; roof, height, facade bearing and current interior remain estimated/schematic |
| 94 | Honors College and Residences South | exterior only | partial | estimate | 20 of 149 objects have interior names (interior 13, atrium 7, corridor 6, partition 6) |
| 96 | Honors College and Residences North | exterior only | none | estimate | 0 of 58 objects have interior names |
| 98 | Acacia | exterior only | partial | estimate | 81 of 509 objects have interior names (interior 37, bed 16, desk 13, partition 12); 21 ambiguous (chair 18, table 15) |
| 100 | Our Saviour Lutheran Church | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 102 | Windsor Halls | exterior only | partial | estimate | 112 of 196 objects have interior names (interior 107, dining 37, bed 18, lounge 18); README: roofs/heights are estimated and interiors schematic |
| 104 | Alpha Tau Omega | exterior only | partial | estimate | 24 of 126 objects have interior names (room 11, dining 7, interior 6, foyer 3); 27 ambiguous (stair 25, stairs 1, table 1) |
| 106 | Life Science Plant and Soils Laboratory | exterior only | placeholder | estimate | 8 of 641 objects have interior names (room 4, interior 3, ceiling 1); 30 ambiguous (shelf 30) |
| 108 | Pi Kappa Alpha (Pike) | exterior only | none | estimate | 0 of 608 objects have interior names |
| 110 | Winifred Parker Hall | exterior only | partial | estimate | 27 of 582 objects have interior names (lobby 10, ceiling 4, desk 4, reception 4); 25 ambiguous (table 14, chair 10, slab 1) |
| 112 | Sigma Phi Epsilon | exterior only | none | estimate | 0 of 639 objects have interior names |
| 114 | Dauch Alumni Center | exterior only | partial | estimate | 25 of 663 objects have interior names (partition 8, lobby 7, corridor 4, lounge 4); 30 ambiguous (stair 24, chair 6) |
| 116 | MRI Modular Facility (MRI1 / PMRI) | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 118 | Delta Chi | exterior only | partial | estimate | 33 of 564 objects have interior names (bed 17, dining 8, desk 6, partition 2); 6 ambiguous (chair 4, table 2); README: roof, entry, planting and schematic interior retain documented limits |
| 120 | Life Science Ranges Greenhouse & Service Building (LSR) | exterior only | placeholder | estimate | 1 of 49 objects have interior names (interior 1) |
| 122 | Cary Quadrangle West (CQW) | exterior only | none | estimate | 0 of 1667 objects have interior names |
| 124 | Von’s Shops | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior; README: no verified interior plan |
| 126 | Kappa Alpha Theta | exterior only | placeholder | estimate | 6 of 430 objects have interior names (room 3, partition 2, corridor 1); README: facade bearing and schematic interior remain estimates; interior remains schematic |
| 128 | Krach Leadership Center | exterior only | placeholder | estimate | 3 of 36 objects have interior names (lobby 3); 16 ambiguous (chair 6, slab 5, table 3) |
| 130 | Tarkington Hall | exterior only | partial | estimate | 269 of 1361 objects have interior names (room 121, lobby 90, desk 39, lounge 31); 26 ambiguous (table 11, seat 10, chair 8) |
| 132 | Purdue Drug Discovery Facility | exterior only | placeholder | estimate | 12 of 36 objects have interior names (lobby 10, desk 2, reception 2, interior 1); 1 ambiguous (slabs 1) |
| 134 | Martin C. Jischke Hall of Biomedical Engineering | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 136 | Henni's Hair Shop | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 138 | Ray W. Herrick Laboratories | exterior only | partial | estimate | 40 of 80 objects have interior names (interior 23, office 14, offices 3, partitions 2); 1 ambiguous (stairs 1) |
| 140 | Ross Ade | exterior only | placeholder | estimate | 4 of 2118 objects have interior names (ceiling 4, interior 4); 74 ambiguous (seats 59, table 13, slab 2) |
| 142 | Veterinary Pathology Building | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 144 | Wood Street Parking Garage | exterior only | none | estimate | 0 of 79 objects have interior names; 16 ambiguous (stair 15, stairwell 1) |
| 146 | Herrick Laboratories (HERL) | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 148 | National Soil Erosion Laboratory | exterior only | placeholder | estimate | 10 of 560 objects have interior names (interior 6, bed 2, cabinet 1, ceiling 1); 13 ambiguous (shelf 9, table 4) |
| 150 | Chauncey Cooperative | exterior only | partial | estimate | 24 of 260 objects have interior names (bed 8, dining 7, partition 6, room 2); 4 ambiguous (stair 4); README: roof, height, facade spacing and schematic interior remain estimated |
| 152 | Hanley Hall | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 154 | Drew and Brittany Brees Student Athletic Academic Center | exterior only | partial | estimate | 27 of 106 objects have interior names (partition 13, classroom 10, room 4, lobby 1); 37 ambiguous (chair 22, table 15); README: interior is schematic and height/orientation remain estimated; height and interior remain estimated/schematic |
| 156 | Mann Hall | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 158 | Unitarian Universalist Church of Tippecanoe County | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 160 | Morgan J. Burke Boilermaker Aquatic Center | exterior only | partial | estimate | 41 of 1129 objects have interior names (mezzanine 38, bed 2, interior 1); 13 ambiguous (seat 12, table 1) |
| 162 | Smalley Center | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior; README: facade, entrance, roof, and interior remain approximate; entrance, roof, facade details, and interior remain approximate |
| 164 | Virginia C. Meredith Residence Hall | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 166 | Birck Nanotechnology Center | exterior only | placeholder | estimate | 7 of 110 objects have interior names (lobby 7) |
| 168 | Animal Disease Diagnostic Laboratory | exterior only | none | estimate | 0 of 8 objects have interior names |
| 170 | Veterinary Medicine Isolation Facility | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 172 | Bindley Bioscience Center | exterior only | none | estimate | 0 of 528 objects have interior names |
| 174 | First Street Towers, Central (FSTC) | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 176 | Sigma Chi | exterior only | none | estimate | 0 of 597 objects have interior names |
| 178 | Beta Theta Pi | exterior only | none | estimate | 0 of 349 objects have interior names; README: interior and several dimensions remain estimated or unavailable |
| 180 | Flex Lab | blocked | unknown | blocked | asset unavailable: README marks the asset unavailable; no source .blend in Git or in Rossen's local clones (checked 2026-12-07). Blocked until the source asset is restored. |
| 182 | Phi Kappa Sigma | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior; README: interior omitted because no verified plan was found |
| 184 | Utility Plant Office Facility | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 186 | Sigma Alpha Epsilon | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 188 | First Street Towers, West (FSTW) | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 190 | Mccutcheon Hall | exterior only | placeholder | estimate | 7 of 219 objects have interior names (lounge 4, interior 3); 1 ambiguous (slab 1) |
| 192 | SAMARA (John and Catherine Christian House) | exterior only | partial | estimate | 34 of 1102 objects have interior names (foyer 18, dining 11, interior 5, partition 5); 2 ambiguous (slab 2) |
| 194 | Delta Delta Delta | exterior only | partial | estimate | 32 of 1328 objects have interior names (lounge 20, interior 12, partition 6, room 4); 23 ambiguous (stair 22, slab 1) |
| 196 | Faith West Community Center | exterior only | placeholder | estimate | 5 of 34 objects have interior names (interior 3, furniture 1, partitions 1); 1 ambiguous (seats 1, tables 1) |
| 198 | Redeemer Lutheran Church | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 200 | Alpha Phi | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior; README: roof, height, story count and interior remain estimates; roof, height, story count and interior remain estimated |
| 202 | Alpha Chi Omega | exterior only | partial | estimate | 20 of 834 objects have interior names (dining 9, corridor 6, interior 5); 5 ambiguous (seat 3, slab 2); README: roof still broad versus reference and interior remains schematic; roof and interior limitations documented |
| 204 | Chi Psi | exterior only | placeholder | estimate | 5 of 225 objects have interior names (partition 3, dining 1, room 1); 10 ambiguous (stair 5, chair 4, table 1) |
| 206 | Fairway Cooperative | exterior only | partial | estimate | 47 of 571 objects have interior names (interior 45, bed 12, partition 12, lounge 6); 23 ambiguous (stair 20, slab 3) |
| 208 | Convergence Center for Innovation and Collaboration | exterior only | partial | estimate | 193 of 764 objects have interior names (lobby 180, mezzanine 14, lounge 3, reception 2); 4 ambiguous (slab 4); README: facade and interior limits documented |
| 210 | Alpha Epsilon Pi | blocked | unknown | blocked | asset unavailable: README marks the asset unavailable and flags a location conflict; no source .blend in Git or in Rossen's local clones (checked 2026-12-07). Blocked until the so |
| 212 | Gamma Phi Beta | exterior only | partial | estimate | 24 of 255 objects have interior names (interior 24, partition 3); 5 ambiguous (stair 4, slab 1); README: GIS area and story-count conflicts, current facade details and interior remain uncertain or schematic |
| 214 | Alpha Omicron Pi | exterior only | partial | estimate | 123 of 1780 objects have interior names (bed 90, partition 11, dining 9, kitchen 8); 18 ambiguous (stair 14, slab 4); README: roof reads steeper than Street View and unseen elevations/interior remain estimated |
| 216 | Evans Scholars House | exterior only | partial | estimate | 46 of 202 objects have interior names (dining 18, cabinet 13, interior 5, partition 5); 7 ambiguous (seat 3, chair 2, slab 1); README: roof dimensions and interior layout remain estimated; vertical/interior details estimated |
| 218 | Phi Kappa Psi / Indiana Delta | exterior only | partial | estimate | 267 of 969 objects have interior names (lounge 74, partition 50, room 48, bed 36); 102 ambiguous (stair 76, table 19, stairwell 6); README: roof height and schematic interior remain estimated; Roof height and interior remain estimated |
| 220 | Theta Chi | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 222 | Purdue University Daniel Turf Center | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |
| 224 | Zundo Family Dentistry | exterior only | partial | estimate | 35 of 275 objects have interior names (reception 17, cabinet 8, ceiling 4, corridor 3); 44 ambiguous (chair 44, seat 4) |
| 226 | The Caretaker’s Cottage | exterior only | none | estimate | 0 of 71 objects have interior names |
| 228 | Family Express | exterior only | placeholder | estimate | 7 of 503 objects have interior names (cabinet 6, interior 1); 234 ambiguous (shelf 225, table 9) |
| 230 | Village Bottle Shoppe | exterior only | unknown | estimate | master manifest lists only 1 object(s) (joined mesh); names cannot show whether it has an interior |

