# David and Bonnie Brunner Equine Hospital

Kyle · BREQ · Purdue GIS 689 · 14 December 2026

**Exterior 7.7/10 · Interior 7.7/10** · Provisional · Below target

Codex compared the sixth saved revision with the available photos. Unseen sides and rooms were skipped. The estimates below apply to this standalone draft. It has no assigned master rank, independent approval or official campus score.

[Library](../../modular/buildings/purdue_brunner_equine_hospital.blend) · [Builder](../../modular/buildings/build_purdue_brunner_equine_hospital.py) · [Review data and six hashes](review.json) · [Reopen checks](check.json) · [Camera settings](cameras.json)

![Exterior](exterior.jpg)

[Reverse](reverse.jpg) · [Front](front.jpg) · [Back](back.jpg) · [Left](left.jpg) · [Right](right.jpg) · [Roof](roof.jpg) · [Entry](entry.jpg)

## Comparison with the tour

Before the last two passes, the provisional exterior and interior scores were 7.3 and 7.3. This report uses the [project criteria](../../METHODOLOGY.md). The limited photographs do not support official acceptance.

The first pass had a blocked treatment camera. The second pass corrected the camera and added exposed trusses, lights and service details. The third removed the duplicate shared facade. The fourth trimmed the two end returns and added door bars and a reception surround. The fifth pass added the corral glazing, imaging gantry, stall placards and masonry bands. The sixth enclosed the imaging bay.

| Side | Criterion | Points | Evidence and deduction |
| --- | --- | ---: | --- |
| Exterior | Openings | 2.4/3 | The corral and gait photos show a large glazed opening mixed with small windows. The revised opening restores that contrast. The remaining bays have an overly regular pitch. |
| Exterior | Entrances | 1.7/2.5 | The arrival canopy and raised roof monitors are legible. The emergency pen gates and loading frontage are simplified. |
| Exterior | Proportions and roof | 1.8/2 | Three projecting wings and the low central roof follow the aerial. The east roof has a simplified profile. |
| Exterior | Materials | 1.1/1.5 | Red metal seams, brick tones and overhangs read clearly. Brick detail and wall joints remain sparse. |
| Exterior | Elevation consistency | 0.7/1 | The opposing views retain the U-shaped courts. The shared interior face is visible in the standalone reverse view. |
| Interior | Layout | 2.2/3 | The open breezeway and service aisle separate the ward rows. Their exact widths and reception route are inferred. |
| Interior | Distinctive rooms | 2.0/2.5 | There are 17 stall bays in three sizes and treatment frames. The imaging gantry is present, but its enclosure and the induction area remain schematic. |
| Interior | Furniture | 1.6/2 | The rail, high teal doors, chair groups and stall grilles match the types shown. Hardware and treatment furniture repeat. |
| Interior | Finishes and lighting | 1.1/1.5 | Pale walls, timber backing and exposed fixtures reproduce the main color groups. Floor and ceiling textures are flat. |
| Interior | Walkthrough | 0.7/1 | Stall rows and central circulation are legible. The tour does not establish every connection between the wings. |

![Reception](reception.jpg)

![Ward](ward.jpg)

[Room](room.jpg) · [Equipment](equipment.jpg) · [Circulation](circulation.jpg) · [Treatment](treatment.jpg) · [Specialty space](specialty.jpg) · [Cutaway](cutaway.jpg) · [Ground floor](lower.jpg)

## Evidence

[Purdue Veterinary Medicine tour](https://vet.purdue.edu/hospital/virtual-tour/hospital.php?id=2) · [Pepper Construction project record](https://www.pepperconstruction.com/annualreview22/purdue-university-veterinary-hospital) · [Esri aerial](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-9675201.009035433,4926893.706820749,-9675007.009035433,4927087.706820749&bboxSR=3857&imageSR=3857&size=500,500&format=jpg&f=image) · [Purdue GIS](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=FID%3D689&outFields=*&outSR=4326&f=json)

Purdue tour photographs reviewed on 14 December 2026, with capture dates unknown. Room photos establish visible fittings and finishes. The aerial establishes roof form. The GIS polygon supplies the slab outline. Room placements, exact heights and opening schedules remain estimates.

[equine reception area](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=28) · [anesthesia induction](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=33) · [breezeway](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=29) · [equine corral](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=42) · [diagnostic imaging](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=31) · [outdoor horse pens and equine emergency](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=43) · [gait analysis](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=44) · [intensive care unit icu](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=32) · [medicine ward](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=30) · [outpatient unit](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=27) · [surgery complex](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=34) · [theriogenology barn](https://vet.purdue.edu/hospital/virtual-tour/tour-stop.php?id=35)

## Technical checks

The [WGS84 source](feature.json) was projected around 40.4274, −86.9137 at 84,810.6041654 and 111,040 metres per degree of longitude and latitude. [Placement](placement.json) records the proposed midpoint and rotation baked into the mesh. The largest local slab vertex deviation from the projected outline was 0.067 mm. The slab is generated from that same outline, so the match measures construction precision only.

Blender 5.3.1 reopened the saved file with automatic scripts disabled. The collection contained 11 meshes and no linked libraries. The SHA-256 stayed unchanged through rendering. A pairwise triangle check at the two proposed translations found only shared slab-edge contact. The campus master was untouched.

The dedicated builder resets the scene and overwrites this library. Run it in a fresh Blender background process with both JSON inputs available.
