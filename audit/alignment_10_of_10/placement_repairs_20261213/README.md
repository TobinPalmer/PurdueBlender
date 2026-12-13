# Campus placement repairs, 13 December 2026

The [101 flagged buildings](disposition.csv) come from the [screen at 43106afe](../screen_43106afe/README.md). [Before and after sections](comparison.png) show four examples. [Fresh-open results](fresh.json) identify the exact revised files.

## Changes

- Unlinked ten overlapping massing shells at Ross-Ade Stadium, one at Slayter Center and one at Zeta Beta Tau. Their original source libraries remain in the repository. Supersession entries in the manifest keep them out of subsequent master rebuilds.
- Adjusted the Ross-Ade west approach and outer concourse to clear the two public road meshes. Kept the field, seating and placement marker fixed. The revised deck projection has approximately 0.44 m minimum clearance from the Stadium/Northwestern asphalt and 7.91 m from the west/south asphalt. Ross-Ade's previous visual review predates this geometry edit.
- Retained the separate dining and locker room buildings. Their massing now follows [Purdue GIS](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0) with an allowance for the concourse. Heights and roof forms remain approximate.
- Trimmed parking, service drive, curb and paint geometry against localized repair areas at twelve buildings. The projected asphalt inside those areas fell from 1,700.025 m² to 0.003 m² in total, with less than 0.002 m² remaining per site. These measurements describe the edited areas, not the entire campus.
- Removed outdated supersession labels from the active Fire Department and Schowe House assets.

## Reopen and limitations

Blender 5.3.1 loaded all 844 referenced libraries and all 176 target collections from their expected paths. The revised stadium sections no longer cross the remaining dining, locker room or Brees Center sections at Z 0.177, 1.537 or 3.337 m. The other 175 target buildings retained their original sampled mesh sections within 1 mm. No target placement marker moved.

The original convex envelopes include open courtyards and spaces between wings. Below-grade vertices include foundations, basements and a diving well. Provenance Apartments 005 has a +1.80 m marker over a +1.814 m terrain sample. These observations did not justify shifting the buildings.

Shared-wall and connector contacts remain recorded in the CSV. Sampled sections cannot establish that every trim or connector joint is free of interpenetration. The ground checks used additional sections near grade and the original terrain samples where available. Site props and landscaping can still project onto pavement. This is a placement repair pass with no new visual grades or independent sign-offs.
