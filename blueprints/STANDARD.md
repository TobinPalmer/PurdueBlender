# Standard plan (draft v1, awaiting approval)

One sheet per building, showing the whole building, every floor, drawn the same way.

## Found or made

1. Look first for an existing plan that covers every floor of the whole building and is dimensioned. If there is one, keep it and mark it `found`.
2. Otherwise redraw one from the collected floor plans and mark it `made`.
3. If the source plans cannot cover the building, mark it `none`. Do not invent floors or walls.

## File

- `research/second_pass/buildings/<building_id>/references/<Building_Name>_standard.svg` (PNG only if vector drawing is not possible).
- 1 SVG unit = 1 metre. One panel per floor, all at the same scale and orientation.
- Each floor is a group with an id (`basement`, `ground`, `level1`, ...) and `data-origin`, the panel's top-left corner, so floors can be stacked.

## Content

- Title, building code, overall width and depth in metres and feet, gross square footage if published.
- A footprint panel with overall and wall-segment dimensions.
- The footprint drawn as a red dashed line over every floor, so the fit is visible.
- Scale bar, north arrow, sources with date accessed.
- Walls `#1f2933`, rooms `#eef1f4`, room numbers centred. No evacuation routes, legends or icons.

## Scale and accuracy

- Footprint geometry comes from the Purdue Libraries campus GIS layer (`mapsweb.lib.purdue.edu/arcgis/rest/services/Purdue/campus/FeatureServer/0`), the data behind the Campus Facilities and Buildings Historic Database. Use the current footprint, queried in EPSG:26916 (metres).
- Fit each floor to the footprint. Record on the sheet that interior walls are schematic unless the source is a surveyed drawing.
- Only exterior dimensions come from GIS. Never label a room dimension that the source does not give.
- A level that cannot be placed or scaled goes in a separate panel marked NOT TO SCALE.

## Index

INDEX.md has a `standard` column: `found`, `made` or `none`. A blank means not yet assessed.

## Interior tours (TOURS.md)

Every building folder also gets a `TOURS.md`, including folders committed earlier (add it on the next pass).

- The best interior tour videos for that building: YouTube walkthroughs, official Purdue tours, dorm tours, department tours, whatever shows the interior best.
- One URL per line, followed by a few words on what it shows.
- Only list a video that actually shows that building's interior. The goal is accurate interior modeling.
