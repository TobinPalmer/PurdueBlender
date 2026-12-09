# Joyful Journey Adult Day Service (`massing_joyful_journeys_abaf5c3`, Rank 223) — Second-Pass Ground-Truth Research Dossier

## 1. Identity, Manifest Contract & Authoritative Footprint
- **Official Building Name:** Joyful Journey Adult Day Service (`Joyful Journey, Inc.`)
- **Street Address:** **600 Lindberg Road, West Lafayette, IN 47906** (NW corner of Lindberg Road & North Salisbury Street)
- **Occupancy & Mission:** Non-profit adult day center providing welcoming, home-like daytime social engagement, cognitive/creative arts (*Opening Minds through Art — OMA*), music/sing-alongs, family dining, games/trivia/bingo, therapeutic garden walks, and supportive nursing/care-team services for older adults (`joyfuljourneywl.org`).
- **Manifest Contract (`modular/manifest.json`):**
  - `id`: `massing_joyful_journeys_abaf5c3`
  - `kind`: `massing` (**WORLD campus coordinates**, identity placement in `purdue_campus_master.blend`)
  - `file`: `buildings/massing_joyful_journeys_abaf5c3.blend`
  - `scene`: `Building_massing_joyful_journeys_abaf5c3`
  - `collection`: `Asset_massing_joyful_journeys_abaf5c3`
  - `root_empty`: `AssetRoot_massing_joyful_journeys_abaf5c3` at `(0.0, 0.0, 0.0)`
  - Baseline world bounds: `X = [-104.0456, -65.9148]`, `Y = [2056.2388, 2078.0803]`, `Z = [0.0, 8.76]`
  - Strict neighbor clearance: North neighbor `massing_house_869182096` begins at `Y >= 2081.82`; West neighbor `massing_house_869182098` ends at `X <= -107.12` -> site geometry remains strictly inside `X = [-106.2, -57.5]`, `Y = [2047.5, 2080.8]`.

### Calibrated 12-Vertex Orthogonal Footprint (`ORIGIN = (-85.0, 2067.0)`, `THETA = +17.8750°` CCW)
Verified directly against the existing `.blend` bottom ring (`jj_footprint_calibrated.json`) to `< 0.01 m` orthogonality:
- **West 1-Story Wing (OMA Art Studio & Gallery):** `U = -18.42 .. -7.92`, `V = -4.82 .. +4.90` + North Wing `U = -13.91 .. -3.28`, `V = +4.90 .. +9.60`
- **Center 1-Story Main Hall (Stone Gable, Covered Porch, Living Hearth, Dining & Kitchen, ADA Restroom + Rooftop Cupola):** `U = -7.92 .. +9.45`, `V = -8.75 .. +5.85`
- **East 2-Story Hipped Pavilion (1F Games/Bingo Parlor + Stair, 2F Executive Director & Care-Team Nursing Suite):** `U = +9.45 .. +17.98`, `V = -6.40 .. +5.85`

---

## 2. Ground-Truth Exterior Architecture (`sv_01..09`, `esri_z20`, 2018 3DEP LiDAR NDHM)
1. **Verified 2018 Indiana 5-ft 3DEP LiDAR NDHM Heights (`in2018_29951890_12_ndhm.tif`):**
   - `p10 = 3.13 m` (1-story eaves ~`3.10 m`), `med = 4.72 m` (1-story ridges ~`5.45 m`), `p90 = 6.46 m` (2-story eaves ~`5.95 m`), **`max = 7.95 m`** (2-story East hipped roof peak & white rooftop cupola finial!).
2. **Authentic Facade Materials & Massing (`sv_01`, `sv_02`, `sv_03`, `sv_04`, `sv_05`):**
   - **East 2-Story Hipped Pavilion (`sv_02`, `sv_04`, `sv_05`):** Rustic tan/russet stacked Indiana fieldstone 1F base (`0..3.10 m`) + warm taupe-olive horizontal lap siding 2F (`3.10..5.95 m`) with crisp white cornerboards & window casings; weathered brown-gray architectural shingle hipped roof rising to `7.95 m` accented by small **white-trimmed decorative gable wall-dormers** on both South & East eaves; dark-framed windows with **barn-red/burgundy louvered shutters** on the South facade and a tall 2F portrait window + paired 1F picture windows facing Salisbury St East.
   - **Center Stone Front Gable & Covered Porch (`sv_01`, `sv_05`):** Projecting rustic fieldstone front gable framed in white trim with two tall dark-framed windows flanked by barn-red louvered shutters; recessed covered entrance porch directly East with white columns, white railing balustrade, glazed warm wood door & white-trimmed attic-vent dormer gable; crowned on the main ridge by the **signature white square louvered rooftop cupola with concave dark bronze bell roof & spire finial** (`sv_01`, `sv_05`).
   - **West 1-Story Lap-Siding Wing & North Fenced Sensory Garden (`sv_01`, `sv_03`, `sv_04`, `esri_z20`):** Taupe-olive horizontal lap siding, crisp white trim, weathered brown-gray hipped & gabled shingle roofs, tan vinyl privacy fence enclosing the North therapeutic sensory garden patio, and silver American flagpole on the NE lawn (`sv_04`).
   - **Site & Signage (`sv_01..05`, `esri_z20`):** Curved concrete parking & rounded SE drop-off loop off Lindberg Rd, SE corner twin-post **`600`** address sign + **`Joyful Journey / Adult Day Service`** monument sign (`sv_05`), rounded foundation boxwood hedges, 3 tall conical arborvitae evergreens at the SW corner (`sv_03`), and lush deciduous shade trees framing the East & West lawns.

---

## 3. Coherent Walkable 2-Floor Interior Architecture (`joyfuljourneywl.org` Program)
1. **Welcome Foyer & Reception Desk (1F Center-South):** Warm oak reception desk, framed `JOYFUL JOURNEY • 600 LINDBERG RD` welcome sign, waiting bench & participant art.
2. **Hearth Living Room & Sing-Along Piano Lounge (1F Center-West):** Stacked fieldstone fireplace hearth w/ glowing fire & oak mantel, plush beveled sage & cream sofas/armchairs in a social circle on woven rug, upright oak sing-along piano w/ `"YOU ARE MY SUNSHINE"` sheet music.
3. **Opening Minds through Art (OMA) Creative Studio & Gallery (1F West Wing):** Bright daylight art tables w/ watercolor palettes & brush cups, freestanding wooden easels w/ vibrant participant paintings, art supply shelves & `"EVENING OF THE ARTS"` gallery wall.
4. **Communal Family Dining Room & Warming Kitchen (1F Center-East):** 4 round oak dining tables w/ floral centerpieces & curved padded chairs, warm Shaker-cabinet family warming kitchen w/ granite island, sink/gooseneck faucet, fridge, microwave & coffee urn station.
5. **Games, Trivia & Bingo Activity Parlor + Enclosed Oak Staircase (1F East Pavilion):** Activity table set w/ colorful Bingo cards, `DAILY ACTIVITY SCHEDULE` wall board, bookshelves & oak staircase ascending cleanly to 2F.
6. **Accessible Senior ADA Restroom (1F North-Center, frosted privacy window):** 4-wall warm subway tile wainscot w/ bullnose cap, 2-sink oak/granite vanity w/ faucets & mirrors, stainless towel/bin, wide-open ADA stall exposing sculpted porcelain toilet & bilateral chrome grab bars.
7. **2F Executive Director & Care-Team Nursing Office + Family Consultation Suite (2F East Pavilion):** Oak executive desk w/ grounded telemetry/care-plan monitor, nursing wellness station & supply cabinet, cozy family consultation chairs & sunlit East/South windows.

---

## 4. Primary Source Index (`audit/massing_joyful_journeys_abaf5c3/second_pass/sources/source_index.json`)
All **14 SHA-256-indexed primary sources** (Esri z19/z20 aerials, calibrated 12-vertex footprint JSON, 2018 3DEP LiDAR NDHM height stats, and 9 multi-angle Google Street View captures from Lindberg Rd & N Salisbury St) are archived in `audit/massing_joyful_journeys_abaf5c3/second_pass/sources/`.
