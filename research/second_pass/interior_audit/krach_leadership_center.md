# Krach Leadership Center (KRCH): interior audit

**Plan fidelity 2.5/10.** The shell, outline, penthouse mass, south atrium stair and the double-height Room 260 are there. Almost nothing else inside is. All four floors use the same generic layout (a row of large equal bays to the north, repeated lounge sets to the south), with no elevator, no restrooms and none of the three enclosed stairs.

Reviewed: 2027-01-01. Grade only, nothing changed.

- Asset: `modular/buildings/krach_leadership_center.blend`, SHA-256 `8de66309867b9ada557a9e377c751d6954e36b77dfbfc29a45250db2504afed5`. The separate `massing_...krch_debcdf8.blend` was not graded.
- Method: horizontal cuts at z = 1.6, 6.2, 10.9, 15.6 and 21.0 m, plus top views clipped at each floor. Opened in Blender 5.0.1 (file was written by a newer version).
- Evidence A: Purdue's published first-floor emergency plan (`research/second_pass/buildings/krach_leadership_center/references/1st-Flor-Exits.jpg`).
- Evidence B: third-party copies of Purdue floor drawings for B and 1-5. The floor 1 layout agrees with A (some room numbers differ). Upper floors have no second source, and current as-built status is not established.

| Severity | Where | Plan shows | Saved model has |
|---|---|---|---|
| Critical | All floors | Enclosed north-core stair (S01) and east stair (S03) | Neither. Floor slabs run straight across both shafts |
| Critical | All floors, penthouse | One elevator (E01) beside the north stair | No elevator or shaft |
| Critical | Floors 1-4 | Restroom core (x59/x58/x52) with support rooms | No restrooms or support rooms |
| Critical | Floors 2-4 | Three different layouts | Near-identical repeat of one generic layout |
| High | Floor 1 | NW suite 129 (129A-D, 131, 135, 138), reception desk, large east rooms 169/169A, 169B | Equal bays about 10 m wide, each with a table or desk rows |
| High | Floor 1 | Vestibules 1H02, 1H03, 1H04; south rooms 148, 160, 164 | No vestibules or these rooms |
| High | Floor 2 | Suite 229 (A-E), 230/230A, service counter 233/235, 238, rooms 273/277/283, open 270 | None of these rooms |
| High | Floor 3 | About 30 enclosed rooms (336 suite, 329 suite, 365 suite, 366-378) | None |
| High | Floor 4 | About 25 offices (402-422, 469-492), 431 suite, 460/462, 464A/B, central desk 446 | None |
| High | South atrium stair, floors 2-4 | Long sloped opening, about x -16 to 0 m on floor 2 (scaled from the sheet) | Opening and stair only about x -12.9 to -5.6 m |
| Medium | Floors 1-4, west edge | Floor meets the angled west wall | Slab edge cuts one straight diagonal, leaving a triangular hole up to roughly 1.8 m wide along the wall |
| Medium | Floors 1-4 | Several rows of steel columns | Only a line of piers near the south wall |
| Medium | Penthouse | Stair 5S01, elevator 5E01, lobby 5H01, mechanical room 535 | Empty roof box |
| Medium | Basement | Full basement floor | Not modeled. The repo research notes say not to model below ground because of the render ground plane, so flag for that later sweep |

## What matches
- Exterior outline and orientation (model +Y is plan north).
- Penthouse position and size, over the northwest pavilion.
- Room 260 footprint and its double height through floor 3.
- A south atrium stair rising to floor 4, though undersized.

## Limits
- Plan positions are scaled from the sheets, so treat them as about 1-2 m.
- Floor heights and furniture were not graded against a source.
- A repo research note calls this asset exterior-only. The grade measures the interior against plans regardless.
