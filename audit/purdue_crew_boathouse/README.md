# Purdue Crew Boathouse

Kyle · CREW · Purdue GIS 811 · 14 December 2026

[Standalone library](../../modular/buildings/purdue_crew_boathouse.blend) · [Builder](../../modular/buildings/build_purdue_crew_boathouse.py) · [Reopen checks](check.json)

## Scope and evidence

Five doors follow the five approximately 4.87 m recesses on the north edge. The 41.43 × 36.88 m main rectangle simplifies the small perimeter offsets and south projections up to 2.13 m. Four storage bays contain racing shells, with workbenches in the fifth bay. The upper floor has two exercise areas. The GIS level count is one, but the archives explicitly describe two stories. The model follows the archives. Restrooms and foyer details remain unresolved.

[Purdue Archives](https://archives.lib.purdue.edu/agents/corporate_entities/720) describes the levels and five bays. [Purdue Crew](https://www.purduecrew.com/interested-athletes) provides training-room context. [West Lafayette](https://www.westlafayette.in.gov/Home/Components/FacilityDirectory/FacilityDirectory/10/450) identifies the community bay and entrance. Sources consulted 14 December 2026. Photo capture dates are unconfirmed. Reference links and published descriptions support a draft only.

The [Purdue GIS query](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=FID%3D811&outFields=*&outSR=4326&f=json) supplies the [source feature](feature.json) in WGS84. The survey date is unknown. The [proposed placement](placement.json) uses the manifest origin at 40.4274, −86.9137 and scales longitude by 84,810.6041654 and latitude by 111,040 metres per degree. The center is the projected bounding-box midpoint. Geometry already includes the footprint rotation, so the suggested marker has zero rotation. No previous marker exists for this ID. Master placement error and overlap remain untested.

## Review status

The collection `Asset_purdue_crew_boathouse` reopened in Blender 5.2.3 LTS with 7 mesh objects, no linked dependencies and a ground minimum of 0 m. Maximum modeled height is 12.24 m. Roof pitch, heights, facade openings, signage, finishes, room positions and fixture counts are estimates. The model needs measured plans and matched photographs of all elevations, entrances, circulation and occupied spaces before either score can be issued. No official scores or master links have been added.

Run the dedicated builder in a fresh Blender background session. It resets the scene and overwrites this standalone library. The adjacent feature and placement files are required for rebuilding.

## Saved library views

![Entrance elevation](exterior.png)

![Opposite elevation](reverse.png)

![Roof removed](cutaway.png)

![Boat storage with the upper level hidden](bays.png)
