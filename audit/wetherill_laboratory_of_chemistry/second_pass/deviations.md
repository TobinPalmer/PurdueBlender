# Wetherill Laboratory of Chemistry: deviations from the evidence (second pass)

Places where the model knowingly differs from the research, or where a position is an estimate.
Builder lines are in `audit/wetherill_laboratory_of_chemistry/second_pass/tools/builder_src/`. Research files
(owned by the research lead since 17:37Z, brief 1.7) are in `research/second_pass/buildings/wetherill_laboratory_of_chemistry/`.
State: the r01 asset (session started 22:25Z) and the r02 builder (commit a116f915). Rows marked
**r02 candidate** are planned changes; when one is built, its row moves to the change log.

## A. Deliberate deviations (kept)

| # | Model | Evidence | Why the model differs |
| --- | --- | --- | --- |
| A1 | Lobby (2S01) side walls at x = +-4.95 (`p6b_interior_spaces.py:74` `LOBBY_W`) | Plan lobby x -4.2..4.4 (`research_notes.md:111`); vestibule 185A x -4.4..+4.4 (`interior_layout.md:94`) | Walls on the portico pilaster centres, so they meet the facade at piers, not mid-window. The 0.55 m shift is within the plan's +-0.6 m georeference accuracy (`interior_layout.md:36`), as `interior_layout.md:59` also records. |
| A2 | Head of the two side flights / north edge of the 2S01 void at y -23.6 (`p6b_interior_spaces.py:77` `LOBBY_TOP`) | Side flights y -27.2..-23.0, void closed at y ~-23.0 (`interior_layout.md:96`) | 0.6 m, at the limit of the plan accuracy. Not changed. |
| A3 | **Resolved in r03:** SE stair S7 (`1S02`) now has a dedicated at-grade east terrazzo entrance landing (`x 36.6..38.023, FFL -0.60`) and straight 18-riser CAD flight rising west to Floor 2 (`wthr_floorplan_1.jpg`), switching back on Floors 2–4. | SE stair `1S02` exits at grade through the double-leaf limestone/lantern East door at `Col E-3` (`y ~ -19.0 m`) (`sources/east_door_1s02_and_east_facade_1411.jpg`, `wthr_floorplan_1.jpg`). | Matches CAD Floor 1 plan directly. |
| A4 | Basement not modelled | Basement documented on `wthr_floorplan_b.jpg` (`interior_layout.md:115-120`) | Brief 1.5 ground rule: the asset stops at the 1st-floor slab (lowest z -0.62). |
| A5 | Brown connector: abutment stub only (`p3b_faces.py:301-312`) | Connector outside the ring (`change_log.md:52-53, 108`; audit `discrepancy_checklist.md:20`) | Brown is a separate asset. |
| A6 | Room 281 (West Study Lounge) runs from the lobby portal west only to the S2_1 partition at x -17.555 (finishes to x -17.48); the S2_2/S2_3 partition (x -13.837) is removed on floor 2 (`p6a` `suite_lines`, `p6c3` `build_labs`) | 281 is x -20..-4.4 (`interior_layout.md:102`) | The west end (x -20..-17.6) is not visible in any photo; `leighty_commons_3.jpg` ends at the wing south wall. Keeps the floor-2 suite grid. |
| A7 | Booths in 2H01 at x 6.0..9.8 | x +5.6..+9.3 (`interior_layout.md:103`) | Leaves the wall beside the WTHR 200 east door free for the "LECTURE ROOM 200" plaque (`p6b_interior_spaces.py:82`, plaque at x 5.8). |
| A8 | Periodic-table print in 281: 3x3 tiles C H Es / Mg I S / Ti Ra Y (`p6b2_commons_west.py:45`) | `interior_layout.md:99` says "4x4" | Read directly from the close-up `leighty_commons_3.jpg` (my crop of the print, viewed 2026-12-07: 3 columns x 3 rows, C cyan, H grey, Es orange / Mg lime, I and S green / Ti pink, Ra lime, Y pink; spells CHEMISTRY). The photo wins. |
| A9 | South-west wing: 7 window columns at 3.17 m (`p3b_faces.py:65`); names on the 5 western spandrels (WILLSTATTER, VAN'T HOFF, LEWIS, LAVOISIER, GOMBERG), the 2 panels nearest the pavilion plain (`p3b_faces.py:67-71`) | The research lead's proof sheet `sources/south_west_wing_5_names_proof.jpg` is titled "VERIFIED RR10 CORRECTION: South-West Wing has 7 Window Columns at ~3.17 m pitch": panel A `oep_wthr_southwest_view.jpg` shows 7 columns, panel B the 1955 archive photo, panel D `wthr_floorplan_3.jpg` 5 + 2 windows; SW-6/SW-7 are hidden by the pavilion in `purdue_front.jpg`, "leave blank" | Research README.md:173-175, research `discrepancy_checklist.md:9` and `interior_layout.md:126` still say 5 columns at ~4.6 m and zero blank panels. That contradicts the newer RR10 sheet; the model follows the sheet (photos + plan). Asked the research lead to reconcile (RESEARCH REQUEST 11). |
| A10 | West grade exit at stair 1S05 not modelled | Exit at s ~35.5 m from the SW corner, y ~+6.0..+8.5 (research README.md:212) | r02 candidate (door in the west face between the window columns at s 33.2 and 37.6, `p3b_faces.py:99`). |

## B. Estimates (no measured evidence; positions read from photos)

| # | Item | Basis |
| --- | --- | --- |
| B1 | 281 lounge furniture, finishes, drums, light bars, soffit (`p6b2_commons_west.py` header, lines 1-40) | `leighty_commons_1.jpg`, `leighty_commons_3.jpg`; every position is an estimate |
| B2 | Portal head 2.6 m above the 2nd floor; west parapet cap 1.20-1.24, reeded glass to 1.45, rail 1.45-1.48 (`p6b_interior_spaces.py:80`) | `leighty_commons_1.jpg` (head fascia and band read against the 0.95 m counter) |
| B3 | Lobby finishes (marble, coffer, cove light, 8 pendants), molecule sculpture position, bust positions, display wall size | `audit/wetherill_lab/reference_commons.jpg`, `leighty_commons_1..6.jpg`, `interior_layout.md:95-103` |
| B4 | Lab fit-out kit, offices, corridor trim, notice boards | Typical for the type (`p6c1_lab_kit.py:8`, `p6c3_rooms_corridors.py:166`); no corridor or lab photos of WTHR were found (`interior_layout.md:113`) |
| B5 | Floors 1, 3, 4, 5 partitions | CAD sheets `wthr_floorplan_1..5` as summarised in `interior_layout.md:62-80`; room uses estimated |

## C. Known gaps still open (r02 candidates, in priority order)

| # | Model now | Evidence | Plan |
| --- | --- | --- | --- |
| C1 | WTHR 200: 16 seat rows + cross aisle (`p6b_interior_spaces.py:83`), ceiling 8.8 (`:339-342`), no balcony | 18 rows A-R in 3 sections, 4-row Balcony 300 entered at +6.6 from 3H01, ceiling ~10.0-10.4 (`interior_layout.md:85-88`; research `discrepancy_checklist.md:16`) | Rebuild the rake to 18 rows, add the balcony, raise the ceiling |
| C2 | Flat table rooms: WTHR 120 under the east court, one room under the west court (`p6b_interior_spaces.py:369-382`) | WTHR 104 (9 tiered rows) under the east court, 121/120 north of it; WTHR 160 (8 rows, north) + 172 (12 rows, south) under the west court (`interior_layout.md:67-68`) | Tiered rooms 104, 160, 172 |
| C3 | SW stair omitted (its west mid-landing would show in the s 8.9 west window column, `HANDOFF.md:20`) | SW stair x -38.3..-33.0, y -20.0..-17.5, floors 1-4; keep the mid-landing back from the glass or behind the sash meeting rail (`interior_layout.md:79`) | Mid-landings at +4.6 / +8.6 sit at the row C / B meeting rails |
| C4 | Court windows on one rhythm, about 3.1 m on every wall (`p5_cornice_roof_courts.py:152-163`); floors per court in `COURTS` (`:22-26`) | Per-wall counts: W court 4 N / 4 W / 4 S / 1 E; E court 6 N (F2-4) / 4 E (2 on F5) / 4 S / 0 W; hall well F4 5 N / 5 S / 2 W / 2 E, F5 3 N / 5 S (`interior_layout.md:30-32`) | Per-wall schedules |
| C5 | Floor 3/4 pavilion: lab suites | Mellon Library 301/301D (x -20.5..+14.5) with an internal stair to 482/401 (`interior_layout.md:73, 76`) | Library fit-out behind the pavilion windows |
| C6 | Connector stub solid from grade (`p3b_faces.py:303`) | Bridge on floors 2-4 over an open breezeway with the accessible double door and 4 windows (research README.md:203-206) | Open the 1st floor under the stub |
| C7 | Roof: first-pass units re-levelled (`change_log.md:56`) | Overruns x -14..-9.5 and 9.5..14.5, y -16.6..-11, z ~20-21; NE penthouse z ~22; stack rows (research README.md:218) | Add overruns and stack rows |
