# R138 Ray W. Herrick Laboratories (`HLAB`) — `revision_r02` Changelog

- **Asset ID:** `ray_w_herrick_laboratories` (177 S. Russell St, West Lafayette, IN · Purdue Facility `#1675` · Purdue GIS `FID 878` · Flad Architects / AEI / Kettelhut 2013 LEED Gold)
- **Builder:** `modular/buildings/build_ray_w_herrick_laboratories_second_pass.py`
- **Asset File:** `modular/buildings/ray_w_herrick_laboratories.blend`
- **Verified SHA-256:** `ad06bd364f751862130df3a398a1d810d1068c0360400e8dc3eba4504af3b871` (`2,550,121` bytes)
- **Blender Version:** Blender 5.3.1 (`--factory-startup`, Apple Metal GPU Cycles)

## 1. Exact `verifier-3`-Parity Fresh-Open Technical Scoreboard (`revision_r02/metadata.json`)

| Gate | `review_r01` Baseline | `revision_r02` Result | Status |
| --- | --- | --- | --- |
| Exact 3-category coplanar SAT `4 mm` (`diff / cross / same`) | `686` total | **`0 / 0 / 0` (`0`)** | PASS |
| Exact 3-category coplanar SAT `6 mm` (`diff / cross / same`) | `~700` total | **`0 / 0 / 0` (`0`)** | PASS |
| Symmetric surface-to-surface BVH BFS floating (`18 mm`, `z <= 0.12 m`) | `4` | **`0`** | PASS |
| Symmetric surface-to-surface BVH BFS floating (`25 mm`, `z <= 0.025 m`) | `4` | **`0`** | PASS |
| Centroid-referenced inverted closed shells (`5,772` islands) | `0` | **`0`** | PASS |
| Engine Test Cell exhaust pipe vs ceiling LED BVH overlaps | `4 / 4` | **`0 / 4`** | PASS |
| Mirrored image/signage UV faces (`85,749` UV faces) | `0` | **`0`** | PASS |
| Portable packed RGBA textures (`img.filepath` & `packed_files`) | `4/4` | **`6/6`** (`0` host/tmp paths) | PASS |
| Flat 2-node PBR materials / Object-coord `TexBrick` | `0 / 0` | **`0 / 0`** | PASS |
| Camera-visible AREA lights (`29` lights) | `0 / 24` | **`0 / 29`** | PASS |
| Bounds (`X=[-23.16, 23.16]`, `Y=[-39.03, 39.03]`, `Z=[0.00, 16.67]`) | Pass | **`bounds_ok: true`** | PASS |
| Scene / Sole Collection / Identity `AssetRoot` / Strays / Fonts | Pass | **Exact match, `0` strays** | PASS |

## 2. Complete Resolution of All 5 Independent `review_r01` Findings (`R01-F01`–`R01-F05`)

### `R01-F01` (Critical — Geometry Purity: SAT Overlaps & Floating Stair Components)
- Fixed `_fix_outward_normals()` using centroid-relative signed volume + per-face convex outward normal verification and switched cylinder/tube creation to `bmesh.ops.create_cone(..., cap_tris=True)`, eliminating >450 inverted-cap coplanar SAT overlaps across chair/table legs, sensor tripods, and fixtures.
- Strictly partitioned all Foundation Plinth, Level 1/2/3 Floor Slabs, and 3F Skylight Roof Deck rectangles with `1 mm` (`_e = 0.001`) micro-seams, and cleaned all abutting wall/coping/curtainwall/P-trap/door-bottom planes -> **`0 / 0 / 0` SAT at both `4 mm` and `6 mm`**.
- Grounded East 3-Story Fire Stairwell carriage stringers cleanly into every landing (`zm - 0.04` / `z1 - 0.04`), extended the L1->L2 Atrium Feature Stair flush to the L2 balcony slab (`Y = -24.00`), and flushed all wall-mounted fixtures -> **`0` floating islands at both `18 mm` and `25 mm`**.

### `R01-F02` (High — Exterior Fidelity: NW Loading Portal & 3F Trellis Junction)
- **Un-mirrored West NW Loading Portal (`E71–E75`, `07_ext_nw_loading_portal_probe.png`):** Matched `S08B` & `S12` exactly — North side (`Y = 26.55..29.35`) features an articulated 5-panel horizontal sectional overhead roll-up door beneath `2×1` wide glazed transoms; South side (`Y = 25.30..26.55`) features the single glazed exit door + horizontal stainless crash bar + `1×2` stacked transoms, looking into a brightly lit E–W loading corridor.
- **3F Double-Skin / Bay 4 Solar Louver Trellis Junction (`08_ext_3f_trellis_junction_probe.png`):** Extended the outer Double-Skin glazing cleanly up to `Z = 16.38` beneath a continuous flush fascia header across Bays 1–4 (`X ≈ +4.7 m`), removing the stepped double-header gap, and upgraded the 2F Bay 4 terrace 2-rail galvanized pipe guardrail (`r = 0.030 m`, `Z = 9.65..10.85`).

### `R01-F03` (Critical — Interior Collisions, Raw Exterior Brick & 2F PBE Daylight Leaks)
- **Zero Engine Test Cell Exhaust-vs-LED Collisions (`15_int_l1_engine_cell_probe.png`):** Split ceiling linear LED troffers in all 4 North Engine Test Cells into twin flanking N–S rows (`cx ± 1.95 m`, `> 1.7 m` clear of exhaust stacks at `(cx, 35.0)` -> `0/4` overlaps).
- **Zero Exposed Raw Exterior Brick Indoors (`14`, `15`, `17`, `20`):** Installed painted beige CMU jamb liners + 9 cm Kalwall recess return trims inside all 4 Engine Test Cells (`S11A`), painted white CMU liner along the Thermal Lab West wall (`14`), warm drywall liners across L1/L2 South & West office brick piers and L1 PBE Control Room West brick pier (`17`), and dark acoustic liners over both the West brick blade pier and both `-X`/`-Y` faces of East Brick Fin `E17` inside the L1 PBE Simulator (`17`) and L2 PBE Semi-Anechoic Chamber (`20`).
- **Sealed 2F PBE Semi-Anechoic Chamber (`20_int_l2_pbe_anechoic_probe.png`):** Extended `M04` roof deck cleanly to `Y = -29.64` (eliminating the 36 cm overhead ceiling daylight slit), installed a full-ceiling dark acoustic panel (`Z = 9.05..9.25`), seated all interior door leaves flush to floor (`0 mm` light crack), lined all 4 walls with dense beveled acoustic wedges, and added a SW acoustic measurement equipment rack.

### `R01-F04` (High — Interior Circulation, Lighting & Trim)
- **Unobstructed Main Entry & Atrium Lobby (`10`, `13`):** Relocated the 1F Atrium waiting seating group to the East alcove (`X = 10.2..13.0, Y = -30.2..-27.2`) and reception desk to `Y = -26.0..-25.0`, leaving the paired West main entry doors (`HLAB1`) 100% unobstructed.
- **Atrium Lighting & Purdue Gold Continuity (`13`):** Added 4 recessed warm linear LED ceiling fixtures on the 1F Atrium soffit and capped the grey L2 slab edge (`Z = 4.30..4.57`) seamlessly across the Purdue Gold feature wall.
- **Lit Corridors, Mezzanine & Connecting Doors (`07`, `16`, `17`, `23`–`25`):** Added ceiling LED fixtures + ray-invisible AREA fill lights to the 1F E–W Loading Corridor, 1F/2F West Core/Elevator Corridor, 1F/2F East Transition Hall, and boosted 2F North Mezzanine illumination (`1100 W`); added framed connecting interior doors between the L1 PBE Control Room & Simulator (`17`) and between the 3F East Conference Rooms (`25`).

### `R01-F05` (Moderate — Interior Equipment & Fixture Craft)
- **1F Psychrometric Chambers (`16`):** Replaced flat DAQ screens on chamber faces with recessed transparent glass observation porthole windows revealing interior stainless evaporator coil banks, dial pressure gauges, red valve handwheels, and insulated South walk-in doors with viewports & chrome cam-latches.
- **1F Engine Test Cells (`15`):** Upgraded to 6-rib / 5-groove cast-iron T-slotted bedplates (`S11A`), articulated engine blocks (red valve cover, intake plenum, radiator shroud, exhaust header) & cylindrical eddy-current dynamometers.
- **1F PBE Control & Simulator (`17`):** Added a bolstered racing bucket seat, steering console/column/wheel & 3-panel panoramic ANSYS CFD display inside the Simulator, plus an audio mixing fader console, keyboard, 3 varied screens & 2 ergonomic task chairs in the Control Room.
- **3F Mechanical Penthouse AHUs (`22`):** Upgraded all 3 AHUs with 8-blade recessed aluminum louvered intake grilles, dial pressure gauges, bolted viewport inspection hatches & vertical ceiling supply duct risers.
- **1F/2F Restrooms (`18`):** Added under-sink stainless P-trap drain pipes, wall-mounted automatic soap dispensers, brushed stainless paper-towel/waste units, barrel-hinged recessed privacy stall doors & chrome slide latches.
- **Workstations (`16`, `17`, `19`, `21`):** Added keyboards, wireless mice & 3 distinct 2×-supersampled antialiased packed screen textures (`HLAB_DAQ_Screen.png`, `HLAB_CAD_Screen.png`, `HLAB_Building_BMS.png`) alongside `HLAB_Sign_Main.png`, `HLAB_Exterior_Plaque.png`, and `HLAB_Whiteboard.png`.
