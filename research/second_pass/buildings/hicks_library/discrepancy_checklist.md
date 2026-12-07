# Hicks Library: discrepancy checklist (second pass)

Updated 2026-12-07. Status: **open** (unresolved, modelled as stated), **resolved** (decided with evidence), **noted** (no effect on the model).

| # | Discrepancy | Sources | Decision in the model | Status |
| --- | --- | --- | --- | --- |
| D1 | South notch, west cheek: the GIS ring puts it at x = -3.595, LiDAR berm/ground edges suggest about -2.8 (1.2 m east). Points of 1.1-1.6 m height near x -3.0 to -3.7, y -7.6 to -8.4 may be an object (bench/planter) or the berm. | GIS_FID197, LIDAR18 | GIS ring kept (the other seven cheeks agree with LiDAR within ~0.4 m, which is the LiDAR edge blur). | open |
| D2 | First-pass asset: 2.9 m box, continuous sloped apron outside the ring, gravel roof with five pyramid skylights, north canopy with sign, plaza paving and sunken lightwells. | PHYS23_NE, ESRI_Z20_Z21, LIDAR18 | All removed: box is 4.80 m (LiDAR), roof is a flat white membrane with no skylights (aerial, LiDAR), berms only at the four corners (photo, aerial), no canopy or lightwells (aerial, photo). | resolved |
| D3 | Soffit height under the overhangs is not measurable directly. Photo perspective gives about 2.2-2.45 m. | PHYS23_NE | 2.35 m (estimate). | open |
| D4 | Recess depth (glazing set back from the face). LiDAR ground returns reach 1.12 m inside the north roof edge (lower bound); photo perspective suggests about 1.5-2.2 m. | LIDAR18, PHYS23_NE | 1.6 m (estimate). | open |
| D5 | North recess subdivision: the photo shows brick piers inside the 17.2 m recess; their number and positions are uncertain at 616 px. | PHYS23_NE | Piers placed to match the matched-view fit (r01). | open |
| D6 | East face: a small dark opening above the SE berm, south of the brick end pier of the east recess. It may be the recess continuing behind the pier above the berm. | PHYS23_NE | Checked in the matched view; modelled as the recess continuing about 1 m past the cheek above the berm, if the fit supports it. | open |
| D7 | GIS ring rotated ~0.35-0.4 deg counter-clockwise from the local axes; the LiDAR roof edges were measured axis-aligned. | GIS_FID197, LIDAR18 | Box and berms built in the ring orientation (0.38 deg); the difference is < 0.1 m at the box ends. | resolved |
| D8 | GIS `Shape__Area` 822.72 and `Shape__Length` 158.88 do not match the reprojected ring (475.89 m², 120.88 m). | GIS_FID197 | Reprojected ring used (first-pass dossier). | noted |
| D9 | Planned 2026 metal coverings on the four sloped masonry walls (BOT/CHE): completion not verified; all photos predate it. | BOT_CHE_2025 | 2023 brick appearance modelled. | open |
| D10 | Door positions: only the west entrance is named (LIB17_WEST). Walks lead into all four notches (aerial). | LIB17_WEST, ESRI_Z20_Z21 | Door pairs in the west, north, east and south recesses (estimate for N/E/S). | open |
| D11 | Wall brick vs berm brick colour: the berm pavers read lighter and more orange than the box brick in the photo (light angle or different brick). | PHYS23_NE | Two brick materials, the berm slightly lighter/warmer. | resolved |
