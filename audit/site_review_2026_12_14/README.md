# Campus site review · December 14, 2026

**9.167/10 overall** across 29 equally weighted groups. The five road groups average **9.03**. The twelve precincts average **9.16** and the seven embedded artwork groups average **9.09**. The remaining votes come from terrain, three shared asset libraries and the legacy landmarks. Each shared kit counts once for its own quality, regardless of instance count. The 21 modules alone average 9.19. The research pack, buildings and historical prototypes have no vote. This measures a group average, so individual grades below nine remain visible.

[Scores and hashes](results.json) · [Road samples by way](ways.csv) · [Module checks](checks.json) · [Geometry and master](geometry.json) · [Camera positions and imagery URLs](cameras.json)

## Category averages

| Category | Groups | Earlier | Current |
| --- | ---: | ---: | ---: |
| Roads | 5 | 9.03 | 9.03 |
| Precincts | 12 | 9.16 | 9.16 |
| Terrain | 1 | 9.25 | 9.25 |
| Shared libraries | 3 | 9.57 | 9.57 |
| Legacy landmarks | 1 | 8.60 | 9.15 |
| Embedded artwork | 7 | 8.61 | 9.09 |

The side-by-side artwork views use the same lighting and camera setup for the earlier and current meshes. The detail pass changed 98 site objects and 19 artwork or display objects across six building files. The same 29 groups retain the same weights. All six category means exceed 9.0 before rounding. Seven individual groups remain below nine, including the Armstrong, Mary and Ringel pieces. The molecular installation and the 21 site modules retain their scores. The updated precinct views show the revised linked fountains.

[Before and after gallery](../../finished_site/regrade_2026_12_14/detail_pass/comparison.jpg) · [Revision and hash history](results.json)

### Reference comparisons

* [Engineering Fountain](https://www.housing.purdue.edu/images/decorative-inline/fountain.jpg) shows the separation of the tall fins and low wings, the stepped surface pattern and central spray. [Loeb Fountain](https://business.purdue.edu/undergraduate/academics/images/loeb-fountain.webp) shows low converging arcs and a raised central drum.
* [Faith West outdoor seating](https://s3.amazonaws.com/faith-web-assets/general/_800x450_crop_center-center_none/Faith-West-Outdoor-Seating.jpg?focal=none&mtime=20170522171607&tmtime=20251211165539) establishes the red lower letters and inverted orange upper pair. The [Bailey entrance comparison](../massing_ralph_bettye_bailey_hall_406c4db/second_pass/sources/D7_west_recess_signage_sculpture_and_optics.jpg) shows a recessed eighth note behind the black and white planes.
* The [Ringel exhibition photo](../stewart_center/second_pass/sources/ringel_gallery_pyp6.jpg) supplies pedestal proportions and an equestrian theme. The [church exterior](../st_thomas_aquinas_5535390/second_pass/sources/homeofpurdue_exterior_2020.jpg) does not resolve Mary's face or hands. See the Armstrong and Class of 1950 references below.

## Roads

| Group | Ways | Points on or near pavement | Coverage | Ways with no hits | Grade |
| --- | ---: | ---: | ---: | ---: | ---: |
| [roads_central_ns](#roads_central_ns) | 92 | 8,353 / 8,423 | 99.17% | 0 | 9.20 |
| [roads_mitch_daniels_state](#roads_mitch_daniels_state) | 224 | 14,622 / 14,647 | 99.83% | 0 | 9.20 |
| [roads_west_south](#roads_west_south) | 162 | 11,677 / 11,743 | 99.44% | 0 | 9.10 |
| [roads_stadium_northwestern](#roads_stadium_northwestern) | 89 | 6,361 / 6,361 | 100.00% | 0 | 8.95 |
| [roads_parking_service](#roads_parking_service) | 939 | 37,670 / 39,274 | 95.92% | 4 | 8.70 |

Every two metres from the start of each [OpenStreetMap](https://www.openstreetmap.org/copyright) way in the repository corridor inventory, retain samples within campus X −1500 to 1900 m and Y −1250 to 1200 m. Measure XY distance to the closest projected asphalt, intersection pad, gravel, service apron or bridge surface across the combined network. The 15 cm tolerance covers 78,683 of 80,448 samples (97.81%). This tests the modeled pavement against its input network. An adjacent road can cover a sample. It cannot establish striping, deck height, driveability or current access. The visual grades apply to corridors, while the CSV includes all 1,506 in-bounds ways.

Four ways have no hits. The location comparisons below use Esri World Imagery. The explanations are interpretations of the imagery and masks.

* [835919805](../../finished_site/regrade_2026_12_14/geoalley.jpg) has only three in-bounds samples at the east crop. Its largest gap is 0.47 m.
* [859024670](../../finished_site/regrade_2026_12_14/geodrive.jpg) runs under the Young Hall footprint. Five points miss.
* [942020208](../../finished_site/regrade_2026_12_14/geoaisle.jpg) conflicts with a house massing proxy over a parking aisle. All 74 points miss, up to 40.39 m.
* [1095763318](../../finished_site/regrade_2026_12_14/geosouth.jpg) is near the changed Ross-Ade south end zone. Eleven points miss. Confirm the current route before paving it.

**Open clearance issue.** The [east Ross-Ade embankment](../master_above_9/ross_ade.jpg) extends onto asphalt beyond the static footprint. The automated 533-footprint checks passed, but the full campus still fails the zero-clipping requirement there. The stadium geometry was outside this site edit.

### Repairs and checks

* [Before](../../finished_site/regrade_2026_12_14/bridge_before.jpg) and [after](../../finished_site/regrade_2026_12_14/campus_terrain_2.jpg) show the river crossing. Fitting the five road files to terrain and the structural decks removed 2,292 duplicate faces and 17 duplicate instances. A second pass checked 887,560 road vertices against the local datum. None fell outside −0.6 to +1.5 m. No edge rose more than 1 m with a rise above 60% of its 3D length. These are gross error checks. They do not certify every curb or accessibility slope.
* Clipping walks to their precincts reduced boundary overshoots from three to zero and overlapping precinct bounding boxes from fifteen to zero. The 18 loaded modules contain 754,811 static faces and 26,179 linked instances. Eleven tiny turf or mulch faces under 10⁻⁸ m² remain. The seam test cannot rule out every coplanar surface.
* Moved the [Engineering fountain](../../finished_site/regrade_2026_12_14/geoEngineering.jpg) to (−7.80, 137.93) and [Loeb](../../finished_site/regrade_2026_12_14/geoLoeb.jpg) to (−181.52, −265.52) in campus metres. Removed the duplicate basin geometry. See [Purdue's description of the fountain tradition](https://housing.purdue.edu/visit/guests-alumni/traditions.html).
* Six building libraries changed only for embedded art and its furnishings. The comparison covered transforms, vertex positions, face indices, material assignments and modifier names/types. The existing architectural grades carry forward. The [Armstrong reference](https://www.homeofpurdue.com/listing/neil-armstrong/1481/) and [Class of 1950 reference](https://www.slideshare.net/slideshow/beyond-the-class-of-1950-lecture-hall-5397874/5397874) inform composition and pose. The figures are interpretive.

## Grading and evidence

One grader reviewed the saved revisions. For each of 18 spatial modules and the legacy landmarks, the contact sheet pairs Esri World Imagery with an overhead Cycles view, four approaches and two details. These renders isolate the linked site layers. Camera rows give camera XYZ, aim XYZ and orthographic width in metres (zero for perspective). Library sheets show normalized previews. Each embedded art sheet shows three isolated views. Fixtures, trees, pads and incidental decorations are assessed in context, without individual grades. Coverage of artwork relies on named groups and may omit unlabelled pieces.

The six scores below follow [§3.4](../../README.md#34-independent-visual-review-rubric-10-point-scale) in order, with maxima of 2 for alignment, 2.5 for cross sections, 2 for vegetation, 1.5 for furniture, 1 for materials and 1 for visual fidelity. Kits, landmarks and artwork receive a single assessment of form, finish, placement and reference fidelity. Missing reference coverage reduces confidence. The average goal is separate from independent certification and the higher module acceptance thresholds.

<a id="roads_central_ns"></a>
### Roads Central Ns · 9.20/10

[Views](../../finished_site/regrade_2026_12_14/roads_central_ns.jpg) · [Saved library](../../modular/site/roads/roads_central_ns.blend) · 1.9 / 2.35 / 1.8 / 1.4 / 0.95 / 0.8

[Plan](../../finished_site/regrade_2026_12_14/roads_central_ns_0.jpg) · [Approach 1](../../finished_site/regrade_2026_12_14/roads_central_ns_1.jpg) · [Approach 2](../../finished_site/regrade_2026_12_14/roads_central_ns_2.jpg) · [Approach 3](../../finished_site/regrade_2026_12_14/roads_central_ns_3.jpg) · [Approach 4](../../finished_site/regrade_2026_12_14/roads_central_ns_4.jpg) · [Detail 1](../../finished_site/regrade_2026_12_14/roads_central_ns_5.jpg) · [Detail 2](../../finished_site/regrade_2026_12_14/roads_central_ns_6.jpg)

University at Third has distinct green bike surfacing, stop bars and parallel crossing bars. Grant and Wood has a legible corner ramp. Moved one street sign off a ramp and grounded two lamps by the Oval Drive walk. The verge still alternates abruptly with parking pavement. Hayes and Meridian have short coverage gaps.

<a id="roads_mitch_daniels_state"></a>
### Roads Mitch Daniels State · 9.20/10

[Views](../../finished_site/regrade_2026_12_14/roads_mitch_daniels_state.jpg) · [Saved library](../../modular/site/roads/roads_mitch_daniels_state.blend) · 1.95 / 2.35 / 1.8 / 1.4 / 0.9 / 0.8

[Plan](../../finished_site/regrade_2026_12_14/roads_mitch_daniels_state_0.jpg) · [Approach 1](../../finished_site/regrade_2026_12_14/roads_mitch_daniels_state_1.jpg) · [Approach 2](../../finished_site/regrade_2026_12_14/roads_mitch_daniels_state_2.jpg) · [Approach 3](../../finished_site/regrade_2026_12_14/roads_mitch_daniels_state_3.jpg) · [Approach 4](../../finished_site/regrade_2026_12_14/roads_mitch_daniels_state_4.jpg) · [Detail 1](../../finished_site/regrade_2026_12_14/roads_mitch_daniels_state_5.jpg) · [Detail 2](../../finished_site/regrade_2026_12_14/roads_mitch_daniels_state_6.jpg)

Median noses, opposing cycle tracks and crossing bars remain legible at Grant. The two State Street crossings now use the structural decks. The stop shelter has a shallow apron and the gutter inlet terminates abruptly. Some western stretches have repetitive planting.

<a id="roads_west_south"></a>
### Roads West South · 9.10/10

[Views](../../finished_site/regrade_2026_12_14/roads_west_south.jpg) · [Saved library](../../modular/site/roads/roads_west_south.blend) · 1.9 / 2.3 / 1.8 / 1.4 / 0.9 / 0.8

[Plan](../../finished_site/regrade_2026_12_14/roads_west_south_0.jpg) · [Approach 1](../../finished_site/regrade_2026_12_14/roads_west_south_1.jpg) · [Approach 2](../../finished_site/regrade_2026_12_14/roads_west_south_2.jpg) · [Approach 3](../../finished_site/regrade_2026_12_14/roads_west_south_3.jpg) · [Approach 4](../../finished_site/regrade_2026_12_14/roads_west_south_4.jpg) · [Detail 1](../../finished_site/regrade_2026_12_14/roads_west_south_5.jpg) · [Detail 2](../../finished_site/regrade_2026_12_14/roads_west_south_6.jpg)

The Jischke and Harrison roundabout matches the aerial approach angles and has a distinct truck apron. The Harrison bridge no longer has a floating road overhead. Ravinia Road still has missed segments and the outer verges need more planting.

<a id="roads_stadium_northwestern"></a>
### Roads Stadium Northwestern · 8.95/10

[Views](../../finished_site/regrade_2026_12_14/roads_stadium_northwestern.jpg) · [Saved library](../../modular/site/roads/roads_stadium_northwestern.blend) · 1.7 / 2.35 / 1.75 / 1.4 / 0.95 / 0.8

[Plan](../../finished_site/regrade_2026_12_14/roads_stadium_northwestern_0.jpg) · [Approach 1](../../finished_site/regrade_2026_12_14/roads_stadium_northwestern_1.jpg) · [Approach 2](../../finished_site/regrade_2026_12_14/roads_stadium_northwestern_2.jpg) · [Approach 3](../../finished_site/regrade_2026_12_14/roads_stadium_northwestern_3.jpg) · [Approach 4](../../finished_site/regrade_2026_12_14/roads_stadium_northwestern_4.jpg) · [Detail 1](../../finished_site/regrade_2026_12_14/roads_stadium_northwestern_5.jpg) · [Detail 2](../../finished_site/regrade_2026_12_14/roads_stadium_northwestern_6.jpg)

Every sampled point has pavement. The oblique Stadium junction has separate crosswalks and a bike lane, but some turn approaches show abrupt striping ends. The east Ross-Ade embankment intrudes into the road in the full master. This prevents clearance acceptance even though the footprint mask passes.

<a id="roads_parking_service"></a>
### Roads Parking Service · 8.70/10

[Views](../../finished_site/regrade_2026_12_14/roads_parking_service.jpg) · [Saved library](../../modular/site/roads/roads_parking_service.blend) · 1.7 / 2.25 / 1.7 / 1.35 / 0.9 / 0.8

[Plan](../../finished_site/regrade_2026_12_14/roads_parking_service_0.jpg) · [Approach 1](../../finished_site/regrade_2026_12_14/roads_parking_service_1.jpg) · [Approach 2](../../finished_site/regrade_2026_12_14/roads_parking_service_2.jpg) · [Approach 3](../../finished_site/regrade_2026_12_14/roads_parking_service_3.jpg) · [Approach 4](../../finished_site/regrade_2026_12_14/roads_parking_service_4.jpg) · [Detail 1](../../finished_site/regrade_2026_12_14/roads_parking_service_5.jpg) · [Detail 2](../../finished_site/regrade_2026_12_14/roads_parking_service_6.jpg)

Accessible bays have symbols, access stripes and wheel stops. Moved three stop posts and one emergency phone off drives. Aisle coverage is the weakest of the five groups. Four ways have no matching samples. Some curbs end at grass without a return.

<a id="precinct_centennial_walc"></a>
### Precinct Centennial Walc · 9.35/10

[Views](../../finished_site/regrade_2026_12_14/precinct_centennial_walc.jpg) · [Saved library](../../modular/site/precincts/precinct_centennial_walc.blend) · 1.9 / 2.35 / 1.9 / 1.4 / 0.95 / 0.85

Clipped walkway spill at three boundaries. Paving bands and seatwalls meet cleanly. The repetitive tree silhouettes and simplified planting edges remain visible.

<a id="precinct_chauncey_riverfront"></a>
### Precinct Chauncey Riverfront · 8.50/10

[Views](../../finished_site/regrade_2026_12_14/precinct_chauncey_riverfront.jpg) · [Saved library](../../modular/site/precincts/precinct_chauncey_riverfront.blend) · 1.75 / 2.15 / 1.65 / 1.3 / 0.9 / 0.75

The banks and trail respond to slope, but the orthophoto shows far denser woods. A sparse trail edge and simple benches weaken pedestrian views.

<a id="precinct_discovery_park"></a>
### Precinct Discovery Park · 9.20/10

[Views](../../finished_site/regrade_2026_12_14/precinct_discovery_park.jpg) · [Saved library](../../modular/site/precincts/precinct_discovery_park.blend) · 1.9 / 2.3 / 1.85 / 1.4 / 0.95 / 0.8

Planter coping, grasses and seating read well. Wide empty hardscape and repeated bench layouts limit realism.

<a id="precinct_engineering_mall"></a>
### Precinct Engineering Mall · 9.45/10

[Current views](../../finished_site/regrade_2026_12_14/detail_pass/precinct_engineering_mall.jpg) · [Earlier views](../../finished_site/regrade_2026_12_14/precinct_engineering_mall.jpg) · [Saved library](../../modular/site/precincts/precinct_engineering_mall.blend) · 1.95 / 2.4 / 1.85 / 1.45 / 0.95 / 0.85

The spokes now converge on the actual fountain. Brick edging, drains and the lamp ring read clearly. The new plume clears the stone wings. The planted margins remain uniform.

<a id="precinct_memorial_mall_union"></a>
### Precinct Memorial Mall Union · 9.10/10

[Views](../../finished_site/regrade_2026_12_14/precinct_memorial_mall_union.jpg) · [Saved library](../../modular/site/precincts/precinct_memorial_mall_union.blend) · 1.85 / 2.3 / 1.85 / 1.4 / 0.9 / 0.8

The duplicate fountain is gone. The former courtyard leaves a simplified area of lawn. Strong gateway and paving hierarchy, with sparse details in the larger courts.

<a id="precinct_north_athletics"></a>
### Precinct North Athletics · 9.10/10

[Views](../../finished_site/regrade_2026_12_14/precinct_north_athletics.jpg) · [Saved library](../../modular/site/precincts/precinct_north_athletics.blend) · 1.8 / 2.35 / 1.8 / 1.4 / 0.95 / 0.8

Corrected the promenade, cycleway and aggregate edges. Brick courts and limestone beds are clear. The stadium interface remains unresolved.

<a id="precinct_north_central_quads"></a>
### Precinct North Central Quads · 9.25/10

[Views](../../finished_site/regrade_2026_12_14/precinct_north_central_quads.jpg) · [Saved library](../../modular/site/precincts/precinct_north_central_quads.blend) · 1.9 / 2.35 / 1.85 / 1.4 / 0.95 / 0.8

Good path branching and bench shadows. Dense crowns partially conceal the path approaches and the square bed margins look repetitive.

<a id="precinct_slayter_north_res"></a>
### Precinct Slayter North Res · 8.90/10

[Views](../../finished_site/regrade_2026_12_14/precinct_slayter_north_res.jpg) · [Saved library](../../modular/site/precincts/precinct_slayter_north_res.blend) · 1.85 / 2.25 / 1.75 / 1.35 / 0.9 / 0.8

The graded walks, sign plinth and playing fields read clearly. Trees are too regularly spaced and several pads have hard edges into the lawn.

<a id="precinct_south_campus_ag"></a>
### Precinct South Campus Ag · 9.20/10

[Views](../../finished_site/regrade_2026_12_14/precinct_south_campus_ag.jpg) · [Saved library](../../modular/site/precincts/precinct_south_campus_ag.blend) · 1.9 / 2.3 / 1.85 / 1.4 / 0.95 / 0.8

Clipped the walkway margins. Path junctions, acorn lamps and planted beds survive the repair. Some isolated benches sit directly on grass.

<a id="precinct_third_street_promenade"></a>
### Precinct Third Street Promenade · 9.45/10

[Views](../../finished_site/regrade_2026_12_14/precinct_third_street_promenade.jpg) · [Saved library](../../modular/site/precincts/precinct_third_street_promenade.blend) · 1.95 / 2.4 / 1.85 / 1.45 / 0.95 / 0.85

Readable gold lettering, contrasting concrete margins and cycle markings. One bench crowds a grate. Repeated furniture spacing is conspicuous.

<a id="precinct_west_academic_beering"></a>
### Precinct West Academic Beering · 9.30/10

[Current views](../../finished_site/regrade_2026_12_14/detail_pass/precinct_west_academic_beering.jpg) · [Earlier views](../../finished_site/regrade_2026_12_14/precinct_west_academic_beering.jpg) · [Saved library](../../modular/site/precincts/precinct_west_academic_beering.blend) · 1.95 / 2.35 / 1.85 / 1.4 / 0.95 / 0.8

Removed the overlapping generic basin. The relocated Loeb jets occupy the circular court. Some drainage and granite details remain schematic.

<a id="precinct_west_res_corec"></a>
### Precinct West Res Corec · 9.15/10

[Views](../../finished_site/regrade_2026_12_14/precinct_west_res_corec.jpg) · [Saved library](../../modular/site/precincts/precinct_west_res_corec.blend) · 1.9 / 2.3 / 1.8 / 1.4 / 0.95 / 0.8

The path and street interfaces read clearly with stone benches and bicycle markings. Large lawns have limited variation.

<a id="campus_terrain"></a>
### Campus Terrain · 9.25/10

[Views](../../finished_site/regrade_2026_12_14/campus_terrain.jpg) · [Saved library](../../modular/site/terrain/campus_terrain.blend) · 1.9 / 2.35 / 1.8 / 1.4 / 0.95 / 0.85

Four bridge structures span the river. The pedestrian paving, piers and railings read clearly. Distant banks need denser planting and less uniform rock treatment.

<a id="campus_foliage_library"></a>
### Campus Foliage Library · 9.50/10

[Views](../../finished_site/regrade_2026_12_14/campus_foliage_library.jpg) · [Saved library](../../modular/site/libraries/campus_foliage_library.blend)

59 marked groups in the normalized lineup. Species silhouettes and seasonal color remain distinct across levels of detail. Thin canopy edges are coarse at close range.

<a id="campus_materials_library"></a>
### Campus Materials Library · 9.60/10

[Views](../../finished_site/regrade_2026_12_14/campus_materials_library.jpg) · [Saved library](../../modular/site/libraries/campus_materials_library.blend)

Checked packed textures and 33 sphere swatches. Good brick bonding, asphalt grain and metal variation. Color and water transparency still vary with lighting.

<a id="campus_props_library"></a>
### Campus Props Library · 9.60/10

[Views](../../finished_site/regrade_2026_12_14/campus_props_library.jpg) · [Saved library](../../modular/site/libraries/campus_props_library.blend)

23 collection assets including shelter, stop sign, emergency phone and acorn lights. Strong silhouettes and readable signs. Minor hard transitions on smaller fixtures.

<a id="landmarks"></a>
### Legacy fountains and skybridge · 9.15/10

[Current views](../../finished_site/regrade_2026_12_14/detail_pass/landmarks.jpg) · [Earlier views](../../finished_site/regrade_2026_12_14/landmarks.jpg) · [Saved library](../../modular/site/campus_site.blend)

Engineering now has curved limestone wings, recessed joints, relief tiles and a narrow spray instead of the opaque cone. Eight unsupported bench slabs became supported timber seats clear of the radial walks. Loeb has a raised dark drum, converging streams, bollard caps and a wet stone deck. The skybridge now has glazed bays, rails, transoms and kick panels. Spray is static, dedication plates lack text and the bridge bay count is inferred.

<a id="neil"></a>
### Neil Armstrong · 8.95/10

The later [entrance review](../../audit/campus_photo_review/revisions/18/0981b3ac7934/README.md) rotated the complete bench group to face the plaza. The isolated sculpture views and the recorded master bounds predate that change. The casting geometry and artwork grade are unchanged.

[Current views](../../finished_site/regrade_2026_12_14/detail_pass/Neil.jpg) · [Earlier views](../../finished_site/regrade_2026_12_14/Neil.jpg) · [Saved library](../../modular/buildings/neil_armstrong_hall.blend)

The turned head, swept hair, jacket, raised seams, bent knee, worn bronze and layered books now read clearly across the three views. The hands remain more symmetrical than in the photograph. The jaw and brow are angular.

<a id="mary"></a>
### St. Thomas Aquinas · Mary · 8.65/10

[Current views](../../finished_site/regrade_2026_12_14/detail_pass/Mary.jpg) · [Earlier views](../../finished_site/regrade_2026_12_14/Mary.jpg) · [Saved library](../../modular/buildings/st_thomas_aquinas_5535390.blend)

The veil now has a continuous rim, a tiered base meets the niche and a rosary hangs from the joined hands. The sleeves and face remain simplified. The church references do not establish the precise carving, so the drapery and rosary are interpretive.

<a id="ringel"></a>
### Stewart Center · Ringel Gallery · 8.95/10

[Current views](../../finished_site/regrade_2026_12_14/detail_pass/Ringel.jpg) · [Earlier views](../../finished_site/regrade_2026_12_14/Ringel.jpg) · [Saved library](../../modular/buildings/stewart_center.blend)

Slender white plinths match the exhibition photograph more closely. A rearing bronze horse anchors the group. Its stance, mane and base are distinct in close-up. The three companion pieces are original interpretations, and the present exhibition is unconfirmed.

<a id="class"></a>
### Class of 1950 · The Way It Was · 9.05/10

[Current views](../../finished_site/regrade_2026_12_14/detail_pass/Class.jpg) · [Earlier views](../../finished_site/regrade_2026_12_14/Class.jpg) · [Saved library](../../modular/buildings/class_of_1950.blend)

The standing student leans toward the seated one with his foot on the slats. Their hands meet over the bench. Wide trouser cuffs, low shoes, a skirt, necklace, swept hair and a raised chin better match the historic photograph. Sleeve bends and facial expressions remain stylized.

<a id="molecule"></a>
### Wetherill · molecular lights · 9.10/10

[Views](../../finished_site/regrade_2026_12_14/Molecule.jpg) · [Saved library](../../modular/buildings/wetherill_laboratory_of_chemistry.blend)

The suspended framework, colored node lights, multiple bonds and fine suspension cables read from below. The lighting is fairly uniform.

<a id="bailey"></a>
### Bailey Hall · entrance reliefs · 9.45/10

[Current views](../../finished_site/regrade_2026_12_14/detail_pass/Bailey.jpg) · [Earlier views](../../finished_site/regrade_2026_12_14/Bailey.jpg) · [Saved library](../../modular/buildings/massing_ralph_bettye_bailey_hall_406c4db.blend)

Both entrances now have an eighth note cut through two contrasting relief planes. The flag, stem, round head and recessed backing read in profile and in the frontal view. The recess depth and hidden supports are inferred.

<a id="faith"></a>
### Faith West · café lettering · 9.50/10

[Current views](../../finished_site/regrade_2026_12_14/detail_pass/Faith.jpg) · [Earlier views](../../finished_site/regrade_2026_12_14/Faith.jpg) · [Saved library](../../modular/buildings/faith_west_community_center_84aa829.blend)

The orange upper pair rotates the lower red Fe through 180 degrees as in the outdoor seating photograph. Three laminated layers, scooped counters, serifs and a metal foot replace the separated block capitals. Exact paint gloss and layer spacing remain approximate.

The final Blender 5.3.1 reopen resolved all 847 linked libraries and all 18 site modules. Blender verified the 90 saved placements, collection counts and library hashes with the detail pass loaded. The master file itself is unchanged. The placement snapshot retains its original hashes. Only Class of 1950 and Faith West have updated artwork hashes among those 90 placements.

## Repeat the checks

With LFS files hydrated, run `python3 audit/site_review_2026_12_14/verify.py` from the repository root to compare the 29 hashes, checks, sample totals and averages. This verifies recorded evidence. To test the linked master and the 90 earlier placements with the two updated artwork hashes, run the following command with Blender 5.3.

```sh
blender --background --factory-startup --disable-autoexec purdue_campus_master.blend --python-exit-code 1 --python audit/master_above_9/check.py -- --site-review-2026-12-14
```

To reproduce the road CSV from the saved meshes and repository OpenStreetMap extracts, install NumPy and Shapely 2 and run `python3 audit/site_review_2026_12_14/coverage.py` with Blender on PATH or pass its executable path as the first argument. The script exports pavement faces into a temporary directory, recomputes all sample distances and compares all six CSV columns. The archived run matched all 1,506 records.

The Stewart Center revision added inspect IDs to the four Ringel sculptures and changed Loeb seating and west door trim. The sculptures retain their geometry and score. The reviewed host digest is retained in `artwork_review_sha256`.
