# Stone Hall (`massing_stone_hall_ston_d3f479a`) — Second-Pass Revision `r06` Changelog

- **Building:** Winthrop E. Stone Hall (`STON`, Rank 19, GIS FID 240)
- **Revision:** `r06` (resolves ALL 3 remaining interior findings from `@verifier-3`'s `review_r05`; Exterior already locked at **10.0/10.0**)
- **Asset:** [`modular/buildings/massing_stone_hall_ston_d3f479a.blend`](../../../../modular/buildings/massing_stone_hall_ston_d3f479a.blend)
- **Asset SHA-256:** `0854b89544edd60a5cab9ea7da7697eab9a6bc6588043e0fd9e0530d6fd689b5`
- **Collection / Scene:** `Asset_massing_stone_hall_ston_d3f479a` / `Building_massing_stone_hall_ston_d3f479a`
- **Mesh Counts & Portability:** 13 clean mesh objects, `285,160` vertices, `71,290` faces, 1 packed PNG (`STON_LobbyDirectory_PNG`), `0` unpacked external images (`portable: true`), exact GIS FID 240 bounds preserved (`bounds_min=[-171.845, -338.690, 0.000]`, `bounds_max=[-113.267, -273.716, 14.510]`).

---

## Fixes Applied Since `r05` (`review_r05`: Exterior 10.0/10.0, Interior 9.20/10.0 -> 10.0/10.0)

1. **`INT-R05-1` — PCRC Metabolic Kitchen Hood-vs-Troffer Clipping & 100% Native Brightness (`int_f1_metabolic_kitchen.png`):**
   - Relocated Floor 1 Metabolic Kitchen ceiling LED troffers into the 3 open aisles (`v = 27.95, 31.70, 35.85` x `u = 27.6, 31.5, 35.4`, 9 bright troffers) and moved the circular HVAC ceiling diffuser cleanly into the open center aisle `(33.4, 31.70)` — **ZERO clipping** with either commercial exhaust hood or ceiling exhaust ducts!
   - Added recessed bright commercial vapor-tight LED task light strips along the underside of **BOTH** stainless range exhaust hoods (`u = 28.55..34.45`, `iy ± 0.18`), illuminating the 6-burner cast-iron grates, red control knobs, stainless counters, prep sinks, and commercial fridges brightly and evenly under **100% native asset lighting** (all `r06` eye-level interior renders rendered with ZERO `REV_IntLight` helper lamps!).
2. **`INT-R05-2` — East Stairwell Lower-Right Brick Patch, Upper Soffit Seam & Handrail Wall-Return Ends (`int_east_stairwell.png`):**
   - Widened the lower stairwell dado plaster lining (`sc ± (hw + 0.90)`, `z = 0.08..Z_F1 + 0.016`) across the full width between the stairwell enclosure walls, eliminating the small exposed red brick corner completely.
   - Matched stairwell landing depth (`0.28 m`) to the continuous sloped terrazzo flight waist soffit (`0.28 m`), extended waist edges seamlessly into landings, and added painted plaster soffit closure trim between corridor drop ceilings (`CEIL_F1/F2/F3`) and stairwell landing undersides (`Z_F2/F3/F4 - 0.28`) — eliminating the thin dark horizontal soffit seam completely.
   - Added solid brushed-stainless end-caps to `_add_sloped_rail()` plus neat 90-degree horizontal stainless wall-return brackets turning the wall-mounted handrails cleanly into the plaster walls at both ends (zero open dark tube ends).
3. **`INT-R05-3` — Coplanar Offset Hygiene:**
   - Gave drop ceilings (`ins = WALL_T + 0.046`, padded cutouts) and ground foundation pads (`ins_f = WALL_T + 0.050`) distinct insets from floor slabs (`ins = WALL_T + 0.036`), and inset elevator shaft plaster walls (`±10 mm`) inside their slab cutout, eliminating the `169x` ceiling/slab/foundation/elevator edge coplanar pairs.
   - Offset all whiteboards `+8 mm` off plaster walls, offset `STON 122` under-window birch shelving & dark-metal radiator convector grille (`>= 6 mm` disjoint), offset restroom/DEXA fixtures, offset South Portal terrace top (`1.114 m`) vs brick/soil/piers, and offset Mediums vitrine backing (`6 mm` from walnut frame).
