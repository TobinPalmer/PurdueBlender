# Discrepancy Checklist — Institute of Religion (`massing_the_church_of_jesus_christ_of_latter_day_saints_6f2a451`)

Comparison of the current first-pass asset (`SHA 415a63df6bdbc6cd6f345eb712bde19167f20e4db88d3b0fe383ceb140fdceef`, built by `modular/buildings/build_massing_the_church_of_jesus_christ_of_latter_day_saints_6f2a451.py` and rendered in `audit/massing_the_church_of_jesus_christ_of_latter_day_saints_6f2a451/renders/01_west_northwest_hero.png`, `02_west_facade.png`, `03_top.png`) against second-pass verified evidence (`REF-01`–`REF-11`). Ranked by visual severity and official exterior rubric weight (`Windows & openings 3.0`, `Signature architecture 2.5`, `Proportions, massing & roof 2.0`, `Materials & colour 1.5`, `Consistency 1.0`).

---

## Priority 1 — Critical / High Visibility (Roof Form, Neighbor Misattribution, Fenestration & Ground Gate)

1. **Completely wrong roof form — fictional `5.45 m` main gable + fictional `5.90 m` raised red secondary gable instead of `4.15 m` flat-deck perimeter mansard roof (`Proportions, massing & roof 2.0` + `Signature 2.5` + `Consistency 1.0`):**
   - **Current asset (`01_west_northwest_hero.png`, `03_top.png`):** Models a full-width north-south pitched gable roof (`eave = 4.30 m`, `ridge = 5.45 m`) with triangular brick gable ends on the North and South walls, PLUS a `7.2 m × 13.5 m` raised rust-red metal cross-gable (`ridge = 5.90 m`) over the eastern half.
   - **Real building (`REF-05` 3.05 cm/px leaf-off ortho + 3,484-pt LiDAR, `REF-04`, `REF-06`, `REF-07`, `REF-11`):**
     - **Has ZERO gables and ZERO raised red roof!** `REF-11` + LiDAR prove the higher copper-red roof visible behind `V1` is **4-story Marriott Hall (`FID 847`, ridge `+16.96 m` above grade)** across the `12`-ft east alley.
     - 14 Waldron St has a **flat dark EPDM/TPO membrane roof (`z = +4.11 m` median, `6` interior diamond-cricket drains dipping to `z ≈ +3.86 m`)** bounded by a **`17.31 m × 31.83 m` dark bronze/metallic upper coping cap (`z = +4.15 m`, inset `~0.33 m` inside the brick wall planes)** and a **continuous `~48°–52°` sloped dark charcoal-brown architectural-shingle mansard skirt (`z = +3.15 .. +4.15 m`)** + **`0.15 m` dark horizontal eave fascia (`z = +3.00 .. +3.15 m`, overhanging `~0.35–0.40 m` outside the brick walls)** wrapping **all 4 sides** with mitered hip corner caps (`REF-04`, `REF-06`)!
     - Over the West entry + plaque zone (`s_NW = 7.31 .. 16.12 m`), the mansard overhang steps **`~0.50–0.55 m` further west** (`total overhang `~0.85–0.90 m` past main brick wall, at the same `z = +4.15 m` coping height`) to shelter the entry landing (`REF-01`, `REF-05`).

2. **Severe fenestration & entrance errors across all four elevations (`Windows & openings 3.0` + `Consistency 1.0`):**
   - **Current asset (`02_west_facade.png`):**
     - Models **only 2 tiny square windows** (`1.05×1.08 m` and `0.92×1.02 m` at high `z = 2.12–2.18 m`) on the West wall and **0 openings on North, East, and South walls**!
     - Builds a protruding brick portal box (`outward +0.28 m`) with **4 brick piers** and places the double doors asymmetrically inside the **leftmost bay**, leaving two oversized blank glass bays to the right and omitting the limestone wall plaque!
   - **Real building (`REF-01`, `REF-02`, `REF-03`, `REF-04`, `REF-05`, `REF-06`, `REF-10`):**
     - **West Facade (`32.51 m`, `NW -> SW`):**
       - **6 rectangular dark-framed single windows (`W-1..W-6`, each `~0.88 m W × 1.30 m H`, `z = +1.35 .. +2.65 m`, with `0.07 m` pale precast/limestone sill at `z = +1.28..+1.35 m` and `~0.10 m` brick reveal)** centered at `s_NW =` **`2.03 m` (`W-1`), `5.77 m` (`W-2`), `15.30 m` (`W-3`), `19.73 m` (`W-4`), `26.20 m` (`W-5`), `30.00 m` (`W-6`)**!
       - **Recessed 3-Bay Glazed Main Entrance (`s_NW = 7.85 .. 12.58 m`, width `4.73 m`, recessed `~0.75 m` INWARD behind the main brick wall plane — NOT protruding!):** Symmetric **`[1.05 m North sidelight (s=7.90..8.94 m) | 0.37 m interior brick pier (8.94..9.31 m) | 1.79 m centered paired glass doors + wide transom (9.31..11.10 m) | 0.41 m interior brick pier (11.10..11.51 m) | 1.06 m South sidelight (11.51..12.58 m)]`**, spanning from the `+0.32 m` landing up to `z = +2.91 m` with continuous transom bar at `z = +2.41 m` (`2.09 m` clear door height) and small dark intercom/sconce on the north brick cheek wall!
       - **Flush Limestone Identification Plaque (`s_NW = 12.99 .. 14.48 m`, `z = +1.61 .. +2.41 m`, `1.49 m W × 0.80 m H`):** Light warm-gray engraved stone tablet mounted between the South sidelight jamb and `W-3`!
     - **North Facade (`17.97 m`, `NW -> NE`):** Eastern `11.79 m` and western `4.61 m` are windowless brick; at **`s_NW = 4.61 .. 6.18 m` (`width 1.58 m`, `z = +0.15 .. +2.91 m`)** sits a **full-height dark-bronze glazed North secondary entrance + transom bay** (`REF-04`, `REF-10`)!
     - **East Facade (`32.51 m`, `NE -> SE`):** Contains **6 dark-framed window/opening bays (`E-1..E-6`)** at `s_NE ≈ 0.8 m, 5.1 m, 8.3 m, 13.2 m, 21.3 m, 27.4 m` (`REF-04`, matching the 7 inter-window shrub bays in `REF-05`), aligned to the `+1.35 .. +2.65 m` classroom window band!
     - **South Facade (`17.97 m`, `SW -> SE`):** Western `4.54 m` (`REF-06`) is verified blank brick; `REF-05` shows a **concrete threshold pad at `s_SW ≈ 10.3..11.8 m`** (probable flush hollow-metal rear service door) and **2 gray square HVAC condensers on a concrete pad at `s_SW ≈ 12.1..16.1 m`**.

3. **Below-grade ramp vertices (`z_min = -0.2512 m`) drop `sp_render.py` `SP_Ground` and float all 4 walls (`AGENT_BRIEF.md` §1.5 / §5):**
   - **Current asset:** Drops the outer West ramp tip and rail posts to `z = -0.20 .. -0.2512 m`, while wall bases sit at `z = 0.00 m`. `sp_render.py` places `SP_Ground` at `min(z) = -0.2512 m`, exposing a `0.25 m` floating gap under the entire building!
   - **Required fix:** Clamp **all geometry to `z >= 0.00 m`** (`z = 0.00 m` = West approach walk / perimeter grade `189.12–189.39 m` NAVD88; build the entry landing & FFE threshold at `z = +0.32 m` or `+0.36 m` so the **3–4 concrete risers** on the north side and **`3.05 m` sloped concrete ADA ramp** in the center rise cleanly from `z = 0.00 m` up to `z = +0.32..+0.36 m` with **zero negative-Z vertices**!).

---

## Priority 2 — Important Signature, Material & Structure Fixes

4. **Wrong approach stair/ramp layout & dark rail color (`Signature 2.5` + `Materials 1.5`):**
   - **Current asset (`01_west_northwest_hero.png`):** Places dark charcoal/black rails (`rgb 0.10, 0.10, 0.09`) on a narrow ramp and puts 3 disconnected floating step blocks tucked behind the left side.
   - **Real building (`REF-01`, `REF-02`, `REF-03`, `REF-05`):**
     - **White-painted tubular steel pipe guardrails** (`continuous sloped top + mid rail + vertical posts`, bright white `~0.85 RGB`) flank both sides of the **`~1.55 m` wide × `3.05 m` long concrete ADA ramp** (`s_NW ≈ 8.9 .. 10.5 m`).
     - Immediately **north (left) of the ramp** (`s_NW ≈ 7.3 .. 8.9 m`, sharing the north guardrail line) is a **`~1.6 m` wide, 4-riser (`3-tread`) cast-concrete stair** rising from the West plaza walk (`z = 0.00 m`) to the wide concrete entry landing (`z = +0.32..+0.36 m`), while a **second concrete approach walk** on the south (`s_NW ≈ 11.4 .. 12.9 m`, separated from the ramp by a `~0.9 m` mulched planter strip) slopes gently up to the south half of the entry landing!

5. **Missing `AssetRoot` empty, opaque zero-transmission glazing & missing `10/10` interior (`Gates` + `Windows 3.0` + `Interior 10.0`):**
   - **Current asset:** Places one merged hollow mesh directly under `Asset_massing_the_church_of_jesus_christ_of_latter_day_saints_6f2a451` with **no `AssetRoot` object** (`fails reviewer collection gate: Asset_<id> with AssetRoot at identity!`), **`0` interior slabs/walls/ceilings/furnishings**, and opaque `transmission=0` dark teal-gray glass (`0.045, 0.10, 0.12`).
   - **Required fix ([interior_layout.md](interior_layout.md), `REF-12`–`REF-16`, `AEC-01`):** Parent all objects under `AssetRoot` at identity `(0, 0, 0)` (retaining campus-world coordinates on child geometry per `"kind": "massing"` manifest contract so world bounds match `FID 779`!), use Cycles semi-transmissive dark architectural glass (`transmission ~0.48–0.58`), and model the complete single-storey slab-on-grade interior (`z_slab = +0.02..+0.32 m`, standard `+2.76 m` and raised `+2.94 m` `2×4` ACT ceilings with `3500K` recessed `2×4` troffers, West Entry Vestibule `100A` with potted green plant in South sidelight, Central Foyer `100B`, North Vestibule `100C` + N–S Corridor `100`, Accordion-Divided Chapel/Classrooms `110`+`111`, Multi-Purpose Lounge & Ping-Pong/Game Hall `112`, Serving Kitchen `113`, Restrooms `114/115`, Mechanical `118`, West Study/Offices `101`–`106`, and drawn/parted off-white window draperies matching `REF-14`) with zero window-partition collisions and zero vertices below `z = 0.00 m`.

6. **Monochrome flat brick & wrong window trim (`Materials & colour 1.5`):**
   - **Current asset:** Uses uniform flat terracotta `(0.31, 0.105, 0.070)` with protruding `LDS_Institute_Stone` surround boxes around all 4 sides of the 2 windows.
   - **Real building (`REF-01`, `REF-03`, `REF-06`):** Windows have **NO full stone surrounds** — they sit recessed `~0.08–0.10 m` directly into dark red-brown running-bond brick (`subtle multi-tone brown-red variation + dark/weathered mortar`), with **only a thin pale precast/limestone bottom sill** (`~0.06–0.07 m` high) and slim dark bronze-black aluminum frames (`~0.05 m`), while the mansard skirt shows subtle horizontal **dark charcoal-brown architectural shingle coursing**!
