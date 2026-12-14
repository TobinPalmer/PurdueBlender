# Purdue Baseball Clubhouse

Kyle · BBCH · GIS 814 · 14 December 2026

[Library](../../modular/buildings/purdue_baseball_clubhouse.blend) · [Builder](../../modular/buildings/build_purdue_baseball_clubhouse.py) · [Technical results](check.json) · [Cameras and lighting](cameras.json)

## Photographic review

**Exterior incomplete · Interior incomplete**. Codex reviewed the saved library using [photo-v1](../../METHODOLOGY.md). No independent review or master integration has occurred.

Light hipped roofs now follow both wings in the aerial. Compared with the earlier empty lockers and light floor, the revised suite has numbered wood compartments, gear, a dark floor inset and baseball lettering.

The floor emblem is simplified. The side doors, meeting and treatment rooms, finishes and the route from the dugout need photographic confirmation.

![Exterior](exterior.png)

[Reverse](reverse.png) · [Front](front.png) · [Back](back.png) · [Left](left.png) · [Right](right.png) · [Roof](roof.png) · [Entrance](entry.png)

![Cutaway](cutaway.png)

![Interior view](interior.png)

![Second interior view](interior2.png)

## Evidence and limitations

[Esri World Imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-9678395.760272706,4929752.09103125,-9678283.760272706,4929864.09103125&bboxSR=3857&imageSR=3857&size=500,500&format=jpg&f=image) supports the overhead comparison. [Purdue GIS](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=FID%3D814&outFields=*&outSR=4326&f=json) supplies the [WGS84 feature](feature.json). The aerial is not a ground-level view. Sources consulted 14 December 2026. Capture dates and survey dates are unknown.

[Purdue’s baseball guide, page 9](https://s3.us-east-2.amazonaws.com/sidearm.nextgen.sites/purduesports.com/documents/2018/5/22/2017BSBGuide.pdf?timestamp=20180522082415#page=9) shows individual lockers and indoor practice areas.

The Alexander Field clubhouse follows the tilted long axis of the GIS polygon. A 36.07 × 12.90 m team block connects to a 28.15 × 16.35 m training hall. The model simplifies two 1.83 m recesses. Lockers, meeting seating, treatment tables and three netted hitting lanes illustrate the room program.

[CDFL](https://cdfl.com/purdue-university-alexander-field) identifies the clubhouse functions. [Purdue baseball notes, page 13](https://s3.us-east-2.amazonaws.com/sidearm.nextgen.sites/purduesports.com/documents/2018/5/23/PSUnotes.pdf#page=13) provide context for the wood lockers and divided practice lanes. Sources consulted 14 December 2026. Photo capture dates are unconfirmed. Reference links and published descriptions support a draft only.

[Previous assessment and views](https://github.com/TobinPalmer/PurdueBlender/tree/d1c19cd/audit/purdue_baseball_clubhouse)

## Geometry checks

The [local outline](placement.json) uses the manifest origin at 40.4274, −86.9137 with 84,810.6041654 m per degree of longitude and 111,040 m per degree of latitude. The bounding-box midpoint is the proposed translation. The mesh includes the rotation. No master placement or overlap check was performed.

Slab overlap was **99.25%**. Rasterize the downward ground faces larger than 8 m² in cameras.json and the GIS polygon at 50 pixels per metre, rounding each vertex to the nearest pixel. Divide intersection area by union area. Both use the same GIS reference, so this tests model construction only. Heights and finishes are estimates.

Blender 5.3.1 reopened the file with factory settings and automatic scripts disabled. The collection `Asset_purdue_baseball_clubhouse` contained 45 meshes, no linked libraries and a vertical range of 0–8.715 m. The file hash stayed unchanged through inspection. First inspection SHA-256 was `1f96beb1db0b21e87e17771ca19024248144206fe56196880a6b3f294494400c`.

Build only in a fresh background session. The builder resets the scene and overwrites its own standalone library. Keep feature.json and placement.json alongside this report.
