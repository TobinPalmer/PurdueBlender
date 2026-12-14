# Purdue Softball Clubhouse

Kyle · SBCH · Purdue GIS 863 · 14 December 2026

[Standalone library](../../modular/buildings/purdue_softball_clubhouse.blend) · [Builder](../../modular/buildings/build_purdue_softball_clubhouse.py) · [Reopen checks](check.json)

## Scope and evidence

The Bittinger Stadium team suite and enclosed practice hall connect through a glazed passage. GIS gives a 35.95 × 12.80 m west block and a 24.37 × 16.26 m east block. The model simplifies one 1.83 m recess. Training lanes, lounge, locker bays, meeting seating and treatment tables represent the published program.

[Purdue Athletics](https://purduesports.com/facilities/bittinger-stadium) documents the connected practice hall and team spaces. [Trevor Mahlmann’s aerial gallery](https://photos.tmahlmann.com/Places/Purdue/Bittinger-Stadium) provides stadium context, without surveyed elevations. Sources consulted 14 December 2026. Photo capture dates are unconfirmed. Reference links and published descriptions support a draft only.

The [Purdue GIS query](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=FID%3D863&outFields=*&outSR=4326&f=json) supplies the [source feature](feature.json) in WGS84. The survey date is unknown. The [proposed placement](placement.json) uses the manifest origin at 40.4274, −86.9137 and scales longitude by 84,810.6041654 and latitude by 111,040 metres per degree. The center is the projected bounding-box midpoint. Geometry already includes the footprint rotation, so the suggested marker has zero rotation. No previous marker exists for this ID. Master placement error and overlap remain untested.

## Review status

The collection `Asset_purdue_softball_clubhouse` reopened in Blender 5.2.3 LTS with 10 mesh objects, no linked dependencies and a ground minimum of 0 m. Maximum modeled height is 8.82 m. Roof pitch, heights, facade openings, signage, finishes, room positions and fixture counts are estimates. The model needs measured plans and matched photographs of all elevations, entrances, circulation and occupied spaces before either score can be issued. No official scores or master links have been added.

Run the dedicated builder in a fresh Blender background session. It resets the scene and overwrites this standalone library. The adjacent feature and placement files are required for rebuilding.

## Saved library views

![Entrance elevation](exterior.png)

![Opposite elevation](reverse.png)

![Roof removed](cutaway.png)
