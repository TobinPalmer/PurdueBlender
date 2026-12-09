# Sources Archive — Veterinary Medicine Isolation Facility (VMIF, Rank 170)

All primary visual and geospatial sources archived during the second-pass build of `massing_veterinary_medicine_isolation_facility_66d1305`:

| File | Provider | Description & Role |
|---|---|---|
| `purdue_gis_vmif.json` | Purdue University ArcGIS (`BuildingShapesZip4/FeatureServer/0`) | Official WGS84 12-vertex cruciform footprint (`BLDG_ABBR='VMIF'`, `BUILDING_1='1419'`, `ADDRESS='402 S University Street'`, `GlobalID='{3F2DAB32-C1BF-4A2B-8C89-4AB9BA50A014}'`, `NUM_LEVELS=1`, `Extrution=12`). Exact projected ring area = `491.25 m²` (`5,287.8 sq ft`). |
| `esri_vmif_mosaic.png` | Esri World Imagery (`MapServer/tile/19/197686..197687/135564..135565`) | Stitched level-19 vertical aerial mosaic showing exact cruciform roof form: silver-grey sloped standing-seam metal mansard/hip skirt wrapping the West & East arms around a white low-slope membrane roof well, flat coped roofs on the North & South projections, central rooftop HEPA/HVAC equipment cluster + longitudinal E–W rooftop duct chase, and the West paved truck/horse-trailer unloading pad. |
| `vet_isolation_2005_interior.jpg` | Purdue News Service (`purdue.edu/uns/images/+2004/vet-isolation.jpg`) | Official 2005 interior photograph showing cream-painted running-bond CMU sanitary walls, cream tubular-steel exam stocks with black rubber kickboard panels, brushed aluminum/stainless observation window frame, light-grey tambour medical supply cabinets, red rolling endoscopy/monitor cart, wall intercom phone box, and stainless wash basin. |
| `baseline/baseline.blend` | Repository baseline snapshot | Untouched copy of prior first-pass `.blend` (which had shifted the polygon to local origin `(0, 0)` and left preview cameras/studio lights in the scene). |

## Coordinate Restoration Note
`modular/manifest.json` specifies `kind="massing"` and `placement_transform="identity; object coordinates retained in campus world space"` (`bounds_world_m: [[-140.95, -98.65], [-1054.15, -1033.55], [0.0, 16.0]]`). The second-pass model restores the exact Purdue GIS VMIF polygon in **campus world coordinates** (`X ∈ [-138.36, -101.04] m`, `Y ∈ [-1054.04, -1033.48] m`, `Z = 0.0` grade) so linking directly at identity places VMIF at its true West Lafayette location south of Harrison Street / southeast of ADDL.
