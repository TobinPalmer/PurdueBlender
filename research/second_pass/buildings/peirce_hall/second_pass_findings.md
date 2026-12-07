# Peirce Hall (PRCE): second-pass findings (Rossen, exterior-only)

Mode: exterior-only (brief 1.6, user instruction 2026-12-07 01:15 EST). Interior not researched.
Local frame: asset frame of `modular/buildings/peirce_hall.blend` (X east, Y north, Z up, metres,
origin = campus XY (-115.170644, -85.321301)). Ground reference 189.87 m NAVD88 (LiDAR grade near the west face).

Labels: **M** = measured from a source (with method), **E** = estimated/inferred, **A** = assumption (no direct evidence).

## Sources used

| id | source | what it shows | use |
|---|---|---|---|
| P1 | `sources/purdue_events_facade_2022.jpg` (Purdue events page photo, 478x310) | near-frontal **west** face; PSYC left (north), CL50 right (south) | bay rhythm, rows, window types, base/coping, low-zone louvre screen |
| PS-SIGN | `../psychological_sciences/sources/psych_sciences_sign_2014_original.jpg` (Mickrine, Wikimedia Commons, CC BY-SA 3.0, 2014-04-01) | Peirce seen from the **NW** (west face + north face west segment); the PSYC dossier calls it a PSYC view (PSYC-V2) - reinterpreted here only | north-west segment bays, door with white louvre, roof vent |
| SC-SV | `../stanley_coulter_hall/sources/streetview_northwest_context_2017.png` (existing repo image; provenance in the SC dossier) | east face north group + north face east segment, from SE of SC | east bay group, middle row = real windows on the east |
| AER | Esri World Imagery crops already in the repo (CL50 / SC dossiers), lean north ~1.55 px/m | roof, south-facing walls | notch north wall bays, south wall above low zone, roof units |
| LIDAR | IndianaMap 2018 QL2 COPC tile `in2018_29951885_12` (public S3, HTTP range read), clipped to 26,506 pts: `data/lidar/in2018_29951885_12.peirce_hall_clip.laz` | heights of every roof zone | massing heights, low zone, notch, roof units |
| GIS | campus GIS PRCE ring (`audit/peirce_hall/second_pass/evidence/gis_rings_local.json`) | footprint | outer outline (kept, no regression) |

## Massing (M = LiDAR / GIS)

- Main roof membrane 10.81-10.85 m (M, LiDAR zone median); parapet / coping top 11.35-11.45 m (M) -> parapet about 0.6 m.
  First pass was too tall (coping 11.55, max 12.215).
- Main block: x -19.65..19.63, y -7.0 (west part) / -6.5 (east part)..12.71 (M, GIS + LiDAR edge).
- South projection: x -10..-3.5, y -9.0..-6.8, roof about 10.9 (M, LiDAR).
- South wing: x -3.5..3.74, y -12.7..-6.5, roof 10.84-10.88, parapet line near x -3 (11.33) (M).
- Low zone (L-shaped), x -19.65..-10 for y -12.7..-7.0 plus x -10..-3.5 for y -12.7..-9.0: flat top about 3.1 m, 3.5 m at the
  y -12.3 edge (M). In P1 its west side is a grey horizontal-louvre screen about 2.5-3 m tall next to a brick pier, with a
  diagonal handrail (M, P1). Interpreted as a one-storey screened service enclosure (E).
- Notch x 3.74..19.65, y -12.7..-6.5: grade about +0.2 m (M), low element about 0.85-0.9 m at x 6..12, y -7.25..-9.5 (M, purpose unknown).
- East areaway / depression about 1.0-1.5 m deep at x 21..23.5, y -8..9 (M). Terrain feature outside the asset; not modelled.
- Roof units: 12.3-12.84 m at x -14..-12.5, y about 9; 11.55 m at x 4..5, y 9; stack about 12.65 m at (-12, -2.25) (M, LiDAR max-z cells).
- PSYC connector (roof 12.5 m) abuts the north face at x -4.67..4.67 (M, LiDAR + GIS); that wall zone stays blank.

## West face (P1, about 15 px/m, M unless noted)

- Three groups of three bays; group centres y = 8.7, 3.2, -2.35; bay pitch 1.54 m; window width about 1.0 m.
- Ground row: double-hung windows, upper sash 3x2 lights, plain lower sash, sill about 0.25 m, head about 2.0 m.
- Middle row: blind recessed brick panels with pale stone sills, 3.7-6.6 m; south group shorter (bottom about 4.6 m).
- Top row: white 6-over-6 windows 8.4-10.0 m.
- Pale base course at grade; pale coping band at the top; no belt course visible.

## North face

- West segment (PS-SIGN): blank brick for the first 2.5-4 m from the NW corner; a three-bay group at x about -16.5/-15/-13.5
  with middle recessed panels and top windows; the bay at about -16.5 has a dark door with a white louvre above at ground level (M, oblique, +-0.5 m);
  a second group near x -9.5 is likely (E).
- Connector zone x -4.67..4.67: blank (M, abutting PSYC connector).
- East segment (SC-SV): windows at x about 17.5..13.0 (three) and 11.8..7.5 (two or three) (M, oblique, +-0.7 m) -> groups at 15.3 and 9.5 (E).

## East face (SC-SV)

- North group of three windows at y about 7.15 / 8.75 / 10.15, about 1.1 m wide, about 2 m blank to the NE corner (M, +-0.5 m).
- Middle row here is real tall windows, not blind panels (M). Ground row hidden in the photo.
- Further groups at y 3.2 and -2.35 repeat the west rhythm (A).

## South-facing walls (AER)

- Notch north wall (y -6.5): four windows at x about 6.2-11.0 (pitch about 1.6) and three framed windows at 14.0-17.3 (M, aerial, +-0.4 m).
- Main south wall above the low zone (y -7.0): three windows at x about -16.6..-12.6 (M, aerial).
- Projection, wing faces: no usable evidence -> standard bay module, sparse (A).

## Not supported / removed from the first pass

See `discrepancy_checklist.md`. Main points: the P1 facade was put on the north face; a north canopy entry and steps have no source;
generic windows on party walls; the low zone was full height; heights too high.

## Interior (not reviewed)

The asset keeps the first-pass interpretive interior (660 objects). Only items that would show outside the new walls are fixed or hidden
(logged in `audit/peirce_hall/second_pass/change_log.md`).
