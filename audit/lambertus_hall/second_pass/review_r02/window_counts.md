# Lambertus Hall r02 — window / opening counts, reference vs model

Reviewer: independent second-pass visual review agent (primary review, r02, sha `74f6708a…1334`).

Frame: asset metres, +X east, +Y north. Floors: L1 0.0, L2 4.40, L3 8.40, L4 12.40, L5 16.20 (model slab tops).

## How the counts were measured

- **Reference.** BSA floor plans B–F (`bsa_plan_B..F`, calibrated crops `cs_east_C` 43.65 px/m, `cs_eastM_BDEF` 38 px/m,
  `cs_westMS_D` 43.7 px/m, `cs_westN_BCDEF` 58.3 px/m, `cs_plans_BCD/EFA` 14.59 px/m, `zoom_north_walls` ~58.7 px/m).
  I measured each opening with a grey-run profile along the glazing line (`cache/.../scripts/wall_profile.py`), and
  cross-checked the photos (`purdue_dedication_2023` crops `zoom_bays_count`, `zoom_Sbay_x2`, `zoom_L1_store`;
  `ennead_ext_0007`, `ennead_0007_vertical_scale`; `purdue_leed_2023_ext`; Google pano `C01` for the north face).
- **Model.** Ray-cast lite inventory of the cache copy (`cache/.../inspect/lites.txt`, 96 openings), plus vertical ray
  profiles (`inspect/vlines.json`), confirmed in my own renders (`renders/own/elev/*`, `renders/own/ext/*`).
- Plan module: every plan opening on N/E is one **1.52 m (5'-0")** lite pair; west mullion ticks are every ~1.52 m.

## East face (no photo; plans B–F = only evidence for positions, heights estimated)

| Segment / floor | Reference (plans) | Model r02 | Verdict |
| --- | --- | --- | --- |
| East S (x≈21.3), L1–L5 | 6 per floor = 30; each 1.51–1.58 m; **paired**: centre spacing alternates 2.78 / 3.35 m; solid piers alternate 1.2 / 1.8 m. y −16.6..−18.2, −19.4..−21.0, −22.8..−24.3, −25.5..−27.1, −28.9..−30.4, −31.7..−33.2 | 6 per floor = 30 ✓; each **2.10 m** (+38 %), 2 lites; spacing near-uniform 3.0–3.3 m; piers 0.9–1.2 m. y −15.70..−17.80, −19.00..−21.10, −22.15..−24.25, −25.35..−27.45, −28.55..−30.65, −31.55..−33.65 | count ✓, width ✗, rhythm ✗ (pairing lost; glass/wall ratio 0.70 vs 0.55) |
| East M (x≈21.75), L1 | **1 window** (y 5.68–7.28, 1.53 m) + personnel door (y≈0.9–1.6) + overhead door (y≈−3.1..0.5) under a canopy (x 22–24.4, y −3.8..2.5); rooms at y 3–5 and −7.7..−10 are windowless | **3 windows** (y −8.9..−7.1, 3.2..5.0, 6.3..8.2; 1.8–1.9 m) + personnel door (y≈1.0, z 0–2.17) + panelled overhead door (y≈−1.3, z 0–3.39) + canopy (z 4.11–4.39, to x 24.65) (`inspect/vlines.json`) | door / overhead door / canopy ✓; ✗ **+2 windows** at L1 (y −8.9..−7.1 and 3.2..5.0) |
| East M, L2–L5 | 6 per floor = 24; 1.51–1.55 m; paired (centre spacing 2.75 / 3.35 m). y 5.7..7.25, 2.95..4.5, −0.4..1.15, −3.2..−1.6, −6.5..−5.0, −9.3..−7.75 | 6 per floor = 24 ✓; **2.00 m** (+31 %); spacing 2.9–3.25 m (uniform); N windows shifted 0.4–0.85 m north. y 6.3–8.3, 3.1–5.1, −0.15–1.85, −3.3..−1.3, −6.2..−4.2, −9.2..−7.2 | count ✓, width ✗, rhythm ✗ |
| East N (x≈20.4), L1–L5 | 4 per floor = 20; 1.52 m each, paired (2.75 / 3.40 / 2.73 m). y 14.75..16.3, 17.5..19.0, 20.85..22.45, 23.6..25.2 | 4 per floor = 20 ✓; **unequal widths 2.1 / 2.3 / 1.7 / 2.0 m**. y 14.5–16.6, 17.5–19.8, 21.0–22.7, 23.6–25.6 | count ✓, width ✗ (irregular), rhythm ✗ |
| NE stair (x≈20.4), L1 | ~1.44 m opening y 29.35..30.8 (door at grade, plan B) | door at y≈31.2, z 0–2.17 (`inspect/vlines.json`) | ✓ (position within ~0.5 m) |
| NE stair, L2–L5 | 1 window per floor, y ≈29.6..31.7 (C/D; weak on E/F) | 1 per floor, y 30.0–31.8 (1.8 m) | ✓ |
| East notches (S y −14.48..−10.45, N y 9.40..13.42) | plan B/C: notch back wall at x≈18.75–18.9, alcove glazing; plan C L2 void wall solid at x≈17.1 | glass plane at **x 18.43 / 18.34** (0.42–0.45 m west of the plan line), 4 lites, z 0.3–19.6 | position ✗ (modeler-acknowledged); heights unverifiable |

## West face (photos from the SW + plans)

| Segment / floor | Reference | Model r02 | Verdict |
| --- | --- | --- | --- |
| S bay, L2–L4 tall glazing | plans C/D/E ticks at y −15.48, −17.12, −18.6, −20.13, [−21.65], −23.18, −24.72, −26.22 → **7 lites**, 10.74 m; photo `zoom_bays_count` right panel / `zoom_Sbay_x2` ~6 interior mullions → 7 lites | **8 lites** (1.41 m), y −26.70..−15.40 = **11.30 m** | ✗ **+1 lite**, bay 0.5 m too long at its S end |
| S bay, L5 ribbon | plan F: 7 lites | **8 lites** | ✗ +1 lite |
| M bay, L2–L4 | ticks 8.40, 6.88, 5.38, 3.83, [2.3], 0.78, −0.75, −2.24 → 7 lites (10.64 m) | 7 lites, y −2.40..8.30 (10.70 m) | ✓ |
| M bay, L5 ribbon | plan F: 7 | 7 | ✓ |
| N bay, L2–L4 | ticks 32.27 … 21.6 → 7 lites (10.67 m) | 7 lites, y 21.50..32.40 (10.90 m) | ✓ |
| N bay, L5 ribbon | plan F: 7 | 7 | ✓ |
| L1 storefront (each bay) | photo `zoom_L1_store` / `zoom_bays_count`: ~5–6 lites × 3 panes, heavy head transom; plan B ticks too sparse | 5 lites per bay | count uncertain → **not scored** |
| West notches (S y −14.55..−10.53, N y 9.33..13.34) | photo `zoom_bays_count` (right panel, left strip): dark glazing on the notch back wall from grade to near the parapet; plans: notch glazing on each floor | 3 lites, z 0.3–19.6 (full height) | ✓ (consistent with the photo; HANDOFF's "double-height L1–L2" wording is not what the model or photo shows) |

## North face (plans + Google pano C01 at ~98 m; no close photo)

| Segment / floor | Reference | Model r02 | Verdict |
| --- | --- | --- | --- |
| Band x −2.3..8.35, L3–L5 | plans D/E/F: 7 lites per floor (glazing line x −2.3..8.35); C01: one tall multi-lite band above the NW projection | 7 lites per floor ✓ (x −2.30..8.33). Vertical profile: L3 glass z 9.07–10.71, spandrel panel 10.79–12.99, L4 glass 13.07–14.93, **brick band z 15.01–16.55**, L5 ribbon 16.63–19.05 | count ✓; **brick band ✗**: C01 shows one continuous glazed field from the projection top (~9.1 m) to ~19–19.8 m with no brick stripe (a 1.54 m band would be ~7.5 px tall in the pano and is absent; medium confidence) |
| Slot x 12.7..15.65, L1–L5 | plans B–F: glazing x 12.7..15.65 on every floor; C01 shows **separate punched windows with brick between floors** | 2 lites wide, x 12.60..15.75; **continuous curtain-wall slot**, glass z 0.07–19.53 with only 0.48 m spandrel panels at the slabs (z 4.01–4.49, 8.01–8.49, 12.01–12.49, 15.81–16.29) | position ✓; treatment ✗: C01 (registered to ±3 px: predicted px 747–757, observed 744–756) shows separate ~1.9 m punched windows with ~2 m of brick between floors |
| NW projection (meeting room), L1–L2 | plan B: room x≈−2.0..2.6 north of the main wall; C01: light-grey framed two-storey volume with dark glass | x −1.90..2.20, 3 lites × 4 rows, glass z 0.5–7.73; brick walls and brick parapet z 7.81–8.89, coping 8.91–8.97 | count unverifiable (no close photo); finish ✗ (low–medium confidence): C01 reads as a light-grey framed box, the model is brick-framed |
| Vestibule (double doors) | plan B: double doors x≈2.6..8.2 | x 2.42..6.90 glazed doors + airlock box x 7.04..8.10 | ✓ plausible |
| Rest of N wall (x 8.35..12.6, 15.75..20.4) | solid on all plans | solid brick | ✓ |

## South face

Party wall against Dudley Hall's hinge (GIS FID 432 strip y −34.1..−38.7): no exterior facade, no openings expected.
Model: plain brick. ✓ (not scored as a facade).

## Totals (L1–L5, exterior openings counted as windows)

| Face | Reference | Model | Difference |
| --- | ---: | ---: | --- |
| East (S 30 + M 25 + N 20 + stair 4) | 79 | 81 | +2 (east M L1) |
| West tall-bay lites L2–L4 (S+M+N) | 21 | 22 | +1 (S bay) |
| West L5 ribbon lites | 21 | 22 | +1 (S bay) |
| North band lites L3–L5 | 21 | 21 | 0 |
