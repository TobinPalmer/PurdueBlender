# Krannert Building (`krannert_building`) — Second-Pass Revision `r03` Changelog

- **Asset:** `modular/buildings/krannert_building.blend`
- **SHA-256:** `b63eb771a38672db4ba10f9887cc07e6854f0589efe33c52c6d0e5c54d49fb56`
- **Scene / Collection / Root:** `Building_krannert_building` / `Asset_krannert_building` / `AssetRoot_krannert_building` (`449` objects = `448` meshes + `1` root empty; `0` stray objects, `0` leaked cameras/lights, `0` external images)
- **Bounds (local meters):** `X ∈ [-38.53, +40.94]`, `Y ∈ [-25.40, +24.40]`, `Z ∈ [-0.20, +37.00]` (`79.47 x 49.80 x 37.20 m`)

## Surgical Self-Audit Polish (`r02` -> `r03`)
1. **Krannert Auditorium (`KRAN 140/250`) Stage Egress & Slab Clearance (`int_03_1f_krannert_auditorium.png`):**
   - Split the walnut stage wainscoting cleanly around both real stage egress doors (`X = -17.8` and `-6.0`) so both doors open full-height down to the stage floor unobstructed.
   - Inset the adjacent 1F ceiling & 2F floor corridor slabs strictly `0.16 m` outside the Auditorium West (`X = -19.40`) and South (`Y = -19.80`) walls, eliminating the thin horizontal dark slab-edge seam at `Z = 4.25..4.60 m`.
2. **Continuous Parapet Roof Coping Corner Caps (`roof.png`, `match_aerial_roof.png`):**
   - Closed the 3 tiny re-entrant parapet coping corner squares (`(-3.80, -4.20)` L-wing inner corner and `(32.60, 15.28)` / `(32.60, -1.88)` East step-back corners) cleanly with zero overlap.
3. **Full Synchronized `r03` Review Renders:**
   - Re-rendered all 13 `sp_render.py` exterior views (`1000px`, 20 spp), all 9 photo-matched exterior & roof views, all 9 100%-native-lit eye-level interior perspectives (`1F Drawing Room`, `Helical Grand Stair`, `Krannert Auditorium 140`, `2F Parrish Library Winding Table`, `2F Parrish Bookstacks & Daybeds`, `2F Bloomberg Trading Lab`, `2F Rawls Skybridge`, `3F Tiered Curved-Oak Case-Study Classroom`, `7F Executive Boardroom`), and all 5 multi-floor orthographic cutaways against exact `r03` SHA-256.
