# Placement audit note (coordinator, 2026-12-08) - builder must read before the next revision
Read-only placement audit (cache\_placement_audit\report.md, overlay cache\_placement_audit\overlays\r074_massing_alpha_kappa_lambda_88dda6c.jpg) rated this asset **misplaced**: centroid 5.18 m, wall bearing skew 4.95 deg, IoU 0.519 vs Purdue GIS FID 688 SOAKL / OSM way/301841244.
Cause: the massing footprint comes from a noisy 2018 leaf-on LiDAR polygon (objectid 409920, 598 m2) that spills ~9.1 m north into tree shadow and ~6.0 m east over parked cars.
Fix in the asset (no marker/master edits): rebuild the footprint to GIS SOAKL / OSM way/301841244 (476 m2): envelope centre shift (+1.94 m, -3.65 m), walls rotated +4.95 deg to -1.77 deg bearing.
