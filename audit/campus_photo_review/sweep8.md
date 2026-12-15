# One-pass building and interaction review · 15 December 2026

The sweep covers [48 previously untouched buildings and two incomplete reviews](pass7.md). The local goal is **at least 8.8 exterior and 8.8 interior**. The campus benchmark remains 9.0 on both sides.

| Outcome | Buildings |
|---|---:|
| Already at 8.8 on both sides, interaction checks only | 13 |
| Newly at 8.8 on both sides | 2 |
| Improved assets still below the sweep goal | 33 |
| Revised but insufficient photographic evidence for scores | 2 |

Each of the 37 changed libraries received one review. No follow-up attempts are queued. Sigma Chi and the Purdue Crew Boathouse crossed the threshold. The other changes mainly address blank walls, room identity and interactive furnishings. The wall displays are reconstructions. No score was awarded for target counts, geometry counts or successful exports.

## What was tested

All 50 files were scanned in Blender 5.3.1. Reopened the 37 saved revisions with automatic scripts disabled, validated mesh copies and dependencies, checked file hashes before and after, and reviewed exterior, interior, close-up and cutaway views. The Workbench cutaway uses the height recorded in each test file. The input wall and revised wall use the same camera. Compare finish colors using the Cycles views. Historic photographs, aerials and contextual sources have different coverage and cannot verify all current rooms.

For each new target, [check_sweep8.py](../../scripts/game/check_sweep8.py) checks nine direct picking rays and 54 vertical samples from 0.8 to 1.3 metres off the wall. All 333 rays and 1,998 floor and headroom samples passed. These tests cover only the interaction area. Run with Blender 5.3.1 in background mode from the project root with factory settings and automatic scripts disabled. The [builder](../../scripts/photo_upgrades/sweep8.py) uses [measured wall positions](../../scripts/photo_upgrades/sweep8.json) and the source hashes from commit `b3aefbfa`.

The group had **37 authored targets and 1,961 surface points** in the runtime check. TREC, the Fire Department, West Lafayette Junior-Senior High School and Pete Dye Clubhouse had no usable targets. The catalog and mismatch checks still ran for them. Checking each target does not verify that a player can reach every area.

Across campus, 2,380 authored nodes passed the glTF test. The local runtime exercised 31,335 additional surface points. The existing Union, WALC and Krannert door tests, Beering seat checks, CoRec hoop checks, Slayter piano checks and Union Club Hotel lamp checks also passed. The [readiness snapshot](../../game/readiness.json) counts 224 libraries with partial coverage, 16 without targets and zero verified for full gameplay. Surface scans used a scratch directory so unfinished prototype files stayed intact. See the [test definitions and limitations](../../game/README.md#full-game-readiness).

## Results

Scores are exterior / interior. Tested targets include both authored and prototype surface points.

| ID | Building | Before | After | Tested targets | Outcome |
|---:|---|---|---|---:|---|
| 161 | [Animal Holding Facility](revisions/161/sweep8/README.md) | 8.3 / 8.5 | 8.3 / 8.5 | 14 | Below |
| 162 | [Smalley Center](revisions/162/sweep8/README.md) | 8.7 / 8.4 | 8.7 / 8.5 | 137 | Below |
| 167 | Turf Recreation Exercise Center (TREC) | 9.1 / 8.9 | 9.1 / 8.9 | 0 | Already met |
| 168 | Animal Disease Diagnostic Laboratory | 9.1 / 8.8 | 9.1 / 8.8 | 93 | Already met |
| 170 | [Veterinary Medicine Isolation Facility](revisions/170/sweep8/README.md) | 8.6 / 9.1 | 8.7 / 9.1 | 5 | Below |
| 171 | [Gemini Cooperative](revisions/171/sweep8/README.md) | 8.8 / 8.4 | 8.8 / 8.5 | 46 | Below |
| 172 | Bindley Bioscience Center | 9.1 / 8.8 | 9.1 / 8.8 | 73 | Already met |
| 173 | Purdue Fire Department | 9.1 / 8.9 | 9.1 / 8.9 | 0 | Already met |
| 176 | [Sigma Chi](revisions/176/sweep8/README.md) | 8.7 / 8.9 | 8.8 / 8.9 | 1 | Newly met |
| 177 | [Marwood Cooperative](revisions/177/sweep8/README.md) | 9.3 / 8.6 | 9.3 / 8.6 | 15 | Below |
| 178 | Beta Theta Pi | 8.8 / 9.0 | 8.8 / 9.0 | 26 | Already met |
| 180 | Flex Lab | 9.1 / 8.9 | 9.1 / 8.9 | 485 | Already met |
| 182 | [Phi Kappa Sigma](revisions/182/sweep8/README.md) | 8.9 / 8.7 | 8.9 / 8.7 | 57 | Below |
| 183 | West Lafayette Junior-Senior High School | 9.1 / 8.9 | 9.1 / 8.9 | 0 | Already met |
| 184 | [Utility Plant Office Facility](revisions/184/sweep8/README.md) | 8.3 / 8.5 | 8.3 / 8.5 | 59 | Below |
| 186 | Sigma Alpha Epsilon | 9.1 / 8.9 | 9.1 / 8.9 | 44 | Already met |
| 187 | [Kappa Delta Rho](revisions/187/sweep8/README.md) | 9.2 / 8.7 | 9.2 / 8.7 | 8 | Below |
| 189 | [Purdue Village Administration Building](revisions/189/sweep8/README.md) | 8.4 / 8.6 | 8.4 / 8.6 | 1 | Below |
| 194 | [Delta Delta Delta](revisions/194/sweep8/README.md) | 8.5 / 8.4 | 8.5 / 8.4 | 28 | Below |
| 195 | [Delta Zeta](revisions/195/sweep8/README.md) | 9.0 / 8.4 | 9.0 / 8.4 | 17 | Below |
| 197 | [Niswonger Aviation Tech](revisions/197/sweep8/README.md) | 9.1 / 8.6 | 9.1 / 8.6 | 1 | Below |
| 199 | Sigma Nu | 9.2 / 8.9 | 9.2 / 8.9 | 10 | Already met |
| 200 | [Alpha Phi](revisions/200/sweep8/README.md) | 8.5 / 8.4 | 8.5 / 8.5 | 2 | Below |
| 202 | [Alpha Chi Omega](revisions/202/sweep8/README.md) | 8.9 / 8.4 | 8.9 / 8.5 | 15 | Below |
| 204 | [Chi Psi](revisions/204/sweep8/README.md) | 9.0 / 8.5 | 9.0 / 8.6 | 1 | Below |
| 206 | [Fairway Cooperative](revisions/206/sweep8/README.md) | 9.0 / 8.4 | 9.0 / 8.5 | 98 | Below |
| 207 | [Northwest Chiller Plant](revisions/207/sweep8/README.md) | 9.0 / 8.5 | 9.0 / 8.5 | 2 | Below |
| 210 | [Alpha Epsilon Pi](revisions/210/sweep8/README.md) | 9.1 / 8.5 | 9.1 / 8.5 | 52 | Below |
| 211 | Circle Pines | 9.1 / 8.8 | 9.1 / 8.8 | 110 | Already met |
| 212 | [Gamma Phi Beta](revisions/212/sweep8/README.md) | 9.1 / 8.6 | 9.1 / 8.7 | 75 | Below |
| 213 | [Phi Kappa Tau](revisions/213/sweep8/README.md) | 9.2 / 8.6 | 9.2 / 8.7 | 15 | Below |
| 216 | [Evans Scholars House](revisions/216/sweep8/README.md) | 8.9 / 8.6 | 8.9 / 8.6 | 12 | Below |
| 217 | Pete Dye Clubhouse | 9.2 / 8.8 | 9.2 / 8.8 | 0 | Already met |
| 219 | [Purdue Center for Regional Development (Schowe House)](revisions/219/sweep8/README.md) | 8.8 / 8.5 | 8.8 / 8.6 | 57 | Below |
| 220 | [Theta Chi](revisions/220/sweep8/README.md) | 8.9 / 8.4 | 8.9 / 8.5 | 25 | Below |
| 221 | [Zeta Beta Tau](revisions/221/sweep8/README.md) | 9.1 / 8.7 | 9.1 / 8.7 | 93 | Below |
| 222 | [Purdue University Daniel Turf Center](revisions/222/sweep8/README.md) | 9.0 / 8.6 | 9.0 / 8.7 | 82 | Below |
| 223 | Joyful Journeys | 8.8 / 9.0 | 8.8 / 9.0 | 5 | Already met |
| 224 | [Zundo Family Dentistry](revisions/224/sweep8/README.md) | 8.5 / 8.5 | 8.5 / 8.5 | 9 | Below |
| 225 | [Riverside Covenant Church](revisions/225/sweep8/README.md) | 8.9 / 8.5 | 8.9 / 8.6 | 40 | Below |
| 226 | [The Caretaker’s Cottage](revisions/226/sweep8/README.md) | 8.5 / 8.8 | 8.5 / 8.8 | 2 | Below |
| 227 | [Provenance Apartments 005](revisions/227/sweep8/README.md) | 8.5 / 8.7 | 8.5 / 8.7 | 28 | Below |
| 228 | [Family Express](revisions/228/sweep8/README.md) | 8.9 / 8.6 | 8.9 / 8.7 | 22 | Below |
| 229 | West Lafayette Intermediate School | 9.2 / 8.9 | 9.2 / 8.9 | 34 | Already met |
| 230 | [Village Bottle Shoppe](revisions/230/sweep8/README.md) | 9.2 / 8.6 | 9.2 / 8.7 | 2 | Below |
| 231 | [Horizon Bank](revisions/231/sweep8/README.md) | 9.0 / 8.4 | 9.0 / 8.5 | 21 | Below |
| 808 | [ADM Agricultural Innovation Center](revisions/808/sweep8/README.md) | 8.1 / 8.5 | 8.1 / 8.5 | 73 | Below |
| 811 | [Purdue Crew Boathouse](revisions/811/sweep8/README.md) | 8.7 / 8.9 | 8.8 / 8.9 | 1 | Newly met |
| 807 | [Well House No. 9](revisions/807/sweep8/README.md) | Incomplete | Incomplete | 1 | Evidence gap |
| 810 | [Transportation Service Wash Facility](revisions/810/sweep8/README.md) | Incomplete | Incomplete | 1 | Evidence gap |
