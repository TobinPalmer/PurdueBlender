# Delon and Elizabeth Hampton Hall of Civil Engineering (`HAMP`) — Second-Pass Revision `r05` Changelog

- **Building ID:** `massing_hampton_hall_of_civil_engineering_hamp_9715f0e` (Rank 33, GIS FID 272, 550 Stadium Mall Drive)
- **Asset Path:** `modular/buildings/massing_hampton_hall_of_civil_engineering_hamp_9715f0e.blend`
- **Asset SHA-256:** `1104984ac4d4b0d2b649b7895f25422db877f3d5a352860f1788cdd40c418b68`
- **Builder Script:** `modular/buildings/build_massing_hampton_hall_of_civil_engineering_hamp_9715f0e_second_pass.py`
- **Collection / Scene:** `Asset_massing_hampton_hall_of_civil_engineering_hamp_9715f0e` / `Building_massing_hampton_hall_of_civil_engineering_hamp_9715f0e`
- **Asset Metrics (Reopened `.blend` Verification — `sat_audit_r05.json`):**
  - `103` objects (`73` portable procedural PBR meshes + `30` camera/glossy/transmission-invisible native Cycles architectural fill lights)
  - `322,220` vertices / `232,043` polygons
  - `6` packed internal signage/display textures (`HAMP_CADScreen_Tex`, `HAMP_ConnerLab_Tex`, `HAMP_Directory_Tex`, `HAMP_GreenRoofSign_Tex`, `HAMP_LectureScreen_Tex`, `HAMP_WoodCommons_Tex`), `0` unpacked external images, `0` external libraries, `0` leaked objects, `0` visible lights (`portable: true`)
  - Exact GIS FID 272 world bounds: `min = [-142.3349, 259.9254, 0.0000]`, `max = [-38.4210, 370.5708, 20.6500]` (`size = 103.914 × 110.645 × 20.650 m`)
  - **True 2D SAT diff-material coplanar overlaps:** **`0`**
  - **Blocked glazing faces (across `3,308` checked panes):** **`0`**

---

## Resolution of All 3 `review_r04` Findings (`#17`)

1. **`EXT-R04-1` (Banks Green Roof Sedum Beds & Far-Right Parapet Junction — `ext_green_roof_courtyard.png`, `cutaway_f2.png`, `int_greenroof_lounge_f2.png`):**
   - Replaced all flat pastel-green bed slabs and sharp 4-sided pyramid cones with **dense, low-profile organic sedum & native prairie-grass groundcover mats**:
     - Upgraded `HAMP_GreenRoof_Soil`, `HAMP_GreenRoof_Sedum`, `HAMP_GreenRoof_MossOlive`, `HAMP_GreenRoof_SageGrass`, and added `HAMP_GreenRoof_RussetSedum` using 2-scale organic botanical Noise + ColorRamp + Bump procedural PBR.
     - Built an undulating smooth-shaded living sedum carpet tapering softly into textured dark humus/mulch beds inside dark bronze metal planter curbs.
     - Scattered dense overlapping low-profile rounded 2-tier sedum cushion mounds (`h = 0.065..0.135 m`) using an R2 quasi-random low-discrepancy distribution (zero row/grid alignment) with organic flowing multi-species drifts (moss, olive, sage, russet) plus slender arching multi-blade prairie-grass tuft clusters.
   - Sealed the far-right Zone F/G parapet jog (`u = 23.03..24.14, v = -0.34..2.27`) watertight with continuous flush **Indiana limestone parapet coping** (`z = 9.11..9.28`) tying cleanly into the 4-story north wing wall, and seated the continuous stainless-steel perimeter safety guardrail along the limestone coping centerline returning neatly into the 4-story Zone F wall at `(23.08, 2.05)`.

2. **`INT-R04-1` (F2 Green Roof Study Lounge Baseboard Seam & Foreground Furnishing — `int_greenroof_lounge_f2.png`, `cutaway_f2.png`):**
   - Installed a continuous **dark charcoal rubber cove baseboard** (`HAMP_Int_Baseboard_Rubber`, `z = 8.028..8.145`) + floor backing strip + dark bronze door threshold across the entire exterior Green Roof courtyard window wall (`v = 2.712`), completely sealing the thin raw exterior brick floor/wall seam.
   - Densely furnished the lounge foreground and center while preserving a clean axial walkway to the Green Roof terrace double doors:
     - **Left-center lounge seating cluster:** Woven charcoal-sage architectural area rug (`HAMP_Int_Lounge_AreaRug`), 2-seat sculpted green upholstered lounge sofa on oak legs, 2 curved green Swanlund armchairs, and warm oak/dark-steel coffee table with open laptop & binders.
     - **Right-center collaborative study table:** Warm oak collaborative table (`2.40 × 1.16 m`) on dark-steel legs with recessed power/data grommet strip, 6 contoured ergonomic swivel chairs, and 2 open laptops.
     - **Sustainability Display & Wall Architecture:** Mounted a framed **"M. Katherine Banks Green Roof Laboratory"** sustainability & stormwater monitoring infographic (`HAMP_GreenRoofSign_Tex`, packed PNG) with an oak ledge on the right wall pier, added a warm vertical oak acoustic slat accent wall on the left pier, framed both with lush indoor ficus plants, and repositioned the back-left study table cleanly clear of the camera foreground.

3. **`INT-R04-2` (Wood Commons Corner Brick Sliver & NE Stairwell Upper Landing Guardrail/Nosings — `int_wood_commons_atrium.png`, `int_ne_glazed_stairwell.png`):**
   - Extended the smooth painted plaster interior corner wrap across `v = 1.84..2.685` (`u = -26.008..-25.972`, Ground through F3) and symmetrically on the south return (`v = -16.505..-15.66`), eliminating the exposed vertical red brick sliver behind the F1 mezzanine glass guardrail in Wood Commons.
   - Installed **continuous code-compliant stainless-steel safety guardrails** (vertical balusters every `~0.34 m`, top handrail at `+1.04 m`, twin horizontal mid-rails, and base kick rail) along all open upper-floor horizontal corridor/landing slab edges (`fl = 1, 2, 3`, both north and west cutout edges plus top-floor opening edge) across all 4 stairwells including the NE Glazed Stairwell.
   - Added **contrasting dark charcoal anti-slip rubber stair nosing strips** (`HAMP_Int_Baseboard_Rubber`, offset `4 mm` above tread -> `0` coplanar overlaps) across every white concrete stair tread and landing departure edge across all 4 stairwells.
