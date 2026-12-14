# Campus placement review · 14 December 2026

The [results](results.json) cover all 90 saved libraries with official exterior and interior scores strictly above 9.0. Ranks identify 86 buildings in the main table. The other four keys are Purdue GIS feature IDs. This review checks placement and linkage, without changing architectural grades.

The original master already linked 86 qualifying collections, including Campus Edge and FUSE. Four new collection instances add both Brunner hospitals and the baseball and softball clubhouses. The generic House_1106726513 proxy covered both hospital footprints and was unlinked. The terrain ends before the two ball fields, Faith West and Redeemer Lutheran, so these four sites have local ground pads at the campus subgrade.

## Evidence

The six sheets show north up. Cyan lines are modeled mesh sections at 2.1 m above campus zero, including partitions. Yellow outlines come from [Purdue building shapes](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0). The backgrounds are [Esri World Imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer). Each record includes its export URL. Compare walls with the building perimeter, nearby streets and adjacent roofs. Aerial imagery can show roof displacement and earlier construction phases.

[Sheet 1](overlay_1.jpg) · [Sheet 2](overlay_2.jpg) · [Sheet 3](overlay_3.jpg) · [Sheet 4](overlay_4.jpg) · [Sheet 5](overlay_5.jpg) · [Sheet 6](overlay_6.jpg)

The campus projection uses the origin and metres per degree in the manifest. For 80 sites, the results include nearby Purdue outline comparisons. Each sample entry gives the fraction of boundary samples within one metre of a section, feature ID, abbreviation and median distance in metres. Samples are 0.75 m apart. These are diagnostic distances to mesh sections, including interior details. Curved stadia, multi-building groups, open garages and underground spaces require visual interpretation. The other 10 sites were checked against imagery. The aerial image at 3rd and West predates construction, so its GIS outline controls.

The [Phi Kappa Psi chapter](https://purdue.phikappapsi.com/contact) confirms 1307 Tower Drive despite the former tenant name on the GIS polygon. [Alpha Omicron Pi](https://purdue.alphaomicronpi.org/) confirms 242 S Grant Street. The ground surfaces at Hillenbrand and South Hall overlap, but the 2.1 m sections are clear. Wiley and Tarkington meet at the shared pavilion edge. Their mesh sections intersect within a 0.14 m strip. The existing placement preserves the surveyed joint.

Ground checks sample a 3 × 3 grid over the central half of each building's bounds. Basement depth is recorded separately in the world bounds. These checks establish site placement and orientation. They do not certify every mesh, underground space or point of contact.

To repeat the link and hash checks, open the recorded master with Blender 5.3 in background mode and run [check.py](check.py) with Python exceptions configured to exit nonzero. It requires the matching master and building revisions with Git LFS content present.

## Road clearance exception

The road screen projects the 2.1 m sections onto the master's asphalt surfaces, excluding parking lots. A null distance means no asphalt was found in the search window extending 10 m beyond the section bounds. Only [Ross-Ade Stadium](ross_ade.jpg) showed a crossing. Yellow marks the asphalt boundary, cyan the section and red the intersection. The section length on pavement counts all intersecting segments, including parallel surfaces.

At 0.05, 0.2, 1.0 and 2.1 m, the crossing was confined to the east side of the embankment and concourse mesh. The bowl and field align with the aerial. Moving the entire stadium would displace both. The placement is verified, and the embankment still needs a local geometry correction. This review leaves the graded library and road network unchanged.
