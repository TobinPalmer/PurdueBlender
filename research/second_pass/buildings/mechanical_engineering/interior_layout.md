# Mechanical Engineering: interior layout (second pass, r03)

Agent: Rossen second-pass agent (conversation 39cc46f6-be52-46b7-8f55-e8f13170cd6d), 2026-12-07.
Builder: `modular/buildings/build_mechanical_engineering_second_pass_r03.py` (assembled from
`audit/mechanical_engineering/second_pass/tools/r03_parts/`). Source ids (I01-I21, M01-...) refer to
`audit/mechanical_engineering/second_pass/reference_index.json`.

## Frame used in this note

Plan positions are given in the builder's plan frame (metres): origin O = (-33.664, 13.689) in asset-local XY,
`u` along U = (0.7733, 0.6340) (the long axis of the 1932 bar), `v` along V = (0.6340, -0.7733) (across the bar,
from its portal/mall face at v ~ 0.35 toward the 1929 wing, which ends at v 67.03). The Gatewood courtyard block is
rotated 45 degrees; it uses a second frame `gf(a, b)` (a = (U+V)/sqrt2, b = (V-U)/sqrt2, origin uv(-17.36, 13.47)).

## Evidence

| Evidence | What it gives | Scale |
| --- | --- | --- |
| I01-I06 MSKTD 2015 study, existing plans p42-p47 (basement to fourth floor) | pre-renovation rooms, corridors, stairs, Gatewood room numbers, atrium voids | to scale (measured by overlay, `tools/plan_overlay.py`) |
| I10-I13 Purdue ME evacuation plans 2025, p12-p15 | post-renovation corridors, portal stair, elevator beside it on every floor, 1929 rooms, exits | schematic, not to scale |
| I14-I16 Scholer portfolio (atrium, tiered classroom, lab) | atrium voids, balcony rails, finishes; classroom 1130; lab benches | photos |
| I18 Purdue ME 2025 article (atrium photo) | the Heavilon Hall clock on the atrium floor-2 balcony, pendulum and weights | photo |
| I22 Purdue ME 2022 booklet p. 3 section (`ren22_p03_wing_heights_section.jpg`) | measured floor-to-floor heights & `3'-8"` (`1.118 m`) inter-wing offsets between 1932 Bar and Gatewood | dimensioned orthographic section |
| I23-I24 MSKTD 2015 study p. 25 & p. 51 (`study2015_p25_code_story_counts.jpg`, `study2015_p51_basement_room_schedule.jpg`) | official story + basement counts per wing; complete SMAS Basement room schedule (`B024-B086`, `B102-B172`, `BE02-BE04`) | code & SMAS tables |
| I25-I26 Purdue ME tour & 2025 reopening (`tour_clock_closeup.jpg`, `gallery_25.jpg`) | close-up geometry & human-scale calibration of the 1895 Heavilon Hall clock, stand, frame and pendulum vitrine | photos |
| I27-I33 MSKTD 2026 & Pepper post-renovation portfolio (`msktd_v11..v18`, `pepper_computer_classroom.jpg`) | post-2025 portal hall & switch-back stair (`I27`), 1932 bar corridor (`I28`), instructional/controls labs (`I29-I30`), blue/green teaming rooms (`I31-I32`), computer classroom (`I33`) | post-2025 photos |
| I34-I40 Purdue ME tour & 2025 reopening (`tour_machine_shop.jpg`, `tour_instructional_hall.jpg`, `tour_historywall.jpg`, `gallery_18..31.jpg`) | 1929 Manufacturing Studio (`I34-I35`), SAE bay (`I36`), instructional lab hall (`I37`), exposed brick History Wall (`I38`), sloped ME-Gatewood ramp (`I39`), donor corridor (`I40`) | post-2025 photos |
| Exterior window rows (r03 facades) | every slab level (slab bottom above window heads, floor top at least 0.35 below sills) | measured on the model |

Where plans and model disagree, the **model envelope wins** (the exterior is the reviewed geometry) and the plan
topology is fitted into it. Known fits:

- The 2025 floor-2 plan (p14) draws the Gatewood/east-wing party line at about v 43.7; the to-scale 2015 plan (p45)
  places rooms 2121/2122 at about v 41; the model's party line is at v 39.45-39.8. Rooms are fitted to v 39.6.
- Atrium void A's east edge is about 0.9 m further east on the plans than in the model; kept at the model's edge.
- The 2015 kitchen 1138 / IDF block reaches v ~39; the model keeps it at v 22-32 (estimate, small).

## Levels (all slabs agree with the window rows)

| Wing | Floors (top of slab, m) | Ceilings / soffits | Floor count evidence |
| --- | --- | --- | --- |
| 1932 bar | G 0.05, F1 3.45, F2 7.9, F3 12.45, attic 15.75 | 3.0, 7.25, 11.5, 15.1 | basement windows + 3 rows + attic (exterior); plans p43-p47 |
| Gatewood (2011) | F1 0.15 (double height), F2 7.9, F3 12.5 | soffits 7.3 / 11.75; 15.45 W block and east wing; 19.4 / 17.5 courtyard block; atrium roof 11.9 | 3 window rows with a tall blank band (double-height floor 1, M02); plans p44-p46 |
| 1929 wing | G 1.2 (raised over a crawl space), F1 5.0, F2 8.5 | 11.35 under the 11.7 roof | 3 window rows; plans p12-p14 |
| 1942/1948 wing | 1.3, 4.5 | 7.25 | 2 window rows |

Gatewood floor 2 (7.9) equals bar F2 (7.9): the direct floor-2 connection mentioned in the 2025 reopening news (T02).
**Measured architectural cross-section (`I22`):** 1932 Bar floor-to-floor intervals are `G->F1 = 13'-4"` (`4.064 m`),
`F1->F2 = 14'-4"` (`4.369 m`), `F2->F3 = 13'-0"` (`3.962 m`), `F3->Attic = 12'-0"` (`3.658 m`, total `G->Attic =
52'-8" = 16.053 m`), and `Attic->Crown = 11'-10.5"` (`3.620 m`). Gatewood intervals are `Basement->F1 = 16'-8"`
(`5.080 m`), `F1->F2 = 24'-0"` (`7.315 m`), `F2->F3 = 16'-8"` (`5.080 m`), and `F3->Eave = 16'-8"` (`5.080 m`).
Gatewood F1 steps up `+3'-8"` (`+1.118 m`) above 1932 Bar G (linked by the interior ramp `I39` and new 2025 stair
`T05`), so `3'-8" + 24'-0" = 27'-8" = 13'-4" + 14'-4"` puts **Gatewood F2 and 1932 Bar F2 at the exact same datum**,
while Gatewood F3 sits `+3'-8"` (`+1.118 m`) above 1932 Bar F3. In the model, exterior grade sits ~`0.5-0.6 m` above
the semi-sunken Bar G slab (`0.05 m`), keeping every slab cleanly between the exterior window heads and sills.
The 1929 levels differ from the bar's; where the 1929 F2 cross corridor meets the Gatewood east wing the doors are
shown closed (the ramp/steps between the levels are not modelled).

## Signature spaces

1. **Hollander Atrium (Gatewood)** - evidence I03, I04, I12, I14, I18.
   - Floor 1 at 0.15 under the 11.9 atrium roof with skylights; two openings through floor 2:
     void A uv(-11.7..-1.2, 18.6..23.4) and void B (legs along the floor-2 corridor v 27.43 and the void-edge
     corridor u 9.2, far edge in front of the clock landing). Glass balcony rails on every void edge.
   - Floor 2 around the voids per p45/p14: class row 2142/2138/2134 and computer lab 2130 (u 0-26.8,
     v 19.55-25.3), corridor v 25.3-27.43, void-edge corridor u 9.2-10.6, lounge 2137 with an interior window,
     Railside open lounge 2108 with counters, offices 2129-2121 and 2128-2122 on both sides of the corridor
     u 21.0-22.6 that continues to the party wall.
   - Tiered classroom 1130 on floor 1 (I15): stepped rows facing the front wall.
2. **Heavilon Hall clock** (I18, I25, I26, T06) - calibrated on frontal close-up `I25` against the `42 in` (`1.067 m`)
   balcony guardrail and `11-ft` (`3.35 m` overall / `~2.7 m` rod) pendulum (`see facade_and_detail_schedules.md`
   section 4B): translucent white annulus dial (`1.88 m` face dia, `1.96 m` outer bronze bezel dia, `0.88 m` clear
   centre window, Roman numerals `I-XII` with `IIII`, dial centre `2.25 m` above F2 = `z ~ 10.15 m`), carried in an
   **open dark-bronze double-tube steel arch frame** (`~2.15 m` wide x `2.55 m` tall, not a wooden cabinet) over an
   exposed **1895 green cast-iron cabriole-legged movement table** with brass gears on a low oak plinth; frameless
   glass guardrail nose (`1.07 m`) in front, and a `0.55 x 0.55 m` x `1.05 m` deep stainless/glass vitrine below the
   `0.38 m` white slab fascia enclosing the `~0.24 m` lenticular bob and `200-lb` counterweight.
3. **Portal hall and stair (1932 bar)** - evidence I10-I13, M26, **I27** (`msktd_v15_portal_stair.jpg`, post-2025 photo
   confirming light terrazzo stair flights/landings, clear glass guardrail with warm wood handrail on brushed steel
   posts, white walls, and dark-bronze multi-pane pavilion windows), and T05 (intermediate landing + new passenger
   elevator just inside the north portal); positions fitted to the portal bay u 52.2-55.9.
   - G: vestibule screen at v 1.9 with doors at u 53.2 and 54.9 (behind the portal doors); H1 flight on the west
     half (u 52.275-54.0) from G to F1 with a half landing; a passage on the east half to the corridor.
   - F1-F3: switch-back flights (H1/H2) with a divider wall, landings open to the corridor, rails and lights.
   - Elevator shaft u 46.3-49.6 (back wall v 3.6, doors on the corridor) on G-F3.
4. **1929 Project Machine Shop / Manufacturing Studio (G029/G039)** - evidence I02, I10, **I34-I36**, T06:
   u 38.675-47.75, v 25.525-56.97: lathes, mills and CNC machines (`I34`), large corridor observation storefront with
   yellow safety framing and white 2x2 drop ceiling with LED strips (`I35`), exposed original red-brown brick History
   Wall along the ground corridor (`I38`), SAE/motorsports bay (`I36`), and receiving/dock room behind the SW overhead
   door (v 57.4-60.6; plan "Ramp up" G044; the ramp is shown flat).
5. **Research Lab 1164 (Gatewood W block)** - high bay u -20.91..-4.11, v 2.85..8.525, double height to 7.3,
   machines, bridge-crane runway beams with a bridge and hoist (estimate of equipment; the room and its height
   follow p44 and the exterior).

## Layout by wing (evidence vs estimate)

- **1932 bar** - double-loaded corridor v 8.975-11.325 on every floor (I10-I13, p43-p46). Mall-side rooms
  v 0.35-8.825, court-side rooms v 11.475-19.2, partitions on the 3.4911 m bay piers so no wall meets a window.
  Stairs at u 12.3-15.55 (G to attic) and u 43.7-47.0 (G-F3) on the court side; restrooms beside the second stair;
  the NE end rooms (u > 64.54) run the full depth. **Room uses** (labs on G, classrooms/offices above, a computer
  lab on F3) follow the plans only in outline: **estimate**.
- **Gatewood W block** - lobby with reception desk behind the west portal (vestibule 1H12, glass screen), Research
  Lab 1164, corridor v 8.6-10.6 with a 4.0 drop ceiling, row of restrooms / open study / office (v 10.675-13.95),
  switch-back stair; floors 2-3 open offices and labs (**estimate** from p44-p46).
- **Gatewood courtyard block** - floor 1 learning lab/commons, stair, floor 2-3 labs and offices under the hip
  (layout from p44-p46 in outline; furniture **estimate**).
- **Gatewood east wing** - floor 1 machine lab, floors 2-3 benches/desks; east stair u 23.0-26.3; small lobby at
  the NE entrance (**estimate** from p44-p46).
- **1929 wing** - G: corridor under the ridge (u 36.2-38.6), rooms G026-G044B on the SW side, machine shop on the
  NE side, elevator lobby G025A/G025/G027, loading hall, SE stair u 41.5-45.475 (from v 60.43) and G047.
  F1/F2: corridor along the NE wall, cross corridor at the elevator, small-room band (1028-1044 / 2034-2048) and big
  labs (1026-1048 / 2024-2046); F2 cross corridor v 41.8-43.6 toward Gatewood (I10-I12, fitted to the window piers).
- **1942/1948 wing** - double-loaded office corridor u 60.8-62.8, research lab across the SE end, NE entrance hall
  with the glass-block stair light (**estimate**; no plan detail beyond the outline on p43-p44).

## Verified Photo-to-Plan Interior Locations (`REQ 9` & `REQ 11`, `I10–I14, I28, I31, I32, I35, I38, I40, I42–I44, T06`)

- **Hollander Atrium Skylights & Ceiling Grid (`REQ 9`, `I14, I18, I04, I05, I44, M16, LIDAR` — High confidence / measured):**
  - **5** square pyramidal skylights (`2.80 × 2.80 m` in Gatewood's 45° `GF` frame, `3.95 m` pitch along `GF a`, centered at `GF b ≈ -2.10 m` parallel to `g3`'s NE wall: `uv (-6.82, 21.04)`, `(-4.03, 23.83)`, `(-1.24, 26.62)`, `(1.56, 29.42)`, `(4.35, 32.21)`), opening into **one continuous `GF`-aligned ceiling coffer** subdivided by **4 transverse drywall beams** (`soffit z ≈ 12.15 m`) into **5 square white shafts (`z = 12.15..12.70 m`)** (#1–#2 over Void A, #3 over F2 bridge, #4–#5 over Void B toward the clock). Atrium `0.6 m` ceiling tiles run on **`GF` (`ceil_g3`)**, not `BAR`. The `12.9 × 5.8 m` gable box at `u = 10.2..23.2, v = 30.8..37.0` is an **opaque metal mechanical penthouse** over enclosed F2 rooms `2137` and `2125–2129` (no skylight/void).
- **`I28` (`msktd_v17_bar_corridor.jpg`, `REQ 11a` — High confidence / plaque-verified):** **NOT the 1932 bar** (filename misnomer). Plaques read **`1048 ↗`** (flag sign), **`1044`** (single oak door ahead), and **`1042`** (double oak doors right), matching **`I11` (`safety2025` p.13) 1929 Central Wing First Floor (`F1`) single-loaded NE light-court corridor (`u ≈ 42.5..48.1 m, v ≈ 38..67 m`)** looking **SE (`+v`)**, with the **NE exterior window wall (`u = 48.1`, painted dark slate blue-grey brick + grey steel columns/pipes)** on the left, glazed lab `1042` on the right, and island room `1044` (`u ≈ 42.5..45.8, v ≈ 51..59`) ahead.
- **`I38` (`tour_historywall.jpg`, `"One Brick Higher"` History Wall, `REQ 11b` — High confidence / tour + plan verified):** Located in the **1932 Bar Ground Floor (`G`) main corridor (`v = 8.975..11.325`)**, on the **SE wall (`v = 11.325`, backing `G010 / G010A / G020` Prototyping Suite, `u ≈ 16..35 m`, length `~16–19 m`)**, looking **SW (`-u`)** toward `u = 0` (`Motorsports` display & steps up to Gatewood Atrium per `T06` Tour Stops 11–13; `I43` confirms the same glossy buff/ochre salt-glazed historic interior brick at the 1929/1932 Ground T-junction, paired with preserved 1932 checkerboard grey terrazzo flooring).
- **`I40` (`gallery_18.jpg`, `"In gratitude to our donors"` black wall & `REQ 12g` Bar `F1` `u`-ranges — High confidence / 300-dpi `M14` p.7 CAD + `I03` + `I11` verified):**
  - **Phantom `ST2` clarification (`REQ 12g`):** Neither pre-2023 `I03` (`study2015_p44`, which had `SMAS Classroom 1052` at `u = 41.2..49.8`) nor post-2025 `M14` p.7 / `I11` has a second interior SE stair `ST2` at `u = 43.7..47.0`! Only **two** stairs exist in the 1932 Bar: **`ST1` (`Stair 1S01`) at `u = 11.4 .. 14.5 m, v = 11.3 .. 19.1 m`** (SE of corridor) and **`Portal Stair 1S04` at `u = 50.5 .. 54.8 m, v = 0.35 .. 8.9 m`** (NW of corridor).
  - **Exact Bar `F1` SE-side `u`-ranges (`M14` p.7 CAD + `I11`):** `Classroom 1006` (`u = 14.5..24.1`), `Classroom 1012` (`u = 24.1..34.8`), `3D Print Lab 1020/1022` (`u = 34.8..41.5`), **`1929` connector corridor `1023` (`u = 41.5 .. 44.5 m`)**, and the **new stacked Restroom/Shaft/Custodial Core (`1062 / 1064`) at `u = 44.5 .. 55.6 m, v = 11.3 .. 18.8 m`**, whose **open navy-blue vertical-tile entry alcove sits at its NE corner `u = 53.7 .. 55.6 m`** (`v = 11.3..13.2 m`)! (New Bar `Elev.` on `I11` sits on the **NW** side of the corridor at `u ≈ 47.5..50.3 m` just SW of `1S04`, while the `1929` `Existing Elevator` is at `u = 44.6..47.9, v = 19.6..22.0 m`.) In `I40` (camera at `u ≈ 58.5 m` looking `-u` SW), the **black donor wall** spans `u ≈ 55.6 .. 58.5 m` on the SE wall (`v = 11.325`) right before the `u = 53.7..55.6 m` blue-tile restroom alcove.
- **`1929` `F1` Pods `1034`/`1044`, Double Doors `1042` & Structural Columns (`REQ 12h, i` — `I11, I28, I31, I37, I41, M14` p.7 verified):**
  - **Pods `1034` (`v ≈ 35..44`) & `1044` (`v ≈ 49..58`) (`u ≈ 42.2..45.6`, `REQ 12h`):** Identical construction in `I28`, `I31`, and `I37` (`tour_instructional_hall.jpg`): **NW & SE short ends are solid drywall** (NW end has a single oak door with glass lite; interior opposite end is solid blue drywall with TV), while **BOTH the NE wall (`u ≈ 45.6`, facing the exterior-window corridor) AND the SW wall (`u ≈ 42.2`, facing Labs `1032`/`1042`) have TWO 2-panel storefront glass windows** (with central frosted band) set between drywall piers (`I31` right wall + `I37` through-view confirm `1034`'s SW wall is glazed!).
  - **`I28` double oak doors (`REQ 12h`):** Plaque reads **`1042`** — they open directly into **Instructional Lab `1042` (`Fluid Mechanics / ME 309`, `u = 26.8..42.2 m, v ≈ 45..57 m`, `I11` & `M14` p.7)**, whose glazed corridor storefront and lab benches appear in the right foreground of `I28`.
  - **`1929` Interior Columns vs Exterior Pilasters (`REQ 12i`, `I41, I28, I03, M14` p.7):** Historic construction photo `I41` and CAD plans `I03` / `M14` p.7 prove the `1929` steel frame has **two interior H-column lines (`u ≈ 33.6 m` and `u ≈ 42.1 m`, the latter embedded along the SW wall of Pods `1034`/`1044`)** sitting on the **EXACT SAME `v` grid lines as the exterior brick pilasters** (`zero v-offset`; transverse floor girders frame straight across from each interior column into its matching wall pilaster). Along the **NE exterior wall (`u = 48.1 m`)** there are **no freestanding interior structural columns out in the corridor**—only shallow flush/embedded wall pilasters on those same `v` lines plus exposed `~0.16 m` round grey cast-iron drain/utility riser pipes standing `~0.25 m` inside the window wall in `I28`.
- **`I35` (`gallery_20.jpg`, `"Manufacturing Studio"`, `REQ 11d` — High confidence / cross-photo verified with `I43`):** Cross-matching the overhead red sprinkler main, dropped white rectangular HVAC ducts, and balloon bouquet against `I43` (`gallery_27.jpg`) proves `I35` looks **NW (`-v`)** along the **1929 Central Wing Ground (`G`) corridor (`u = 36.2..38.6, v ≈ 30..50`)**: the **foreground left oak-framed observation windows** are on the **SW wall (`u = 36.2`, looking into `G028 / G032 / G036` Small Machine Tools / Wood Shop / SAE)**, while the **right grey metal-framed windows + oak door + `"MANUFACTURING STUDIO"` TV + wood bench** are on the **NE shop wall (`u = 38.6`, looking into `G029 / G039 Project Machine Shop`)**. The bright yellow box on the left (`u ≈ 36.2`) is a **standard OSHA-yellow steel flammable-liquid safety storage cabinet** (`~1.1 × 0.45 × 1.65 m`).
- **`I31` (blue conference room) & `I32 / I42` (green collaboration room) (`REQ 11e` — High confidence / verified):**
  - **`I31` (`msktd_v16_blue_conf_room.jpg`):** **Room `1034` or `1044`** (`1929 Central Wing First Floor F1` glass-walled island conference/teaming pods, `u ≈ 42.5..45.8, v ≈ 35..43` or `51..59`, `I11`); left glass faces the `u = 45.8..48.1` NE light-court corridor & red-brick 1942 wing across the court, right glass faces instructional lab `1032` or `1042` (`I28` shows blue/grey carpet inside `1044`).
  - **`I32` (`msktd_v14_stair_and_collab.jpg`) & `I42` (`gallery_26.jpg`):** **Room `1057`** (`1932 Bar First Floor F1`, `u ≈ 54.7..58.0, v = 0.35..8.975`, immediately NE of `STAIR 1S04` whose door sign is legible on the left of `I32`; `M14` p.7 labels both narrow pavilion-window rooms flanking `1S04` as yellow `"INFORMAL COLLAB"` rooms).

## Uncertainties and things not modelled

- **Basement** (p42): below grade, not modelled (brief 1.5); see "Below grade" below. The bar's low window row
  belongs to the G level (floor 0.05), so the G rooms, not a plenum, sit behind it.
- **1929 elevator penthouse**: the plans show the elevator at F3, but no penthouse is visible on the exterior
  references, so the shaft stops under the 1929 roof. The shaft is shortened to v 19.55-21.75 to clear the first NE
  window.
- **Level changes** between the 1929 wing (1.2/5.0/8.5) and Gatewood/the bar are not modelled (closed doors).
- **Furniture and equipment** everywhere are generic, linked duplicates; counts and positions are estimates.
- **First-pass interior**: kept, hidden, in `ME_FirstPass_Interior_Superseded_r03` (parented to the root). Its
  transforms are baked into the mesh data, so the 37 slide-12 partitions read back at their documented placement
  (z 0..3.8, `audit/complete_me/partitions.py`). A first r03 build misread them at z -1.9..1.9: hidden objects are
  not evaluated, so after a reload their `matrix_world` is identity and checkers placed them at the origin.

## Below grade (not modelled: sp_render ground constraint)

Brief 1.5 (coordinator ruling, 2026-12-07): fully below-grade levels are documented here, not modelled, because
`sp_render.add_ground()` puts the ground plane at the asset's lowest z.

- **Evidence:** I01, the 2015 MSKTD "Existing Basement Floor Plan" (study p42, to scale 3/32" = 1'-0"), **I24**
  (`study2015_p51_basement_room_schedule.jpg`, Purdue SMAS Basement Room Schedule), **I23** (Ralph Gerdes Code Study
  story/basement counts), and **I22** (2022 architectural cross-section).
- **Official SMAS room list (`I24`):**
  - **Historic ME Basement (`10,430 GSF`, `B0xx`):** `B024` Mechanical, `B025` Mechanical (Circulating Water Tank),
    `B060` Mechanical/Storage (Air Compressors), `B070` Mechanical/Central Storage (Ventilation Equip), `B070A`
    Utility Room, `B082` Custodial, `B084` Building Storage, `B086` Building Storage.
  - **Gatewood Basement (`B1xx` + `BE02-BE04`):** `B102` Flame Diagnostics Lab, `B103` Lab Support, `B107` Electrical
    Switchgear Room, `B107A` Transformer Vault, `B135` Elevator Equipment, `B137` Mechanical, `B138` Men's Restroom,
    `B139` BDF, `B140` Women's Restroom, `B142` Research Lab, `B147` Research Lab, `B150` GA Office / Computational
    Biomechanics, `B152` Biomaterials & Biomechanics Lab, `B152A` Biological Sample Prep, `B152B` Tissue Engineering
    Lab, `B157` Applied Optics Lab, `B163` Elevator Equipment, `B164` Bio-ME Lab, `B166`/`B168` Unisex Restrooms,
    `B170` IDF, `B171` Custodial, `B172` Recycling Room, `BE02`-`BE04` Elevators.
- **Extent by wing (from I01 & I24):**
  - **Gatewood:** full basement under the footprint (`B102-B172`, research labs, electrical vaults, mechanical, restrooms).
  - **1932 bar:** central basement corridor with `B060-B086` mechanical/storage rooms; flanking blocks marked "UNEXCAVATED".
  - **1929 wing:** almost entirely "UNEXCAVATED" crawlspace except `B024-B025` at its NW end near the elevator, matching
    the raised 1929 ground floor (`1.2 m`).
  - **1942/1948 wing:** `B0xx` mechanical/electrical (`MDP` switchboard, study p85) in the NW half; SE end "UNEXCAVATED".
- **Measured depth (`I22`):** **Gatewood Basement** is **`16'-8"` (`5.080 m`)** floor-to-floor below Gatewood F1
  (`-3.962 m` relative to 1932 Bar G); **1932 Bar Basement** is **`8'-0"` (`2.438 m`)** plus **`5'-0"` (`1.524 m`)**
  sub-crawl (**`13'-0"` / `3.962 m` total** below Bar G).
- **Exterior:** no basement-specific features (areaways, light wells) were identified in the exterior references
  used for this pass, so nothing is modelled for the basement.
