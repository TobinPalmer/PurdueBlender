# Independent Visual Review: Agricultural Administration Building (`agricultural_administration_building`) — `r01`

- **Rank:** 38 (Wave 2, `exterior_only`)
- **Asset:** `modular/buildings/agricultural_administration_building.blend`
- **SHA-256 (verified on disk):** `f5375efb4b13574fd677e1ba22b6b50a60b51befa06b2445f218800fab910be7`
- **Reviewer:** `rev-w2-b` (independent visual review of committed `r01` asset)
- **Exterior Score:** **7.35 / 10.0** (`accepted: false`)
- **Interior Score:** `null` (`interior_status: "none"`, exterior shells with dark window backing & blinds only)

## Score Breakdown

| Criterion | Awarded | Max | Summary |
| --- | ---: | ---: | --- |
| Windows & openings | 2.10 | 3.00 | Clean bay schedule and window families across all wings, but paired-window center strips (`0.16 m`) and frames (`0.065 m`) are too thin (-0.25), east `AGAD3` storefront & stair window sill/bracket disagree with `S07` (-0.25), north portal door/transom split disagrees with `S09` (-0.15), and south courtyard / modern west lack close ground photos & `eye_*` renders (-0.25). |
| Signature architecture | 1.90 | 2.50 | Strong north pavilion composition (`ERECTED / A.D. 1908.`, Tuscan columns, scroll consoles, modillion cornice, crossettes). Deducted for shallow pediment (`21.4°` vs `~24°`), protruding apex pedestal & square tympanum diamond (-0.20), low/faint `A.D. 1908.` & blocky capitals (-0.15), `AGAD3` lintel height & grey sill blocks (-0.15), and unverified/simplified south porch & west terrace trim (-0.10). |
| Proportions, massing & roof | 1.75 | 2.00 | Exact 24-vertex GIS ring (`1.47e-6 m`), true 38.1° LiDAR-matched hipped roof, west terrace, and south porch. Deducted for missing `roof.png` & `southwest.png` renders (-0.15) and shallow pediment apex / omitted north lawn grade rise (-0.10). |
| Materials, colour & depth | 0.95 | 1.50 | Glazing renders flat near-black with barely visible blinds (-0.20); cornice is warm limestone instead of blue-grey painted galvanized metal (-0.15); standing-seam roof lacks crisp dark shadowed seam ribs (-0.15); brick slightly uniform vs mottled tapestry brick (-0.05). |
| Whole-building consistency | 0.65 | 1.00 | 7 rendered cardinal/oblique views and 4 matched views are clean and coherent, but Chain B never ran (6 of 13 official views and all 13 close-ups missing, -0.30) plus minor scene engine/preview collection hygiene (-0.05). |
| **Total** | **7.35** | **10.00** | **Not accepted (`failed_gates`: `reference_coverage`, `no_unresolved_material_discrepancy`)** |

## Key Findings

1. **High — Paired-window proportions:** Widen center mullion strips (`0.16 → ~0.36 m`) and outer frames (`0.065 → ~0.11 m`) to match `S07`.
2. **High — East portal (`AGAD3`) & stair window (`E10` bay `E2`):** Raise storefront head/lintel (`4.22 → 4.44 m`), fix stair window sill height (`5.94 → 6.26 m`), remove the anomalous U-shaped sill bracket with grey corner blocks, and refine the 3-column storefront glazing.
3. **High — Materials (glass/blinds, metal cornice, roof seams):** Add sky-reflective glass + varied cream blinds, switch cornice to blue-grey painted metal (`#A1A5AB`), and render crisp dark shadowed standing-seam roof ribs.
4. **Medium — North pediment & portal (`E05`):** Steepen pediment rake (`21.4° → ~24°`, apex `~17.08 m`), replace square diamond with wide lozenge, reduce apex pedestal projection, lift/sharpen `A.D. 1908.`, and match the 3-column portal door/transom division.
5. **Medium — Render & photo coverage:** Complete the full 13-view + close-up render set (`roof.png`, `southwest.png`, `eye_*.png`) on `r02` and seek current ground photos of the south courtyard and west elevation.
