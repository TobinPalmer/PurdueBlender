# Mechanical Engineering — independent second-pass visual review r01

| | |
| --- | --- |
| Building / revision | `mechanical_engineering`, r1 |
| Asset | `modular/buildings/mechanical_engineering.blend` |
| SHA-256 (verified before and after review) | `78ad49c8ba0d34ae346430ee037d0807dd3316706f4c64466d1d63f4a55185f7` |
| Score | **5.90 / 10** (unrounded sum 5.8999…; threshold 9.9, no approved exception) |
| Accepted | **No** |

The reviewer did not author r1 and did not edit or save the asset. The `.blend` was opened headless and read-only for every check. The score was set from the sources and the reviewer renders before reading the modeler's records. The modeler had proposed no score.

## Criterion scores (`evaluate.py` → `result.json`)

| Criterion | Max | Awarded |
| --- | ---: | ---: |
| Windows / openings, all elevations | 3.0 | 1.25 |
| Signature architecture | 2.5 | 1.40 |
| Proportions, wings, roof, silhouette | 2.0 | 1.65 |
| Material, colour, surface scale, depth | 1.5 | 1.00 |
| Whole-building consistency | 1.0 | 0.60 |

## Gates

| Gate | Result |
| --- | --- |
| Correct identity | pass |
| Adequate exterior reference coverage | **fail**: no current views of the Gatewood west, south and court faces, the 1929/1942 SE and SW ends, or the 1932 SE face. The 1942 NE face is covered only by 2015 photos. |
| No unresolved material exterior discrepancies | **fail**: see findings 1–5 |
| Saved file reopens | pass |
| Expected collection / export | pass |
| Portable dependencies | pass: no linked libraries. One packed orphan-era image still stores an absolute `C:\Users\Tobin\…` path. |
| No regression to footprint, orientation or scale | pass: the root and frame are unchanged. The LiDAR DSM MAE of 0.512 m (91.7 % of cells within 1 m) was reproduced by the reviewer in `rv_stats.json`. |

## What r1 gets right

- The wings are separated with LiDAR-correct heights. The roof zones match the M10 orthophoto and the M13 aerial (`strip_top_m10.jpg`, `strip_aerial_m13.jpg`).
- The 1932 mall face has the right rows: basement, water table, two tall floors and a short top floor. It also has the right bay rhythm: 3 wide bays NE of the pavilion and about 14 to its SW.
- The historic portal is in the right place.
- The Gatewood 4-bay, 3-row rhythm is correct.
- Both portal types are distinct.

## Most important findings (facade / floor / feature → required correction)

1. **Gatewood mall face, portal bay, floors 2–3.** There are no visible windows above the arch, only a floating stone sill on blank brick. M02 and M12 show 2 large floor-2 windows on a continuous stone sill and 2 floor-3 windows. **Fix:** recessed portal-bay panel with 2+2 windows; remove the covering wall box (see bug B1). Evidence: `strip_gatewood_portal_bay.jpg`, `rv_ortho_nw_gatewood.png`.
2. **Gatewood mall face, window positions around the portal.**
   - The extra window column `bay_upper` (u −20.7…−18.3) sits where the photos show a solid wide pier.
   - The SW stub (u −28.6…−26.1) has floor-2 and floor-3 windows where the photos show blank brick with the 2011 plaque.
   - The ground-floor stone blocks sit over the windows. In the photos they cap the piers between windows.
   - The glazed side entry right of the arch is missing.
3. **1932 portal pavilion, floors 1–2.** The narrow flanking windows on both sides of the portal are hidden behind the 0.18 m pavilion brick skin; only the basement slivers show. These windows are visible in the 2015 photo, M01 and M13 (`rv_close_old_portal.png`).
4. **1942/48 east entrance.** The door is fully covered by a solid stone slab. The 2015 photo shows an open stone frame with a lamp medallion over a recessed double door (`strip_east_entry_2015.jpg`).
5. **1932 SW end.** The exposed 2.3 m strip beside Gatewood is blank. M02 and M12 show a window column with a patterned panel there.
6. **Historic portal detail.**
   - The carved spring blocks and arch bands are plain.
   - The crest is a plain square, but the source shows a carved elongated octagon.
   - The lettering floats 0.11 m off its panel and casts a "double text" shadow.
   - The arch-head soffit shows flat red brick.
7. **1932 eave material.** It is modelled as dark gray metal. M01, M02 and the 2015 photo show a pale copper-patina gutter and cornice.
8. **Patterned spandrels and bay depth.** The herringbone panels read as a plain bond change. The 1932 corner bays lack the recessed panels and corbelled heads seen in the 2015 photo.
9. **Gatewood east service block, south face.** It follows every GIS digitising step, producing a sawtooth facade with a window per 1–3 m step. This is not supported by M10 or any photo. It should be verified or simplified.
10. **Unverified faces.** About half of the wall area is estimated, including the Gatewood W, S and court faces, the 1929/1942 rear and side faces, and the 1932 SE face. The Gatewood courtyard block also has 4-row band datums that do not line up with the 3-row west wing.

## Bugs / modelling errors (object · approx. local position · view)

Positions are in the 1932 frame of `volumes.json`: u along the mall facade toward NE, v toward SE, z up, in metres.

- **B1** `ME_SP_Gatewood_brick_gw`: in `gw_portal()`, the box "wall above the arch" (z 7.41–16.0, full bay width, u −25.87…−20.91, v 2.30–2.65) duplicates the 10.6–13.0 and 13.0–16.0 boxes. It buries the floor-3 window; only its sill (`ME_SP_Gatewood_stone`, z ≈10.5) is left floating on the wall. Probes at z 7.5 and 11.8 hit brick. The coincident duplicate faces total about 189 m² (`zfight_exact.json`). Views: `rv_ortho_nw_gatewood.png`, `rv_close_gw_portal.png`.
- **B2** `ME_SP_1932_North_Wing_brick_old`: the pavilion skin boxes (u ≈ 50.6–51.8 and 56.3–57.6, v 0 to −0.18, z 3.3–15.45) cover the narrow windows at u 56.9 and 51.2 on floors 1–2. Probes hit brick at 19.82 m. View: `rv_close_old_portal.png`.
- **B3** `ME_SP_1942_1948_East_Wing_stone`: the entrance "surround" is a solid box, 2.7 × 0.18 × 3.2 m, at u 69.4, v ≈ 43.4, z 0–3.2, drawn over the door glazing. A probe toward the door hits stone. View: `rv_close_1942_entry.png`.
- **B4** `ME_SP_Entrance_Name_0/1`: the text sits at v 0.32 while the name-panel face is at v 0.43, so it floats 0.11 m off the panel and produces a shadow ghost. View: `rv_close_old_portal.png`.
- **B5** `ME_SP_1932_North_Wing_brick_old` / `old_portal()`: the rectangular wall void (u ±1.4 around 54.07, top z 6.75) leaves a flat red-brick soffit visible above the fanlight, with no curved intrados through the 0.45 m recess. The reveal walls are 1 mm boxes, leaving 5 cm slots to the void edge. View: `rv_close_old_portal_m01.png`.
- **B6** All wings, `*_stone` vs `*_brick*`: each window sill top (z = sill height, depth 0 to −0.24) is coplanar with the top of the wall box under the window, so the 0.2 m reveal z-fights. Examples: 1932 at z 4.45, 1942 at z 1.7, 1929 at z 1.9 and Gatewood at z 5.4 (`zfight_exact.json`).
- **B7** Coping vs wall tops are coplanar at several levels: 1929 parapet z 13.0, 1942 z 8.4, Gatewood connector z 13.3, east block z 19.2 and the junction boxes. Visible from the aerial views.
- **B8** `ME_SP_Gatewood_stone`: the 17.4–17.6 band on the courtyard block (projection 0.08 m) sits behind the 0.12 m piers and reads as dashes. View: `rv_ortho_se_rear.png`, left half.
- **B9** `ME_SP_Gatewood_stone`: the band at z 14.85–15.15 under the mall-wing eave has no photo support. View: `rv_ortho_nw_gatewood.png`.
- **B10** `ME_SP_Gatewood_stone`: the lintel blocks (u = bay centre ± 0.75, z 4.2–4.6) are centred over the windows. They belong on the piers. View: `strip_gatewood_portal_bay.jpg`.
- **B11** `ME_SP_1942_1948_East_Wing_metal_panel`: the skylight hatches' bottoms are coplanar with the roof membrane (z 7.9), giving about 3 m² of minor coplanarity.
- **B12** File hygiene: the packed image `ME_R3_Indiana_2023_Orthophoto_FID857_Roof` keeps an absolute `C:\Users\Tobin\…` filepath. It is not exported, but should be cleared or made relative.

## Files

- `evaluate.py` → `result.json`: the scored criteria, findings, gates and uncertainties.
- `reviewer_render.py`: renders the 21 `rv_*.png` views (orthographic elevations, close-ups, obliques, roofs, top) with the same lighting as the modeler.
- `inspect_asset.py` → `inspect_asset.json`, then `zfight_exact.py` → `zfight_exact.json`. Re-running `inspect_asset.py` regenerates the large candidate file, which was deleted after use.
- `probe_checks.py` → `probe_checks.json`: ray probes for the hidden windows, the covered door, the lettering offset and dependencies.
- `rv_model_dsm.npy`, `rv_lidar.npy`, `rv_stats.json`, `rv_compare.png`: an independent re-run of the modeler's DSM and LiDAR scripts on the saved asset.
- `make_strips.py` → `strip_*.jpg`: source next to reviewer render. `src_crop_*.jpg` are crops of the dossier sources.
