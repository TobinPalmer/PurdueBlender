# Independent Visual & Technical Review `review_r01` — R132 Purdue Drug Discovery Facility (`massing_purdue_drug_discovery_facility_fc72a4a`)

- **Reviewer:** `verifier-1` (Independent Visual Reviewer #1, Gemini)
- **Reviewed Asset:** `modular/buildings/massing_purdue_drug_discovery_facility_fc72a4a.blend`
- **Verified Byte Size:** `1,600,257` bytes (`Blender 5.3.1` fresh-open)
- **Verified SHA-256:** `f5184c725f3082f29e57dfff2be32141672204a7d89c0fd9acf578698005b4a9` (exact match to `revision_r01/audit_report.json`)
- **`review_r01` Verdict:** **`EXTERIOR 9.4 / 10.0` · `INTERIOR 6.2 / 10.0` · `OVERALL 7.8 / 10.0` · `ACCEPTED = FALSE`**

---

## 1. Independent Fresh-Open Technical Gate Verification (`inspection_report.json`)

The exterior BSA massing is super faithful (`P01`, `P02`, `P05`, `A01`) and almost every geometric purity gate already passes at **literal zeroes**:

| Independent Technical Gate | `review_r01` Independent Result | Status |
|---|---|---|
| Scene / Collection / Root Contract | `Building_massing_purdue_drug_discovery_facility_fc72a4a` / sole `Asset_...` / `AssetRoot_...` (`0` unparented) | **PASS** |
| Stray Cameras / Fonts / Curves / Libraries | **`0 / 0 / 0 / 0`** | **PASS** |
| Packed Portable RGBA Textures / Non-Empty Paths | **`4/4` packed RGBA (`0` unpacked, `0` broken, `0` non-empty paths)** | **PASS** |
| Flat 2-Node Shaders / Object-Coord `TexBrick` | **`0 / 59` flat · `0` Object-coord `TexBrick`** | **PASS** |
| Visible AREA Lights / Direct Sky Leaks | **`0 / 74` visible · `0 / 74` direct sky leaks** | **PASS** |
| Inverted Closed Shells / Mirrored `TEX_IMAGE` UVs | **`0 / 7,505` inverted · `0` mirrored image UVs** | **PASS** |
| Exact BVH SAT Coplanar Overlaps (`4 mm` & `6 mm`) | **`0 / 0 / 0`** (`4 mm`) · **`0 / 0 / 0`** (`6 mm`) | **PASS** |
| Component-Graph BFS Floating (`> 18 mm`, from `Z <= 0.12 m`) | **`0 / 7,546`** across all 9 meshes | **PASS** |
| Blocked Exterior Glazing (`0.25 m` struct / `0.55 m` furn) | **`0 / 1,216`** structural · **`0 / 1,216`** furniture | **PASS** |
| Non-Manifold Edges (`41` open single-sided shells) | **`446`** non-manifold edges | **FAIL** |

---

## 2. Actionable Findings Blocking `10.0 / 10.0` (`R01-F01` – `R01-F06`)

1. **`R01-F01` (Critical, Ext+Int — Raw Exterior Brick Inside Perimeter Window Reveals & Dark Sill Cracks):**
   - In perimeter PI Offices (`r01_int_06_f1_pi_office.png`) and SE/NW Conference Rooms (`r01_v_int_05_f3_se_conf_brick_jamb.png`), raw red exterior brick is visibly exposed along the vertical interior window jambs and a dark crack runs along the interior sill. On the exterior, SE 1-story receiving steel doors lack frames/hardware (`r01_ext_05`) and the North stair egress door (`r01_ext_06`) is undersized.
   - **Fix:** Add full-depth interior warm-drywall window jamb/header returns and solid sills covering 100% of brick and sealing the sill gap; frame & add pulls to SE receiving doors and size North egress door to `2.15 × 1.00 m`.
2. **`R01-F02` (Critical, Int — South Stairwell Dark Upper Void & Unlit SE Elevator Lobby):**
   - In `r01_int_09_south_stairwell.png`, the interior white drywall liner stops short of the upper floor slab leaving a gaping pitch-black void chasm above the stair landing and upper flight. In `r01_int_08_f1_elevator_corridor.png`, the foreground SE Elevator Lobby is pitch-dark/unlit and the call panel & floor indicator have zero lit buttons/digits.
   - **Fix:** Extend stairwell drywall liners cleanly up to every slab/soffit across both stairwells w/ bright stairwell lighting; add overhead troffers + invisible AREA lights in F1–F3 SE Elevator Lobbies + glowing call buttons & digital floor indicators.
3. **`R01-F03` (Critical, Int — ADA Restroom Giant Front Vanity Cutout Notch, Doorless Stalls & Faceted Toilets):**
   - In `r01_v_int_04_f1_ada_restroom_notch.png`, every ADA Restroom vanity has a giant rectangular cutout straight through its front facade exposing the underside of the sink basin; toilet stalls are completely doorless; and toilets are coarse 8-sided faceted cones w/ giant flat slab tanks and zero seat rings or flush levers/valves.
   - **Fix:** Close the vanity front cleanly (ADA apron or framed cabinet doors, hiding the sink bowl inside); add hinged toilet stall doors w/ twin chrome barrel hinges & latches; upgrade toilets to smooth 24-seg contoured commercial bowls w/ seat rings, chrome flushometer valves (or beveled tanks w/ levers) & proper wall-mounted side grab bars/dispensers.
4. **`R01-F04` (Major, Int — Boxy 90° Un-Beveled Seating, Angular 12-Seg Halo Rings & Low-Poly Lab Fixtures):**
   - Commons Atrium club armchairs are razor-sharp 90° slab boxes & halo rings are faceted 12-seg polygons (`r01_v_int_01`, compare `P11`); Conference & Office chairs are flat L-brackets on solid hexagonal grey pucks w/ a blank slab AV podium (`r01_v_int_02`, `r01_v_int_05`, compare `P14`); Wet Lab sinks sit over an open cabinet cutout, fume-hood lower bases are blank doorless boxes (compare `P15`), glassware is 8-sided cones/cylinders, and central instrument core devices are blank white cubes (`r01_v_int_03`, `r01_int_04`).
   - **Fix:** Apply smooth convex `profile=0.5` beveled upholstery to Commons club chairs & 36–48 seg smooth halo rings; upgrade conference/office chairs to contoured beveled seats/backs on 5-star caster bases & detail the dark AV lectern (`P14`); enclose lab sink aprons, add recessed steel cabinet doors/louvers/handles under fume hoods (`P15`), smooth 16–24 seg lab glassware, and detailed HPLC/Mass-Spec & Biosafety Cabinet equipment.
5. **`R01-F05` (Major, Ext+Int — Fume-Hood `FLAMMABLE` Atlas Bleed, Clipped Conference TV & Mottled Galvanized Aluminum/Stainless):**
   - EVERY fume-hood `FLAMMABLE / KEEP FIRE AWAY` placard has the green `SAFETY SHOWER` banner bleeding/sliced across its bottom edge (`r01_v_int_03`); the F1 Main Conference 85" TV clips the right end of its title (`...HTS A`) AND is partially blocked by the AV podium monitor (`r01_v_int_02`); and anodized aluminum / stainless steel shaders use heavy blotchy cloud noise reading like dirty galvanized zinc across mullions, elevator doors, mirror frames, pilasters, pegboards & table legs (`r01_int_08`, `r01_v_int_01`, `r01_v_int_04`, `r01_v_int_05`).
   - **Fix:** Fix `drug_posters_atlas.png` UV padding/bounds (zero bleed on `FLAMMABLE`/`ACID`); fit Conference TV title inside safe margins & offset the AV podium to the left of the TV (`P14`); replace blotchy noise on aluminum/stainless with clean subtle brushed anisotropic roughness.
6. **`R01-F06` (Moderate, Int — Sterile Bare PI Offices, Empty Receiving/Conference Rooms & `446` Non-Manifold Edges):**
   - Perimeter PI Offices (`r01_int_06`) contain only a plain desk, slab monitor & L-chair; SE/NW Conference Rooms (`r01_v_int_05`) lack whiteboards/displays/credenzas; SE Receiving/Mail & service rooms are empty (`r01_cut_01..03`); and `41` open non-closed shells produce `446` non-manifold edges.
   - **Fix:** Furnish PI Offices (stocked bookcases, 2 guest chairs, keyboard/mouse/lamp, framed whiteboard/art), add displays/credenzas to SE/NW Conference Rooms, stock SE Receiving/Mail, and close all open single-sided shells into thin watertight solids (`non_manifold_edges == 0`).

---

## 3. Scoring Summary

- **Exterior:** **`9.4 / 10.0`** (Windows 2.8/3.0 · Signature 2.5/2.5 · Proportions/Roof 2.0/2.0 · Materials/Color 1.2/1.5 · Consistency 0.9/1.0)
- **Interior:** **`6.2 / 10.0`** (Layout/Circulation 1.8/2.5 · Furnishings/Fixtures 1.0/2.5 · Materials/Lighting/Signage 1.0/2.0 · Clipping/Floating Purity 1.4/1.5 · Cutaway/Visual Polish 1.0/1.5)
- **Overall:** **`7.8 / 10.0`** · **`accepted: false`**
