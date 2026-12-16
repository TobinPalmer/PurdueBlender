# Campus master placement review

December 15, 2026 · Blender 5.3.1 · [Master](../../purdue_campus_master.blend) · [Results and SHA-256 hashes](results.json) · [Overview](overview.png)

All 240 buildings in the README are present once. The review retained 134 existing placement decisions and checked the other 106, including four new links and Ross-Ade Stadium. All 34 entries on the former handoff list were located by current asset path. This inventory excludes intentionally retired massing and out-of-scope residential libraries. The master still depends on the relative paths in the repository.

## Reading the maps

The [overview](overview.png) plots section linework in campus meters. On the detail sheets, cyan marks the modeled section, yellow the reference footprint and coral nearby pavement edges. North is up. Numbers in the headers are README keys followed by Purdue feature IDs or an archive label. The labels refer to the geometry, which can predate the aerial imagery.

| Sheet | First and last entries |
| --- | --- |
| [1](sheet1.jpg) | Hovde Hall to Zeta Tau Alpha |
| [2](sheet2.jpg) | LDS Institute to Our Saviour Lutheran Church |
| [3](sheet3.jpg) | Alpha Tau Omega to Ross-Ade |
| [4](sheet4.jpg) | Veterinary Pathology to Marwood Cooperative |
| [5](sheet5.jpg) | Beta Theta Pi to Fairway Cooperative |
| [6](sheet6.jpg) | Northwest Chiller Plant to the Caretaker’s Cottage |
| [7](sheet7.jpg) | Provenance Apartments through the Crew Boathouse |

The source for 89 outlines is [Purdue BuildingShapesZip4](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0). The other 17 use archived [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) or Indiana LiDAR footprints. Each archive path and image extent is in [results.json](results.json). Imagery © Esri and contributors, [World Imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer). Mosaic URLs identify a contributing tile.

## What was checked

- The campus origin remains 40.4274° N, 86.9137° W. Longitude and latitude offsets use the manifest scales. Local placements use the saved instance transform. World-coordinate assets retain their baked coordinates.
- The horizontal comparison intersects mesh triangles 2.1 m above the modeled floor datum. It excludes common site accessories by name. Samples at up to 0.7 m intervals on the reference boundary measure distance to the nearest section segment. The median is a boundary fit statistic. Interior lines can lower it and projecting equipment can enlarge the reported section envelope. Neither is a survey of the building center.
- For heading, compare the directions of nearby section edges longer than 0.45 m with reference edges at least 2 m long, modulo 180°. The separate dominant-axis statistic includes internal partitions and can differ considerably on multi-wing plans, especially Armstrong, PGSC and Hockmeyer. The nearby edges and aerial overlays resolve these cases.
- For the 106 placements, 100 median distances are within 0.5 m. All except Ross-Ade are within 1.1 m and 2° on nearby edges. At the stadium the curved bowl, field axis and individual stands provide the stronger alignment evidence. Its median distance is 1.72 m and median nearby-edge difference is 3.63°. The placement decision concerns the site, orientation and local ground contact. Architectural dimensions, heights and present-day occupancy remain separate questions.
- Terrain samples use the graded master mesh, with local pads for sites outside its extent. The clearance screen covers modeled carriageways, service drives and the North Athletics cycleway. A null distance means none was present in the 10 m search margin. Parking, paths and decorative site geometry are outside the structural clearance test. This does not certify collision or gameplay readiness.

The final clean reload found 846 libraries, zero missing links, 121 building markers and 18 site modules. Each reviewed section endpoint was compared with the nearest endpoint extracted from the reopened master. The maximum difference was 0.126 mm. The seven new pad footprints cover all sampled building sections. Including site details in the pavement screen also flags `OSLC_Site` at Our Saviour Lutheran Church and `PKT_Site_Landscape` at Phi Kappa Tau. Those are site meshes, and the structural sections clear the pavement.

## Corrections and limitations

The [clearance details](clearance.png) show the previous edges in red, the revised structural section in cyan and the final pavement or pad boundary in gold.

- Added Well House No. 9, ADM Agricultural Innovation Center, Transportation Service Wash Facility and Purdue Crew Boathouse. The latter two use local ground levels of −2.64 m and −14.30 m. Provenance remains at +1.80 m. The terrain surface sits 2 cm below each datum. Seven outlying sites received closed pads, including an L-shaped pad at Family Express.
- Retired five obsolete house placeholders at Kappa Delta, Life Science Ranges and Well House. The two narrow mapped connectors at MSEE meet its walls. PSYC and Peirce share a connection, as do the Union and Union Club Hotel. These contacts were retained.
- Adjusted the master’s service-drive edges at Alpha Kappa Lambda, Alpha Tau Omega, Von’s and the stadium lighting support. The ATO site mesh still spans the drive below the main section. The building shell clears it. The stadium east embankment was tucked inside the cycleway. The eight section heights from 0.001 to 9.4 m show a minimum sampled clearance of 1.49 m. Neither the bowl nor the playing field moved.
- Aerials show cleared or changed sites at several locations, including MSEE, PGSC, Moosehead, Maclure and the Caretaker’s Cottage. Those placements follow the mapped buildings. Chi Psi uses the archived Indiana footprint at 950 David Ross Road. Fairway uses the archived house footprint at 1320 David Ross Road. Occupant names in different datasets vary.
- The stadium and service-drive adjustments live on local mesh copies inside master collections ending in `_MasterFit`. Other objects remain linked. The graded libraries were unchanged. Preserve these collections, the local graded terrain, the parking garage override and the site pads when updating the master. A generic rebuild from just the library paths would lose these changes.

## Recheck

From the repository root, run the following command with Blender 5.3.1 and all LFS files present.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 purdue_campus_master.blend -P audit/master_all_240/check.py
```

The script verifies the recorded master and library hashes, relative paths, active instances, placement transforms, counts, pads and retired collections. The geographic comparisons and visual judgments are recorded separately in the sheets and results.
