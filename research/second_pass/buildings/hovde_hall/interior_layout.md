# Hovde Hall interior layout (second pass, Rossen, 2026-12-07; updated to the r01 build)

Frame: building (u, v) metres as in `second_pass_findings.md` (u along the long axis toward NW, v toward the NE front; axis of symmetry u = 19.48; NW coordinates are the SE ones mirrored, u' = 38.96 - u). Heights are metres above grade (z = 0). Builder: `modular/buildings/second_pass/build_hovde_hall_sp_int.py` (rooms, stairs, fittings) and `build_hovde_hall_sp_place.py` (first-pass furniture moved into the rooms).

**Status: estimate.** No Purdue floor plan, room-finder map or evacuation plan for Hovde Hall was found in public sources (searches of purdue.edu, Purdue Libraries e-Archives and Wikimedia Commons, 2026-12-07). The layout below is a plausible 1937 administration-building plan derived from the exterior (window rhythm, entrances, stair windows, floor lines) and from the few public interior photographs listed at the end. Every room boundary and every space without a photograph is an **estimate**; what is measured or photographed is marked as such.

## Floor levels (measured from GIS level attributes, checked against the facade)

| Level | Finished floor (m) | Slab | Evidence | Check against openings |
| --- | --- | --- | --- | --- |
| G (ground) | 0.02 | on grade | GIS G = 0; LiDAR grade flat on all sides | G windows 0.45-2.54 |
| F01 | 3.99 | 3.69-3.99 | GIS F01 = 13.075 ft; portico floor and door thresholds at the top of the water table (about 3.8-4.0) | G heads 2.54 < 3.69; F01 sills 4.21 |
| F02 | 7.97 | 7.67-7.97 | GIS F02 = 26.15 ft | F01 heads 6.57 < 7.67; F02 sills 8.48 |
| F03 | 11.60 | 11.30-11.60 | GIS says 39.9 ft (12.16 m), but the measured F03 sills are 12.14 and the F02 heads 10.55; a floor at 12.16 would sit at the sill line, so the floor is set at 11.60 behind the limestone belt course (10.99-12.14). **Deviation from the GIS attribute, documented.** | F02 heads 10.55 < 11.30; F03 sills 12.14 (0.54 above the floor) |
| F03 ceiling | 13.75 (slab 13.75-13.95) | | estimate | F03 heads 13.61 |
| Roof | eave 15.05, deck 17.3, cross ridge 19.5 | | LiDAR | |

## Below grade (not modelled: sp_render ground constraint)

- **Level B (basement):** finished floor about -3.05 m (GIS footprint level attribute B = -10.0 ft below G). Its rooms and uses are not published: no CAMPUSDB room list, plan or photograph of it was found in public sources.
- **Fully below grade:** the LiDAR grade is flat around the building, and no areaways, light wells or basement windows appear in the 2013-2019 photographs and Street View captures, so nothing of it is visible from outside.
- **Not modelled** (brief section 1.5): `scripts/second_pass/sp_render.py` puts `SP_Ground` at the lowest z of the asset, so basement geometry would drop the ground in the official views. The first-pass sub-grade geometry (down to z -4.85) was deleted; the asset's z min is 0.0 (`audit/hovde_hall/second_pass/r01/inspect_bounds_r01.json`).

## Structure of the plan (estimate)

- Exterior walls 0.6 m thick. Interior faces: front wings v 8.58, front pavilions v 9.44, rear wings v -9.43, rear pavilions v -10.30, SE end u -14.96, NW end u 53.92.
- **Double-loaded corridor** along the long axis on every floor: corridor walls 0.2 m centred on v 1.1 and v -2.0 (clear v -1.9 .. +1.0), dark wood doors with casings and brass handles (door type from e-Archives puhistphot 291/292, 1944).
- Front rooms v 1.2 .. 8.58 (pavilions 9.44); rear rooms v -9.43 .. -2.0 (pavilions -10.30).
- Partitions (0.2 m) fall on bay boundaries so that no partition meets a window:
  - SE half: u -3.58 (pavilion / wing), -0.06, 6.10 (front wing rooms); rear: -3.58, 0.34 (stair room), 6.10.
  - NW half: mirror about u 19.48: 42.54, 39.02, 32.86; rear 42.54, 38.62, 32.86.
  - Central block side walls centred on u 13.18 and 25.78, with a plain opening to each wing corridor.
- End-face rooms: the pavilions are one room deep front and rear, split at the corridor.

## Signature spaces

### F01 entrance lobby (central block, estimate in size; function certain)
- u 13.28-25.68, v 1.2-10.7 (inner face of the portico back wall); floor 3.99, coffered ceiling 7.67 (9 x 8 grid of plaster beams 7.40-7.67); open to the cross corridor through a cased opening u 15.0-23.96, 3.2 m high.
- Entered from the portico loggia by the three doors C2-C4 (u 16.88, 19.48, 22.08; exterior evidence Herzog 2016 02); windows C1 and C5 and one side window per side (portico side faces, e-Archives 601).
- Finishes (estimate): polished marble floor with a seal medallion at the centre (the first-pass Purdue seal reduced to 2.6 m: dark marble disc with two brass bands and a brass P set flush in the floor), limestone-coloured wainscot to 5.10 on the side and corridor walls, plaster above, four recessed light panels in the coffers, two pendants on the axis hung from coffer centres (u 15.68 and 23.28; rebuilt from the first-pass fixtures: brass stem and canopy, a 1.1 m brass ring on four spokes carrying eight globes, an alabaster bowl with a brass rim and a lamp below it), four portraits on the side walls (first-pass gilt frames with second-pass painted canvases showing generic half-length sitters; the subjects are not identified).
- No photograph of the lobby was found: the seal, the pendants and the portraits are kept from the first pass as plausible fittings, and their real form is undocumented.

### Main stair hall (rear central projection, estimate)
- The rear projection (u 12.47-26.49) is the natural place for the main stair; its F02 windows light a double-height hall. Inner u 13.08-25.88, v -9.87 .. -2.0; floor 3.99, ceiling 11.30 (F01-F02 double height); open to the F01 corridor through a cased opening u 16.0-22.96.
- Imperial stair: central flight u 17.98-20.98 from F01 (v -2.2) up 18 risers of 0.162 (treads 0.30) to a landing at 6.906 against the rear wall (v -7.3 .. -9.87); two return flights (u 14.5-16.9 and 22.06-24.46) of 7 risers up to F02 galleries along the side walls (v -5.5 .. -2.0), joined by a bridge at v -2.6 .. -2.0 above the foot of the central flight. Marble landing and terrazzo treads, plaster string walls with dark wood handrails, plaster guards with wood caps on the landing, galleries and bridge. Limestone-coloured dado to 5.10 with a cap on the side walls and a plaster cornice (11.10-11.30) around the hall (estimate, matching the lobby wainscot).
- The landing (top 6.906) passes above the head of the bay-5 F01 window (6.57) without crossing it; the F02 windows (8.48-10.55) are above the landing.
- Light: two 2 x 2 m ceiling panels and a pendant globe lantern on the hall axis (u 19.48, v -5.95, globe 10.10-10.65 on a brass rod) with a point lamp below it (estimate; no photograph of the hall was found).
- G level below: rear entrance hall behind the G double door of the rear projection (cased openings to the corridor); the Elliott Hall connector beyond is not part of this asset.

### F02 President's office suite (central block above the lobby; estimate)
- Purdue's President's Office is in Hovde Hall (Purdue news, 2025). Its exact room is not published; placed here behind the three central F02 windows of the portico back wall (C2-C4), the most prominent room of the building.
- Office u 15.6-23.4, v 1.2-10.7, entered from two anterooms (u 13.28-15.4 and 23.6-25.68, with windows C1, C5 and the portico side windows) through side doors at v 2.2; the anterooms open to the corridor by doors at u 14.4 and 24.56. Floor 7.97 (blue carpet), ceiling 11.30. Each anteroom has two ceiling light panels and a secretary's workstation (desk, monitor, chair) by the window (estimate).
- Finishes from e-Archives puhistphot 515 (president's office, about 1948) and puhistphot 278 (Elliott's office, 1940): dark wood panelling to 10.40 with a ledge, two built-in bookcases with book rows (u 15.63-15.98 / v 3.0-5.0 and u 23.02-23.37 / v 8.3-10.3), radiators under the three windows, a brass ceiling fixture at the centre. First-pass furniture re-placed inside the room: executive desk group, credenza, fireplace (corridor-side wall), sofa, armchair, coffee table and flags.

### F02 Trustees' Room (NW front wing; arrangement from a photograph, position estimated)
- e-Archives pada 197 (1954) shows the Trustees' Room in the Executive Building: dark flush vertical panelling to about window-head height with a ledge carrying a row of small framed photographs, light plaster frieze above, fluted wood pilasters between the windows, radiators under the windows, venetian blinds, two inverted-bowl pendants on rods, a portrait on the end wall and a long dark table with leather armchairs.
- Placed in the NW front wing at F02 (four windows, bays u 28.24-37.48): u 25.88-38.92, v 1.2-8.58, two 1.2 m doors from the corridor at u 26.66 and 38.14. Red carpet, panelling to 10.57 (2.6 m above the floor) with a ledge and six framed photographs above it on the corridor wall, three wood pilasters between the windows, radiators under the windows, a framed portrait on the NW end wall, two brass bowl pendants on rods, plaster above, ceiling 11.30. The first-pass boardroom table, chairs, lectern and screens are re-placed here.

## Secondary stairs (estimate from the rear facade)

The 2019 rear Street View capture shows, in the outermost rear-wing bay of each wing (u -1.60 and 40.56): a door with a stone surround and steps at G, a blank wall at F01, a stair window about 1.0 m wide at z 6.3-9.2 instead of the F02 window, and a normal F03 window. This is the signature of a dog-leg stair whose half-landings sit against the rear wall:

- Stair rooms u -3.48 .. 0.24 (SE) and 38.72 .. 42.44 (NW), v -9.43 .. -2.0; two lanes (SE: u -3.48 .. -1.72 and -1.52 .. 0.24).
- F01 (3.99) -> half-landing 5.98 at the rear wall -> F02 (7.97) -> half-landing 9.79 -> F03 (11.60); 13 / 13 / 12 / 12 risers, treads 0.28-0.305, floor landings at the corridor side (v -4.57 .. -2.0; F03 v -4.85 .. -2.0); guards with wood caps along the open well edges.
- The half-landing at 5.98 explains the blank F01 wall; the stair window 6.3-9.2 sits between the two half-landings (5.98 and the 9.49 underside of the next one).
- **G -> F01 (estimate):** one straight flight of 24 risers (0.165 x 0.23) in the corridor-side lane, from the rear-entrance vestibule (foot at v -7.93, 1.5 m inside the rear door) up to an F01 landing at v -2.64 .. -2.0. A dog-leg with the upper landings would put a half-landing across the rear door; the straight run is the simplest arrangement that keeps the door clear, but the exterior does not reveal it.

## Other rooms (estimate)

- Offices on all floors in the remaining front and rear rooms. Each room has workstations along the window wall (desk, monitor, task chair; one shared mesh, linked duplicates), a bookshelf with a filing cabinet against a partition, and, in rooms wider than 3 m, a round meeting table with four chairs in the inner zone (shared meshes). Plaster walls, wood base, acoustic-tile ceilings with two rows of recessed emissive panels at modest strength.
- G floor: offices in the same grid; central block G: rear entrance hall and two front offices.
- F03: offices under the attic, ceiling 13.75; central block F03: three front offices and two rear offices off the corridor.
- Windows carry venetian blinds at fixed heights, varied deterministically (the 2019 rear capture and pada 197 show blinds lowered in many windows).

## Evidence list (interior)

| Source | What it shows | Used for |
| --- | --- | --- |
| e-Archives pada 197 (1954) | Trustees' Room | Trustees' Room finishes, lighting, furniture arrangement |
| e-Archives puhistphot 515 (about 1948) | President's office, dark vertical panelling | President's office finishes |
| e-Archives puhistphot 278 (1940) | Elliott's office, dark wood bookshelves | built-in bookcases |
| e-Archives puhistphot 291 / 292 (1944) | an office: light plaster walls, dark stained door with architrave casing | office doors, casings, wall colour |
| e-Archives pada 195 (1943) | portico stair top and column plinths | portico floor level |
| e-Archives pada 408 (2008) | provost's office (little room detail) | corroboration only |
| Purdue news 2025 (dossier) | building houses the President's Office and the Board of Trustees office | room functions |
| GIS footprint levels | G / F01 / F02 / F03 / R attributes | floor levels |
| 2019 rear Street View (dossier) | rear stair windows, rear door, blinds | secondary stairs, blinds |

All e-Archives images are analysis-only (rights not cleared) and stay in the cache folder; see `audit/hovde_hall/second_pass/reference_index.json`.
