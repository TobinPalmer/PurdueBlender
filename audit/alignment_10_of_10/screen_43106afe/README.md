# Campus placement screening, 13 December 2026

[Per-building measurements](placements.csv) cover all 176 buildings rated 10/10 at commit `43106afe2e7011915f0f8633d1c2c8cf07d7bfba`. The README had 80 verified positions and 96 pending. This screening leaves those decisions unchanged.

Blender 5.3.1 opened an isolated copy of the master with SHA-256 `aee8445996f09f945210c3148e39f4960f0d59aee6d6b15a06d18dd95987ca5e`. All 856 referenced libraries resolved. All 176 target collections had geometry and the expected library path. The screen indexed 835 active building collections or instances.

## Findings

- 101 buildings triggered at least one geometry or metadata warning. Of the 75 with none, 61 also had an overlapping GIS candidate and a terrain sample. These include 34 pending and 27 previously verified placements. Each still needs building-specific interpretation before sign-off.
- 56 wall envelopes intersected pavement and 27 intersected neighboring envelopes. These counts overlap. Ross-Ade Stadium and Lilly Hall warrant a closer check using actual wall sections. The stadium envelope extends over three house assets. Lilly Hall's envelope intersects the Life Science Plant and Soils Laboratory envelope by 805 m². Convex envelopes span open courtyards, setbacks and gaps.
- 48 minimum elevations fell outside ±0.15 m. Basement geometry commonly triggers this warning. Seven terrain rays missed the terrain mesh.
- At Provenance Apartments 005 (227), the master and manifest both specify +1.80 m. Terrain at the wall envelope bounding-box center is +1.8144 m. The README exclusion note conflicts with the live link. Moving the marker to zero would bury the base.
- The manifest carries superseded labels for Purdue Fire Department (173) and Schowe House (219) despite active links. Confirm the intended versions before changing either record.

## How to read the measurements

The repository's [snapshot exporter](../../../scripts/export_master_alignment_snapshot.py) estimates wall footprints using the convex hull of world-space vertices at Z 0.5–4 m. The wall_source column identifies any fallback. The center columns are hull centroids. Blank marker values indicate a direct link. The minimum elevation is the lowest modeled point. The terrain column is a downward ray against the linked terrain file at the wall bounding-box center.

The exporter looked for a legacy site collection and indexed no roads. The pavement check therefore used the five linked road files at their saved world coordinates. It combined 142,834 nondegenerate projected triangles from visible asphalt and intersection-pad meshes, including parking and service drives. Road area is the union of intersections with each wall hull. Both pavement and neighbor warnings use a threshold above 0.25 m². Neighbor areas follow the order of the neighbor IDs. These tests cannot establish zero clearance violations or distinguish vertically separated surfaces.

The [Purdue GIS building layer](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0) supplied 945 geometries from 946 records. After projection using the manifest origin, 156 targets had a candidate with positive hull intersection. The other 20 have blank GIS fields. The candidate maximizes intersection over union (hull_iou). Its identity requires confirmation, particularly for Chi Psi, where the candidate is labeled Zeta Psi. Center gap measures centroid separation. Axis gap compares minimum-area rectangle axes modulo 90 degrees and cannot detect reversed entrances or quarter turns.

All targets were reviewed on overview sheets using [Esri World Imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) at zoom 17. Tile availability indicates image coverage only. Imagery dates, resolution and tree cover limit identification. No placement was moved or independently certified from these screens.
