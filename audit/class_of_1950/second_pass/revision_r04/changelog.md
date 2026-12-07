# Class of 1950 Lecture Hall (`class_of_1950`) — Second-Pass Changelog (`r04`)

- **Asset Path:** `modular/buildings/class_of_1950.blend`
- **Asset SHA-256 (`r04`):** `403cb8a75e7c9eee3f6d71eadc683fc25f0f3bcd570fc136d8a1440ebb2ed75b`
- **Scene / Collection / Root:** `Building_class_of_1950` / `Asset_class_of_1950` / `AssetRoot_class_of_1950` (`73` objects: `1` identity Empty root + `66` portable procedural PBR meshes [incl. packed procedural oil portrait canvas] + `6` 3D font objects; `0` Blender `LIGHT` objects, `0` `CAMERA` objects, `0` unpacked external images/fonts/libraries -> 100% portable).
- **Verified Local Bounds:** `bounds_min = [-30.5225, -18.3700, 0.0000]`, `bounds_max = [13.2025, 19.0300, 10.9600]` (`43.73 x 37.40 x 10.96 m`).

## Exact Fixes Addressing ALL 5 Findings from `@verifier-1` `review_r03` (#91)

1. **`EXT-1` — Curved South Frieze Medallions Moved Directly Above All 8 Column Axes:**
   - Replaced the 7 window-bay-midpoint medallions with **8 carved circular Indiana limestone medallions** (stepped outer ring + carved inner boss) centered directly over all 8 cylindrical brick column axes (`COL_ANGLES_DEG`), matching both real exterior photos on `slideshare_slide1.jpg`.
2. **`EXT-2` — Deepened Purdue Red-Brown Brick Albedo & Sealed NW/NE 1-Story Coping Corner:**
   - Deepened `CL50_Purdue_Brick` shader (`Color1=(0.21, 0.040, 0.017)`, `Color2=(0.082, 0.017, 0.008)`, darker warm mortar `(0.23, 0.20, 0.17)`) from pale salmon-pink to authentic warm Purdue red-brown wire-cut brick (`slideshare_slide1.jpg`, `earchives_2690_sw_column_1992.jpg`).
   - Offset the NW & NE 1-story wing white parapet coping start cleanly to `Y_STEP_N + 0.015` (and trimmed the step-in brick transition wall to `Y_STEP_N - 0.005`), eliminating the tiny dark vertical corner notch seen in `ext_06_nw_oblique.png`.
3. **`INT-1` — Level 1 Curved-Corridor Red Benches Cleared of ALL Seminar Doors (`121, 125, 129`):**
   - Repositioned the Level 1 curved-corridor red benches strictly onto the solid curved wall piers (`-6.7°`, `+2.1°`, `+10.6°`, width `1.85 m`) strictly clear of all 3 oak seminar doorways (`-10.5°`, `-1.8°`, `+6.8°`) by `>= 0.80 m` on every side.
4. **`INT-2` — SW/SE Grand Stairwell Monolithic Painted-Plaster Soffit & Zero Mid-Landing Tear:**
   - Moved both sloped monolithic stair soffits and the mid-landing underside slab onto `b_plaster` (`CL50_Interior_Plaster` — smooth matte architectural painted concrete/plaster, zero checkerboard floor tile on undersides).
   - Inset individual terrazzo treads cleanly (`fx ± 0.705`, strictly above the sloped throat line) inside the wider `0.24 m`-thick smooth plaster soffit (`fx ± 0.73`), eliminating BOTH the pitch-black triangular mid-landing coplanar tear AND all faint horizontal step ridges on the upper flight underside.
5. **`INT-3` — Oil-Toned President Beering Portrait, Empty Gesturing Hand on `"THE WAY IT WAS"`, & Detailed Cinema Projectors:**
   - Replaced the 3-primitive icon with a self-contained **packed procedural Rembrandt-lit academic oil portrait** (`CL50_Beering_Portrait_Oil_Img`, packed inside `.blend`, `0` external deps) depicting President Steven C. Beering in dark navy suit, collared shirt, Purdue gold tie, and brushed-back silver hair on a UV-mapped flat canvas inside a stepped double-beveled gold museum frame with cream linen mat & brass nameplate.
   - Removed the protruding flat square brown box off the standing male student's left arm in `"THE WAY IT WAS"` and posed his left forearm with an open sculpted gesturing bronze hand (`slideshare_slide4.webp`).
   - Added full architectural equipment detail to BOTH Rear Projection Booth 4K cinema projectors (chamfered silver top lid, 5-fin recessed rear exhaust louver grille, illuminated rear touch-control LCD, green power status LED, SDI/power patch port, dual brushed-aluminum rear carrying handles, stepped multi-ring telescoping projection lens barrel, plus 8 silver fader sliders on the audio mixing deck).
