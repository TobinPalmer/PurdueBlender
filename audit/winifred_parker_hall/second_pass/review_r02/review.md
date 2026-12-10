# Winifred Parker Hall (`winifred_parker_hall`): independent review, round 2 (r02)

- **Reviewer:** verifier-pkrw-r02 (independent; did not build this asset)
- **Asset:** `modular/buildings/winifred_parker_hall.blend`
- **SHA-256:** `13e64f3a099b699941b8369e914089c037dae2377659ae57b282101e991cd9c4`. This matches `r02/fresh_open_check.json`. The renders were made after the save.
- **Scores:** exterior **7.3**, interior **8.6**, overall **7.95**. **Not accepted.**

## Gates
| Gate | Result |
|---|---|
| identity | ✅ |
| reference_coverage | ❌ The north elevation has no valid source: sv_05 shows a parking lot |
| no_unresolved_material_discrepancy | ❌ The window proportions and pattern are wrong on all elevations |
| reopen | ✅ (`gate_check.py` → `gate_check.json`) |
| collection | ✅ Scene `Building_…`, collection `Asset_…`, root at the origin, 37/37 objects |
| portability | ✅ 0 libraries, 21/21 images packed, 0 cameras, 0 fonts |
| no_footprint_regression | ✅ Bounds are unchanged from r01 |

## r01 findings: re-check
- EXT-R1-1: The monument sign is now fully in frame (fixed). The L4-L5 sky-through is gone, but those rooms are blank white boxes, so this is only partly fixed.
- INT-R1-1: The ADA door is now hinged, the window wall is tiled and a drum light was added. However, the **left stall partition was removed**, which is a regression. The int_12 doorway is fixed.
- INT-R1-2: All four text fixes check out in zoomed crops of int_01, int_03/04, int_10/12 and int_11.

## Exterior (compared against sv_01/02/03, the vpsl hero photo, the ortho image and LiDAR)
The footprint, courtyards, height, storey count, penthouses and placement of the signature elements are good. The r01 exterior score of 9.85 was too high. The main problems are in fenestration and glazing:
1. **EXT-R2-1 (major):** The windows are near-square instead of tall and narrow (~1:2). The pale limestone heads and sills are missing. The east facade is missing its paired-window couplets. The south bar has 8 bays, but sv_01 shows 9.
2. **EXT-R2-2 (major):** The glass is effectively fully transparent, so the punched windows read as open holes. The SE tower is built from wide horizontal white slabs. The photos show a pale panel frame with narrow vertical lites of blue-tinted glass.
3. **EXT-R2-3 (moderate):** The continuous storefront sunshade and clerestory band along Third St. is missing, and the west slot is too wide.
4. **EXT-R2-4 (moderate):** The brick is too light and pink. The 4F/5F limestone belt course is missing, and the coping is too heavy.
5. **EXT-R2-5 (minor):** In ext_08 the L4-L5 corner rooms are blank white boxes.
6. **EVID-R2-1 (minor):** No source shows the north elevation.

Criteria: windows 1.7/3.0, signature features 1.9/2.5, proportions/roof 1.8/2.0, materials 1.05/1.5, consistency 0.85/1.0. **Total 7.3.**

## Interior
- **INT-R2-1 (moderate):** int_08 stall regression (open left side, oversized room, blank window slab).
- **INT-R2-2 (moderate):** int_09 is a vast ~18x15 m lounge that is nearly empty and has an untextured ceiling.
- **INT-R2-3 (moderate):** The plans have empty, unpartitioned zones: the east spine on L2/L3 and several rooms on L1.
- **INT-R2-4 (minor):** int_11 has a cream slab intruding into the frame and shows only one bed in the double room. int_12 has a wall at the left edge and a clipped chair in the foreground.
- **INT-R2-5 (minor):** The market has no coolers and no POS checkout.

Good work in this revision: the Starbucks, lobby/stair, kitchen, learning studio and suite living room are coherent and well lit, and all signage text is now clean.

The specific fix for each finding is in `result.json`.
