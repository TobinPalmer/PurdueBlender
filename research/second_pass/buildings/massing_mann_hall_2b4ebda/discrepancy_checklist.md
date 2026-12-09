# Second-Pass Discrepancy Checklist — `massing_mann_hall_2b4ebda`

- **Baseline Asset Audited:** `modular/buildings/massing_mann_hall_2b4ebda.blend` (LFS `sha256: 2db3f4fbfc6fa399ad05fe85c72990e3f1c6f6daf0e9ac48cc94cd0b5df4e712`, `712,578` bytes, `1` mesh object `"Mann Hall"`, `4,028` verts, `1,014` faces)
- **Baseline Builder Audited:** [`modular/buildings/build_massing_mann_hall_2b4ebda.py`](../../../../modular/buildings/build_massing_mann_hall_2b4ebda.py)
- **Baseline Render & Grade Audited:** [`audit/massing_mann_hall_2b4ebda/preview/mann_hall_isometric.png`](../../../../audit/massing_mann_hall_2b4ebda/preview/mann_hall_isometric.png), [`audit/massing_mann_hall_2b4ebda/independent_grade/r1/grade.json`](../../../../audit/massing_mann_hall_2b4ebda/independent_grade/r1/grade.json) (First-pass score `8.2/10`, with `0.8/2.0` on *Facade, entrances, and distinctive architecture*)

---

## 1. Root-Cause Forensic Finding (`[TRAP-01]`)

- **Misidentified Photo Used in First Pass:** The archived file `audit/massing_mann_hall_2b4ebda/sources/purdue_official_mann_hall_photo.jpg` (from `research.purdue.edu`, also AI-upscaled on `fortunearchitecture.com` as `Mann-Building-Night.webp`) **does not depict Mann Hall**—its brick wall signage reads `"... LECTURE CENTER"`, it lacks Mann Hall's continuous `0.86 m` buff limestone plinth, it has `7×7` glass bays with an outward-stepping `3`-row vertical metal wall, and it shows a 4-column white barrel canopy absent from Mann Hall (`D3`). Similarly, `Mann-Building-Purdue-University.webp` on `fortunearchitecture.com` depicts a `"Community Health Network"` medical building in Indianapolis. Every discrepancy below compares the baseline asset against **verified real Mann Hall evidence** (`P01..P08`, `PLAN1`, `A01..A03`, `L1`, `G1..G3`).

---

## 2. Ranked Architectural & Technical Discrepancies

### P0 — Primary Massing, Roofscape & Signature Rotunda Drum Defects

1. **`[DISC-01]` Completely Missing `14.33 m` Cylindrical Glass Rotunda Drum (`Z = +13.62 → +15.43 m`) & Sloped Clerestory Monitor (`Z = +10.52 → +11.88 m`):**
   - **Baseline (`mann_hall_isometric.png` & `build_massing_mann_hall_2b4ebda.py` L188–192):** Places a flat grey roof across the entire footprint at `Z = +9.28 m` (`parapet_top`) with a small fictional rectangular grey box (`10.0 × 13.0 m`, `Z = +11.28 m`) in the center.
   - **Reality (`L1`, `P01`, `P02`, `P05..P08`, `PLAN1`, `A01`, `D1`, `D2`):**
     - **Cylindrical Glass Rotunda Drum:** Mann Hall's defining landmark! Centered at **`(-764.48, -473.48) m`** with outer radius **`R = 7.163 m` (`14.33 m = 47.0 ft` diameter)**, rising **`3.6–5.4 m` above the 2-story roof** as a **`24`-facet (`15°` module) × `4`-ring curved/faceted blue-green aluminum curtain-wall cylinder** capped by a `0.45 m` brushed-silver fascia ring that **tilts `7.28°` upward from North (`+13.62 m`) to South (`+15.43 m`)** with a light-grey flat membrane roof inside!
     - **Wedge-Shaped Sloped Clerestory Monitor Spine:** Rises above the West-Central 2-story roof across `X ∈ [-776.2, -760.5], Y ∈ [-513.5, -460.0] m` (`PLAN1`, `D2`), **pitching `1.8°` upward from South (`+10.52 m`) to North (`+11.88 m`, median `+11.28 m = 37.0 ft` GIS `R`!)**, lined with continuous `1.524 m`-module clerestory ribbon windows along its West, North, and East cheeks (`P01, P02, P07`).

2. **`[DISC-02]` Missing Stepped 1-Story vs 2-Story Massing Across East, NE, SE & SW Wings:**
   - **Baseline (`L140–142`):** Extrudes **every single edge** of the 40-vertex polygon uniformly to 2 stories (`Z = +9.28 m` parapet)!
   - **Reality (`L1`, `P01`, `P03`, `PLAN1`, `A01`, `D1`, `D2`):** Nearly **half of Mann Hall's ground footprint is strictly 1-story (`+5.02..+5.17 m` white TPO deck / `+5.89 m` silver parapet fascia)** stepping back to 2-story (`+9.46 m` deck / `+10.00 m` parapet) interior volumes:
     - **NE 1-Story Red-Brick Wing (`V37 → V38 → V39 → V00 → V01`, `X ∈ [-758.17, -746.27], Y ∈ [-473.60, -459.19] m`):** `1-story` (`+5.02 m` deck, `+5.89 m` silver fascia) topped by a **white 2-rail painted pipe terrace guardrail (`Z = +6.25 m`)**, while the 2-story North brick tower (`V36..V34`, `+10.08 m`) rises behind `X = -758.17 m`!
     - **East Mid-North (`V02..V03`) & Mid-South (`V06..V07`) 1-Story Red-Brick Projections (`X ∈ [-750.90, -746.30] m`):** Both `4.57 m × 12.19 m` outer bays are **`1-story` (`+5.16 m` deck / `+5.89 m` silver fascia)**, while the **2-story East-Central red-brick mass (`+9.48 m` deck / `+10.00 m` coping)** steps `4.57 m` West to `X = -750.90 m` (`V04..V05`, `V08..V09`)!
     - **South & SE 1-Story Wing (`V10 → V11 → V19 → V20` and southern `6.1 m` of `V21 → V20`):** The entire SE/South block (`Y < -504.08 m` on East, `Y < -512.0 m` on West) is **`1-story` (`+5.17 m` white TPO deck / `+5.89 m` silver parapet)**, creating the crisp 2-story-to-1-story step halfway along `V21 → V20`!

---

### P1 — Material Palette, Curtain-Wall Grids, Metal Panels & Entrances

3. **`[DISC-03]` Completely Wrong Material Distribution & Missing `0.86 m` Buff Limestone Plinth:**
   - **Baseline (`L106–113, L196–206`):** Paints the entire building uniform medium grey (`0.60, 0.63, 0.64`) with dark charcoal mullions (`0.035, 0.047, 0.055`), a dark grey roof (`0.16, 0.18, 0.19`), zero limestone base, zero East red brick, and a single flat `3.4 m` red-brown patch pasted on the SW West wall!
   - **Reality (`P01..P04`, `A01`, `D3`, `D4`):**
     - **Continuous `2`-Course Buff Indiana Limestone Plinth (`Z = 0.00..+0.86 m`):** Wraps **all four elevations** (` brick, metal, and curtain-wall bases alike`), interrupted only at doorways.
     - **East & North-East Envelope:** Warm **running-bond modular red-orange face brick** (`0.06773 m/course`) across `V34..V39` and `V00..V10` (both 1-story projections and 2-story step-back masses), crowned by **clear-anodized brushed-silver composite parapet fascias** (`0.83 m` tall on 1-story, `0.42–0.54 m` on 2-story).
     - **West Envelope (`V33..V20`):** Alternating **green-tinted low-E curtain walls with clear-anodized silver mullions** (`NOT` charcoal!) and **`5 × 4` flat silver-grey composite metal panel bays** (`V29→V28` and `V25→V24`, `2.44 × 2.15 m` panels).
     - **Roof Decks:** **Bright white TPO membrane** (`#ECEEEB`) on all 1-story, 2-story, and clerestory roofs (`A01, A02`), **NOT** dark charcoal!

4. **`[DISC-04]` Wrong Window/Door Schedules & Missing Post-2007 North Entrance Canopy:**
   - **Baseline (`L145–181, L209–231`):** Places generic `1.55 m` blue rectangles on East/North/South, tiny floating F2-only squares on West (`mann_hall_isometric.png`), and a misplaced `4.6 × 1.35 m` canopy in the middle of the **South** loading-dock facade!
   - **Reality (`P01..P04`, `A01`, `G3`, `D2..D4`):**
     - **North (`V34→V33`, `14.30 m`):** `7`-bay 2-story green-tinted curtain wall (`Bay 1` `MANN-6` double aluminum doors at `X ≈ -766.5..-764.7 m` + narrow `0.65 m` sidelite + `5` wide `2`-lite bays) sheltered by the **post-2007 dark-grey rectangular North entrance canopy** (`X ∈ [-766.5, -760.5], Y ∈ [-458.7, -455.8], Z ≈ +4.1..+4.8 m`, `A01, L1`), plus `6×3` ribbon window on NE 1-story North wall `V37→V38`.
     - **East (`V38→V11`):** `4×3` horizontal ribbon windows (`6.10 × 2.18 m`) centered on each of the three 1-story brick bays (`V38→V39`, `V02→V03`, `V06→V07`), F2 `4`-lite ribbon window on the 2-story brick mass, and 1-story curtain wall on SE bay `V10→V11`.
     - **West (`V33→V20`):** Exact 7-part sequence (`8`-col CW → `3.05 m` recessed door bay → `5×4` blank silver metal bay w/ Col-1 flush door → `3.05 m` recessed window slot → `5×4` blank silver metal bay → `3.05 m` recessed stair/door bay → `8`-col stepped 2st/1st SW CW; **zero** punched windows inside the `5×4` silver metal panels!).
     - **South (`V20→V19→V11`, `26.40 m`):** Continuous 1-story `18`-column green-tinted aluminum curtain wall (`4` angled bays on `V20→V19` containing `MANN-8` ADA entry + `14` bays on `V19→V11`, **zero** South canopy!).

---

### P2 — Second-Pass Asset Hierarchy, Interior Glazing Backing & Coordinate Rules

5. **`[DISC-05]` Missing `AssetRoot` Empty, Opaque Sticker Glazing & Zero Interior Glazing Support:**
   - **Baseline (`reopen_validation.json`):** Single opaque shell mesh `"Mann Hall"` directly in `Asset_massing_mann_hall_2b4ebda` (no `AssetRoot` empty at `(0,0,0)`), opaque painted window stickers (`0.025 m` offset), and `interior_status = none`.
   - **Second-Pass Requirement (`Brief §1.6 & §5`):** Parent all objects under `AssetRoot` at `(0,0,0)` identity **while keeping mesh vertices in Campus World XY (`[-779.71, -746.27], [-517.96, -457.56]`)** (`kind: "massing"`, `placement_origin_xy_m: null`), keep all geometry at **`Z >= 0.00 m`** (`sp_render.py` ground rule), and provide physical transmissive/reflective glass backed by interior floor slabs (`Z = 0.00, +4.57 m`), ceilings, open NW atrium stair, and rotunda drum shaft so daylight/twilight renders show no black voids or slab-across-window artifacts (`P01, P04..P07`).
