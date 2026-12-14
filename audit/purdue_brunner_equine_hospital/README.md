# David and Bonnie Brunner Equine Hospital

Kyle · BREQ · Purdue GIS 689 · 14 December 2026

**Exterior 8.7/10 · Interior 8.3/10** · Provisional · Below target

Codex compared the tenth saved revision with the available photos. Unseen sides and rooms were skipped. The estimates below apply to this standalone draft. It has no assigned master rank, independent approval or official campus score.

[Library](../../modular/buildings/purdue_brunner_equine_hospital.blend) · [Builder](../../modular/buildings/build_purdue_brunner_equine_hospital.py) · [Review data and ten hashes](review.json) · [Reopen checks](check.json) · [Camera settings](cameras.json)

[Previous review](https://github.com/TobinPalmer/PurdueBlender/tree/ea3a61c/audit/purdue_brunner_equine_hospital) · Exterior 7.7 → 8.7 · Interior 7.7 → 8.3

![Approach](approach.jpg)

[Overall](exterior.jpg) · [Reverse](reverse.jpg) · [Front](front.jpg) · [Back](back.jpg) · [Left](left.jpg) · [Right](right.jpg) · [Roof](roof.jpg) · [Entry](entry.jpg) · [Detail](detail.jpg)

## Comparison with the tour

Compare [Purdue reception photos 1–3](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=28) with the corner and lobby. [Medicine ward](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=30), [breezeway](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=29) and [outpatient room](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=27) show the differences between the service corridors and treatment spaces.

Entrance E now wraps the corner with mullioned glazing, individual signs, a bench and bollards under a louvered ridge. The ward has silver mesh fronts and high windows opposite, while the breezeway has teal doors and overhead rails. The treatment frames, scanner, mobile furniture, ceiling panels and waiting area were reworked.

Service-side opening positions and the arrangement of treatment areas remain inferred. The exterior pens, roof equipment and room-specific hardware still differ from the photographs.

| Side | Criterion | Points | Evidence and deduction |
| --- | --- | ---: | --- |
| Exterior | Openings | 2.6/3 | The corner frame turns continuously from the lobby door to the side. The service windows remain too uniform. |
| Exterior | Entrances | 2.2/2.5 | Entrance E, bench, bollards and roof monitor align with the reception image. The loading and pen frontage lacks equivalent detail. |
| Exterior | Proportions and roof | 1.8/2 | The three projecting wings follow GIS and the aerial. The east roof profile and plant layout remain schematic. |
| Exterior | Materials | 1.3/1.5 | Louver blades, downpipes, masonry joints and window sills improve depth. Panel colors and reflections are approximate. |
| Exterior | Elevation consistency | 0.8/1 | The front and corner agree in both views. Rear and shared faces have less photographic support. |
| Interior | Layout | 2.4/3 | Service aisles, stalls and breezeway have separate routes. Their widths and positions remain inferred. |
| Interior | Distinctive rooms | 2.1/2.5 | Ward fronts, treatment rails, imaging and reception are distinct. The larger operating and induction spaces are simplified. |
| Interior | Furniture | 1.7/2 | Mobile carts, steel fittings, grilles and gantry are recognizable. Some stock fittings and fixtures still repeat. |
| Interior | Finishes and lighting | 1.3/1.5 | White panels, gridded ceilings, pendant shades and timber backing follow the tour. The floor finish lacks texture. |
| Interior | Walkthrough | 0.8/1 | The different ward and breezeway views now read as separate spaces. Transitions to specialist rooms lack continuous coverage. |

![Reception](reception.jpg)

![Waiting area](waiting.jpg)

![Ward](ward.jpg)

[Room](room.jpg) · [Equipment](equipment.jpg) · [Circulation](circulation.jpg) · [Treatment](treatment.jpg) · [Specialty](specialty.jpg) · [Fixtures](fixtures.jpg) · [Support](support.jpg) · [Service](service.jpg) · [Cutaway](cutaway.jpg) · [Ground floor](lower.jpg)

## Evidence

[Purdue Veterinary Medicine tour](https://vet.purdue.edu/hospital/virtual-tour/hospital.php?id=2) · [Pepper Construction project record](https://www.pepperconstruction.com/annualreview22/purdue-university-veterinary-hospital) · [Esri aerial](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-9675201.009035433,4926893.706820749,-9675007.009035433,4927087.706820749&bboxSR=3857&imageSR=3857&size=500,500&format=jpg&f=image) · [Purdue GIS](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=FID%3D689&outFields=*&outSR=4326&f=json)

Purdue tour photographs reviewed on 14 December 2026, with capture dates unknown. Room photos establish visible fittings and finishes. The aerial establishes roof form. The GIS polygon supplies the slab outline. Room placements, exact heights and opening schedules remain estimates.

[equine reception area](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=28) · [anesthesia induction](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=33) · [breezeway](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=29) · [equine corral](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=42) · [diagnostic imaging](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=31) · [outdoor horse pens and equine emergency](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=43) · [gait analysis](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=44) · [intensive care unit icu](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=32) · [medicine ward](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=30) · [outpatient unit](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=27) · [surgery complex](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=34) · [theriogenology barn](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=35)

## Technical checks

The [WGS84 source](feature.json) was projected around 40.4274, −86.9137 at 84,810.6041654 and 111,040 metres per degree of longitude and latitude. [Placement](placement.json) records the proposed midpoint and rotation baked into the mesh. The largest local slab vertex deviation from the projected outline was 0.067 mm. The slab is generated from that same outline, so the match measures construction precision only.

Blender 5.3.1 reopened the saved file with automatic scripts disabled. The collection contained 21 meshes and no linked libraries. The SHA-256 stayed unchanged through rendering. A pairwise triangle check at the two proposed translations found only shared slab-edge contact. The campus master was untouched.

The dedicated builder resets the scene and overwrites this library. Run it in a fresh Blender background process with both JSON inputs available.
