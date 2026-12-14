# ADM Agricultural Innovation Center

Kyle · ADM · GIS 808 · 14 December 2026

[Library](../../modular/buildings/purdue_adm_agricultural_innovation_center.blend) · [Builder](../../modular/buildings/build_purdue_adm_agricultural_innovation_center.py) · [Technical results](check.json) · [Cameras and lighting](cameras.json)

## Photographic review

**Exterior incomplete · Interior incomplete**. Codex reviewed the saved library using [photo-v1](../../METHODOLOGY.md). No independent review or master integration has occurred.

The 91.44 m span, recessed entrance and 7.31 m front projection follow GIS. The red gable, rows of light strips, roof vents and lower front roof follow the aerial. A second pass closed the triangular gaps at the front wing ends. Teaching desks, meeting space and workshop benches illustrate published uses.

The exact bay openings, classroom partitions, workstations, interior circulation and conference room finishes need matched views. Equipment modules are placeholders.

![Exterior](exterior.png)

[Reverse](reverse.png) · [Front](front.png) · [Back](back.png) · [Left](left.png) · [Right](right.png) · [Roof](roof.png) · [Entrance](entry.png)

![Cutaway](cutaway.png)

![Interior view](interior.png)

![Second interior view](interior2.png)

## Evidence and limitations

[Esri World Imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-9675935.004153356,4926549.811670238,-9675783.004153356,4926701.811670238&bboxSR=3857&imageSR=3857&size=500,500&format=jpg&f=image) supports the overhead comparison. [Purdue GIS](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=FID%3D808&outFields=*&outSR=4326&f=json) supplies the [WGS84 feature](feature.json). The aerial is not a ground-level view. Sources consulted 14 December 2026. Capture dates and survey dates are unknown.

[Purdue ABE](https://engineering.purdue.edu/ABE/research/facilities) describes teaching, labs and machining. [WBAA](https://www.wbaa.org/education/2012-01-18/purdue-dedicates-new-adm-agricultural-innovation-center) identifies the Reynolds Conference Room.

## Geometry checks

The [local outline](placement.json) uses the manifest origin at 40.4274, −86.9137 with 84,810.6041654 m per degree of longitude and 111,040 m per degree of latitude. The bounding-box midpoint is the proposed translation. The mesh includes the rotation. No master placement or overlap check was performed.

Slab overlap was **99.97%**. Rasterize the downward ground faces larger than 8 m² in cameras.json and the GIS polygon at 50 pixels per metre, rounding each vertex to the nearest pixel. Divide intersection area by union area. Both use the same GIS reference, so this tests model construction only. Heights and finishes are estimates.

Blender 5.3.1 reopened the file with factory settings and automatic scripts disabled. The collection `Asset_purdue_adm_agricultural_innovation_center` contained 7 meshes, no linked libraries and a vertical range of 0–8.57 m. The file hash stayed unchanged through inspection. First inspection SHA-256 was `5b030d073ce48ca73e8c4c21f62cf8df15370c23c2ddaf4df857537a69b379fb`.

Build only in a fresh background session. The builder resets the scene and overwrites its own standalone library. Keep feature.json and placement.json alongside this report.
