# Transportation Service Wash Facility

**Exterior incomplete · Interior incomplete** · Solo review by Codex · 14 December 2026 · GIS 810 · Kyle’s standalone library

The roof view and aerial agree on the narrow brown span, longitudinal ridge and two roof features. The revision adds a west paved strip, threshold aprons, interior wall panels and light supports. Forward and reverse views show an uninterrupted wash lane with a central grate.

The campus map identifies TSWF but provides no elevations. Ground-level opening dimensions, cladding, wash equipment and internal arrangement remain inferred. Obtain matched photography of the ends, side elevations and wash lane before scoring.

[Saved library](../../modular/buildings/purdue_transportation_service_wash.blend) · [Review and photo URLs](review.json) · [Reopen checks](check.json) · [Camera poses and lighting](cameras.json) · [Earlier review and renders](https://github.com/TobinPalmer/PurdueBlender/tree/4de56ff7/audit/purdue_transportation_service_wash)

Blender 5.3.1 reopened `5bc3d94867d0dcffd71c59bcb4cef5203ff6099380e9b8c5df4b4787fccc6711` with scripts disabled. The main floor slab vertices match the previous library exactly. The placement remains separate from the campus master.

## Current views

The contact sheets follow camera order from left to right, then top to bottom.

[front, back, approach, reverse](current/views_1.jpg)

[west, east, roof, entry](current/views_2.jpg)

[lane, return, frame, grate](current/views_3.jpg)

[north](current/north.jpg) · [south](current/south.jpg) · [east](current/east.jpg) · [west](current/west.jpg) · [section](current/section.jpg) · [Section settings](current/sections.json)

## Reference images and video

[Esri aerial](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-9675334.091632763,4926164.795151575,-9675244.091632763,4926254.795151575&bboxSR=3857&imageSR=3857&size=500,500&format=jpg&f=image)

## Other sources

[Esri World Imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-9675334.091632763,4926164.795151575,-9675244.091632763,4926254.795151575&bboxSR=3857&imageSR=3857&size=500,500&format=jpg&f=image) supports the overhead comparison. [Purdue GIS](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=FID%3D810&outFields=*&outSR=4326&f=json) supplies the [WGS84 feature](feature.json). The aerial is not a ground-level view. Sources consulted 14 December 2026. Capture dates and survey dates are unknown.

[Purdue campus map](https://www.purdue.edu/campus-map/graphics/campusmap.pdf) identifies TSWF.

## Evidence follow-up · 15 December 2026

The [Purdue building list](https://www.purdue.edu/treasurer/finance/wp-content/uploads/2023/03/Space-Report_1.13.1HE_Buiding_List_Oct2021.pdf#page=11) identifies TSWF at 308 S Russell Street. Searches by name, abbreviation and address found no matched street-level or indoor photograph. The [elevations](current/views_1.jpg), [roof and approach](current/views_2.jpg) and [interior views](current/views_3.jpg) are renders. Direct comparison is still needed for the glazed door panels, bay walls and overhead fixtures.

A fresh Blender 5.3.1 factory session with automatic scripts disabled reopened the unchanged library. Its SHA-256 before and after inspection matched the Git LFS pointer, camera record, section metadata and review above. Mesh validation on copies found no errors or linked libraries. The existing views therefore cover this exact file. Both grades remain incomplete.
