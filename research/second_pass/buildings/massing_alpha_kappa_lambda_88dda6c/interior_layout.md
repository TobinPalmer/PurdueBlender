# Alpha Kappa Lambda (`massing_alpha_kappa_lambda_88dda6c`) — Second-Pass Interior Layout & Evidence Dossier

- **Building:** Alpha Kappa Lambda — Kappa Chapter House (`BLDG_ABBR = SOAKL`, `BUILDING_1 = 6910`, Purdue GIS `FID 784` / live `FID 688`), **417 Waldron Street, West Lafayette, IN 47906**
- **Queue Rank, Stable ID & Owner:** Rank **74** · `massing_alpha_kappa_lambda_88dda6c` · **Rossen** (`AGENT.md` 10/10 exterior + interior scope; extends exterior [README.md](README.md))
- **Total Finished Area (`G3`):** **`16,406 sq ft` (`1,524.17 m²`)** across 3 structural above-grade volumes (`Vol. 1` 2 stories, `Vols. 2 & 3` 3 stories) plus a full finished lower level (`Tippecanoe County Assessor Layers 63/68/69`, `Record 1110036736`).
- **Documented Interior Campaigns (`I1–I6, P1–P3, H1–H3`):**
  1. **ca. 1902 Residence & 1950 Basement Remodel (`I6`, `H3a`):** Original 2-story house (`Vol. 1`, `136.78 m²` / `1,472 sq ft` per floor); *The Logos* (Fall 1950, p. 4, `I6`) documents remodeling its basement with a **kitchen, dining room, and recreation room**.
  2. **May 1967 – October 1968 `$300,000` Chapter House Expansion (`I3`, `H2`, `H3b`, `G3`):** Dedicated Oct. 26, 1968 (*The Logos*, Nov. 1968 p. 7 & April 1969 p. 17, `I3`), adding the **3-story masonry/CMU + brick Neo-Mansard L-wing (`Vols. 2, 2B & 3`, `~319 m²` / `3,433 sq ft` per floor)** integrated with `Vol. 1` to house **`64` men in two-man study rooms (`grouped into 5 study areas`) and separate sleeping dormitories**, with a **two-story central entryway**, **large 1st-floor formal living room**, and **lower-level dining and lounge areas**.
  3. **ca. 1999–2000 Front Foyer/Portico Remodel & 2022 Return Upgrades (`I1, I2, P2, P3b, H1`):** Created `Vol. 1`'s **double-height East marble entrance foyer (`Z = +1.15 → +5.75 m`)** with 3 marble risers, pedimented gable clerestory, and classical dentil cornice (`I1`), alongside commercial `2×4` LED troffer lighting, mottled VCT social-hall tile, and dark-bronze storefront exit hardware (`I2`).

---

## 1. Evidence Provenance, Public Floor-Plan Status & Confidence Codes

All interior sources (`I1–I7`) and exterior cross-checks (`P1–P3, H1–H3, A1–A3, D1, G1–G3`) are indexed in [reference_index.json](../../../../audit/massing_alpha_kappa_lambda_88dda6c/second_pass/reference_index.json):

- **Public Floor Plans / Fire-Evacuation Maps Status (`Verified Unavailable`):** **No public graphical architectural floor plans, room-finder maps, or wall-mounted fire-evacuation diagrams are published online.**
  - Purdue GIS `FID 784` (`G1`) marks `SOAKL` as privately owned (`OWNER = "GREEK"`, `PU_Occupie = "N"`) with non-public internal network path `G:\GIS\web_pages\html_pages\SOAKL.html` and placeholder `NUM_LEVELS = 1`, `F01..F15 = 0`, `B = 0`.
  - Purdue Office of Emergency Preparedness (`purdue.edu/emergency_preparedness/bep/index.html`) hosts no Building Emergency Plan (BEP) for private Greek chapters (`SOAKL`).
  - Purdue Archives Kappa Chapter file (`archival_objects/34578`) and Veridian *Exponent* (`historicalnewspapers.lib.purdue.edu`) return HTTP `403`, and Tippecanoe County's Beacon property-card portal is bot-gated (not bypassed per `AGENT_BRIEF.md` §6).
- **Primary Interior Sources Retrieved:**
  - **`I1` & `P3b` (*InsideAKL* Winter 2022 Cover & March–April 2022 p. 8):** Full-height color interior views of `Vol. 1`'s double-height East marble foyer (`Z = +1.15 → +5.75 m`), 3 marble steps, oak door/sidelights, rectangular & triangular gable transoms, dentil cornice, and flanking `1/1` windows.
  - **`I2` (*InsideAKL* March–April 2022 p. 8, streams `obj82` & `obj80`):** Two 2022 color views of the `1F` Courtyard Reception / Chapter Social Hall (`12×12` VCT floor, stained-oak raised-panel wainscot dado w/ ledge, cream upper drywall, `2×4` acoustic ceiling & LED troffers, and `Vol. 2B` dark-bronze storefront door looking East onto the NE parking court).
  - **`I3` (*The Logos*, Nov. 1968 p. 7 & April 1969 p. 17 + June 1968 p. 12):** Official AKL National Housing specification (`$300,000`, `64` men, 2-man study rooms in `5` study areas + separate dormitories, 2-story central entryway, `1F` formal living room, lower-level dining & lounge) plus 1968 architectural rendering resolving `Vol. 3` East's southern 3-story window stack (`Y ≈ 160.5 m`).
  - **`I4` (*1998 Purdue Debris* p. 251, `ptr 61798`):** High-angle interior photo of the 1968 **Two-Story Central Entryway**, `2F` speckled terrazzo gallery walkway & knee-wall rail, `1F` baby grand piano under dropped soffit, and patterned leaded-glass interior screen.
  - **`I5` (*1979 Debris* p. 285 & *1999 Debris* p. 210, `ptr 55908`):** `1F` Trophy / Formal Parlor wood paneling, trophy mantle, plaques, wide stained-wood cased archway, and AKL crest podium.
  - **`I6` (*The Logos*, Fall 1950 p. 4) + `G3` (`Assessor Layer 37/63`):** Proves lower-level kitchen/dining/recreation lineage and reconciles `16,406 sq ft` finished area.
  - **`I7` (*InsideAKL* Winter 2024 p. 9 + `P1`):** Night-lit `Vol. 2` East `2F` study room (`V2_E2_W1`) proving warm cream interior walls, silver center mullion, slab-free opening, and half-drawn dark curtain.

| Tag | Meaning |
|---|---|
| **`[M]`** | Measured from 2018 USGS QL2 LiDAR (`D1`), 3-inch IGIO orthophotos (`A1, A2`), Purdue GIS `FID 784` (`G1`), OSM `way/301841244` (`G2`), or Assessor `Layer 37/63` (`G3`) |
| **`[P]`** | Directly observed in interior or through-glazing photographs (`I1–I5, I7, P1–P3, H1–H2`) |
| **`[T]`** | Verified in published AKL housing reports (*The Logos* 1950/1968/1969 `I3, I6`; *InsideAKL* 2022–2024 `I1, I2, I7`) |
| **`[EST]`** | Explicit architectural estimate constrained by the `64`-man / `5`-study-area program, window piers, and structural envelope |

---

## 2. Floor Count, `16,406 sq ft` Area Balance & Vertical Level Schedule

- **Coordinate Datum (matches [README.md](README.md) §2):** Campus-world metres (`+X` East, `+Y` North, `+Z` Up; `Z = 0.00 m` = `189.450 m NAVD88` East front walk grade; **all modelled geometry strictly `Z >= 0.00 m`**). Exterior masonry/brick walls are `0.30 m` thick (`1968 Debris` `H3b` shows CMU block backup + brick veneer); interior partitions are `0.12–0.15 m` (`[EST]`).
- **Floor Count by Volume & `16,406 sq ft` (`1,524.2 m²`) Assessor Reconciliation (`[M/T]` — `G3, I3, I6`):**
  - **Volume 1 (`SE Parlor/Foyer Block`, `X ∈ [-396.10, -383.85], Y ∈ [131.50, 143.80] m`, `136.78 m²` / `1,472 sq ft` gross/floor):** **2 above-grade stories (`1F`, `2F`) + 1 finished Lower Level (`B`)** = `3 × 1,472 = 4,416 sq ft` (less `~250 sq ft` double-height East foyer void at `2F`). *(Unconditioned `4:12` hipped attic above `+6.75 m` eave).*
  - **Volumes 2, 2B & 3 (`1968 L-Shaped Wing + North Wing`, `~319.0 m²` / `3,433 sq ft` gross/floor):** **3 full above-grade stories (`1F`, `2F`, `3F`) + 1 finished Lower Level (`B`)** = `3 × 3,433 = 10,299 sq ft` above grade + `~1,940 sq ft` finished lower-level dining/kitchen/lounge (`+ ~1,490 sq ft` mechanical/storage) = **`16,406 sq ft` total finished living area** (`exact match to Tippecanoe Assessor Layer 63 FinishLivingArea = 16406!`).

| Level & Volume | Finished Floor `Z` (m) | Structural Slab `Z` (m) | Ceiling `Z` (m) | Clear Height (m) | Exterior Window / Spandrel Alignment Check (`Zero Slab-Cut Proof`) |
|---|---:|---:|---:|---:|---|
| **Lower Level (`B`, All Vols)** | **`-1.85`** `[EST]` | `-2.05 .. -1.85` | **`+0.75`** `[EST]` | `~2.60` `[EST]` | **Not modelled (`Z < 0.00 m`, §3 `sp_render` rule).** Houses 64-man Dining Room, Commercial Kitchen & Chapter Lounge (`I3, I6`). |
| **`Vol. 2B` Courtyard Entry** | **`+0.15`** `[M/P]` | `0.00 .. +0.15` | **`+2.95`** `[P]` | `2.80` `[P]` | Matches NE parking-lot grade (`+0.08 m`, `D1`) and `H2b`/`I2` dark-bronze storefront door + overhead glass transom (`Z = +0.15..+2.95 m`). |
| **`Vols. 2 & 3` First Floor (`1F`)** | **`+1.05`** `[M/P]` | **`+0.85 .. +1.05`** | **`+3.60`** `[P/EST]` | **`2.55`** `[P]` | Matches `I2` `~2.55 m` `2×4` acoustic ceiling, `H2a` `1F` curtain-bay sill (`+1.05 m`) & head (`+2.95 m`), and sits `1.10 m` below `Vol. 3` East `1F` window sill (`+2.15 m`). |
| **`Vol. 1` Sunken Marble Foyer** | **`+1.15`** `[M/P]` | **`+0.90 .. +1.15`** | **`+5.75`** `[P]` | **`4.60`** `[P]` | **Double-height hall (`I1, P3b`):** `3` marble risers (`3 × 0.21 m = 0.63 m`) climb East to `+1.78 m` front door; `+5.75 m` dentil ceiling clears `+3.95..+5.55 m` rectangular & gable transoms! |
| **`Vol. 1` First Floor (`1F`)** | **`+1.78`** `[M/P]` | **`+1.55 .. +1.78`** | **`+4.32`** `[EST]` | **`2.54`** `[EST]` | Locked to measured `+1.78 m` East portico terrace (`D1, P2, P3b`). Gives `0.47–0.67 m` interior sill below `+2.25..+2.45 m` `1F` windows and clears `+4.15 m` heads. |
| **`Vols. 2 & 3` Second Floor (`2F`)** | **`+4.28`** `[M/P]` | **`+4.00 .. +4.28`** | **`+6.72`** `[P/EST]` | **`2.44`** `[EST]` | Concealed inside verified white spandrel bands (`Z = +2.95..+4.25 m` on `Vol 2 N` `H2a`; `+3.15..+4.25 m` on `West` `A1`). Clears all `2F` sills (`+4.45..+4.90 m`) & heads (`+5.75..+6.45 m`). **Cut out `2F` void in 2-story central entryway (`§4.2`)!** |
| **`Vol. 1` Second Floor (`2F`)** | **`+4.55`** `[M/EST]` | **`+4.32 .. +4.55`** | **`+6.55`** `[EST]` | **`2.00–2.35`** | Clears `+4.15 m` `1F` window heads and `+4.85..+4.95 m` `2F` sills; ceiling sits below `+6.75 m` boxed hip eave. **Omit `2F` slab over East Foyer well (`X ∈ [-387.8, -383.85], Y ∈ [136.6, 139.3] m`)!** |
| **`Vols. 2 & 3` Third Floor (`3F`)** | **`+6.95 / +7.35`** `[M/P]` | `+6.72..+6.95` (`V2 E/N`)<br>`+7.10..+7.35` (`W & V3`) | **`+9.65`** (`V2`)<br>**`+9.55`** (`V3`) | **`2.20–2.70`** | `V2` East/North `3F` windows start at `Z = +7.00 m` (`P1, H2a`) → place `V2` East/North slab at **`+6.72..+6.95 m`** (`2 steps / 0.40 m` below West/North dorm slab **`+7.10..+7.35 m`**, hidden behind `+6.25..+7.35 m` spandrels `A1, H2a`). Roof slabs sit below `+10.65 m` (`V2`) & `+9.94 m` (`V3`) TPO decks. |

---

## 3. Below grade (not modelled: sp_render ground constraint)

Per `AGENT_BRIEF.md` §1.5, `scripts/second_pass/sp_render.py` places `SP_Ground` at the lowest `Z` of any object in `Asset_massing_alpha_kappa_lambda_88dda6c`. Any mesh below `Z = 0.00 m` (`189.45 m NAVD88`) drops the ground plane and exposes a false foundation plinth in official exterior renders. **All below-grade lower-level geometry (`Z < 0.00 m`) is therefore omitted from the `.blend` (`strict min_z >= 0.00 m`)**, terminating interior basement stairs at closed fire doors at `1F` (`Z = +1.05 m` / `+0.15 m`).

- **Documented Below-Grade Program (`[T]` — *The Logos* Fall 1950 p. 4 `I6` & April 1969 p. 17 `I3`, `G3` `16,406 sq ft`):**
  1. **64-Man Chapter Dining Hall (`est. Vol. 2 Lower Level, X ∈ [-403.3, -393.0], Y ∈ [143.0, 157.7] m, ~145 m²` `[T/EST]`):** Primary chapter meal & banquet room (`"the dining and lounge areas on the lower level"`, `I3`, succeeding the 1950 basement dining room `I6`), accommodating 64 brothers at long tables `[EST]`.
  2. **Commercial Chapter Kitchen, Dishwashing & Dry Storage (`est. Vol. 2 Central/NW Lower Level, X ∈ [-403.3, -395.5], Y ∈ [150.0, 158.0] m, ~65 m²` `[T/M/EST]`):** Commercial cooking line whose vertical exhaust riser aligns directly beneath the measured **spun-aluminum rooftop exhaust fans on `Volume 2`'s deck** at `(-398.6, 155.4 m, Z = +11.78 m)` and twin vents `(-399.6, 152.6)` / `(-398.6, 153.2 m)` (`D1, A1, A2` `[M]`).
  3. **Lower-Level Chapter / Recreation Lounge (`est. Vol. 1 & Vol. 2 East Lower Level, X ∈ [-395.8, -384.2], Y ∈ [131.8, 152.5] m, ~160 m²` `[T/EST]`):** Informal chapter/TV/game lounge and ritual chapter room (`"recreation room"` in `I6`; `"lounge areas on the lower level"` in `I3`), plus boiler/HVAC mechanical (`connected to the 2 SW outdoor condensers at (-397.1, 129.3..130.6 m)` `A2`) and resident laundry `[EST]`.

---

## 4. Circulation, Entrances, Double-Height Foyers & Staircases (`1F–3F`)

1. **Volume 1 Double-Height East Marble Entrance Foyer (`X ∈ [-387.80, -383.85], Y ∈ [136.60, 139.30] m`, `Z = +1.15 → +5.75 m` — `[P/M]` in `I1, P2, P3b, H1`):**
   - **Recessed Vestibule & `3` Veined-Marble Risers (`[P]` in `I1, P3b`):** Entering west through the recessed portico door (`V1_E1_ENT` at `X = -384.50 m, Y ∈ [136.95, 138.95] m, Z_threshold = +1.78 m`), **three wide risers (`2.20 m` N–S × `0.30 m` tread, `0.21 m` riser = `0.63 m` total drop)** clad in polished warm beige/taupe grey-veined marble/travertine descend west to the **sunken marble foyer landing (`Z = +1.15 m`, extending to `X ≈ -387.80 m`)**, guarded on the South (`Y = 136.85 m`) by a matte-black wrought-iron tubular handrail on square posts (`P3b`).
   - **Double-Height Clerestory Archway & Dentil Cornice (`[P]` in `I1`):** Above the honey-stained paneled oak front door (`overhead hydraulic closer on North/right interior side`) and flanking sidelights (`Z = +1.78..+3.88 m`), a crisp white-trimmed **rectangular dark-tinted glass transom (`1.90 × 0.75 m, Z = +3.95..+4.70 m`)** and **2-pane triangular pedimented gable clerestory (`Z = +4.78..+5.55 m`, central white vertical mullion)** sit inside a **gable-headed drywall archway reveal**, crowned along the `+5.75 m` ceiling perimeter by a **white classical dentil cornice (`I1`)**.
   - **Flanking Raised Parlor Alcoves (`Z = +1.78 m`, `[P]` in `I1, P3b`):** North (`Y ∈ [139.30, 143.50] m`) and South (`Y ∈ [131.80, 136.60] m`) of the sunken marble well, `Vol. 1`'s `1F` floor stays at **`Z = +1.78 m`** (plush taupe-brown carpet, `0.12 m` medium-dark stained oak baseboard, and `V1_E1_W1` / `V1_E1_W2` tall `1/1` windows framed in `0.11 m` stained-oak casings & aprons with dark-brown horizontal venetian blinds).

2. **1968 Two-Story Central Entryway, `2F` Terrazzo Gallery & Main Open Stair (`Vol. 2 East / North`, `X ∈ [-391.75, -386.00], Y ∈ [148.50, 152.55] m`, `Z = +1.05 → +6.72 m` — `[P/T]` in `I3, I4, H2a`):**
   - **Double-Height Atrium & North Curtain Bay (`I3, I4, H2a`):** Explicitly named in *The Logos* (April 1969, `I3`) as **`"the two story central entryway"`**, positioned behind `Vol. 2`'s North **3-column × 3-story glazed spandrel curtain bay (`X ∈ [-388.35, -386.15], Y = 152.85 m`, `H2a`)** and adjacent to the `Vol. 2B` courtyard entry (`I3` rendering shows figures entering here).
   - **`2F` Speckled Terrazzo Balcony Gallery (`Z = +4.28 m`, `[P]` in `I4`):** *1998 Debris* p. 251 (`I4`) looks down from the `2F` gallery into this two-story volume, verifying:
     - **Upper Gallery Walkway (`~1.50 m` wide along South/West perimeter of well):** Surfaced in **medium-grey/tan speckled terrazzo tile** and edged by a **`~0.95 m`-tall solid white drywall knee-wall guardrail topped with a `0.12 m` dark-stained wood cap rail** (`I4` bottom-left).
     - **Open Multi-Flight Main Stair (`1F +1.05 m ↔ 2F +4.28 m`, continuing to `3F +6.95/+7.35 m`, `[P/EST]`):** Ascends within the central hub (`X ∈ [-392.8, -389.5], Y ∈ [148.8, 152.5] m`) linking the `1F` foyer/living level (`Z = +1.05 m`, `0.10 m` ramp/threshold to `+1.15 m` `Vol. 1` marble foyer) to the `2F` terrazzo gallery (`+4.28 m`, `1` riser `+0.27 m` into `Vol. 1` `2F` `+4.55 m`) and `3F`.
     - **Interior Screen & Soffit (`[P]` in `I4`):** Wide dropped drywall beam soffit (`Z ≈ +3.60 m`) along the East/South parlor edge sheltering a **black baby grand piano** on dark carpet (`I4` top-left), plus an interior **multi-pane geometric patterned/leaded glass partition screen** (`I4` right) and flush dark-trimmed corridor doorway.

3. **`Vol. 2B` NE Re-Entrant Storefront Vestibule & Enclosed 3-Story Fire Stair (`X ∈ [-393.00, -391.75], Y ∈ [151.00, 155.20] m`, `Z = +0.15 → +9.65 m` — `[P/M]` in `H2b, I2, G3`):**
   - **East-Facing Courtyard Storefront Exit (`X = -391.75 m, Y ∈ [152.85, 154.95] m, Z = +0.15 → +2.95 m`):** Verified from outside in `H2b` and from inside in `I2` (`Zoom 2`): **dark-bronze anodized aluminum commercial storefront frame**, full-lite glass exit door (`overhead closer & panic bar`), adjacent glass sidelight, and rectangular clear glass overhead transom (`Z = +2.20..+2.95 m`) looking directly East across the paved NE parking court.
   - **Enclosed Secondary / Egress Stairwell (`Z = +0.15 → +1.05 → +4.28 → +7.35 m`):** Lit at `2F–3F` by the narrow **`0.55 m`-wide vertical stairwell window/spandrel slot** in the `Y = 152.85 m` re-entrant crease (`Z = +3.50..+8.30 m`, `H2b`), providing code-required second egress from `Vols. 2 & 3` upper residential levels and enclosed access down to the Lower Level (`closed fire door at +0.15/+1.05 m`).

4. **Residential Corridors (`1F–3F`, `[EST]` constrained by `2.6–3.2 m` window piers):**
   - **`Vol. 2` West Stem N–S Corridor (`X ∈ [-396.8, -395.3], Y ∈ [143.0, 158.0] m`, `~1.45 m` clear width `[EST]`):** Divides the `4.0 m`-deep West study-room bank (`X ∈ [-403.35, -399.3] / [-396.8] m`) from East-side communal restrooms, closets, and mechanical chases (`X ∈ [-395.3, -393.0] m`).
   - **`Vol. 3` North Wing N–S Corridor (`X ∈ [-397.8, -396.4], Y ∈ [158.0, 169.8] m`, `~1.40 m` clear width `[EST]`):** Connects the central stairwell/reception hall north to study clusters and separate cold-air sleeping dormitories, terminating beneath the **rooftop access hatch curb (`X = -396.8, Y = 169.3 m`, `D1`)** via wall-mounted ship's ladder at `3F` `[EST]`.

---

## 5. Signature Communal Rooms & `64`-Man Residential Zoning (`1F–3F`)

1. **`1F` Courtyard Reception / Chapter Social Hall (`Vol. 3 South / Vol. 2 Junction`, `X ∈ [-401.25, -393.00], Y ∈ [153.00, 162.50] m`, `Z = +1.05 m`, `~78 m²` — `[P]` in `I2`):**
   - Directly adjoins the `Vol. 2B` NE parking-court storefront exit (`X = -391.75, Y = 152.85..154.95 m`, stepped `4` risers `+0.15 → +1.05 m` or ramped threshold; `I2` right panel).
   - **Verified 2022 Finishes (`I2`):** `12×12 in.` (`0.305 × 0.305 m`) mottled cream-beige commercial VCT floor; **medium-dark stained oak raised-panel wainscot dado (`0.00..1.10 m` above floor) with `~0.12 m` projecting horizontal oak cap ledge** & oak baseboard; smooth warm cream painted upper drywall (`round white wall clock centered on North/West wall`); **`2×4` ft (`0.61 × 1.22 m`) white suspended acoustic ceiling (`Z = +3.60 m`, `2.55 m` clear)** with flush `2×4` LED troffers.

2. **`1F` Large Formal Living Room & Masonry Fireplace Hearth (`Vol. 2 East Arm`, `X ∈ [-392.80, -385.95], Y ∈ [143.80, 149.20] m`, `Z = +1.05 m`, `~38 m²` + Central Entryway open flow — `[T/P/M]` in `I3, I4, I5, P1`):**
   - Documented in *The Logos* (`I3`: **`"large formal living room on the first floor"`**).
   - **East Engaged Fireplace Hearth (`X = -385.95, Y ∈ [146.15, 147.85] m`, `[M/P]` in `P1, H2b, D1`):** Exterior `1.70 m`-wide stepped brick chimney (`stepping to 1.30 m above Z = +3.55..+4.25 m` via limestone weather-table) anchors a **`~1.60 m`-wide red-brown brick / stained-oak mantel fireplace** on the windowless East wall (`backed to the north by the solid brick wall under V2_E1_PENT`, ideal for framed chapter composites). Plush neutral taupe/charcoal carpet (`I4`), leather/fabric sofas, coffee tables, and baby grand piano (`I4`).

3. **`1F` SE Trophy Parlor, Chapter Library & House Officer Suite (`Vol. 1`, `X ∈ [-395.80, -384.15], Y ∈ [131.80, 143.50] m` around Sunken Foyer, `Z = +1.78 m`, `~112 m²` — `[P]` in `I1, I5, P3b`):**
   - **South Formal Trophy Parlor (`Y ∈ [131.80, 136.60] m`):** Lit by `Vol. 1`'s **three South `1F` `1/1` windows (`X ≈ -393.8, -389.2, -385.8 m`)** and East portico bay window **`V1_E1_W1`**; connected via wide dark-stained oak cased openings (`I5-B`), displaying vertical wood paneling / stained-oak wainscot, trophy shelf/mantle with championship cups & shield plaques (`I5-A`), and stained-wood AKL Kappa crest podium (`I5-C`).
   - **North Parlor / Chapter Study Library (`Y ∈ [139.30, 143.50] m`):** Lit by East portico window **`V1_E1_W2`** (`P3b, I1`) and NE terrace slider **`V1_E1_W3`** (`P1`).

4. **Upper Residential Levels — `64` Men in `5` Two-Man Study-Room Areas & Separate Sleeping Dormitories (`[T/M/P/EST]` in `I3, I7, A1, A2, H2a`):**
   - **Official Program (*The Logos* April 1969, `I3`):** **`64` men** housed in **`~28–32` two-man study rooms (`grouped into 5 study areas`)** plus **separate communal cold-air sleeping dormitories** (explaining why `Vol. 2` West has closely spaced `2.6–3.2 m` window stacks while `Vol. 3` North/Center has long windowless brick walls!).
   - **The `5` Constrained Study-Room Areas (`[T]` count = `5`, `[EST]` partition piers locked to exterior windows):**
     1. **Study Area 1 — `Vol. 2` West `1F` (`Z = +1.05 m`, `X ∈ [-403.35, -396.80], Y ∈ [143.0, 157.7] m`):** `5` two-man study rooms (`~2.8 × 4.0 m` each, `10` men) aligned one-to-one with West window stacks `W2_S1..S5` + `1` SW corner room at South stack `X = -399.85 m` (`12` men).
     2. **Study Area 2 — `Vol. 2` West `2F` (`Z = +4.28 m`):** `6` two-man study rooms (`12` men) aligned with `2F` windows of `W2_S1..S5` & South stack `X = -399.85 m`, plus communal `2F` multi-fixture restroom/shower room on East side of corridor (`X ∈ [-395.3, -393.0] m` `[EST]`).
     3. **Study Area 3 — `Vol. 2` West `3F` (`Z = +7.35 m`):** `6` two-man study rooms (`12` men) aligned with `3F` Neo-Mansard window stacks `W2_S1..S5` & South stack, plus `3F` communal restroom `[EST]`.
     4. **Study Area 4 — `Vol. 2` East `2F & 3F` (`Z = +4.28` & `+6.95 m`, `X ∈ [-391.5, -385.95], Y ∈ [143.8, 152.55] m`):** `4–5` two-man study rooms (`8–10` men) lit by East sliders `V2_E2_W1` (`night-lit in 2024 I7-B!`), `V2_E3_W1`, South return slider (`X = -387.4 m`, `P1`), and upper `Vol. 2` North 3-column curtain bay (`H2a`).
     5. **Study Area 5 — `Vol. 1` `2F` (`Z = +4.55 m`, `3` South windows + `2` East flanking windows = `4–5` rooms, `8–10` men) & `Vol. 3` Perimeter Study Suites (`2F/3F` at West stacks `Y = 162.2, 169.0 m` & East stacks `Y = 160.5, 167.2 m` resolved in `I3` = `4–6` rooms, `8–12` men):** Completes the `32` two-man study-room (`64`-bed) capacity.
   - **Typical Two-Man Study Room Fit-Out (`~2.8 × 4.0 m`, `[T/P/EST]`):** Warm cream painted drywall (`verified in 2024 night view I7-B`), commercial carpet/LVT, two built-in/wood student desks + bookshelves + desk chairs + twin wardrobes, surface LED ceiling fixture, and pale/dark curtains or horizontal blinds (`P1, I7`).
   - **Separate Cold-Air Sleeping Dormitories (`Vol. 3` `2F & 3F` Windowless Brick Zones, `X ∈ [-401.25, -393.05], Y ∈ [162.8, 166.5]` & North bay `Y ∈ [168.2, 170.1] m`, `Z = +4.28` & `+7.35 m` — `[T/M/EST]`):** Darkened, well-ventilated communal bunk rooms (`double/triple steel or wood bunk frames for ~32 men per dorm floor`) occupying the solid windowless brick bays of `Volume 3` (`A1, H2a, I3`).

---

## 6. Interior Materials, Colours & Lighting Palette (`Procedural Guidance`)

*(Visual/photographic linear sRGB estimates from diffuse daylight `I1, I2, P3b` and night interior light `I7-B` — not calibrated spectrophotometry).*

| Element | Verified Material & Locations | Est. Linear sRGB & Roughness | Sources |
|---|---|---|---|
| **East Foyer Floor & Steps** | Polished warm beige-taupe grey-veined marble / travertine (`Vol. 1` Sunken Foyer & 3 steps) | `(0.48, 0.43, 0.36)`, `roughness ~0.22` | `I1, P3b` `[P]` |
| **`2F` Central Gallery Floor** | Medium warm-grey / buff speckled cementitious terrazzo tile (`Vol. 2` `2F` balcony) | `(0.28, 0.27, 0.25)`, `roughness ~0.35` | `I4` `[P]` |
| **`1F` Social/Reception Floor** | `12×12 in.` mottled cream-beige commercial VCT tile (`Vol. 3/2` `1F` Reception Hall) | `(0.56, 0.52, 0.44)`, `roughness ~0.42` | `I2` `[P]` |
| **Parlors, Corridors & Study Floors** | Low-pile commercial taupe-brown / charcoal carpet (`Vol. 1` `1F` alcoves, `Vol. 2` Living, Study rooms) | `(0.14, 0.12, 0.11)`, `roughness ~0.92` | `P3b, I4` `[P]` |
| **Interior Walls (`All Levels`)** | Smooth painted warm cream / off-white gypsum drywall (`crisp white `(0.80,0.80,0.79)` in `Vol. 1` East Foyer) | `(0.68, 0.64, 0.56)`, `roughness ~0.78` | `I1, I2, I7-B` `[P]` |
| **Wainscot, Doors & Trim** | Medium-dark stained red-oak / walnut (`raised-panel `1.10 m` wainscot & ledge in `I2`, window casings/baseboards in `I1/P3b`, gallery cap rail in `I4`, solid wood doors) | `(0.15, 0.08, 0.045)`, `roughness ~0.44` | `I1, I2, I4, I5, P3b` `[P]` |
| **Storefront & Stair Handrails** | Dark-bronze anodized aluminum (`Vol. 2B` storefront `I2/H2b`); matte-black wrought iron (`P3b` foyer rail) | `(0.05, 0.04, 0.035)`, `roughness ~0.35` | `I2, P3b, H2b` `[P]` |
| **Ceilings & Interior Lighting** | White `2×4` acoustic T-bar grid (`I2`) or smooth white drywall + dentil cornice (`I1`); warm-white `3500K` flush `2×4` LED troffers (`I2`) & subtle foyer/study ceiling emitters (keep low emission in exterior renders so interiors never blow out!) | Ceiling `(0.78, 0.78, 0.76)`, `roughness ~0.82` | `I1, I2, I7-B` `[P]` |

---

## 7. What Is Visible Through Exterior Glazing (`Rule 7 & §1.5 Compliance`)

1. **`Vol. 1` East Portico Entrance, Sidelights, Transoms & Flanking `1/1` Windows (`P2, P3b, I1`):**
   - Through the lower sidelights and flanking `1/1` windows (`V1_E1_W1, W2`), horizontal **cream/wood venetian blinds** (`set `0.10 m` inside glass, partially open) and warm stained-oak window reveals read faintly; through the upper **rectangular (`+3.95..+4.70 m`) & triangular gable (`+4.78..+5.55 m`) transoms**, the **unobstructed double-height white foyer wall & `+5.75 m` dentil ceiling** must be visible (**zero `2F` slab cutting across the portico transoms!**).
2. **`Vol. 2` & `Vol. 3` `2-Light` Silver-Aluminum Study Windows (`P1, I7-A, I7-B, A1, H2a`):**
   - Daylight (`P1` / `I7-A`) shows **pale off-white/cream curtains or venetian blinds** (`inset `0.12–0.18 m` behind the glass, leaving ~30–50% of panes slightly open into cream-walled 2-man study rooms); night (`2024 I7-B` `V2_E2_W1`) shows **warm cream interior walls/ceilings, a dark half-drawn curtain on one side, and zero slab-cuts**.
   - **Opaque White Insulated Spandrel Panels (`H2a, A1, I3`):** On `Vol. 2` North (`Z = +2.95..+4.25 m` & `+5.75..+7.00 m`), `Vol. 2` West (`5` stacks), `Vol. 2` South (`X = -399.85 m`), and `Vol. 3` East (`2` stacks at `Y ≈ 160.5` & `167.2 m`, `I3`) / West (`2` stacks), the spandrels between floors are **opaque painted white insulated panels** — conceal all `2F` and `3F` structural floor slabs strictly behind these spandrel bands!
3. **`Vol. 2B` NE Courtyard Storefront & Stairwell Slot (`H2b, I2`):**
   - Clear/lightly tinted storefront glass at `Z = +0.15..+2.95 m` reveals the dark-bronze interior frame, `2×4` acoustic ceiling, and cream/oak-wainscoted entry hall (`I2`); the narrow `Z = +3.50..+8.30 m` crease slot shows the interior stairwell wall and flights without clipping.

---

## 8. Explicit Interior Gap & Assumption Register

| ID | Unresolved Interior Detail | Sources Checked & Why Unobtainable | Explicit Modeling Assumption (`[EST]`) |
|---|---|---|---|
| **INT-GAP-1** | **Exact CAD / Blueprint Partition Coordinates & Room Numbers** | `Purdue GIS FID 784` `SOAKL.html` is internal-only (`PU_Occupie="N"`), Purdue OEP has no `SOAKL` BEP, Purdue Archives `34578` & Veridian *Exponent* return HTTP `403`, and Tippecanoe Beacon is bot-gated. | Partition `X/Y` coordinates for the `~30–32` two-man study rooms (`5` study areas) and `Vol. 3` cold-air dormitories are placed `[EST]` strictly on solid brick piers between measured window stacks (`A1, A2, H2a, I3`). |
| **INT-GAP-2** | **Interior Photographs of `2F/3F` Bathrooms, Cold-Air Bunk Dorms & Lower-Level Kitchen** | Not pictured in 1950–2026 *The Logos* / *InsideAKL* or 1964–2007 *Purdue Debris*. | Model clean mid-century institutional tile/partition communal restrooms along the windowless interior core of `Vols. 2 & 3` (`2F/3F`) and simple bunk rows in `Vol. 3`'s windowless dorm bays `[EST]`; omit below-grade kitchen/dining per `sp_render.py` (`§3`). |
| **INT-GAP-3** | **Exact Post-2000 Connection Between `Vol. 1` East Foyer (`I1`) & `1968` Central Entryway (`I4`)** | `I1`/`P3b` looks East toward Waldron St; `I4` (`1998`) looks into the 1968 central hub prior to the ca. 2000 portico remodel. | Connect `Vol. 1`'s `+1.15 m` sunken marble foyer landing west via a wide cased opening (`0.10 m` threshold slope) directly into `Vol. 2`'s `+1.05 m` central entryway & formal living room `[EST]`. |
