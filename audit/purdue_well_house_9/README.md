# Well House No. 9

**Exterior incomplete · Interior incomplete** · Solo review by Codex · 14 December 2026 · GIS 807 · Kyle’s standalone library

The aerial and roof view agree on a compact gray rectangle with an offset raised panel. The revised approach shows the west apron and a short section of the south walk. The work-area and return views now show a lined service room with supported light fixtures and the existing illustrative equipment.

Purdue’s inventory identifies WH-9 but does not show its walls or rooms. No matched ground-level or interior image was found. The wall finish, door, vents, equipment and room arrangement remain unverified. Obtain dated elevation and room imagery before scoring.

[Saved library](../../modular/buildings/purdue_well_house_9.blend) · [Review and photo URLs](review.json) · [Reopen checks](check.json) · [Camera poses and lighting](cameras.json) · [Earlier review and renders](https://github.com/TobinPalmer/PurdueBlender/tree/4de56ff7/audit/purdue_well_house_9)

Blender 5.3.1 reopened `340e394bd509f206939529940a87efc0b5e80ff2ebf0332207f70968cd7438b0` with scripts disabled. The main floor slab vertices match the previous library exactly. The placement remains separate from the campus master.

## Current views

The contact sheets follow camera order from left to right, then top to bottom.

[front, back, approach, reverse](current/views_1.jpg)

[west, east, roof, entry](current/views_2.jpg)

[work area, return, bench, room](current/views_3.jpg)

[north](current/north.jpg) · [south](current/south.jpg) · [east](current/east.jpg) · [west](current/west.jpg) · [section](current/section.jpg) · [Section settings](current/sections.json)

## Reference images and video

[Esri aerial](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-9676531.606628217,4928579.3566784635,-9676441.606628217,4928669.3566784635&bboxSR=3857&imageSR=3857&size=500,500&format=jpg&f=image)

## Other sources

[Esri World Imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-9676531.606628217,4928579.3566784635,-9676441.606628217,4928669.3566784635&bboxSR=3857&imageSR=3857&size=500,500&format=jpg&f=image) supports the overhead comparison. [Purdue GIS](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=FID%3D807&outFields=*&outSR=4326&f=json) supplies the [WGS84 feature](feature.json). The aerial is not a ground-level view. Sources consulted 14 December 2026. Capture dates and survey dates are unknown.

[Purdue building inventory](https://www.purdue.edu/treasurer/finance/wp-content/uploads/2023/03/Space-Report_1.13.1HE_Buiding_List_Oct2021.pdf#page=11) lists WH-9.

## Evidence follow-up · 15 December 2026

The [Purdue building list](https://www.purdue.edu/treasurer/finance/wp-content/uploads/2023/03/Space-Report_1.13.1HE_Buiding_List_Oct2021.pdf#page=11) identifies WH-9, building 1659, at 550 Service Drive. Searches by name, abbreviation and address found no matched street-level or indoor photograph. The [elevations](current/views_1.jpg), [roof and approach](current/views_2.jpg) and [interior views](current/views_3.jpg) are renders. Direct comparison is still needed for the service entrance, the two side openings and the room finishes.

A fresh Blender 5.3.1 factory session with automatic scripts disabled reopened the unchanged library. Its SHA-256 before and after inspection matched the Git LFS pointer, camera record, section metadata and review above. Mesh validation on copies found no errors or linked libraries. The existing views therefore cover this exact file. Both grades remain incomplete.
