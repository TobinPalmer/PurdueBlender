# Transportation Service Wash Facility

Kyle · TSWF · GIS 810 · 14 December 2026

[Library](../../modular/buildings/purdue_transportation_service_wash.blend) · [Builder](../../modular/buildings/build_purdue_transportation_service_wash.py) · [Technical results](check.json) · [Cameras and lighting](cameras.json)

## Photographic review

**Exterior incomplete · Interior incomplete**. Codex reviewed the saved library using [photo-v1](../../METHODOLOGY.md). No independent review or master integration has occurred.

The 7.49 × 19.08 m plan follows the GIS rectangle. A narrow brown roof and two small roof features correspond to the aerial. The interior illustrates an open vehicle lane with drain grating and overhead fixtures.

Ground-level photos could not establish door dimensions, cladding or side elevations. The equipment, lane and circulation are illustrative. No matching room photographs were located.

![Exterior](exterior.png)

[Reverse](reverse.png) · [Front](front.png) · [Back](back.png) · [Left](left.png) · [Right](right.png) · [Roof](roof.png) · [Entrance](entry.png)

![Cutaway](cutaway.png)

![Interior view](interior.png)

![Second interior view](interior2.png)

## Evidence and limitations

[Esri World Imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-9675334.091632763,4926164.795151575,-9675244.091632763,4926254.795151575&bboxSR=3857&imageSR=3857&size=500,500&format=jpg&f=image) supports the overhead comparison. [Purdue GIS](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=FID%3D810&outFields=*&outSR=4326&f=json) supplies the [WGS84 feature](feature.json). The aerial is not a ground-level view. Sources consulted 14 December 2026. Capture dates and survey dates are unknown.

[Purdue campus map](https://www.purdue.edu/campus-map/graphics/campusmap.pdf) identifies TSWF.

## Geometry checks

The [local outline](placement.json) uses the manifest origin at 40.4274, −86.9137 with 84,810.6041654 m per degree of longitude and 111,040 m per degree of latitude. The bounding-box midpoint is the proposed translation. The mesh includes the rotation. No master placement or overlap check was performed.

Slab overlap was **99.87%**. Rasterize the downward ground faces larger than 8 m² in cameras.json and the GIS polygon at 50 pixels per metre, rounding each vertex to the nearest pixel. Divide intersection area by union area. Both use the same GIS reference, so this tests model construction only. Heights and finishes are estimates.

Blender 5.3.1 reopened the file with factory settings and automatic scripts disabled. The collection `Asset_purdue_transportation_service_wash` contained 5 meshes, no linked libraries and a vertical range of 0–5.28 m. The file hash stayed unchanged through inspection.

Build only in a fresh background session. The builder resets the scene and overwrites its own standalone library. Keep feature.json and placement.json alongside this report.
