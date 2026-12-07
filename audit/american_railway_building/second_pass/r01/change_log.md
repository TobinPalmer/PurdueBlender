# American Railway Building: r01 change log

| Item | Value |
| --- | --- |
| Revision | r01 (first second-pass revision) |
| Asset | `modular/buildings/american_railway_building.blend` (ZSTD-compressed, 547,744 bytes) |
| Asset SHA-256 | `fbd1abc7cfc26d5d574dfd57b5208c5e0f543494acb6b9e6dbfdff23cf6b135c` |
| Base asset | first pass, SHA-256 `27999a009409f21f6c7eead9f7749e2707831154df4a72f069fd29d47c50aa9a` (graded 8.5) |
| Builder | `modular/buildings/second_pass/build_american_railway_building_second_pass.py` (frozen copy `..._second_pass_r01.py`) |
| Fresh-open check | [fresh_open_check.json](fresh_open_check.json): scene, collection and AssetRoot present, root identity, 308 objects / 307 meshes, no linked libraries, no external images, no objects without material, bounds z 0 to 9.66 m |
| Mode | exterior-only (brief 1.6); the interior was not researched or improved |

Dev builds `1e4150833241`, `9a3f632a23e5`, `dabfeb1c691c`, `0842057f1989`, `a408e7110d32` were unreviewed checkpoints on the way to this asset (1e41508 was committed in 24c294e as a dev checkpoint).

## Portability

- Removed the linked library `//..\site\foliage_library\engineering_foliage_library.blend` and the 6 shrub instance empties that used it. The shared library file was not touched. No foliage was put back: site landscaping is not part of the review and must never hide the facade (brief 5).
- `linked_libraries` and `external_images` are both empty in the fresh-open check.

## Exterior: what changed and why

The first-pass exterior (402 objects) was removed and rebuilt from measured evidence. The 291 first-pass interior objects were kept (exterior-only rule).

| Area | r01 | Evidence (ids from reference_index.json) | Measured or estimate |
| --- | --- | --- | --- |
| Footprint | 15.855 x 8.282 m rectangle on GIS FID 107, rotation 39.37 deg; FID 110 is an equipment yard, not a wing | GIS FID 107/110, LiDAR (S07), S05 | measured |
| Height | coping top 9.66 m, roof membrane 9.05-9.25 m, cornice 7.83-8.31 m | LiDAR coping p95 9.67; S05 fit | measured |
| Long faces (SE, NW) | six round-arch windows 1.17 m wide at u 2.05 / 4.17 / 6.85 / 9.01 / 11.68 / 13.81; sill 3.48, lower bar 4.12, transom 5.37, springing 5.475; brick rowlock rings, limestone keystones (top 6.67) and impost blocks; ground windows 1.39-2.35 with soldier lintels | 2015 plans (76.7 px/m), S05 joint camera fit (rms 1.09 px) | measured (SE); NW mirrors SE (estimate, D08) |
| SE door | black aluminium double full-glass storefront door, 1.78 m wide at u 7.93 | S05, S03 | measured |
| SW entrance face | rect-arch-rect upper windows (rect 0.87 m at u 1.91 / 6.37, centre arch 1.52 m springing 5.43); incised limestone tablet AMERICAN RAILWAY ASSOCIATION BUILDING centred on the arch (u W/2 +/- 2.84, z 7.20-7.62); '1926' block over the right upper window, plain block over the left (z 6.07-6.32) | S03 fitted camera (built with the v1 SW-only fit, rms 4.07 px; checked again with the v2 refit below), S02 p.104 | measured from the fit; heights above about 5.5 m checked for proportion only (lens distortion) |
| SW door | full-lite black aluminium door 0.98 x 2.28 m in a limestone surround (jamb 0.29 m, head 0.24 m), push bar at z 0.92-0.98, small white sign on the glass, vertical pull handle, card reader, two gooseneck lights, concrete stoop with door mat | S03 fit and zoomed crops | measured (positions); fixture shapes are generic |
| SW centre arch glazing | lower panes are untinted vision glass with a white sheer curtain gathered at the right, hung just behind the frame; fanlight clear dark glass | S03 (2026) | measured (position of curtain from the photo) |
| Window frames | dark bronze, 6 cm face; frames set about 4 cm behind the brick face (was 11 cm in the r01 dev builds) | S03 zoom of the centre arch reveal | measured (approximate) |
| Glass | tall panes pale green film; fanlights clear dark; ground windows frosted mint | S05, S03 | measured (appearance) |
| Brick | running bond, 203 x 71.5 mm units, about 11 mm joints; unit colours red to dark purple-brown, light grey mortar; mean colour calibrated on three S03 brick patches (render/photo linear ratio 1.00-1.10) | S03 | measured (colour), estimate (unit spread) |
| Base | low concrete strip 0-0.20 m, open at the SW door | S01, S03 | estimate (D14) |
| Equipment yard | bronze vertical-slat fence about 2.4 m with double gate and sign on the SE side, screen fence on the NW side, concrete pad, two generic condensing units | FID 110, LiDAR 2.0-2.7 m, S05, S03 | estimate (D10) |
| Roof | light grey membrane, two small vents and a hatch, all below the coping line | aerial (S06) | estimate (positions, D15) |
| Window AC units | omitted (present in the pre-2015 photo, gone in S03) | S02, S03 | measured (current state) |

## Glazing support (counts as exterior work)

- Floor slabs re-meshed to sit inside the new walls (offset 0.395 m from the outer wall planes).
- Upper ceiling added at 6.40-6.45 m so the upper windows do not show an open roof void.
- `RAIL_FocusBooth_Seat` nudged 0.154 m to clear the new wall; 8 pendant cords added so pendant lights seen through the glass are not floating.

## Known uncertainties

- NW face has no photograph; it mirrors the SE face per the 2015 plans (D08).
- NE face details and the yard contents are estimated (D09, D10).
- Rooftop vent positions are estimated (D15).
- The SW stoop reads thinner than in S03 because the model ground is flat at z 0; the photo's ground is a little lower.
- Fixture shapes (gooseneck lights, card reader, condensing units) are generic.

## S03 camera refit (after packaging, same asset)

The first r01 `s03_crop_corner_se` comparison showed the SE face much more foreshortened than in the photo. The v1 S03 camera had been fitted on SW-face points only, so its depth along the SE face was unconstrained. `tools/fit_s03b.py` refits it with 8 SE vertical edges added: the six SE window left jambs and corner C, read from grid crops. The refit gives rms 3.04 px overall and 4.55 px on the SW points. The radial-distortion diagnostic is k1 = 0.02, which is negligible, so the camera stays pinhole.

The v2 camera is at local (-7.832, -17.383, 1.360) m, with rotation (101.66, 0.22, -18.74) deg and a 29.30 mm lens. It is stored in `research_s03_fit.json`; v1 is kept as `research_s03_fit_v1.json`.

`tools/s03_refresh.py r01` re-rendered only the S03 matched view and rebuilt the four S03 comparisons (`s03_pair`, `s03_crop_corner_se`, `s03_crop_sw_entrance`, `s03_crop_upper_sw`). It also patched `render_meta.json`. The asset and the 13 official views are unchanged. With v2, the six SE arches line up with the photo. The SW details still line up with it: tablet, 1926 block, impost blocks, door surround, lights and windows.

v2 back-projects the cornice-level corner block about 0.075 m lower than S05 does. After that offset, the builder heights agree with both photos within about 5 cm, so no geometry changed.
