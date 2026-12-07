STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/hovde_hall/research_report.md: initial split-research audit and ranked evidence gap list upon joining running building hovde_hall

Verified:
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building hovde_hall --status` -> inspected write-set status (`HEAD: d37e71e2`; no `review_r*` folders exist yet as modeler `1f9e9364` is rendering `r01`)
- Read `research/second_pass/buildings/hovde_hall/{README.md,second_pass_findings.md,interior_layout.md}`, `audit/hovde_hall/second_pass/{reference_index.json,coverage_matrix.md,viewpoint_log.json,discrepancy_checklist.md,change_log.md,status.json,HANDOFF.md}`, and `audit/batch3_hovde/{evidence_round13.json,REVIEW_round13_independent.md}`

Unverified:
- Gaps 1–8 below remain open pending targeted archive, Purdue web/directory, Debris yearbook, Scholer collection (`msa5`), Commons, and Flickr searches.

Skipped (out of scope):
- Re-sourcing already calibrated NE front wing/portico heights and 2018 LiDAR roof planes (counted as done per brief 1.7 joining rule)
- Editing `audit/hovde_hall/second_pass/{discrepancy_checklist.md,coverage_matrix.md,viewpoint_log.json,change_log.md,status.json,HANDOFF.md}` or running Blender (retained by modeler `1f9e9364` per handover)

Concerns:
- Shared working copy currently contains uncommitted `r01` build/render outputs (`modular/buildings/hovde_hall.blend`, `audit/hovde_hall/second_pass/r01/*`) owned by active modeler `1f9e9364`; all research commits strictly scope `--paths` to research-owned files.

---

# Ranked Evidence Gap List (`hovde_hall`, exterior and interior)

No second-pass `review_r*` exists yet (`r01` is rendering for its first primary review). Gaps below combine Modeler `RESEARCH REQUEST 1–6`, items marked estimated/low-confidence/unobtainable in the dossier and `coverage_matrix.md`, first-pass `REVIEW_round13_independent.md` notes, and open items in `audit/hovde_hall/second_pass/discrepancy_checklist.md`.

### Gap 1 — F01 Entrance Lobby and Main Staircase Interior Evidence (Modeler Request 1)
- **Face / feature:** Interior — F01 central entrance lobby (behind portico doors C2–C4) and main staircase / stair hall (currently modelled as an imperial stair in the SW rear central projection).
- **Missing or doubtful:** Zero photographs of the lobby or main stair. Floor finish (checkerboard marble, Purdue seal medallion), ceiling (9x8 coffers), wall wainscot, lighting (two ring-and-globe pendants), portrait count/placement, and main stair location and geometry are unverified estimates.
- **Where flagged:** `interior_layout.md:37-48`, `coverage_matrix.md:22-23`, `change_log.md:41-42,62`, `discrepancy_checklist.md:13`, Modeler `RESEARCH REQUEST 1`.
- **Likely score effect:** High — Interior *Signature interior spaces* (2.0 pts) and *Interior materials, ceilings and lighting* (2.0 pts), plus exterior glazing read-through behind portico doors (`Windows and openings`, 3.0 pts).

### Gap 2 — Floor Plans, Room Directory, and Executive Suite Positions (Modeler Request 2)
- **Face / feature:** Interior — All levels (`B`, `G`, `F01`, `F02`, `F03`) room layout, room numbers, evacuation/space maps, and exact floor/room numbers of the President's Office and Board of Trustees / Trustees' Room.
- **Missing or doubtful:** No floor plan, room-finder map, evacuation map, or room list located yet; Office of the Architect container lead (`archives.lib.purdue.edu/repositories/2/top_containers/4868`) was not accessed. Double-loaded corridor plan, President's suite at F02 center front, and Trustees' Room at F02 NW front wing are estimates.
- **Where flagged:** `README.md:25,118,130`, `interior_layout.md:5,20,24-34,50-58`, `coverage_matrix.md:24-26,31`, `change_log.md:58`, Modeler `RESEARCH REQUEST 2`.
- **Likely score effect:** High — Interior *Layout follows evidence* (3.0 pts), *Signature interior spaces* (2.0 pts), and `reference_coverage` gate.

### Gap 3 — SW Rear Facade: Rear Central Projection, Blank F01 Bay 4, and Stair Windows (Modeler Request 3)
- **Face / feature:** Exterior — SW rear elevation: central limestone projection and rear pediment, rear-wing bay 4 blank wall at F01, NW rear wing symmetry, and outermost rear-wing dog-leg stair windows (`z ~ 6.3–9.2 m`).
- **Missing or doubtful:** Relies on oblique/distant 2019 SE-rear and 2009 NW-rear Street View captures. Whether bay 4 at F01 is blank on both wings, exact pilaster/opening layout on the rear central projection above the Elliott connector, and sharper confirmation of the stair windows remain low-to-medium confidence.
- **Where flagged:** `README.md:37-39,54-56,78-79,101-102`, `second_pass_findings.md:58-62,112`, `coverage_matrix.md:17-18,33`, `change_log.md:30,56`, `discrepancy_checklist.md:17`, Modeler `RESEARCH REQUEST 3`.
- **Likely score effect:** Medium-High — Exterior *Windows and openings* (3.0 pts), *Signature architecture* (2.5 pts), and `reference_coverage` gate in `south` / `southwest` / `west` views.

### Gap 4 — SE End Face Direct Photograph and End-Face Bay Spacing (Modeler Request 4)
- **Face / feature:** Exterior — SE short end elevation (`u = -15.56 m`) and horizontal spacing of the 5 bays / 6 pilasters on both end faces.
- **Missing or doubtful:** SE end is obscured by foliage in the 2017 Street View oblique and is mirrored from the 1960s NW end photo (`pbuildings/604`) with estimated equal bay spacing.
- **Where flagged:** `README.md:34,54,100`, `second_pass_findings.md:100,114`, `coverage_matrix.md:14,32`, `change_log.md:19,57`, `discrepancy_checklist.md:6`, Modeler `RESEARCH REQUEST 4`.
- **Likely score effect:** Medium-High — Exterior *Windows and openings* (3.0 pts), *Signature architecture* (2.5 pts), and *Consistency across views* (1.0 pt) in `east` / `southeast` / `eye_east` views.

### Gap 5 — F03 Attic Floor Level vs. GIS Attribute and Attic Ceiling Height (Modeler Request 5)
- **Face / feature:** Interior / Exterior glazing — F03 slab level (`11.60 m` modelled behind the `10.99–12.14 m` belt course vs. GIS `F03 = 39.9 ft = 12.16 m` at the `12.14 m` F03 sill line) and attic ceiling (`13.75 m` estimate).
- **Missing or doubtful:** Documented deviation lacks an architectural section, historic building description, or F03 interior photo showing window sill height above the finished floor.
- **Where flagged:** `interior_layout.md:14-15`, `change_log.md:28,59`, `discrepancy_checklist.md:14-15`, Modeler `RESEARCH REQUEST 5`.
- **Likely score effect:** Medium — Interior *Floor levels and slabs agree with openings and floor counts* (3.0 pts) and exterior F03 glazing checks.

### Gap 6 — Portico NW Side Face and Front Pavilion Ground-Storey Coverage
- **Face / feature:** Exterior — Portico NW side face (`u = 26.28 m` loggia opening, glazed window, ground door under stair) and NE front pavilion ground floors behind shrubs.
- **Missing or doubtful:** Portico side face is attested by one ~1937–40 SE oblique (`pbuildings/601`) mirrored to NW; front pavilion ground storeys are hidden by planting and modelled in limestone after the rear pavilions.
- **Where flagged:** `second_pass_findings.md:98-99,115`, `coverage_matrix.md:12`, `discrepancy_checklist.md:5,11`.
- **Likely score effect:** Low-Medium — Exterior *Windows and openings* (3.0 pts) and *Signature architecture* (2.5 pts) in NE/NW oblique views.

### Gap 7 — Post-1960 Suite Finishes, Presidential Portraits, and Secondary Stair G->F01 Run (Modeler Request 6)
- **Face / feature:** Interior — Post-1960 photographs of the President's Office and Trustees' Room (currently from 1940–1954 b/w photos), portrait subjects/locations in lobby or corridors, and secondary stairs' `G -> F01` run (`24` straight risers estimated).
- **Missing or doubtful:** Modern finishes/lighting/renovations, specific portrait sitters, and ground-to-first secondary stair arrangement are undocumented.
- **Where flagged:** `interior_layout.md:40-41,53-57,66`, `change_log.md:41,43-44,60,62`, Modeler `RESEARCH REQUEST 6`.
- **Likely score effect:** Low-Medium — Interior *Signature interior spaces* (2.0 pts) and *Interior materials, ceilings and lighting* (2.0 pts).

### Gap 8 — Classical Relief Profiles, Elliott Connector Junction, and Open Checklist Verification
- **Face / feature:** Exterior — Exact Corinthian capital / dentil / acroterion relief profiles, SW ground/second-story Elliott Hall connector attachment boundary, and `discrepancy_checklist.md` items 1–17 and 20–23 (`open` pending `r01` build completion).
- **Missing or doubtful:** Carving profiles are photo-estimated without drawings; connector attachment details on Hovde's SW central wall are partly hidden (`discrepancy_checklist.md:18`); checklist items 1–17 and 20–23 await `r01` render verification by modeler/reviewer.
- **Where flagged:** `README.md:11,46,81,108`, `audit/batch3_hovde/REVIEW_round13_independent.md:15`, `discrepancy_checklist.md:7-29`.
- **Likely score effect:** Low-Medium — Exterior *Signature architecture* (2.5 pts) and gates `identity` / `no_unresolved_material_discrepancy`.
