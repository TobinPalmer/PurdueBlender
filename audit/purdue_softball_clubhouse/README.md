# Purdue Softball Clubhouse

Kyle · SBCH · GIS 863 · 14 December 2026

[Library](../../modular/buildings/purdue_softball_clubhouse.blend) · [Builder](../../modular/buildings/build_purdue_softball_clubhouse.py) · [Technical results](check.json) · [Cameras and lighting](cameras.json)

## Photographic review

**Exterior incomplete · Interior incomplete**. Codex reviewed the saved library using [photo-v1](../../METHODOLOGY.md). No independent review or master integration has occurred.

The earlier dark gables were inconsistent with the two pale hipped roofs in the aerial. The revision uses hipped end planes and a pitched connector. The model now has individually numbered locker bays, benches and netted training lanes.

The exact locker arrangement, team rooms, facade openings, dugout connection and service entrance lack matching photographs. The locker design is inferred independently of the baseball review.

![Exterior](exterior.png)

[Reverse](reverse.png) · [Front](front.png) · [Back](back.png) · [Left](left.png) · [Right](right.png) · [Roof](roof.png) · [Entrance](entry.png)

![Cutaway](cutaway.png)

![Interior view](interior.png)

![Second interior view](interior2.png)

## Evidence and limitations

[Esri World Imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-9678163.065498404,4929534.893206347,-9678051.065498404,4929646.893206347&bboxSR=3857&imageSR=3857&size=500,500&format=jpg&f=image) supports the overhead comparison. [Purdue GIS](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=FID%3D863&outFields=*&outSR=4326&f=json) supplies the [WGS84 feature](feature.json). The aerial is not a ground-level view. Sources consulted 14 December 2026. Capture dates and survey dates are unknown.

[Purdue Athletics recruiting overview](https://purduesports.com/softball-recruiting-headquarters) identifies the training and team spaces.

The Bittinger Stadium team suite and enclosed practice hall connect through a glazed passage. GIS gives a 35.95 × 12.80 m west block and a 24.37 × 16.26 m east block. The model simplifies one 1.83 m recess. Training lanes, lounge, locker bays, meeting seating and treatment tables represent the published program.

[Purdue Athletics](https://purduesports.com/facilities/bittinger-stadium) documents the connected practice hall and team spaces. [Trevor Mahlmann’s aerial gallery](https://photos.tmahlmann.com/Places/Purdue/Bittinger-Stadium) provides stadium context, without surveyed elevations. Sources consulted 14 December 2026. Photo capture dates are unconfirmed. Reference links and published descriptions support a draft only.

[Previous assessment and views](https://github.com/TobinPalmer/PurdueBlender/tree/d1c19cd/audit/purdue_softball_clubhouse)

## Geometry checks

The [local outline](placement.json) uses the manifest origin at 40.4274, −86.9137 with 84,810.6041654 m per degree of longitude and 111,040 m per degree of latitude. The bounding-box midpoint is the proposed translation. The mesh includes the rotation. No master placement or overlap check was performed.

Slab overlap was **99.54%**. Rasterize the downward ground faces larger than 8 m² in cameras.json and the GIS polygon at 50 pixels per metre, rounding each vertex to the nearest pixel. Divide intersection area by union area. Both use the same GIS reference, so this tests model construction only. Heights and finishes are estimates.

Blender 5.3.1 reopened the file with factory settings and automatic scripts disabled. The collection `Asset_purdue_softball_clubhouse` contained 40 meshes, no linked libraries and a vertical range of 0–8.715 m. The file hash stayed unchanged through inspection. First inspection SHA-256 was `a1733b390e00739d6ee64ed6d26d1f3230cf7c0ba660fd19a621998f9a3a795f`.

Build only in a fresh background session. The builder resets the scene and overwrites its own standalone library. Keep feature.json and placement.json alongside this report.
