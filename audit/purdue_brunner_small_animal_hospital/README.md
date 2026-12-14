# David and Bonnie Brunner Small Animal Hospital

Kyle · BRUN · Purdue GIS 691 · 14 December 2026

**Exterior 7.7/10 · Interior 7.6/10** · Provisional · Below target

Codex compared the sixth saved revision with the available photos. Unseen sides and rooms were skipped. The estimates below apply to this standalone draft. It has no assigned master rank, independent approval or official campus score.

[Library](../../modular/buildings/purdue_brunner_small_animal_hospital.blend) · [Builder](../../modular/buildings/build_purdue_brunner_small_animal_hospital.py) · [Review data and six hashes](review.json) · [Reopen checks](check.json) · [Camera settings](cameras.json)

![Exterior](exterior.jpg)

[Reverse](reverse.jpg) · [Front](front.jpg) · [Back](back.jpg) · [Left](left.jpg) · [Right](right.jpg) · [Roof](roof.jpg) · [Entry](entry.jpg)

## Comparison with the tour

Before the last two passes, the provisional exterior and interior scores were 7.3 and 7.2. This report uses the [project criteria](../../METHODOLOGY.md). The limited photographs do not support official acceptance.

The first pass blocked several links with exterior panels. The second pass opened passages, added stairs and lined the rooms. The third moved the emergency canopy off the common wall. The fourth added corridor trim, reception framing and lettering. The fifth pass varied the window groups, added a rehabilitation pool and storage, and revised reception and corridor finishes. The sixth pass separated imaging and rehabilitation spaces. The stair and west entrance still need measured plans.

| Side | Criterion | Points | Evidence and deduction |
| --- | --- | ---: | --- |
| Exterior | Openings | 2.4/3 | The dog run photo shows tall paired lights and distinct window groups. The model repeats a single module too often. |
| Exterior | Entrances | 1.7/2.5 | The garden link is glazed and there are two entries. The canopy shape and west emergency entrance are inferred. |
| Exterior | Proportions and roof | 1.8/2 | Four red roof sections and low links follow the aerial. Eaves and plant screens have approximate heights. |
| Exterior | Materials | 1.1/1.5 | Brick color and sill depth are present. Masonry bonds and alternating trim are missing. |
| Exterior | Elevation consistency | 0.7/1 | The wing sequence reads across opposing views. The service elevations lack distinctive details. |
| Interior | Layout | 2.1/3 | Two floors and a return stair connect exam and upper areas. The position of the stair and room sequence are estimated. |
| Interior | Distinctive rooms | 2.0/2.5 | The 16 exam rooms and 11 upper suites follow published counts. The pool is visible, but the treadmill and full feline waiting suite are missing. |
| Interior | Furniture | 1.6/2 | Exam tables, monitors, purple seating and kennels correspond to the tour. Casework and mobile equipment are simplified. |
| Interior | Finishes and lighting | 1.1/1.5 | Pendant lighting and the pale reception surround are present. Ceiling tone and flooring differ from the tour. |
| Interior | Walkthrough | 0.7/1 | The two exam rows and upstairs passage are continuous. Some specialist rooms lack transition areas. |

![Reception](reception.jpg)

![Ward](ward.jpg)

[Room](room.jpg) · [Equipment](equipment.jpg) · [Circulation](circulation.jpg) · [Treatment](treatment.jpg) · [Specialty space](specialty.jpg) · [Cutaway](cutaway.jpg) · [Ground floor](lower.jpg)

## Evidence

[Purdue Veterinary Medicine tour](https://vet.purdue.edu/hospital/virtual-tour/hospital.php?id=1) · [Pepper Construction project record](https://www.pepperconstruction.com/annualreview22/purdue-university-veterinary-hospital) · [Esri aerial](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-9675257.727003954,4927000.894291388,-9675063.727003954,4927194.894291388&bboxSR=3857&imageSR=3857&size=500,500&format=jpg&f=image) · [Purdue GIS](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=FID%3D691&outFields=*&outSR=4326&f=json)

Purdue tour photographs reviewed on 14 December 2026, with capture dates unknown. Room photos establish visible fittings and finishes. The aerial establishes roof form. The GIS polygon supplies the slab outline. Room placements, exact heights and opening schedules remain estimates.

[reception area](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=1) · [anesthesia induction](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=15) · [canine and feline wards](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=11) · [diagnostic imaging](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=13) · [dog run](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=41) · [24 hour emergency care](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=4) · [exam rooms](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=3) · [feline area](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=16) · [intensive care unit icu](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=6) · [intermediate care](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=8) · [internal medicine](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=12) · [dialysis](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=40) · [isolation](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=5) · [multi purpose room](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=17) · [nutrition kitchen](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=7) · [physical rehabilitation and neurology](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=9) · [sterile processing](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=14) · [surgery suites](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=10) · [the dolores mccall pet tribute garden](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=18)

## Technical checks

The [WGS84 source](feature.json) was projected around 40.4274, −86.9137 at 84,810.6041654 and 111,040 metres per degree of longitude and latitude. [Placement](placement.json) records the proposed midpoint and rotation baked into the mesh. The largest local slab vertex deviation from the projected outline was 0.071 mm. The slab is generated from that same outline, so the match measures construction precision only.

Blender 5.3.1 reopened the saved file with automatic scripts disabled. The collection contained 14 meshes and no linked libraries. The SHA-256 stayed unchanged through rendering. A pairwise triangle check at the two proposed translations found only shared slab-edge contact. The campus master was untouched.

The dedicated builder resets the scene and overwrites this library. Run it in a fresh Blender background process with both JSON inputs available.
