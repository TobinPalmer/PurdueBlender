# Rossen second-pass batch

- **Owner:** Rossen (`gotsevrossen`)
- **Working branch:** `second-pass-rossen-next30` (local), started from `origin/master` 7baec6c and merged with 885ff52. The folder name is historical: the batch began as "the next 30" and now covers every Rossen-owned building.
- **Started:** 2026-12-06. Rescoped 2026-12-07.

## Scope

Every modelable **Rossen-owned** row of the root README "Second-pass exterior ranking" after Tobin's commit 885ff52 (2026-12-06), which split all built buildings 50/50: even ranks are Rossen's, odd ranks are Tobin's. That is 111 buildings, worked in rank order (table below). Felix Haas Hall (Rossen's, unranked, earlier second pass r04 = 7.95) follows the ranked rows.

Odd-ranked (Tobin-owned) buildings are not touched.

Blocked rows (the README marks the source asset unavailable; no `.blend` exists in Git or in Rossen's local clones):

| Rank | Building | Missing asset |
| ---: | --- | --- |
| 48 | Native American Educational and Cultural Center | `modular/buildings/native_american_educational_and_cultural_center_nacc.blend` |
| 54 | Zeta Tau Alpha | `modular/buildings/zeta_tau_alpha.blend` |
| 180 | Flex Lab | `modular/buildings/flex_lab.blend` |
| 210 | Alpha Epsilon Pi | `modular/buildings/alpha_epsilon_pi.blend` |

## Target and acceptance

The user's /goal instruction of 2026-12-07: *"Don't stop until every Rossen assigned building gets a 10 out of 10, or the highest you can make, including the interior."*

- **Target:** 10/10 on the official exterior score (`modular/AGENTS.md` second-pass rubric) and 10/10 on a separate interior score.
- **Acceptance bar: 9.5/10**, from the user direction of 2026-11-03 at the top of `AGENT.md`. A building is **accepted** when a primary review **and** a separate confirmation review of the same saved asset SHA-256 each give exterior ≥ 9.5 with every gate passing and interior ≥ 9.5.
- **Toward 10:** after acceptance, up to 2 more improvement revisions; one replaces the accepted revision only if it scores higher and is confirmed.
- **Best achievable:** a building that plateaus below the bar (8 or more reviewed revisions, no gain over the last 3) gets a `threshold_protest.md`, keeps its best reviewed revision and is finished as "best achievable (not accepted)".
- Every failed review is kept. The exact threshold text is in `buildings.json` under `threshold_approval`.

## Interiors

Interiors are **included** (user instruction of 2026-12-07, replacing the exterior-only rule of 2026-10-29 for this batch). First-pass interiors are kept and improved: floor slabs consistent with the exterior openings, layouts from public plans and photos (plausible estimates where no evidence exists, labelled as such), signature spaces, and nothing wrong visible through the glazing.

Interior rubric (recorded under `interior` in each `result.json`; the exterior score stays the official one):

| Criterion | Max |
| --- | ---: |
| Floor levels and slabs agree with openings and floor counts | 3.0 |
| Layout follows evidence (estimates plausible, consistent and labelled) | 3.0 |
| Signature interior spaces | 2.0 |
| Interior materials, ceilings and lighting; nothing wrong through glazing | 2.0 |

## Process

- **Agents:** Antigravity Opus agents, one per building, **10 at a time** in rank order. Each modeler spawns a fresh independent reviewer for every round. When a building finishes, the next queued one starts.
- **Agent instructions:** `AGENT_BRIEF.md` (modelers and reviewers).
- **Per-building state:** `audit/<id>/second_pass/status.json` and `HANDOFF.md`.
- **Overview:** `python audit/second_pass_rossen_next30/tools/status.py`.
- **Agent list:** `agents.json` records which agent works on which building.

## Git

- All agents share one working copy. Every write goes through `tools/git_sync.py`:
  - It commits only the calling building's own paths.
  - It then fetches and **merges** `origin/master`, so newer upstream work is always kept and never overwritten.
  - It merges rather than running `pull --rebase --autostash`, because a rebase or autostash in a shared working copy would disturb other agents' uncommitted files.
- **One branch per building.** When a building finishes, the coordinator creates `rossen/second-pass-<id>`: one commit on top of the current `origin/master` that adds only that building's files (asset, builders, audit, research, renders), and pushes it. Nothing is pushed to master and nothing is force-pushed.
- Shared files (root README, AGENT.md, modular/AGENTS.md, root TODO.md, manifest, placement data, queue and progress JSON) are not edited. Each building's `audit/<id>/second_pass/TODO_handoff.md` lists what master integration will need.

## Rendering

- **Blender:** 5.2.3 LTS, always started through `tools/run_blender.py`, which caps machine-wide parallel Blender runs.
- **Engine:** Cycles on the CPU only. Headless EEVEE crashes on this machine because there is no GPU context.
- **Official review set:** `scripts/second_pass/sp_render.py` (13 views), plus matched views, close-ups and interior views.

## Buildings

| Rank | Building | Building id | Wave | Prior second-pass work |
| ---: | --- | --- | --- | --- |
| 2 | Mechanical Engineering | mechanical_engineering | 1 | Tobin's r01/r02 on master (3.05 / 2.8); Rossen's local r1-r5 (5.90) copied into `audit/mechanical_engineering/second_pass/rossen_local_2026-10-30/` |
| 4 | R. B. Wetherill Laboratory of Chemistry | wetherill_laboratory_of_chemistry | 1 |  |
| 6 | Hovde Hall | hovde_hall | 1 |  |
| 8 | Potter Engineering | potter_engineering | 1 |  |
| 10 | Lambertus Hall | lambertus_hall | 1 |  |
| 12 | Materials Science and Electrical Engineering | materials_science_and_electrical_engineering_msee | 1 |  |
| 14 | Forney Hall of Chemical Engineering | massing_forney_hall_of_chemical_engineering_frny_d94ba3a | 1 |  |
| 16 | Stewart Center | stewart_center | 1 |  |
| 18 | Neil Armstrong Hall | neil_armstrong_hall | 1 | Rossen's r1-r8 imported from `origin/second-pass-rossen-1-30` |
| 20 | Knoy Hall | knoy_hall | 1 |  |
| 22 | American Railway Building | american_railway_building | queued |  |
| 24 | Psychological Sciences Building | psychological_sciences | queued |  |
| 26 | Lawson Hall | lawson_hall | queued |  |
| 28 | Hicks Library | hicks_library | queued |  |
| 30 | Math Sciences | math_sciences | queued |  |
| 32 | Union Club Hotel | massing_union_club_hotel_0d22460 | queued |  |
| 34 | Peirce Hall | peirce_hall | queued |  |
| 36 | Matthews Hall (MTHW) | massing_matthews_hall_mthw_9326885 | queued |  |
| 38 | Agricultural Administration Building | agricultural_administration_building | queued |  |
| 40 | Yue-Kong Pao Hall | massing_yue_kong_pao_hall_a3cb766 | queued |  |
| 42 | Purdue Graduate Student Center | massing_purdue_graduate_student_center_af9c5c7 | queued |  |
| 44 | Ralph & Bettye Bailey Hall (BALY) | massing_ralph_bettye_bailey_hall_406c4db | queued |  |
| 46 | Triangle | massing_triangle_fraternity_8477ad9 | queued |  |
| 50 | Johnson Hall of Nursing (JNSN) | massing_johnson_hall_of_nursing_jnsn_823fca7 | queued |  |
| 52 | University Church | massing_university_church_84b2a1b | queued |  |
| 56 | Purdue Lutheran Ministry | massing_purdue_lutheran_ministry_5425b3c | queued |  |
| 58 | The Church of Jesus Christ of Latter-day Saints Institute of Religion | massing_the_church_of_jesus_christ_of_latter_day_saints_6f2a451 | queued |  |
| 60 | Twin Pines Cooperative | massing_twin_pines_cooperative_8f606f9 | queued |  |
| 62 | Kappa Delta | kappa_delta | queued |  |
| 64 | Glenwood Cooperative | massing_house_301841249_f827941 | queued |  |
| 66 | The Moosehead Lounge | massing_the_moosehead_lounge_f81529e | queued |  |
| 68 | University Book Store | massing_university_book_store_717bf2c | queued |  |
| 70 | Smith Hall | massing_smith_hall_4c2018f | queued |  |
| 72 | Kappa Sigma | massing_kappa_sigma_c1b36ec | queued |  |
| 74 | Alpha Kappa Lambda | massing_alpha_kappa_lambda_88dda6c | queued |  |
| 76 | Delta Gamma | massing_house_301840872_582df9d | queued |  |
| 78 | Roy L. Whistler Hall of Agricultural Research (WSLR) | massing_whistler_hall_6f6bf8d | queued |  |
| 80 | Agricultural and Biological Engineering | agricultural_and_biological_engineering_abe | queued |  |
| 82 | Biochemistry Building | biochemistry_building | queued |  |
| 84 | Bechtel Innovation Design Center | bechtel_innovation_design_center_bidc | queued |  |
| 86 | Sigma Pi | massing_house_301836568_0fbca0e | queued |  |
| 88 | Rawls Hall | rawls_hall | queued |  |
| 90 | Beta Sigma Psi | massing_house_301841254_29ab02d | queued |  |
| 92 | Kappa Kappa Gamma | massing_house_301840871_5d1bc06 | queued |  |
| 94 | Honors College and Residences South | massing_honors_college_and_residences_south_c663781 | queued |  |
| 96 | Honors College and Residences North | massing_honors_college_and_residences_north_3de3b7c | queued |  |
| 98 | Acacia | massing_house_301841251_8a9a05b | queued |  |
| 100 | Our Saviour Lutheran Church | massing_our_saviour_lutheran_church_118afa2 | queued |  |
| 102 | Windsor Halls | massing_windsor_halls_80aeb51 | queued |  |
| 104 | Alpha Tau Omega | massing_house_301840870_c45a5f4 | queued |  |
| 106 | Life Science Plant and Soils Laboratory | life_science_plant_and_soils_laboratory | queued |  |
| 108 | Pi Kappa Alpha (Pike) | massing_house_301841252_e4f8f05 | queued |  |
| 110 | Winifred Parker Hall | winifred_parker_hall | queued |  |
| 112 | Sigma Phi Epsilon | massing_house_301841250_d63b09a | queued |  |
| 114 | Dauch Alumni Center | dauch_alumni_center | queued |  |
| 116 | MRI Modular Facility (MRI1 / PMRI) | massing_mri_modular_facility_mri1_a93e22b | queued |  |
| 118 | Delta Chi | delta_chi | queued |  |
| 120 | Life Science Ranges Greenhouse & Service Building (LSR) | massing_life_science_ranges_greenhouse_and_service_building_c96231f | queued |  |
| 122 | Cary Quadrangle West (CQW) | massing_cary_quadrangle_west_cqw_3d47a7d | queued |  |
| 124 | Von’s Shops | massing_von_s_d207e41 | queued |  |
| 126 | Kappa Alpha Theta | massing_house_301840865_cbf7de2 | queued |  |
| 128 | Krach Leadership Center | krach_leadership_center | queued |  |
| 130 | Tarkington Hall | tarkington_hall | queued |  |
| 132 | Purdue Drug Discovery Facility | massing_purdue_drug_discovery_facility_fc72a4a | queued |  |
| 134 | Martin C. Jischke Hall of Biomedical Engineering | massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a | queued |  |
| 136 | Henni's Hair Shop | massing_henni_s_hair_shop_57f732b | queued |  |
| 138 | Ray W. Herrick Laboratories | ray_w_herrick_laboratories | queued |  |
| 140 | Ross Ade | ross_ade | queued |  |
| 142 | Veterinary Pathology Building | massing_veterinary_pathology_building_48b5a5b | queued |  |
| 144 | Wood Street Parking Garage | massing_wood_street_garage_pgw_2fa056e | queued |  |
| 146 | Herrick Laboratories (HERL) | massing_herrick_laboratories_2138103 | queued |  |
| 148 | National Soil Erosion Laboratory | national_soil_erosion_laboratory | queued |  |
| 150 | Chauncey Cooperative | massing_chauncey_cooperative_fid805 | queued |  |
| 152 | Hanley Hall | massing_hanley_hall_c8a4551 | queued |  |
| 154 | Drew and Brittany Brees Student Athletic Academic Center | brees_student_athletic_academic_center | queued |  |
| 156 | Mann Hall | massing_mann_hall_2b4ebda | queued |  |
| 158 | Unitarian Universalist Church of Tippecanoe County | massing_unitarian_universalist_church_of_tippecanoe_county_2a6793d | queued |  |
| 160 | Morgan J. Burke Boilermaker Aquatic Center | morgan_j_burke_boilermaker_aquatic_center | queued |  |
| 162 | Smalley Center | massing_smalley_center_1902608 | queued |  |
| 164 | Virginia C. Meredith Residence Hall | massing_meredith_hall_4bb4188 | queued |  |
| 166 | Birck Nanotechnology Center | birck_nanotechnology_center | queued |  |
| 168 | Animal Disease Diagnostic Laboratory | animal_disease_diagnostic_laboratory | queued |  |
| 170 | Veterinary Medicine Isolation Facility | massing_veterinary_medicine_isolation_facility_66d1305 | queued |  |
| 172 | Bindley Bioscience Center | bindley_bioscience_center | queued |  |
| 174 | First Street Towers, Central (FSTC) | massing_first_street_towers_central_fstc_929924d | queued |  |
| 176 | Sigma Chi | massing_sigma_chi_fid828 | queued |  |
| 178 | Beta Theta Pi | massing_beta_theta_pi_fid826 | queued |  |
| 182 | Phi Kappa Sigma | massing_phi_kappa_sigma_fid829 | queued |  |
| 184 | Utility Plant Office Facility | massing_utility_plant_office_facility_e219ef5 | queued |  |
| 186 | Sigma Alpha Epsilon | massing_sigma_alpha_epsilon_fid849 | queued |  |
| 188 | First Street Towers, West (FSTW) | massing_first_street_towers_west_fstw_b6c3bbe | queued |  |
| 190 | Mccutcheon Hall | mccutcheon_hall | queued |  |
| 192 | SAMARA (John and Catherine Christian House) | massing_samara_f6b8e61 | queued |  |
| 194 | Delta Delta Delta | massing_house_301841333_affe21e | queued |  |
| 196 | Faith West Community Center | massing_faith_west_community_center_84aa829 | queued |  |
| 198 | Redeemer Lutheran Church | massing_redeemer_lutheran_church_2e5ce2f | queued |  |
| 200 | Alpha Phi | massing_house_301841331_735e92f | queued |  |
| 202 | Alpha Chi Omega | alpha_chi_omega_fid765 | queued |  |
| 204 | Chi Psi | chi_psi | queued |  |
| 206 | Fairway Cooperative | massing_fairway_cooperative_2101b77 | queued |  |
| 208 | Convergence Center for Innovation and Collaboration | convergence_center | queued |  |
| 212 | Gamma Phi Beta | gamma_phi_beta | queued |  |
| 214 | Alpha Omicron Pi | massing_house_970455277_a3fb72a | queued |  |
| 216 | Evans Scholars House | massing_house_301841610_b6ad6ed | queued |  |
| 218 | Phi Kappa Psi / Indiana Delta | phi_kappa_psi_fid856 | queued |  |
| 220 | Theta Chi | massing_house_301841328_39f169f | queued |  |
| 222 | Purdue University Daniel Turf Center | massing_purdue_university_daniel_turf_center_e69b7da | queued |  |
| 224 | Zundo Family Dentistry | massing_zundo_family_dentistry_f840e2b | queued |  |
| 226 | The Caretaker’s Cottage | massing_the_caretaker_s_cottage_6b24af9 | queued |  |
| 228 | Family Express | massing_family_express_a07e1fb | queued |  |
| 230 | Village Bottle Shoppe | massing_village_bottle_shoppe_6a17e23 | queued |  |
| - | Felix Haas Hall | felix_haas_hall | last | Rossen's r04 (7.95) on `origin/codex/haas-front-r05` |

## Results

Finished buildings and their branches are listed here.

| Rank | Building id | Status | Final revision | Exterior (primary / confirm) | Interior (primary / confirm) | Branch |
| ---: | --- | --- | --- | --- | --- | --- |
