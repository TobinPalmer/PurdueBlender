# Hicks Library: coverage matrix (second pass, exterior-only)

Updated 2026-12-07. Sources are the ids in `audit/hicks_library/second_pass/reference_index.json`.
Legend: **D** direct view of the feature, **P** partial or oblique view, **M** measured (LiDAR, GIS), **C** context only, blank = not covered.

## Faces and features × sources

| Face / feature | PHYS23_NE | LIB17_WEST | ESRI_Z20_Z21 | LIDAR18 | GIS_FID197 | MASTERPLAN23 | BOT_CHE_2025 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| North face: brick box above the recess | D (oblique) | | C | M (edge, height) | M (notch line) | | |
| North recess: glazing, piers, soffit | P (oblique, shaded) | | C (walk into notch) | M (depth ≥ 1.12 m) | M (17.2 m width) | C (stairs UP behind) | |
| East face: brick box above the recess | D (grazing) | | C | M | M | | |
| East recess: glazing, soffit, end pier | P (grazing) | | C | M (floor at grade) | M (7.2 m width) | | |
| South face and recess | | | C | M | M (7.1 m width) | | |
| West face and recess (entrance) | | P (described by the first-pass dossier; not re-inspectable) | C | M | M (7.1 m width) | | |
| NE berm (running-bond pavers along the fall line, hip bands, toe band and curb, stone cap; D13) | D | | P | M (height, slope) | M (toe) | | D (text: sloped masonry walls) |
| NW berm | P (far, cheek) | | P | M | M | | D (text) |
| SE berm | P (far, cheek) | | P | M | M | | D (text) |
| SW berm | | | P | M | M | | D (text) |
| Roof field and parapet | | | D (white membrane, no skylights) | M (4.25 m field, 4.80 m parapet) | | | |
| Box top edge / coping | D (no light coping visible) | | P | M | | | |
| Site: lawns, walks, north plaza | P | | D | M (grade) | | | |

## Gaps that limit the score

- **South and west faces** have no usable direct photo. Their recess glazing, door positions and piers are inferred from the north and east recesses (same family) and from the GIS/LiDAR plan. This is recorded as an estimate.
- **SW berm** is seen only in the aerial and LiDAR. Its form follows the other three berms and the GIS ring.
- **Door positions** are confirmed only for the west recess (caption "West entrance"). Doors in the other recesses are estimates based on the walks that lead into every notch (aerial).
- **Exact mullion spacing** is not measurable in the only photo (616 px wide, deep shade). A ~1.5 m storefront module is an estimate.
- **2026 metal coverings** on the berms (planned, BOT/CHE) are unverified; the 2023 brick condition is modelled.
