# Revision r02 — Pi Kappa Phi (`massing_pi_kappa_phi_50e4645`)

- **Asset Path:** `modular/buildings/massing_pi_kappa_phi_50e4645.blend`
- **SHA-256:** `1c9de18aea1fde5cffa164af2af659f0509ba46f921105b5895fb8b9559ebabc`
- **Export Collection:** `Asset_massing_pi_kappa_phi_50e4645` (`65` meshes, `35` native lights, `55,435` polygons, `39` procedural PBR materials)
- **Self-Audit:** `0` leaked objects, `0` external images, `0` axis-aligned diff-material coplanar overlaps, `0` sloped same-facing true-2D SAT overlaps, `0` blocked exterior glazing panes, exact GIS FID 799 world bounds (`X=[300.003, 318.540]`, `Y=[-89.397, -65.554]`, `Z=[0.0000, 10.550]`).

## Resolution of All 8 `review_r01` Findings

### Exterior (`EXT-1` – `EXT-3`)
1. **`EXT-1` (West Entry Gothic Lancets, Greek Door Letters & Barrel Dormer Roof/Edge Polish):**
   - Converted both 1F flanking Gothic lancets (`add_gothic_diamond_window`) from rectangular boxes to true pointed-arch masonry openings with ashlar stone + interior plaster upper spandrel wedges, 8-segment arched dark-bronze perimeter frames, leaded glass (`PKP_LeadedGlass`), and uniform dark-bronze diamond latticework.
   - Added portable 3D Greek **`Π Κ Φ`** geometry helper (`Builder.add_greek_pkp`) and mounted brushed-gold `Π Κ Φ` letters on the oak main entrance door (and over the Great Room fireplace mantel).
   - Welded smooth curved barrel-dormer roof shells, added crisp dark-bronze curved drip-edge fascia rims crowning the front barrel arches, and overlapped the West shingle roof strips seamlessly behind all 3 barrel dormers (`u_dm_back=3.44`, `u_back=3.64`) to eliminate all rear white corner tabs.
2. **`EXT-2` (Roof Shingle Course Orientation, Cross-Gable Valley Planarization & Front Gable Ridge Silhouette):**
   - Rewrote `PKP_RoofShingle` with triplanar normal-based horizontal shingle courses (`abs(Normal.X) > abs(Normal.Y)` selects `(Y, 1.25*X)` vs `(X, 1.25*Y)`), eliminating the flat dark-gray South valley triangle and vertical N-S East slope stripes.
   - Lowered North/South Cross-Gable ridge to `Z_CG_RIDGE = 9.90` with exact mathematical planar valley intersections (`v_cg_pk_s = 2.835`, `v_cg_pk_n = 20.266`), planar Front Gable outer slopes (`Quad + coplanar Valley Tri`), mitered bargeboards, and trimmed E-W ridge caps (`u_ridge - 0.02`) so zero cross-gable tips poke outside the twin West front gables.
3. **`EXT-3` (2F Room 203 Illumination & Exterior Glazing Reflectivity):**
   - Added missing native interior area light `L2_WMid_N` (`2.80, 15.80, 6.22`, `160 W`) illuminating 2F North-West Room 203.
   - Upgraded `PKP_Glass` with subtle Fresnel sky-blue reflectivity (`0.12 + 0.44 * Fresnel(1.52)`) while preserving 95% shadow-ray transmission.

### Interior (`INT-1` – `INT-5`)
4. **`INT-1` (L3 Barrel-Dormer Suite Interior Sealing):**
   - Sealed all three L3 barrel-dormer suites (`V = 9.45, 11.55, 13.65`) with full-height sloped `PKP_Plaster` side partitions (`7.86 -> 9.18`), flush `PKP_Plaster` sloped bedroom ceilings strictly below the West roof underside (`u=2.15..4.12`), flush knee-walls (`u=2.10..2.18`), continuous dormer cheek enclosures (`u=0.14..3.32`), welded smooth curved white plaster barrel vaults (`u=0.16..3.88`), and rear sloped ceiling bridges (`u=3.75..4.12`) — zero dark shingles or roof gaps visible indoors.
5. **`INT-2` (L2 Grand Stairwell 3-Sided Guardrail & Floor-Plan Stair Visibility):**
   - Built a full 3-sided wrap-around oak/walnut balustrade (South, West, and North open stairwell edges + 4 corner walnut newel posts) plus dark-oak stairwell ceiling fascia skirting trimming the open L2 slab cutout.
   - Updated `render_pkp_fast.py` floor-plan cutaway slicing so descending `PKP_IntStair*` flights remain visible one floor down inside the open L2 and L3 stairwell shafts.
6. **`INT-3` (2F/3F Gang Bathroom Tile Wainscot, Real Recessed Sinks & Floor-Anchored Stalls):**
   - Added glazed white ceramic `PKP_SubwayTile` wall wainscot with limestone bullnose cap rail, punched granite vanity countertop around 3 genuine `12 cm`-deep recessed porcelain sink basins with recessed chrome drains and multi-segment curved gooseneck faucets + wrist levers, 6 oak cabinet doors with chrome pulls and recessed toe-kick, and shifted code-proper toilet stalls (`u_st0 = u0 + 0.44`) with floor-mounted pilasters, continuous brushed-chrome overhead headrail, and hinged stall doors (one ajar).
7. **`INT-4` (Smooth Cylinder Welding & Commercial Kitchen Detail):**
   - Welded curved cylinder/rod ring vertices in `MeshBucket.add_cyl_uvz` and `Builder.rod` (eliminating faceted shading across sofas, bolsters, cookware, lamps, and columns).
   - Upgraded Commercial Kitchen with a mirror-smooth 36-segment stainless stock pot (rolled rim, domed lid, lid handle, side loop handles), 6 square cast-iron spider range grates + front bullnose rail, full ceiling-ducted stainless exhaust hood, paneled dual-door commercial cooler with gasket reveals, temperature readout and lower compressor louver, and 2-tier stainless upper wall shelving stocked with porcelain plates and mixing bowls.
8. **`INT-5` (Great Room Beam Lighting Fix, Baseboards & Sculpted Furnishings):**
   - Lowered `L1_GreatRoom_W/E` and `L1_Library_W/E` native area lights from `Z = 3.16` to `Z = 3.04` (7 cm strictly below walnut ceiling beams `3.11..3.326`), eliminating the bright tan light strip along beam undersides.
   - Added continuous dark-wood/sanitary baseboards across Great Room, Library, Rec Room, Dining Room, Commercial Kitchen, Dorm Suites, and L3 Barrel-Dormer Suites.
   - Upgraded Chesterfield sofas (welded 20-seg bolsters, bullnose cushion rolls, walnut plinth), classic stepped upright piano (console legs, music desk, sheet music, 88 keys, brass pedals), fireplace (wrought-iron grate, brass andirons, charred logs, warm `PKP_FireGlow` embers, gold `Π Κ Φ` overmantel emblem), contoured wooden chairs (10° reclined backrest, apron rails, rounded upholstered pad), emerald-glass banker's lamps, plump rounded dorm pillows + folded gold throw, stand-mounted monitors with UI `PKP_Screen` + keyboards/mice/mousepads, bordered woven Persian crimson & navy rugs, Rec Room wall cue rack & framed chapter banner, and Dining Room framed artwork + navy table runners, porcelain dinner plates, flatware, and water goblets.
