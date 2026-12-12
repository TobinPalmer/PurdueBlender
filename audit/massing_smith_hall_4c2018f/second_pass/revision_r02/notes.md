# Smith Hall reconstruction — R02 handoff

Asset: `modular/buildings/massing_smith_hall_4c2018f.blend`  
SHA-256: `401ac2960a04fc189b5bf735cf843f35060fec53a4998a87cb6f0630ef46f139`  
Collection: `Asset_massing_smith_hall_4c2018f`; campus-space XY, identity root.  
Rebuild: open asset in Blender 5.3 and run `modular/buildings/build_massing_smith_hall_4c2018f.py`. Previews: run `render.py` on the saved asset; `inspect.py` reports collection, bounds, hash, and external images.

Reference basis: `reference_index.json` and the building-specific research dossiers, especially S01–S05, S15, S17/S17b, S18, S20, S21, S23 and S24. S03 LiDAR provides the roof heights; S04 and S20 constrain the north portal, windows and materials; S17/S18 document the first-floor circulation and auditorium; S23/S24 inform the lab palette. Contemporary plans/photos do not resolve all rooms or all elevations.

Changes: replaced the uniform 12 m extrusion with the 1913 two-storey hip-roofed block, low 1950 wings, hipped creamery, and higher southwest lab wing; added portal, windows, sills and roof vents. Added main and second floors, approximate partitions and wing connections, stairs, a 205-seat lecture hall, classroom furniture and blue laboratory benches. The southwest wing has one high bay, consistent with the building emergency plan. Basements are omitted to retain the ground datum.

Verification: Blender 5.3 reopened the exact saved file; collection contains 18 mesh objects and an identity `AssetRoot`, bounds `[-307.41,-479.89,0.00]` to `[-229.23,-403.24,14.87]` m, with no external image dependencies. Geometry remains in the massing library's original campus frame. The old source was SHA-256 `5639edb7ce7781bb709a8abb8b6bece54d660f839346af50afddc5b220ed5782`.

Limitations for independent review: The reconstruction uses simplified rectangular wing footprints rather than the full 46-vertex GIS boundary; the south vestibule, east service projection and some courtyard setbacks are missing. Several secondary elevations, creamery cross-roof and exterior stair are simplified, the portal lacks its inscription, and brick is currently a uniform shader. Interior partitions, exact room assignments, some circulation and finishes are approximations; the second-floor floor plan is unpublished. It has not received an independent visual score and the 7/10 exterior/interior target is not established. Review current asset and source images rather than treating previews or this record as acceptance.
