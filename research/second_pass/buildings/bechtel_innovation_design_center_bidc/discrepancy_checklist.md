# Second-Pass Discrepancy Checklist — `bechtel_innovation_design_center_bidc`

- **Baseline Asset Audited:** `modular/buildings/bechtel_innovation_design_center_bidc.blend` (`sha256: 4ead7f6e8009459e4060ae1878d54d643eb0cbac6d9a1dc2ddf5e456208532d8`)
- **Baseline Builder Audited:** [`modular/buildings/build_bechtel_innovation_design_center_bidc.py`](../../../../modular/buildings/build_bechtel_innovation_design_center_bidc.py)
- **Baseline Renders & Probes Inspected:** [`audit/bechtel_innovation_design_center_bidc/overview.png`](../../../../audit/bechtel_innovation_design_center_bidc/overview.png), [`audit/bechtel_innovation_design_center_bidc/validation.json`](../../../../audit/bechtel_innovation_design_center_bidc/validation.json), [`audit/bechtel_innovation_design_center_bidc_independent_grade/result.json`](../../../../audit/bechtel_innovation_design_center_bidc_independent_grade/result.json), [`audit/bechtel_innovation_design_center_bidc_independent_grade/object_list_probe.json`](../../../../audit/bechtel_innovation_design_center_bidc_independent_grade/object_list_probe.json)
- **First-Pass Independent Grade:** `0.40` (`massing_fidelity: 2/5`, `facade_opening_fidelity: 1/5`, `material_color_fidelity: 2/5`, `interior: placeholder`)

---

## 1. Ranked Architectural & Technical Discrepancies

### P0 — Primary Massing, Roofscape & Architectural Form Defects

1. **`[DISC-01]` Missing Outward-Sloping Floor 2 South/SW Curtain Wall, Overhang & Eyebrow (`Z = +3.65 → +10.42 m`):**
   - **Baseline:** Extrudes all 24 ground vertices (`FID 912`) straight up as vertical walls to `Z = +10.80 m` (`WALL_H = 10.2`), extruding ground-floor portal piers (`v11..v14`) and `1H02` vestibule (`v17..v20`) all the way to the roof!
   - **Reality (`P01..P03`, `P08`, `P11`, `PLAN2`, `L1`):** Floor 2 cantilevers over the recessed ground-floor storefronts (`e10`, `e14`) and **tilts outward at `~9.1°`** from `y = -16.65 m` (`Z = +3.65 m`) to `y = -17.73 m` (`Z = +10.42 m`) across `x ∈ [-18.05, +13.37] m`, wrapping around the `4-column` SW West return (`y ∈ [-17.00, -10.22] m` to `x = -18.77 m`), capped by a `0.47 m` brushed-silver eyebrow fascia (`Z = +9.95..+10.42 m`). Meanwhile, `1H02` (`Z = 0..+3.35 m`) and East Canopy Pier `v11..v14` (`Z = 0..+3.85 m`) are strictly **1-story** ground elements!

2. **`[DISC-02]` Completely Missing Multi-Tier Roofscape, Pentagonal Atrium Monitor (`+11.61 m`), NW Sunken Well (`+7.32 m`) & RTUs:**
   - **Baseline:** Flat uniform dark-charcoal slab (`0.15, 0.17, 0.18`) at `Z = +10.20 m` with a `0.60 m` parapet (`+10.80 m`) and a fictional rectangular box `mech_screen` (`10.0 × 5.2 m`) arbitrarily placed in the center-north (`x=-6.0, y=+8.6`).
   - **Reality (`L1`, `A01..A04`, `D1`):**
     - **Main Roof:** Bright **white TPO membrane** at **`Z = +9.81 m`** (`West metal parapet +9.98 m`, `East/NE red-brick parapet +10.07 m`) with `3` dark roof drains and `2` East plumbing vents.
     - **Central 5-Sided Pentagonal Atrium Monitor:** Rises to **`Z = +11.61 m` (North) → `+11.50 m` (South)** over `x ∈ [-8.00, +5.85], y ∈ [-6.10, +0.65] m`, with white TPO shed roof and **South + angled SW clerestory windows** (`Z ≈ +10.10..+11.25 m`).
     - **NW Sunken High-Bay Roof Well:** Drops `2.49 m` below main roof to **`Z = +7.32 m`** (`x ∈ [-16.89, +1.42], y ∈ [+6.80, +15.78] m`), enclosed on West/South/East by **silver horizontal-louvered screens (`Z = +10.12 m`, `4` louver blades)** and stepped **down** on North to a **`+7.81 m` red-brick parapet**, housing **2 grey sheet-metal RTUs** (`+10.11 m` E–W unit & `+8.51 m` N–S unit).
     - **NE Mechanical Penthouse & Stacks:** White/silver square penthouse (`x ∈ [+5.32, +8.03], y ∈ [+6.01, +9.35] m, Z = +10.91 m`) + `2` exhaust stacks rising to **`Z = +12.08..+12.64 m`**.

3. **`[DISC-03]` Missing All Three Projecting Canopies & North Exterior `137B` Mechanical Assembly:**
   - **Baseline:** Zero canopies on South or North; zero exterior mechanical housing on North.
   - **Reality (`P01..P04`, `PLAN2`, `L1`, `A01`):**
     - **South Public Entrance Canopy:** Matte dark charcoal fascia (`x ∈ [-18.05, +2.54] m`, South edge `y = -17.04 m`, `Z = +3.35..+3.85 m`) with recessed LED soffit downlights and East portal leg `v11..v14`.
     - **NW Galvanized Steel Loading Canopy:** `x ∈ [-14.42, -1.21] m` (`13.21 m` w × `1.20 m` N proj, `Z = +3.35..+3.53 m`) with `5` diagonal steel tie-rod/gusset hangers and cylindrical downlights (`P04`).
     - **NE Galvanized Steel Receiving Canopy:** `x ∈ [+10.83, +13.88] m` (`3.05 m` w × `0.80 m` N proj, `Z = +3.30..+3.47 m`).
     - **North `137B` Paint-Booth Exterior Mechanical/Duct Unit:** `x ∈ [-0.85, +5.82] m`, projecting `1.77 m` north (`y = +15.85..+17.62 m`), west stack `Z = +6.95 m`, east housing `Z = +5.54 m`.

---

### P1 — Material Palette, Fictional Trim & Per-Face Opening Schedule Defects

4. **`[DISC-04]` Completely Missing Red-Brick Masonry Envelope (`North`, `East`, `NW`, `SE`, & `e10` Piers) + Fictional Stone Bands:**
   - **Baseline:** Wraps all 24 edges in uniform medium-grey metal (`0.64, 0.66, 0.69`), adds a **fictional `0.42 m` cream cast-stone plinth** (`0.78, 0.75, 0.69`) around the entire building, and adds **two fictional continuous horizontal stone belt courses** (`Z = +4.55 m` and `+9.55 m`) on every wall!
   - **Reality (`P01..P06`, `A01`, `A03`, `D3`, `D4`):** Zero cast-stone plinths or horizontal stone belt courses exist anywhere on BIDC! Over half the exterior perimeter—**entire North wall `e04`**, **entire East wall `e05`**, **NW stepped wall `e03`**, **SE return `e06`**, and **ground-floor piers of `e10`**—is **running-bond red-brown modular face brick** (`#9C5444` with light-grey mortar), contrasting sharply with the **5-course light silver-grey flat insulated metal panels** on main West wall `e01` and **matte dark charcoal** South canopy/spandrel panels.

5. **`[DISC-05]` Wrong Opening Schedules on All Four Elevations:**
   - **West (`e01`):** Baseline places uniform `1.15 m × 2.40 m` curtain-wall windows every `3.6 m`. Reality has **`14` F1 + `10` F2 staggered narrow vertical "barcode" slot windows** (`0.27–0.55 m` wide, tabulated in `README.md` §4.2), and NW wall `e03` is **windowless solid red brick**.
   - **North (`e04`):** Baseline places uniform `1.15 m × 2.40 m` office windows across both floors and zero overhead doors! Reality has **two industrial coiling steel overhead doors** (`3.07 m` and `4.84 m` wide, `Z = 0..+3.20 m`) separated by a `1.43 m` (`7-brick`) red-brick pier, **two multi-lite upper high-bay clerestory transom windows** (`Z = +4.05..+6.65 m`, `P07`) above the `+3.48 m` canopy, hollow-metal egress/receiving doors `BIDC-4` & `BIDC-5`, `241 PESC` F2 windows, and NE stairwell windows (`README.md` §4.3).
   - **East (`e05`):** Baseline places continuous `2.2 m` windows across the entire length. Reality has long windowless shop/lab brick stretches punctuated by **`4` F1** and **`7` F2** specific stair/corridor/office/corner windows (`README.md` §4.4).
   - **South (`e10`, `e14`, `1H02`):** Baseline omits **both `1H02` entrance double-door pairs** (West & East returns), omits the **`16 × 5` sloped curtain-wall mullion grid** (`Row 1` dark spandrel + `Rows 2–5` vision glass), omits **both horizontal tubular sunshade louver racks**, and omits the **2-line pin-mounted brushed-silver `BECHTEL` / `INNOVATION DESIGN CENTER` dimensional letters**.

---

### P2 — Second-Pass Gate, Portability & Hierarchy Defects (`Brief §4`)

6. **`[DISC-06]` Missing `AssetRoot` Empty & Stray External Blend/Image Dependencies:**
   - **Baseline (`object_list_probe.json` & `buildings.json`):** Collection `Asset_bechtel_innovation_design_center_bidc` has **no `AssetRoot` empty** at `(0,0,0)` parenting the building meshes; file also retains linked brush libraries (`essentials_brushes-gp_draw.blend`) and an unpacked external reference to `plan.png` (`prepared_scan` failure in `buildings.json`).
   - **Second-Pass Requirement (`Brief §4.1`):** All geometry must sit inside `Asset_bechtel_innovation_design_center_bidc` parented to an `AssetRoot` empty at `(0,0,0)`, `(0,0,0)`, `(1,1,1)`, with zero linked libraries, zero orphan/external unpacked images, all face normals outward, and all geometry `Z >= 0.00 m`.

7. **`[DISC-07]` Missing Real Interior Floor Layout, Double-Height Voids, Monumental Stair & Glazing-Visible Architecture (`interior_layout.md`):**
   - **Baseline:** Generic placeholder interior (`interior: placeholder` in first-pass grade) lacking BIDC's actual `Z = +4.65 m` Floor 2 slab cutouts (`5-sided Central Atrium` + `NW 137 High Bay`), angled monumental stair `1S01/2S01`, NE fire stair `1S02/2S02`, `1E01` elevator core, `7` outward-tilted (`~9.1°`) South perimeter steel columns, `3` raw mill-scale Atrium wide-flange columns under the curved grey elliptical ceiling cloud, `5` reclaimed-oak `1H01` portals, and the glazing-visible wayfinding accent walls (magenta `221 Cafe`, cyan `1H02`/`103B`/`122`/`220`, lime-green `103A`, red-orange `229`).
   - **Reality (`PLAN1..PLAN3`, `D5`, `P01..P03`, `P07..P12`, `P14..P23`):** Full above-grade room partitioning, voids, stairs, materials, and glazing sightlines must match [`interior_layout.md`](interior_layout.md) while keeping all geometry at `Z >= 0.00 m` (Basement `B003..B041` documented under `sp_render` ground exclusion).
