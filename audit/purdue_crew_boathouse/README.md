# Purdue Crew Boathouse

Kyle · CREW · GIS 811 · 14 December 2026

[Library](../../modular/buildings/purdue_crew_boathouse.blend) · [Builder](../../modular/buildings/build_purdue_crew_boathouse.py) · [Technical results](check.json) · [Cameras and lighting](cameras.json)

## Photographic review

**Exterior incomplete · Interior incomplete**. Codex reviewed the saved library using [photo-v1](../../METHODOLOGY.md). No independent review or master integration has occurred.

The aerial shows a north–south ridge and a raised section over the south entrance. The revised roof follows that direction and meets the raised section. The model now includes a community bay sign, stair rails and monitors near the rowing machines.

The exact stair location, lobby, restrooms, bay assignments and window spacing lack continuous photographic coverage. The raised roof section is approximate.

![Exterior](exterior.png)

[Reverse](reverse.png) · [Front](front.png) · [Back](back.png) · [Left](left.png) · [Right](right.png) · [Roof](roof.png) · [Entrance](entry.png)

![Cutaway](cutaway.png)

![Interior view](interior.png)

![Second interior view](interior2.png)

[Lower boat bays](bays.png)

## Evidence and limitations

[Esri World Imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-9673493.189526267,4927567.254726356,-9673405.189526267,4927655.254726356&bboxSR=3857&imageSR=3857&size=500,500&format=jpg&f=image) supports the overhead comparison. [Purdue GIS](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=FID%3D811&outFields=*&outSR=4326&f=json) supplies the [WGS84 feature](feature.json). The aerial is not a ground-level view. Sources consulted 14 December 2026. Capture dates and survey dates are unknown.

[West Lafayette parks plan, page 82](https://d3n9y02raazwpg.cloudfront.net/westlafayette/a5426554-d05c-11ec-bbb4-0050569183fa-e9e0ba67-222f-4132-8349-5acb9013866a-1656355516.pdf#page=82) describes the community bay and shows the garage side.

Five doors follow the five approximately 4.87 m recesses on the north edge. The 41.43 × 36.88 m main rectangle simplifies the small perimeter offsets and south projections up to 2.13 m. Four storage bays contain racing shells, with workbenches in the fifth bay. The upper floor has two exercise areas. The GIS level count is one, but the archives explicitly describe two stories. The model follows the archives. Restrooms and foyer details remain unresolved.

[Purdue Archives](https://archives.lib.purdue.edu/agents/corporate_entities/720) describes the levels and five bays. [Purdue Crew](https://www.purduecrew.com/interested-athletes) provides training-room context. [West Lafayette](https://www.westlafayette.in.gov/Home/Components/FacilityDirectory/FacilityDirectory/10/450) identifies the community bay and entrance. Sources consulted 14 December 2026. Photo capture dates are unconfirmed. Reference links and published descriptions support a draft only.

[Previous assessment and views](https://github.com/TobinPalmer/PurdueBlender/tree/d1c19cd/audit/purdue_crew_boathouse)

## Geometry checks

The [local outline](placement.json) uses the manifest origin at 40.4274, −86.9137 with 84,810.6041654 m per degree of longitude and 111,040 m per degree of latitude. The bounding-box midpoint is the proposed translation. The mesh includes the rotation. No master placement or overlap check was performed.

Slab overlap was **97.94%**. Rasterize the downward ground faces larger than 8 m² in cameras.json and the GIS polygon at 50 pixels per metre, rounding each vertex to the nearest pixel. Divide intersection area by union area. Both use the same GIS reference, so this tests model construction only. Heights and finishes are estimates.

Blender 5.3.1 reopened the file with factory settings and automatic scripts disabled. The collection `Asset_purdue_crew_boathouse` contained 11 meshes, no linked libraries and a vertical range of 0–12.23 m. The file hash stayed unchanged through inspection. First inspection SHA-256 was `1cbab6850288b61c3caed2acee13b6f2d614b26e970a2debe67bc4ee5fe091a9`.

Build only in a fresh background session. The builder resets the scene and overwrites its own standalone library. Keep feature.json and placement.json alongside this report.
