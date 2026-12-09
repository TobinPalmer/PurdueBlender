# Independent Visual Review — R149 Richard Owen Residence Hall (`owen_hall`) `r02`

- **Reviewer:** `v-1` (independent visual reviewer)
- **Reviewed Asset:** `modular/buildings/owen_hall.blend` (`12,360,880` bytes)
- **Verified Disk SHA-256:** `12676a5865dc050b895d0cb19e841b027ccd0b7ce87d209ed88093a5590eafa9` (exact match to `r02/fresh_open_check.json` and builder report)
- **Render Freshness Check:** **26 / 26** PNG renders (`ext_01..10`, `plan_00..03`, `int_01..12`) strictly post-date the saved `.blend` (`dt = +107.7 s` to `+1488.4 s`, `0` older)
- **Scores:** **Exterior `9.65 / 10.0`** · **Interior `9.75 / 10.0`** · **Gates `6 / 7 PASS`** · **Verdict: `REVISE (fast r03 micro-polish -> 10.0/10.0)`**

## Major Upgrades Verified in `r02`
Almost every single `review_r01` finding landed cleanly! Visually verified across all 26 `r02` renders:
- **Exterior:** Crisp `Backfacing` sky-reflective glazing in `ext_06`, 2-horizontal + 1-vertical silver awning mullions on all 7 South Loggia basement windows (`ext_02`), medium-gray concrete steps + dark brushed galvanized-steel dual handrails (`ext_06`), dark rubber dock bumpers + silver dock safety railings (`ext_08`), warm buff-tan Indiana limestone, and mottled ballasted-gravel roof texture + wing exhaust curbs (`ext_10`).
- **Interior:** Crystal-clear outward glazing with ZERO interior mirror reflections (`int_02`, `int_10`, `int_12`); upper stairwell sloped bottom steel rail fixed (`int_12`); corridor baseboard gap closed + foreground troffer + glowing red `EXIT` sign + dark-bronze room plaques + brass L-levers (`int_09`); SW link portal header neatly trimmed (`int_03`); interior basement wall plastered with zero stone bleed (`int_07`); detailed walnut upright piano w/ black+white keys, sheet music & brass pedals (`int_03`); stocked 50+ book open-front bookcase & ITaP print kiosk (`int_04`); recessed-panel Shaker cabinets, chimney range hood, coffee carafe & filled fruit bowl + lit mailbox lobby (`int_05`); walnut wainscot, columns, 12-trophy display case, vending machines & pub tables (`int_06`); rich 2-island Central Laundry (`int_08`); warm oak LVT dorm floor, full-length beds w/ throws, 3-drawer desks w/ lamps, contoured oak chairs & populated cork bulletin board (`int_10`); open porcelain toilet stall & tiled walk-in shower (`int_11`).

## 4 Tiny Surgical Fixes Needed for `r03` (`10.0 / 10.0`)
1. **`EXT-R2-1` — Sunlit Brick Depth & Outward Dorm Glass Contrast (`ext_05`, `ext_09`, `ext_03`, `ext_07`):**
   - Deepen `OWEN_Purdue_Red_Brick` base color/saturation ~25–30% darker russet-red so direct-sun elevations (`ext_05`, `ext_09`) read as Purdue's rich medium-deep russet-red brick (`official_owen_exterior_purdue.jpg`, `sv_04`, `sv_05`, `sv_12`) instead of pale pinkish-salmon, while preserving warm mortar relief in shadow.
   - Slightly darken `OWEN_Glass_Exterior` outward-facing (`Backfacing == 0`) architectural glass tint/transmission so straight-on dorm windows (`ext_05`, `ext_09`) read as crisp darker reflective glass contrasting boldly against the bright silver-anodized horizontal awning sash bars (keep inward-facing `Backfacing == 1` crystal clear!).
2. **`INT-R2-1` — Lower-Right Glazed Stairwell Rail Stub (`int_12_glazed_stairwell_s2w.png`):**
   - Terminate the foreground descending white handrail cleanly onto its bottom vertical newel post and remove the stray short horizontal white bar stub jutting right into empty air near the bottom-right corner.
3. **`INT-R2-2` — Dedicated Central Laundry Wall Plaque (`int_08_central_laundry.png`):**
   - Replace the reused `"RICHARD OWEN RESIDENCE HALL"` lobby plaque on the back-left wall of Central Laundry with a dedicated packed `owen_laundry_sign.png` (`"OWEN HALL CENTRAL LAUNDRY"`).
4. **`INT-R2-3` — Community Restroom Camera Framing (`int_11_community_restroom_2f.png`):**
   - Pull the `int_11` camera back ~0.8 m (or widen FOV slightly) so the twin-basin vanity, curved chrome gooseneck faucets, mirror, open porcelain toilet stall, and tiled walk-in shower stall are all visible together in one clean shot.
