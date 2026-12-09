# Second-Pass Revision `revision_r02` Changelog — Telecommunications Building (TEL)

- **Building:** Telecommunications Building (TEL, 191 N University St, West Lafayette, IN)
- **Stable ID:** `massing_telecommunications_building_tel_8dfaccf` (Purdue GIS FID 199)
- **Asset Path:** `modular/buildings/massing_telecommunications_building_tel_8dfaccf.blend`
- **Asset SHA-256:** `cada651daa39afebb30fa99b0472d5cbf8d4da39f0e1d24d60c50f4689fafbc8`
- **Scene / Export Collection:** `Building_massing_telecommunications_building_tel_8dfaccf` / `Asset_massing_telecommunications_building_tel_8dfaccf`
- **Reopened Audit Metrics:** `45` objects (`8` procedural PBR meshes [`62,082` verts / `45,149` faces] + `37` native invisible Cycles `AREA` lights), `0` stray/leaked objects, `0` cameras, `0` visible/glossy/transmission lights (`bad_lights: []`), `6` self-contained packed RGBA UI/signage textures (`0` unpacked external images, `0` external libraries), **`0` true-2D diff-material AND `0` same-material SAT coplanar overlaps** (`DIFF=0, SAME=0` under exact `@verifier-2` `0.004 m` / `eps=0.006 m` SAT test), exact GIS FID 199 identity campus bounds `X=[-297.4518, -263.6867]`, `Y=[-163.4898, -143.2737]`, `Z=[0.0000, 10.7400]` m.

---

## Resolution of All 7 `review_r01` Findings (`EXT-1`–`EXT-2`, `INT-1`–`INT-4`, `TECH-1`)

### 1. `EXT-1` — Exterior Brick Albedo, Mortar Contrast & South Cream Precast Calibration
- Deepened `TEL_Brick_Running` and `TEL_Brick_Diaper` linear albedos (`Color1=(0.095, 0.018, 0.011)`, `Color2=(0.052, 0.011, 0.007)`, dark clinker diamond diaper `(0.012, 0.008, 0.007)`, `Mortar=(0.145, 0.132, 0.120)`, `Mortar Size=0.0065`, matte `Roughness=0.88`, `Specular=0.24`) so all sunlit East/West/North/SE elevations hold rich Purdue reddish-brown brick tones under neutral physical daylight (`bg=0.16, exposure=0.0, AgX`) with zero pale-salmon washout.
- Warmed `TEL_Precast_South_Cream` to `(0.58, 0.52, 0.43)` and `TEL_Limestone_Trim` to `(0.55, 0.50, 0.42)` to match the warm cream 10-course horizontally-ribbed South precast concrete expansion wall and Indiana limestone water-table/frieze/coping bands in `sv_13`–`sv_18`.

### 2. `EXT-2` — NE Stair Tower Roof Brick Cleanliness, Entry Nameplate, NE Roof Corner & Detailed 3-Fan RTUs
- Trimmed the curved East brick parapet behind the NE glass stair tower to begin strictly above `Z_TOWER_ROOF = 8.85` and added an opaque interior tower ceiling soffit (`tz_top - 0.055..tz_top - 0.015`) with recessed LED ceiling fixtures, completely eliminating the curved brick mass previously poking into the upper-right of the glass curtain wall (`ext_01`, `ext_08`).
- Sealed the NE roof pier-to-curve junction cleanly with an inset limestone corner coping cap (`Z_PARAPET_HIGH - 0.008` for zero same-object coping Z-fighting) and TPO roof filler (`ext_07`).
- Replaced the blank grey East entrance bar with a crisp dark-bronze-and-white packed nameplate (`TEL_Packed_EntrySign`: `"TELECOMMUNICATIONS BUILDING // 191 N UNIVERSITY ST"`).
- Upgraded all 6 rooftop 3-fan RTU condenser units with recessed dark fan wells, 4-blade impellers, central motor hubs, cross guard grilles, and 6-slat side intake louvers (`ext_07`).

### 3. `INT-1` — Balanced 100%-Native Illumination Across Every Room (`0` Bad Lights)
- Added `37` fixture-matched invisible Cycles `AREA` lights (`build_native_lights`, all strictly `visible_camera=False`, `visible_glossy=False`, `visible_transmission=False`, `visible_diffuse=True` → `bad_lights: []`) aligned directly beneath physical ceiling luminaires across L1 Lobby, NE Stair Tower, NOC, Switch Vault, NW Restrooms, SE Suite, UPS/Receiving, SW Egress Stairwell, L2 Gallery/Kitchenette, Conference Room, Fiber Lab, North Offices, and Corridors.
- Added physical LED ceiling linear fixture (`Z=7.42`) and mid-landing wall sconce (`Z=3.85`) inside the SW Egress Stairwell (`int_09`) plus bright linear backlit vanity light bars above both NW Restroom mirrors (`int_05`).
- Sealed the full-height fire-rated shaft enclosure of the SW Egress Stairwell (`lx=1.728..1.85` through `Z_L2_CEIL - 0.005`, plus East/North plenum closure bands) so zero gap exposes the exterior SW alcove plenum (`int_09`).

### 4. `INT-2` — Grounded NW Restroom Stalls, Recessed Oval Porcelain Sinks & Unobstructed Framing
- Grounded all NW Restroom toilet stalls on floor-mounted stainless steel pilasters (`Z=0.014..2.14`) tied to a continuous overhead stainless headrail (`Z=2.08..2.14`), hinged stall doors with chrome latches, and ADA grab bars.
- Built 2 recessed oval porcelain sink basins with dark recessed bowls, chrome drains, curved gooseneck faucets, soap pumps, stainless paper-towel dispenser, and hand dryer beneath the framed mirror & LED vanity light bar.
- Repositioned `int_05_l1_nw_restroom.png` camera to `(3.35, 12.2, 1.55) -> (1.90, 16.4, 1.15)` in the open circulation aisle so both the grounded toilet stalls and twin-basin vanity are showcased cleanly without foreground stall clipping.

### 5. `INT-3` — Sculpted Ergonomic 5-Star/Café Chairs & 6 Self-Contained Packed Dark-UI Graphics
- Replaced all rigid chairs and floating caster dots building-wide with sculpted ergonomic 5-star swivel chairs (`add_swivel_chair`: 5 connected sloped aluminum caster arms anchored to casters, pneumatic cylinder, waterfall seat, curved lumbar spine, contoured 4-tier backrest, T-arms) and slender curved bentwood/steel café chairs (`add_cafe_chair`) for the L2 Break Lounge.
- Generated and packed 6 crisp pure-stdlib PNG UI/signage textures (`TEL_Packed_NOC_Map`, `TEL_Packed_NOC_Metrics`, `TEL_Packed_NOC_Status`, `TEL_Packed_Lobby_Dir`, `TEL_Packed_RF_Spectrum`, `TEL_Packed_EntrySign`; `0` external files) mapped cleanly onto all 6 NOC video wall screens, all NOC & Office dual monitors, Lobby directory & reception plaque, Lobby & Office 202 framed topology displays (all verified right-side up and left-to-right), Executive Conference 85" display, RF spectrum analyzer, Vault crash-cart laptop, and East entry nameplate.

### 6. `INT-4` — Hero Room Detail Polish (East Lobby, Switch Vault, L2 Gallery/Kitchenette, Office 202)
- **East Lobby (`int_01`):** Added front `"PURDUE UNIVERSITY // TEL"` reception plaque, dual workstation monitors, badge scanner, refined multi-stem potted ficus plant in rimmed ceramic planter, and framed campus fiber topology art.
- **Core Switch Vault (`int_04`):** Added recessed rear perforated rack doors with chrome handles and side ventilation louvers across all 3 rows, upgraded crash cart with casters/push-bar and a sleek hinged laptop displaying live dark-UI bandwidth telemetry.
- **L2 Gallery & Kitchenette (`int_07`):** Merged L2 East Gallery floor into a single seamless terrazzo polygon (closing floor seam), upgraded bistro tables to smooth 32-segment round oak tops with café chairs, and added coffee carafe with brewed coffee & 3 ceramic mugs beside the sink and microwave.
- **L2 North Office 202 (`int_08`):** Added framed campus topology display on the West wall, brushed-steel architect desk lamp, refined potted plant, and detailed RF spectrum analyzer on the test bench.

### 7. `TECH-1` — Exact `0 / 0` True-2D SAT Coplanar Overlap Elimination
- Eliminated all `33` `review_r01` coplanar overlaps (thin `0.14 m` exterior limestone water-table/frieze veneers, SW stairwell enclosure wall clear of exterior alcove at `lx=1.78`, Vault/SE wall junction at `x=25.48`, Kitchenette toe-kick & ceiling troffer/diffuser clearances, `6 mm` UV screen offsets, Polycom/grommet separation, NE roof filler & RTU fan hub clearances).
- Independently verified exact `@verifier-2` SAT check (`area >= 0.005 m²`, `dot >= 0.998`, `dist <= 0.004 m`, `eps = 0.006 m`): **`DIFF = 0, SAME = 0`**.
