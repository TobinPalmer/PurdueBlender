# Windsor Halls — second-pass review r02

- Building / asset: `massing_windsor_halls_80aeb51` (Rank 102)
- Revision reviewed: `audit/massing_windsor_halls_80aeb51/second_pass/r02/` (no change_log.md present)
- Reviewer: verifier-windsor-r02 · 2026-12-10T12:01:13Z
- Asset: `modular/buildings/massing_windsor_halls_80aeb51.blend`
- sha256 `70e0a82aebd6f6d51477a2ef1d0c52ebfc44caa497aac4d311ea0ba4faa07964`, which matches `r02/fresh_open_check.json`. All renders are timestamped after the save (blend saved 22:42:49; renders 22:43:36–22:57:46).

## Verdict

| | Score |
|---|---|
| Exterior | **7.3** |
| Interior | **8.6** |
| Overall (mean) | **7.95** |
| Accepted | **NO** |

### Exterior criteria
| Criterion | Max | Awarded |
|---|---|---|
| Windows / fenestration | 3.0 | 2.0 |
| Signature features | 2.5 | 1.6 |
| Proportions / roof | 2.0 | 1.65 |
| Materials | 1.5 | 1.2 |
| Consistency | 1.0 | 0.85 |

### Interior criteria
Spatial coherence/envelope 8.4 · Furnishing/craft 8.5 · Lighting/presentation 8.7 · Program fidelity 8.8

The exterior score is lower than r01's 8.35 because this review counted window types and bays explicitly against the hero, sv_01 and sv_04 photos. r01 did not quantify these, and the shortfalls were already present in r01.

## Gates (independent headless Blender 5.3 check, `gate_check.py`)
| Gate | Result |
|---|---|
| identity | pass (sha matches) |
| reference_coverage | pass |
| no_unresolved_material_discrepancy | **fail**: teal eave band, white window frames and oriels against the photos' limestone and dark-bronze leaded sash |
| reopen | pass |
| collection | pass: `Asset_…` collection and root at origin; 44 objects, all inside it |
| portability | pass: 0 libraries, 21 of 21 images packed, 0 cameras |
| no_footprint_regression | pass: bounds (-58.0,-65.1,0)–(55.6,79.3,20.0); r02 adds connector and apron fill |

## r01 → r02 fix status
- **EXT-R1-1: partly resolved.** The SW connector now meets Wood; the Wood annex and NE/SE aprons are flush; 3F windows now show interiors. Still open: bay windows read as white booths and the oriels are hollow.
- **EXT-R1-2: partly resolved.** Dormers are closed and the ext_01 tree is removed. The doors were changed, but to glazed double doors rather than the Tudor-arched single door. The ext_04 trees are still flat triangles.
- **INT-R1-1: mostly resolved.** Seams and the int_10 crack are gone. Remaining: int_08 jamb and daylight streak, int_09 jamb.
- **INT-R1-2: mostly resolved.** The oven, push bars, range, ADA stall and bath tile are done. The int_11 toilets are still hidden.
- **INT-R1-3: resolved.**

## Findings

### EXT-R2-1 (major): windows are single plain sashes; Wood plaza wings under-counted; garden level missing
Views: ext_01, ext_02, ext_03, ext_05, ext_10. Refs: hero, sv_01, sv_04.
1. Replace the windows with paired or tripled dark-bronze leaded casements, using a limestone mullion and a raised limestone surround with sill and head (about 0.15 m reveal).
2. Re-space Wood's plaza-facing arms to about 8 bays per floor from the central gable to the outer chimney (currently 3 in ext_01).
3. Add the partly exposed garden/basement row of small paired windows below the water table on all three halls.

### EXT-R2-2 (major): oriels are hollow flat white boxes; portals are rectangular; bay windows read as white booths
Views: ext_01, ext_02, ext_03, ext_10, int_09. Refs: sv_01, sv_04, hero.
1. Build each oriel as a 3-sided canted limestone bay:
   - stepped corbels at the base, leaded windows, carved spandrels and a coped parapet;
   - floored, ceiled and open to the lounge inside.
2. Replace each portal with a Tudor-arched limestone surround, label moulding and a single dark-oak arched door.
3. Rebuild the 1-story bays as polygonal limestone bays with leaded sash and a copper hip roof.

### EXT-R2-3 (moderate): missing wall-gables, teal eave band, short chimneys, abstract sculpture
Views: ext_01, ext_03, ext_05, ext_10. Refs: hero, sv_04, sv_07.
1. Replace the dormers and blank triangles with flush brick wall-gables that rise through the eave. Give them windows (or an oculus on the courtyard gables) and limestone coping.
2. Remove the teal fascia; use a dark gutter over a limestone-coped eave.
3. Make the chimneys tall and slender with limestone caps.
4. Replace the arch sculpture with a bronze figure group on a round pedestal.

### EXT-R2-4 (moderate): Dining Court SW wedge (~220 m² of GIS FID 66) is still lawn; Wood SW annex is undersized
Views: ext_07, ext_09. Refs: 2023 orthophoto overlay, GIS FID 66/64.
1. Fill two areas with 1-story flat-roofed brick (z 0–3.7 m):
   - the wedge between x=-21 and the diagonal (-19.6,4.5)→(-11.3,12.9)→(-3.6,21.2), about 160 m²;
   - the west lobe to (-32.4,17.4), about 57 m².
2. Extend the Wood SW annex to the FID 64 rectangle reaching Y≈-71.8 m (the model currently stops at -65.1 m).

### EXT-R2-5 (minor): flat-triangle trees and dark-blue horizon
Views: ext_04 (trees); ext_02, ext_05, ext_07, ext_08 and int_10 (blue band).
1. Use dense leaf-card canopies.
2. Give the world a neutral ground-coloured lower hemisphere, or extend the ground plane, so no blue band shows.

### INT-R2-1 (moderate): oriel lounge not inside the oriel; brick jambs; unglazed window; daylight streak
Views: int_09, int_08, int_01.
1. int_09: open the lounge into the enclosed bay with window seats, and plaster the brick jamb at x≈560.
2. int_08: the left window (x≈195–285) shows a bare brick jamb and no glass.
   - Glaze the window and plaster the reveal.
   - Restore the end-wall windows that r01 had.
   - Remove the top-left streak (x≈60–280, y≈140–250).
3. int_01: plaster the upper-left clerestory reveal (x≈118–135).

### INT-R2-2 (moderate): bath hides all toilets; student room has no storage; lobby duplicates parlor
Views: int_11, int_10, int_12.
1. int_11: add stall doors (one ajar) with visible toilets and flushometers, and re-frame so all 3 sinks show.
2. int_10: add two wardrobes against a solid wall.
3. int_12: give the Warren/Vawter lobby its own program: reception counter, brass mailbox wall, oak stair and a hall-specific plaque. It is currently a near-copy of int_06.

### INT-R2-3 (minor): craft polish
Views: int_02, int_04, int_06, int_07, int_12.
1. int_02: replace the flat food slabs with stainless hotel pans holding textured food, and add glass sneeze guards.
2. int_04: add ceiling fixtures and a hand or 3-compartment sink.
3. int_06/07/12: raise the pendant segment count.
4. int_07: remove the red block in the stair opening (top right) and fix the clipped sofa at bottom right.

## Uncertainties
- No change_log.md exists for r02; fixes were inferred from r01/r02 render comparison.
- There are no close photos of the Warren/Vawter courtyard faces or the Dining Court east facade.
- No real interior photos are archived; interiors were judged on coherence, craft and the dossier program.

## Recommended gallery (from r02)
- **Exterior:** ext_01, ext_02, ext_03, ext_06, ext_08, ext_10
- **Interior:** int_01, int_02, int_06, int_07, int_09
- **Cutaway:** plan_01
