# Second-Pass Architectural Build Plan — Rank 100: Our Saviour Lutheran Church (`massing_our_saviour_lutheran_church_118afa2`)

## Coordinate System & Modular Architecture
- **Local Orthogonal Frame -> WORLD Campus Space (`to_world(u, v, z)`):**
  - Origin `(CX_W, CY_W) = (447.50, 48.00)` (centered cleanly on the East Sanctuary N–S ridge axis!), azimuth `THETA = +0.974°` CCW (matching exact OSM East wall angle `atan2(453.932-453.440, 62.349-33.390)`!).
  - Under this exact orthogonal frame:
    - **East Sanctuary Wing:** `u in [-6.35, +6.15]` (`12.50 m` wide E–W), `v in [-14.50, +14.45]` (`28.95 m` long N–S). Concave catenary A-frame roof rising from `z = 4.20 m` eaves to **`z = 18.25 m`** main N–S ridge, flaring smoothly at South (`v = -14.50`) to **`19.15 m`** peak + white rooftop cross (`19.15..21.35 m`), and at North (`v = +14.45`) to **`18.45 m`** peak!
    - **West Education / Fellowship Wing:** `u in [-16.60, -6.35]` (`10.25 m` E–W), `v in [-0.25, +14.55]` (`14.80 m` N–S), straight steep gable ridge along `v = +7.15` at **`z = 14.25 m`** (matching surveyed 2018 LiDAR `14.14–14.26 m`!) sloping to `z = 5.40 m` North/South eaves!
    - **SW Diagonal Entry Narthex Wing:** Exact 37° rotated local frame matching `V1(430.736, 47.825) -> V2(426.631, 44.705) -> V3(431.805, 37.942) -> V4(435.299, 40.596)` (`8.55 m` wide × `5.15 m` projecting SW), sweeping concave chestnut shingle roof soaring to **`z = 10.20 m`** with dusty teal board-and-batten gable & 4-bay SW storefront (`Invite / Equip / Encourage / Inspire`)!
    - **Inner Courtyard Vestibule & SE Brick Block:** Sheltered glass double-door main entry (`V3..V4..V5`) at `z = 0..4.4 m`, plus SE brick corner block (`u = +4.6..+6.15, v = -14.50..-10.60, z = 0..4.70 m`) matching `sv_03..04`!

## Script Breakdown (all `<= 450` lines)
1. `generate_oslc_textures.py`: 18 crisp 2x-supersampled TrueType RGBA textures:
   - `tex_oslc_stained_glass.png` (South triangular radiating stained-glass cross: royal blue, emerald green, ruby red, gold, white mullions — true alpha/transmissive stained glass!)
   - `tex_oslc_monument.png` (SE brick/limestone monument sign: `OUR SAVIOUR LUTHERAN CHURCH • 300 W. FOWLER AVE • ALL ARE WELCOME`)
   - `tex_oslc_wall_sign.png` (`OUR SAVIOUR LUTHERAN` brushed-bronze facade plaque)
   - `tex_oslc_banners_sw.png` (4 hanging vertical Narthex storefront banners: `Invite / Equip / Encourage / Inspire`)
   - `tex_oslc_chancel_banner.png` (`IN YOUR PRESENCE THERE IS FULLNESS OF JOY` sunlit mountain banner)
   - `tex_oslc_alleluia.png` (`ALLELUIA` crisp white-on-cedar chancel header plaque)
   - `tex_oslc_livestream.png` (Sanctuary livestream display showing worship chancel)
   - `tex_oslc_mosaic_art.png` (Colorful stained-glass mosaic wall frame on East sanctuary wall)
   - `tex_oslc_welcome_board.png` (Narthex `WELCOME TO OUR SAVIOUR LUTHERAN • PLM` directory & schedule)
   - `tex_oslc_fellowship_board.png` (Fellowship Hall community & Purdue Lutheran Ministry calendar board)
   - `tex_oslc_office_diploma.png` (Pastor's Study ELCA ordination & Purdue cross art)
   - `tex_oslc_exit.png` (Illuminated red `EXIT` sign)
   - `tex_oslc_stations_relief.png` (Warm carved oak biblical relief plaque texture)
   - `tex_oslc_hymnal.png` (Crimson ELW Lutheran hymnal cover)
   - `tex_oslc_teal_siding.png` (Signature dusty teal-blue vertical board-and-batten gable siding!)
   - `tex_oslc_shingle_roof.png` (Warm chestnut-brown architectural shingle roof!)
   - `tex_oslc_buff_brick.png` (Warm golden-buff mid-century running-bond brick!)
   - `tex_oslc_terrazzo.png` (Warm cream/tan sanctuary terrazzo floor tile!)
2. `scripts/oslc_core.py`: Exact `to_world(u, v, z)`, `MeshBuilder`, concave catenary curve helper, beveled boxes, framed art, branching multi-leaf campus trees, grounded boxwood hedges & PBR + packed texture shader library.
3. `scripts/oslc_exterior.py`: Concave-sweeping A-frame Sanctuary shell & roof (`19.15 m` peak + white cross + triangular stained-glass cross window + North teal curved gable + brick chimney), West `14.25 m` teal transverse gable wing, SW diagonal `10.20 m` concave-swept Narthex w/ 4-bay banner window & sheltered glass entry doors, East 4-bay window+teal spandrel facade, SE brick vestibule block, curved dry-stacked limestone retaining wall, SE monument sign, SW boxwood hedge, East green garden fence, West parking apron & trees (`0` neighbor collisions!).
4. `scripts/oslc_interior_sanctuary.py`: Towering vaulted Cathedral Sanctuary w/ dark walnut concave glulam A-frame ribs & honey-oak tongue-and-groove ceiling deck, sculptural 3D multi-tiered **Tree of Life** wood wall relief + `ALLELUIA` reredos, octagonal oak chancel platform, green-parament altar w/ brass candlesticks & processional cross, pulpit, grand/digital church piano, twin livestream displays, rows of oak worship chairs w/ teal cushions & red hymnals, marble Baptismal Font & Paschal Candle, West carved relief plaques w/ linear light, and South Choir & Pipe Organ Balcony!
5. `scripts/oslc_interior_west.py`: SW Diagonal Narthex Welcome Commons (4 hanging `Invite/Equip/Encourage/Inspire` banners, coffee hospitality counter, welcome board), West Wing Fellowship Hall (banquet tables, chairs, hospitality kitchenette w/ hollow stainless sink & articulated Shaker cabinets), Pastor's Study/Office, and 4-Wall Subway-Tiled ADA Restroom (hollow porcelain sink, frosted window, floor-anchored ADA stall w/ headrail, grab bars & Sloan toilet)!
6. `modular/buildings/build_massing_our_saviour_lutheran_church_118afa2_second_pass.py`: Master builder generating 6 semantic meshes + invisible native Cycles AREA lights + 18 packed RGBA images.
7. `audit/massing_our_saviour_lutheran_church_118afa2/second_pass/render_oslc_review.py`: Full 7-gate fresh-open audit (strict `0.55 m` inward / `0.45 m` outward glazing raycast, welded-box 3D SAT, manifest neighbor collision check) + 25-view Cycles OPTIX GPU review suite.
