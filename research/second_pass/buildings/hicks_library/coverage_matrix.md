# Hicks Library: coverage matrix (second pass, exterior-only)

Updated 2026-12-07 (research lead pass). Source IDs refer to `audit/hicks_library/second_pass/reference_index.json`.
Legend: **D** direct view of the feature, **P** partial or oblique view, **M** measured (LiDAR, GIS, or calibrated wall homography / camera fit), **C** corroborating interior/plan/text context, blank = not covered.

## Faces and features × sources

| Face / feature | WILCOX15_NE (2015, 1920px) | LIB17_WEST (2017, 1200px) | EA205_N (1982, 1800px) | EA150_S / EA198_SE / EA146_S (1982) | EA151_W / EA203 (1982) | EA147_149_FOYER (1982) | ESRI_Z20_Z21 (2023) | LIDAR18 / GIS_FID197 | HIKS_EES_2026 / BOT_CHE_2025 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **North face:** upper brick wall, soldier lintel, control joints (`x = -8.57, +8.50`), 0 slots (NE & NW verified) | D / M | | D / M | | | | C | M | |
| **North recess:** 2× 1.42 m full-depth piers (`x ≈ -4.48..-3.06, +2.99..+4.41`), `3 \| 4 \| 3` fixed window bays on ~0.66 m brick knee wall, **0 doors**, ~0.75–0.80 m setback | P / M (Pier 1, E & centre windows, lawn) | | D / M (all 3 groups, 4 centre bays, knee wall, both piers) | | | C (3-bay E & W end windows over stairs; no N door) | D (unbroken turf in N shadow, no walk) | M (notch 17.17 m) | C ("two entrances open" of 3 total: E, W, S) |
| **East face:** upper brick wall, soldier lintels, control joints (`y ≈ -5.95, -3.61, -2.72, +4.75`), SE slot (`y -5.95..-3.61`) | D / M | | | P (EA198: E slot, soldier head) | | | C | M | |
| **East recess:** ~0.75–0.80 m setback, S-end double door pair (`y ≈ -2.42..-0.50`, yellow sign) + 4 equal fixed bays N | D / M | | | | | C (EA149: E double door at S end) | D (walk `y -2.5..4.9`) | M (notch 7.18 m) | C |
| **South face:** upper brick wall, soldier lintels, control joints (`x ≈ ±5.25..5.55, ±11.20..11.35`), 2 slots (`x ≈ -11.19..-5.84` & `+5.56..+11.11`) | | | | D / M (EA150 frontal, EA198 SSE, EA146 colour) | P (EA151 raking) | | C | M | |
| **South recess:** `2 fixed bays \| central double door pair with transom (x ≈ -0.96..+0.96) \| 2 fixed bays` | | | | D / M (EA150 & EA198 shadow-lifted zooms) | | | D (central walk) | M (notch 7.09 m) | C |
| **West face:** upper brick wall, soldier lintels, control joints (`y ≈ -5.81, -2.70, +4.68`), SW slot (`y ≈ -5.81..-3.03`), 0 NW slot | | D / M (post-2013 modern!) | | | D / M (EA151, EA203) | | C | M | |
| **West recess:** ~0.75 m setback, S-end double door pair (`y ≈ -2.41..-0.49`) + 4 equal fixed bays (~1.17 m) N on ~0.66 m brick + soldier-cap knee wall | | D / M (post-2013 modern!) | | | D (EA151) | C (EA147: W double door at S end) | D (walk `y -2.3..-0.6`) | M (notch 7.08 m) | C |
| **Four corner berms:** variegated buff/orange-brown pavers, dark recessed joints, hip bands, toe curb, stone toe caps, continuous sloped paver sills inside the 4 slots | D (NE, SE cheek) | D (NW, SW, W slot sill) | D (NE, NW) | D (SW, SE, S/E slot sills) | D (NW, SW) | | D (all 4) | M (heights, slopes, toes) | C (4 sloped masonry walls; 2026 work) |
| **Roof & parapet coping:** flat white membrane, no skylights, thin ~0.06 m light grey sheet-metal gravel-stop cap (`z = 4.74..4.80 m`) with ~3.0 m seams | D (thin light cap) | D (thin light metal cap + seams) | P | D (EA150: flat roof, light coping) | D | | D (white membrane to edge) | M (field 4.25 m, top 4.80 m) | |
| **Site & south boundary:** E/W/S walks, unbroken N lawn, 4 D-lawns, S stadium island (`x -3.50..+4.30, y -14.92..-12.48`), State St sunken court & round stair drum at `y ≈ -22.5..-31 m` (outside `y = -14.76` bound) | P (NE/N lawn) | D (W walk/lawn, boulder) | P (N plaza walk, gravel drip) | D (EA150/146: oval island, sunken court) | P | | D / M (`0.5 m` grid) | M (grade) | D (HIKS_EES_2026: round stair drum) |

## Remaining minor uncertainties

1. **No post-1982 photograph of the South (Mitch Daniels Blvd) face:** The S slots and `2 | double door | 2` S recess schedule are directly verified in 1982 (`EA150_S_AERIAL`, `EA198_SE`, `EA146_S_STATE`), and survival of the identical slot/recess/brick family after the 2013 renovation is confirmed on both E (`WILCOX15_NE`, 2015) and W (`LIB17_WEST`, 2017).
2. **Post-August-2026 berm finish (`D9`):** Purdue Operations notices confirm phased masonry work was scheduled through August 7, 2026, and is no longer listed under active construction in November 2026, but no post-August-2026 exterior photo or public as-built spec exists to verify whether metal coverings were installed on the four berms. The verified 2015/2017/2023 brick-paver condition is modelled and documented.
3. **South recess exact setback depth:** E (`0.73–0.80 m`), W (`~0.75 m`), and N (`~0.73–0.80 m`) recesses all measure ~3.5–4 modular bricks deep (`0.75–0.80 m`); S recess depth is estimated to match the same `~0.75–0.85 m` structural overhang family (consistent with shadow width in `EA150_S_AERIAL` and `EA198_SE`).
