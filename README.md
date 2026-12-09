# Purdue Campus Map

3D Blender campus map of **232** Purdue West Lafayette buildings and verified fraternity, sorority, cooperative, and Evans Scholars houses linked into [`purdue_campus_master.blend`](purdue_campus_master.blend) (Blender 5.3; [latest master verification](modular/verification.json) · [sync audit](audit/master_sync_10_of_10_2026-12-07.json)). Individual building `.blend` libraries and builders live in [`modular/buildings/`](modular/buildings/), curated 10/10 exterior + interior galleries live in [`finished_buildings/`](finished_buildings/README.md), and full modeling/review rules live in [`AGENT.md`](AGENT.md).

## Quick-Start Prompts

### Continue 10/10 Building Upgrades (Exterior + Interior)
```text
Pull origin/master, check README.md and AGENT.md, and spawn parallel Gemini subagents (builders and independent visual verifiers, never SOL agents) to upgrade the next remaining buildings assigned to Tobin [or Tobin Mac / Rossen] to an independently verified 10.0/10.0 on both exterior and interior. For each building that reaches 10/10, save its curated exterior and interior renders into finished_buildings/<building_id>/ and run python3 scripts/update_readme_10_of_10.py to update README.md, leaving purdue_campus_master.blend completely untouched if you are not Tobin (including Tobin Mac and Rossen). Commit and push every substantive checkpoint and 10/10 completion immediately to origin/master, rotating subagents onto the next remaining buildings until all are done.
```

### Continue Master Blend Position & Alignment Verification (Tobin Only)
```text
Pull origin/master, confirm you are running as Tobin (never Tobin Mac or Rossen), inspect the Master Blend Position & Alignment Verification table in README.md and modular/manifest.json, and spawn parallel Gemini subagents (alignment inspectors/fixers and independent verifiers, never SOL agents) to verify and fix the position, rotation, and ground elevation (Z=0) of every remaining building in purdue_campus_master.blend. Compare each building's live linked placement in purdue_campus_master.blend against Purdue GIS footprints, aerial imagery, and neighboring roads and buildings, fixing any misaligned asset coordinates or placement markers with zero overlap and re-verifying a clean fresh-open of the master file. Update each building's position status in README.md, run python3 scripts/update_readme_10_of_10.py, and commit and push every verified fix immediately to origin/master while rotating subagents through the remaining buildings.
```

### Campus Environment, Roads & Landscaping Swarm (Site Realism)
```text
Pull origin/master, read Section 3 of README.md and AGENT.md, and launch a parallel Antigravity swarm of Gemini workers (builders, independent visual reviewers, and one serialized committer — never SOL agents) to execute the Campus Environment, Roads & Landscaping Realism Plan. Complete and independently verify Wave 0 first (geospatial/Arboretum data pack, multi-LOD foliage library, PBR material library, and Purdue street-furniture kit), then fan out in parallel across Wave 1 (terrain/Wabash River and the 5 arterial road corridors), Wave 2 (Tier 1 hero precincts to 10.0/10), and Wave 3 (remaining precincts to ≥9.5/10). Enforce zero building clipping, strict Z-layering, LOD budgets, portable relative links, and multi-angle renders checked against real Purdue aerial/Street View references. Save curated renders in finished_site/<module_id>/, update Section 3 of README.md, leave purdue_campus_master.blend untouched unless running as Tobin, and commit and push every verified milestone immediately to origin/master.
```

---

<a id="second-pass-exterior-ranking"></a>
## 1. Building Upgrades — 10/10 Progress (Exterior + Interior)

All **232** campus buildings are split across **Tobin** (116, odd ranks 1–231), **Rossen** (81, even ranks 2–156, unavailable 180/210, plus Rank 232 Felix Haas Hall), and **Tobin Mac** (35 buildings — ~30% of Rossen's original share, even ranks 158–230 excluding unavailable 180/210, **building upgrades only**). `Tobin Mac` follows the same non-Tobin rules as `Rossen`: commit and push assigned building changes directly to `origin/master`, and **never touch `purdue_campus_master.blend`** or master alignment. Priority ordering comes from [`research/second_pass/queue.json`](research/second_pass/queue.json).

<!-- 10-of-10-progress:start -->
**Last updated:** 2026-12-08 — **91 / 232 buildings verified 10/10 (141 remaining).** Tobin: **77 / 116** (39 remaining). Tobin Mac: **10 / 35** (25 remaining). Rossen: **4 / 81** (77 remaining). Curated galleries: [`finished_buildings/`](finished_buildings/README.md).

| Scope | Total buildings | Verified 10/10 | Remaining to 10/10 | Complete |
| --- | ---: | ---: | ---: | ---: |
| **Tobin** (odd ranks 1–231; master blend owner) | 116 | **77** | **39** | 66.4% |
| **Tobin Mac** (30% of Rossen's original share; non-Tobin rules — no master edits) | 35 | **10** | **25** | 28.6% |
| **Rossen** (remaining even ranks + Rank 232 Felix Haas; no master edits) | 81 | **4** | **77** | 4.9% |
| **All campus buildings** | **232** | **91** | **141** | **39.2%** |
<!-- 10-of-10-progress:end -->

<!-- building-upgrades-table:start -->
| Rank | Building / asset | Owner | 10/10 status |
| ---: | --- | --- | --- |
| 1 | [Walc](modular/buildings/walc.blend) | Tobin | **[10.0/10 (r03)](audit/walc/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/walc/) |
| 2 | [Mechanical Engineering](modular/buildings/mechanical_engineering.blend) | Rossen | [8.05/10 ext · 8.7/10 int (r04)](audit/mechanical_engineering/second_pass/review_r04/result.json) |
| 3 | [Bell Tower](modular/buildings/bell_tower.blend) | Tobin | **[10.0/10 (r05)](audit/bell_tower/second_pass/review_r05/result.json)** · [Gallery](finished_buildings/bell_tower/) |
| 4 | [R. B. Wetherill Laboratory of Chemistry](modular/buildings/wetherill_laboratory_of_chemistry.blend) | Rossen | **[10.0/10 (r04)](audit/wetherill_laboratory_of_chemistry/second_pass/review_r04/result.json)** · [Gallery](finished_buildings/wetherill_laboratory_of_chemistry/) |
| 5 | [University Hall](modular/buildings/university_hall.blend) | Tobin | **[10.0/10 (r06)](audit/university_hall/second_pass/review_r06/result.json)** · [Gallery](finished_buildings/university_hall/) |
| 6 | [Hovde Hall](modular/buildings/hovde_hall.blend) | Rossen | **[10.0/10 (r03)](audit/hovde_hall/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/hovde_hall/) |
| 7 | [Electrical Engineering](modular/buildings/electrical_engineering.blend) | Tobin | **[10.0/10 (r06)](audit/electrical_engineering/second_pass/review_r06/result.json)** · [Gallery](finished_buildings/electrical_engineering/) |
| 8 | [Potter Engineering](modular/buildings/potter_engineering.blend) | Rossen | [7.8/10 ext · 8.85/10 int (r03)](audit/potter_engineering/second_pass/review_r03/result.json) |
| 9 | [Stanley Coulter Hall](modular/buildings/stanley_coulter_hall.blend) | Tobin | **[10.0/10 (r05)](audit/stanley_coulter_hall/second_pass/review_r05/result.json)** · [Gallery](finished_buildings/stanley_coulter_hall/) |
| 10 | [Lambertus Hall](modular/buildings/lambertus_hall.blend) | Rossen | [8.3/10 ext · 7.9/10 int (r02)](audit/lambertus_hall/second_pass/review_r02/result.json) |
| 11 | [Beering Hall](modular/buildings/beering_hall.blend) | Tobin | **[10.0/10 (r07)](audit/beering_hall/second_pass/review_r07/result.json)** · [Gallery](finished_buildings/beering_hall/) |
| 12 | [Materials Science and Electrical Engineering](modular/buildings/materials_science_and_electrical_engineering_msee.blend) | Rossen | **[10.0/10 (r05)](audit/materials_science_and_electrical_engineering_msee/second_pass/review_r05/result.json)** · [Gallery](finished_buildings/materials_science_and_electrical_engineering_msee/) |
| 13 | [Purdue Memorial Union](modular/buildings/purdue_memorial_union.blend) | Tobin | **[10.0/10 (r04)](audit/purdue_memorial_union/second_pass/review_r04/result.json)** · [Gallery](finished_buildings/purdue_memorial_union/) |
| 14 | [Forney Hall of Chemical Engineering](modular/buildings/massing_forney_hall_of_chemical_engineering_frny_d94ba3a.blend) | Rossen | **[10.0/10 (r05)](audit/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/second_pass/review_r05/result.json)** · [Gallery](finished_buildings/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/) |
| 15 | [Dudley Hall](modular/buildings/dudley_hall.blend) | Tobin | **[10.0/10 (r03)](audit/dudley_hall/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/dudley_hall/) |
| 16 | [Stewart Center](modular/buildings/stewart_center.blend) | Rossen | [6.6/10 ext · 7.3/10 int (r01)](audit/stewart_center/second_pass/review_r01/result.json) |
| 17 | [Armory](modular/buildings/armory.blend) | Tobin | **[10.0/10 (r06)](audit/armory/second_pass/review_r06/result.json)** · [Gallery](finished_buildings/armory/) |
| 18 | [Neil Armstrong Hall](modular/buildings/neil_armstrong_hall.blend) | Rossen | [6.2/10 ext · 7.25/10 int (r09)](audit/neil_armstrong_hall/second_pass/review_r09/result.json) |
| 19 | [Stone Hall (STON)](modular/buildings/massing_stone_hall_ston_d3f479a.blend) | Tobin | **[10.0/10 (r06)](audit/massing_stone_hall_ston_d3f479a/second_pass/review_r06/result.json)** · [Gallery](finished_buildings/massing_stone_hall_ston_d3f479a/) |
| 20 | [Knoy Hall](modular/buildings/knoy_hall.blend) | Rossen | [6.2/10 ext · 6.75/10 int (r01)](audit/knoy_hall/second_pass/review_r01/result.json) |
| 21 | [Hall of Data Science and AI](modular/buildings/massing_hall_of_data_science_and_ai_dsai_c8a41cc.blend) | Tobin | **[10.0/10 (r03)](audit/massing_hall_of_data_science_and_ai_dsai_c8a41cc/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/massing_hall_of_data_science_and_ai_dsai_c8a41cc/) |
| 22 | [American Railway Building](modular/buildings/american_railway_building.blend) | Rossen | [9.5/10 ext (r02)](audit/american_railway_building/second_pass/review_r02/result.json) |
| 23 | [Brown Laboratory of Chemistry](modular/buildings/brown_laboratory_of_chemistry.blend) | Tobin | **[10.0/10 (r04)](audit/brown_laboratory_of_chemistry/second_pass/review_r04/result.json)** · [Gallery](finished_buildings/brown_laboratory_of_chemistry/) |
| 24 | [Psychological Sciences Building](modular/buildings/psychological_sciences.blend) | Rossen | [6.1/10 ext (r01)](audit/psychological_sciences/second_pass/review_r01/result.json) |
| 25 | [Class Of 1950](modular/buildings/class_of_1950.blend) | Tobin | **[10.0/10 (r04)](audit/class_of_1950/second_pass/review_r04/result.json)** · [Gallery](finished_buildings/class_of_1950/) |
| 26 | [Lawson Hall](modular/buildings/lawson_hall.blend) | Rossen | [7.6/10 ext (r01)](audit/lawson_hall/second_pass/review_r01/result.json) |
| 27 | [Grissom Hall](modular/buildings/massing_grissom_hall_01fd0e0.blend) | Tobin | **[10.0/10 (r05)](audit/massing_grissom_hall_01fd0e0/second_pass/review_r05/result.json)** · [Gallery](finished_buildings/massing_grissom_hall_01fd0e0/) |
| 28 | [Hicks Library](modular/buildings/hicks_library.blend) | Rossen | [9.05/10 ext (r03)](audit/hicks_library/second_pass/review_r03/result.json) |
| 29 | [Helen B. Schleman Hall](modular/buildings/massing_schleman_hall_schm_ad4b05b.blend) | Tobin | **[10.0/10 (r05)](audit/massing_schleman_hall_schm_ad4b05b/second_pass/review_r05/result.json)** · [Gallery](finished_buildings/massing_schleman_hall_schm_ad4b05b/) |
| 30 | [Math Sciences](modular/buildings/math_sciences.blend) | Rossen | [6.5/10 ext (r01)](audit/math_sciences/second_pass/review_r01/result.json) |
| 31 | [Physics Building](modular/buildings/physics_building_phys_3bf42f3.blend) | Tobin | **[10.0/10 (r04)](audit/physics_building/second_pass/review_r04/result.json)** · [Gallery](finished_buildings/physics_building/) |
| 32 | [Union Club Hotel](modular/buildings/massing_union_club_hotel_0d22460.blend) | Rossen | [6.6/10 ext (r02)](audit/massing_union_club_hotel_0d22460/second_pass/review_r02/result.json) |
| 33 | [Hampton Hall of Civil Engineering (HAMP)](modular/buildings/massing_hampton_hall_of_civil_engineering_hamp_9715f0e.blend) | Tobin | **[10.0/10 (r05)](audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r05/result.json)** · [Gallery](finished_buildings/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/) |
| 34 | [Peirce Hall](modular/buildings/peirce_hall.blend) | Rossen | [9.5/10 ext (r02)](audit/peirce_hall/second_pass/review_r02/result.json) |
| 35 | [Wang Hall](modular/buildings/massing_wang_hall_wang_0dac5ab.blend) | Tobin | **[10.0/10 (r02)](audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_wang_hall_wang_0dac5ab/) |
| 36 | [Matthews Hall (MTHW)](modular/buildings/massing_matthews_hall_mthw_9326885.blend) | Rossen | In progress |
| 37 | [Heine Pharmacy](modular/buildings/heine_pharmacy.blend) | Tobin | **[10.0/10 (r05)](audit/heine_pharmacy/second_pass/review_r05/result.json)** · [Gallery](finished_buildings/heine_pharmacy/) |
| 38 | [Agricultural Administration Building](modular/buildings/agricultural_administration_building.blend) | Rossen | [7.35/10 ext (r01)](audit/agricultural_administration_building/second_pass/review_r01/result.json) |
| 39 | [University Lutheran Church](modular/buildings/massing_university_lutheran_church_20903f1.blend) | Tobin | **[10.0/10 (r04)](audit/massing_university_lutheran_church_20903f1/second_pass/review_r04/result.json)** · [Gallery](finished_buildings/massing_university_lutheran_church_20903f1/) |
| 40 | [Yue-Kong Pao Hall](modular/buildings/massing_yue_kong_pao_hall_a3cb766.blend) | Rossen | In progress |
| 41 | [Marriott Hall](modular/buildings/massing_marriot_hall_7cd3eb5.blend) | Tobin | **[10.0/10 (r04)](audit/massing_marriot_hall_7cd3eb5/second_pass/review_r04/result.json)** · [Gallery](finished_buildings/massing_marriot_hall_7cd3eb5/) |
| 42 | [Purdue Graduate Student Center](modular/buildings/massing_purdue_graduate_student_center_af9c5c7.blend) | Rossen | In progress |
| 43 | [Student Health Center (PUSH)](modular/buildings/massing_student_health_center_push_1200c3b.blend) | Tobin | **[10.0/10 (r06)](audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/result.json)** · [Gallery](finished_buildings/massing_student_health_center_push_1200c3b/) |
| 44 | [Ralph & Bettye Bailey Hall (BALY)](modular/buildings/massing_ralph_bettye_bailey_hall_406c4db.blend) | Rossen | [7.2/10 ext (r01)](audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/review_r01/result.json) |
| 45 | [Krannert Building](modular/buildings/krannert_building.blend) | Tobin | **[10.0/10 (r04)](audit/krannert_building/second_pass/review_r04/result.json)** · [Gallery](finished_buildings/krannert_building/) |
| 46 | [Triangle](modular/buildings/massing_triangle_fraternity_8477ad9.blend) | Rossen | Remaining |
| 47 | [St. Thomas Aquinas Center](modular/buildings/massing_st_thomas_aquinas_5535390.blend) | Tobin | **[10.0/10 (r04)](audit/massing_st_thomas_aquinas_5535390/second_pass/review_r04/result.json)** · [Gallery](finished_buildings/massing_st_thomas_aquinas_5535390/) |
| 48 | Native American Educational and Cultural Center — **asset unavailable** (`modular/buildings/native_american_educational_and_cultural_center_nacc.blend`) | Rossen | Remaining |
| 49 | [Pi Kappa Phi (Omega)](modular/buildings/massing_pi_kappa_phi_50e4645.blend) | Tobin | **[10.0/10 (r03)](audit/massing_pi_kappa_phi_50e4645/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/massing_pi_kappa_phi_50e4645/) |
| 50 | [Johnson Hall of Nursing (JNSN)](modular/buildings/massing_johnson_hall_of_nursing_jnsn_823fca7.blend) | Rossen | Remaining |
| 51 | [Delta Tau Delta](modular/buildings/massing_delta_tau_delta_e06b0b5.blend) | Tobin | **[10.0/10 (r07)](audit/massing_delta_tau_delta_e06b0b5/second_pass/review_r07/result.json)** · [Gallery](finished_buildings/massing_delta_tau_delta_e06b0b5/) |
| 52 | [University Church](modular/buildings/massing_university_church_84b2a1b.blend) | Rossen | Remaining |
| 53 | [Shoemaker Cooperative](modular/buildings/massing_shoemaker_cooperative_2159ea4.blend) | Tobin | **[10.0/10 (r02)](audit/massing_shoemaker_cooperative_2159ea4/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_shoemaker_cooperative_2159ea4/) |
| 54 | Zeta Tau Alpha — **asset unavailable** (`modular/buildings/zeta_tau_alpha.blend`) | Rossen | Remaining |
| 55 | [Phi Delta Theta](modular/buildings/massing_phi_delta_theta_258cddd.blend) | Tobin | **[10.0/10 (r02)](audit/massing_phi_delta_theta_258cddd/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_phi_delta_theta_258cddd/) |
| 56 | [Purdue Lutheran Ministry](modular/buildings/massing_purdue_lutheran_ministry_5425b3c.blend) | Rossen | Remaining |
| 57 | [Delta Sigma Phi](modular/buildings/massing_house_860826641_2c90f97.blend) | Tobin | **[10.0/10 (r02)](audit/massing_house_860826641_2c90f97/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_house_860826641_2c90f97/) |
| 58 | [The Church of Jesus Christ of Latter-day Saints Institute of Religion](modular/buildings/massing_the_church_of_jesus_christ_of_latter_day_saints_6f2a451.blend) | Rossen | Remaining |
| 59 | [Lilly Hall of Life Sciences](modular/buildings/massing_lilly_hall_e7fc13e.blend) | Tobin | **[10.0/10 (r02)](audit/massing_lilly_hall_e7fc13e/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_lilly_hall_e7fc13e/) |
| 60 | [Twin Pines Cooperative](modular/buildings/massing_twin_pines_cooperative_8f606f9.blend) | Rossen | Remaining |
| 61 | [Hillel](modular/buildings/massing_hillel_36d2ba1.blend) | Tobin | **[10.0/10 (r02)](audit/massing_hillel_36d2ba1/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_hillel_36d2ba1/) |
| 62 | [Kappa Delta](modular/buildings/kappa_delta.blend) | Rossen | Remaining |
| 63 | [Telecommunications Building (TEL)](modular/buildings/massing_telecommunications_building_tel_8dfaccf.blend) | Tobin | **[10.0/10 (r02)](audit/massing_telecommunications_building_tel_8dfaccf/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_telecommunications_building_tel_8dfaccf/) |
| 64 | [Glenwood Cooperative](modular/buildings/massing_house_301841249_f827941.blend) | Rossen | Remaining |
| 65 | [Hansen Life Sciences](modular/buildings/hansen_life_sciences.blend) | Tobin | **[10.0/10 (r03)](audit/hansen_life_sciences/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/hansen_life_sciences/) |
| 66 | [The Moosehead Lounge](modular/buildings/massing_the_moosehead_lounge_f81529e.blend) | Rossen | Remaining |
| 67 | [Hawkins Hall](modular/buildings/massing_hawkins_hall_282335f.blend) | Tobin | **[10.0/10 (r02)](audit/massing_hawkins_hall_282335f/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_hawkins_hall_282335f/) |
| 68 | [University Book Store](modular/buildings/massing_university_book_store_717bf2c.blend) | Rossen | Remaining |
| 69 | [Alpha Xi Delta](modular/buildings/massing_house_301841248_fe939c7.blend) | Tobin | **[10.0/10 (r02)](audit/massing_house_301841248_fe939c7/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_house_301841248_fe939c7/) |
| 70 | [Smith Hall](modular/buildings/massing_smith_hall_4c2018f.blend) | Rossen | Remaining |
| 71 | [Asian American and Asian Resource and Cultural Center](modular/buildings/asian_american_resource_and_cultural_center.blend) | Tobin | **[10.0/10 (r02)](audit/asian_american_resource_and_cultural_center/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/asian_american_resource_and_cultural_center/) |
| 72 | [Kappa Sigma](modular/buildings/massing_kappa_sigma_c1b36ec.blend) | Rossen | Remaining |
| 73 | [Cary Quadrangle East (CQE)](modular/buildings/massing_cary_quadrangle_east_cqe_230c813.blend) | Tobin | **[10.0/10 (r02)](audit/massing_cary_quadrangle_east_cqe_230c813/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_cary_quadrangle_east_cqe_230c813/) |
| 74 | [Alpha Kappa Lambda](modular/buildings/massing_alpha_kappa_lambda_88dda6c.blend) | Rossen | Remaining |
| 75 | [Chi Omega](modular/buildings/massing_chi_omega_a9eb08d.blend) | Tobin | **[10.0/10 (r04)](audit/massing_chi_omega_a9eb08d/second_pass/review_r04/result.json)** · [Gallery](finished_buildings/massing_chi_omega_a9eb08d/) |
| 76 | [Delta Gamma](modular/buildings/massing_house_301840872_582df9d.blend) | Rossen | Remaining |
| 77 | [Mackey Arena](modular/buildings/mackey_arena.blend) | Tobin | **[10.0/10 (r03)](audit/mackey_arena/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/mackey_arena/) |
| 78 | [Roy L. Whistler Hall of Agricultural Research (WSLR)](modular/buildings/massing_whistler_hall_6f6bf8d.blend) | Rossen | Remaining |
| 79 | [University Street Parking Garage](modular/buildings/massing_university_street_parking_garage_pgu_be81bec.blend) | Tobin | **[10.0/10 (r02)](audit/massing_university_street_parking_garage_pgu_be81bec/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_university_street_parking_garage_pgu_be81bec/) |
| 80 | [Agricultural and Biological Engineering](modular/buildings/agricultural_and_biological_engineering_abe.blend) | Rossen | Remaining |
| 81 | [Marc and Sharon Hagle Hall (HAGL)](modular/buildings/massing_marc_and_sharon_hagle_hall_hagl_071ffd6.blend) | Tobin | **[10.0/10 (r02)](audit/massing_marc_and_sharon_hagle_hall_hagl_071ffd6/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_marc_and_sharon_hagle_hall_hagl_071ffd6/) |
| 82 | [Biochemistry Building](modular/buildings/biochemistry_building.blend) | Rossen | Remaining |
| 83 | [Alpha Gamma Rho](modular/buildings/massing_house_301841253_f0b3be3.blend) | Tobin | **[10.0/10 (r02)](audit/massing_house_301841253_f0b3be3/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_house_301841253_f0b3be3/) |
| 84 | [Bechtel Innovation Design Center](modular/buildings/bechtel_innovation_design_center_bidc.blend) | Rossen | Remaining |
| 85 | [Phi Mu](modular/buildings/massing_house_301836574_fff1661.blend) | Tobin | **[10.0/10 (r03)](audit/massing_house_301836574_fff1661/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/massing_house_301836574_fff1661/) |
| 86 | [Sigma Pi](modular/buildings/massing_house_301836568_0fbca0e.blend) | Rossen | Remaining |
| 87 | [Islamic Society of Greater Lafayette (ISGL)](modular/buildings/massing_islamic_societyof_greater_lafayette_0130012.blend) | Tobin | **[10.0/10 (r02)](audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_islamic_societyof_greater_lafayette_0130012/) |
| 88 | [Rawls Hall](modular/buildings/rawls_hall.blend) | Rossen | Remaining |
| 89 | [Grant Street Parking Garage (PGG)](modular/buildings/massing_grant_street_parking_garage_pgg_f46c894.blend) | Tobin | **[10.0/10 (r02)](audit/massing_grant_street_parking_garage_pgg_f46c894/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_grant_street_parking_garage_pgg_f46c894/) |
| 90 | [Beta Sigma Psi](modular/buildings/massing_house_301841254_29ab02d.blend) | Rossen | Remaining |
| 91 | [Black Cultural Center](modular/buildings/black_cultural_center.blend) | Tobin | **[10.0/10 (r02)](audit/black_cultural_center/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/black_cultural_center/) |
| 92 | [Kappa Kappa Gamma](modular/buildings/massing_house_301840871_5d1bc06.blend) | Rossen | Remaining |
| 93 | [Ward L. Lambert Fieldhouse and Gymnasium](modular/buildings/lambert_fieldhouse.blend) | Tobin | **[10.0/10 (r02)](audit/lambert_fieldhouse/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/lambert_fieldhouse/) |
| 94 | [Honors College and Residences South](modular/buildings/massing_honors_college_and_residences_south_c663781.blend) | Rossen | Remaining |
| 95 | [Baptist Student Foundation](modular/buildings/massing_baptist_student_foundation_c3d8114.blend) | Tobin | **[10.0/10 (r03)](audit/massing_baptist_student_foundation_c3d8114/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/massing_baptist_student_foundation_c3d8114/) |
| 96 | [Honors College and Residences North](modular/buildings/massing_honors_college_and_residences_north_3de3b7c.blend) | Rossen | Remaining |
| 97 | [Cary Quadrangle South (CQS)](modular/buildings/massing_cary_quadrangle_south_cqs_7ee2283.blend) | Tobin | **[10.0/10 (r02)](audit/massing_cary_quadrangle_south_cqs_7ee2283/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_cary_quadrangle_south_cqs_7ee2283/) |
| 98 | [Acacia](modular/buildings/massing_house_301841251_8a9a05b.blend) | Rossen | Remaining |
| 99 | [Pi Beta Phi](modular/buildings/massing_house_301838781_891384f.blend) | Tobin | **[10.0/10 (r02)](audit/massing_house_301838781_891384f/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_house_301838781_891384f/) |
| 100 | [Our Saviour Lutheran Church](modular/buildings/massing_our_saviour_lutheran_church_118afa2.blend) | Rossen | Remaining |
| 101 | [McDonald's](modular/buildings/massing_mcdonald_s_ab77b70.blend) | Tobin | **[10.0/10 (r02)](audit/massing_mcdonald_s_ab77b70/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_mcdonald_s_ab77b70/) |
| 102 | [Windsor Halls](modular/buildings/massing_windsor_halls_80aeb51.blend) | Rossen | Remaining |
| 103 | [Frieda Parker Hall](modular/buildings/frieda_parker_hall.blend) | Tobin | **[10.0/10 (r02)](audit/frieda_parker_hall/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/frieda_parker_hall/) |
| 104 | [Alpha Tau Omega](modular/buildings/massing_house_301840870_c45a5f4.blend) | Rossen | Remaining |
| 105 | [Horticulture Building](modular/buildings/horticulture_building.blend) | Tobin | **[10.0/10 (r02)](audit/horticulture_building/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/horticulture_building/) |
| 106 | [Life Science Plant and Soils Laboratory](modular/buildings/life_science_plant_and_soils_laboratory.blend) | Rossen | Remaining |
| 107 | [Alpha Chi Rho](modular/buildings/massing_alpha_chi_rho_0cb591a.blend) | Tobin | **[10.0/10 (r02)](audit/massing_alpha_chi_rho_0cb591a/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_alpha_chi_rho_0cb591a/) |
| 108 | [Pi Kappa Alpha (Pike)](modular/buildings/massing_house_301841252_e4f8f05.blend) | Rossen | Remaining |
| 109 | [FarmHouse Fraternity, Purdue Chapter](modular/buildings/massing_farmhouse_fraternity_purdue_chapter_0b8908b.blend) | Tobin | **[10.0/10 (r02)](audit/massing_farmhouse_fraternity_purdue_chapter_0b8908b/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_farmhouse_fraternity_purdue_chapter_0b8908b/) |
| 110 | [Winifred Parker Hall](modular/buildings/winifred_parker_hall.blend) | Rossen | Remaining |
| 111 | [Lyles-Porter Hall](modular/buildings/lyles_porter_hall.blend) | Tobin | **[10.0/10 (r02)](audit/lyles_porter_hall/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/lyles_porter_hall/) |
| 112 | [Sigma Phi Epsilon](modular/buildings/massing_house_301841250_d63b09a.blend) | Rossen | Remaining |
| 113 | [Ernest C. Young Hall (YONG)](modular/buildings/massing_young_hall_yong_cae1b95.blend) | Tobin | **[10.0/10 (r02)](audit/massing_young_hall_yong_cae1b95/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_young_hall_yong_cae1b95/) |
| 114 | [Dauch Alumni Center](modular/buildings/dauch_alumni_center.blend) | Rossen | Remaining |
| 115 | [Philip E. Nelson Hall of Food Science (NLSN)](modular/buildings/massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b.blend) | Tobin | **[10.0/10 (r02)](audit/massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b/) |
| 116 | [MRI Modular Facility (MRI1 / PMRI)](modular/buildings/massing_mri_modular_facility_mri1_a93e22b.blend) | Rossen | Remaining |
| 117 | [Sigma Kappa](modular/buildings/massing_house_301840869_1b80ace.blend) | Tobin | **[10.0/10 (r03)](audit/massing_house_301840869_1b80ace/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/massing_house_301840869_1b80ace/) |
| 118 | [Delta Chi](modular/buildings/delta_chi.blend) | Rossen | Remaining |
| 119 | [Wiley Dining Court (WDCT)](modular/buildings/massing_wiley_dining_court_wdct_8a6c669.blend) | Tobin | **[10.0/10 (r02)](audit/massing_wiley_dining_court_wdct_8a6c669/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_wiley_dining_court_wdct_8a6c669/) |
| 120 | [Life Science Ranges Greenhouse & Service Building (LSR)](modular/buildings/massing_life_science_ranges_greenhouse_and_service_building_c96231f.blend) | Rossen | Remaining |
| 121 | [FUSE](modular/buildings/massing_fuse_39cf4b5.blend) | Tobin | **[10.0/10 (r02)](audit/massing_fuse_39cf4b5/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_fuse_39cf4b5/) |
| 122 | [Cary Quadrangle West (CQW)](modular/buildings/massing_cary_quadrangle_west_cqw_3d47a7d.blend) | Rossen | Remaining |
| 123 | [Wiley Hall](modular/buildings/wiley_hall.blend) | Tobin | **[10.0/10 (r02)](audit/wiley_hall/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/wiley_hall/) |
| 124 | [Von’s Shops](modular/buildings/massing_von_s_d207e41.blend) | Rossen | Remaining |
| 125 | [Hi Vine](modular/buildings/massing_hi_vine_dbdf0c5.blend) | Tobin | **[10.0/10 (r02)](audit/massing_hi_vine_dbdf0c5/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_hi_vine_dbdf0c5/) |
| 126 | [Kappa Alpha Theta](modular/buildings/massing_house_301840865_cbf7de2.blend) | Rossen | Remaining |
| 127 | [Phi Gamma Delta](modular/buildings/massing_house_301837281_58ead22.blend) | Tobin | **[10.0/10 (r02)](audit/massing_house_301837281_58ead22/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_house_301837281_58ead22/) |
| 128 | [Krach Leadership Center](modular/buildings/krach_leadership_center.blend) | Rossen | Remaining |
| 129 | [Frances M. Shealy Residence Hall](modular/buildings/massing_shealy_frances_m_residence_hall_a210e50.blend) | Tobin | **[10.0/10 (r03)](audit/massing_shealy_frances_m_residence_hall_a210e50/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/massing_shealy_frances_m_residence_hall_a210e50/) |
| 130 | [Tarkington Hall](modular/buildings/tarkington_hall.blend) | Rossen | Remaining |
| 131 | [Latino Cultural Center (current, FID 925)](modular/buildings/massing_latino_cultural_center_lcc_9cc71b3.blend) | Tobin | **[10.0/10 (r02)](audit/massing_latino_cultural_center_lcc_9cc71b3/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_latino_cultural_center_lcc_9cc71b3/) |
| 132 | [Purdue Drug Discovery Facility](modular/buildings/massing_purdue_drug_discovery_facility_fc72a4a.blend) | Rossen | Remaining |
| 133 | [Duhme (Ophelia) Residence Hall](modular/buildings/massing_duhme_ophelia_residence_hall_1bb4e9c.blend) | Tobin | **[10.0/10 (r04)](audit/massing_duhme_ophelia_residence_hall_1bb4e9c/second_pass/review_r04/result.json)** · [Gallery](finished_buildings/massing_duhme_ophelia_residence_hall_1bb4e9c/) |
| 134 | [Martin C. Jischke Hall of Biomedical Engineering](modular/buildings/massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a.blend) | Rossen | Remaining |
| 135 | [France A. Córdova Recreational Sports Center](modular/buildings/massing_france_a_c_rdova_recreational_sports_center_ae69df0.blend) | Tobin | **[10.0/10 (r03)](audit/massing_france_a_c_rdova_recreational_sports_center_ae69df0/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/massing_france_a_c_rdova_recreational_sports_center_ae69df0/) |
| 136 | [Henni's Hair Shop](modular/buildings/massing_henni_s_hair_shop_57f732b.blend) | Rossen | Remaining |
| 137 | [Maclure Cooperative](modular/buildings/maclure_cooperative.blend) | Tobin | **[10.0/10 (r03)](audit/maclure_cooperative/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/maclure_cooperative/) |
| 138 | [Ray W. Herrick Laboratories](modular/buildings/ray_w_herrick_laboratories.blend) | Rossen | Remaining |
| 139 | [Stewart Cooperative House](modular/buildings/massing_house_1089875810_8c9b95d.blend) | Tobin | **[10.0/10 (r02)](audit/massing_house_1089875810_8c9b95d/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_house_1089875810_8c9b95d/) |
| 140 | [Ross Ade](modular/buildings/ross_ade.blend) | Rossen | Remaining |
| 141 | [Jimmy John's](modular/buildings/massing_jimmy_john_s_12edba1.blend) | Tobin | **[10.0/10 (r01)](audit/massing_jimmy_john_s_12edba1/second_pass/review_r01/result.json)** · [Gallery](finished_buildings/massing_jimmy_john_s_12edba1/) |
| 142 | [Veterinary Pathology Building](modular/buildings/massing_veterinary_pathology_building_48b5a5b.blend) | Rossen | Remaining |
| 143 | [Creighton Hall of Animal Sciences](modular/buildings/massing_creighton_hall_of_animal_sciences_crtn_a88d450.blend) | Tobin | **[10.0/10 (r02)](audit/massing_creighton_hall_of_animal_sciences_crtn_a88d450/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_creighton_hall_of_animal_sciences_crtn_a88d450/) |
| 144 | [Wood Street Parking Garage](modular/buildings/massing_wood_street_garage_pgw_2fa056e.blend) | Rossen | Remaining |
| 145 | [Campus Edge](modular/buildings/massing_campus_edge_343e3d8.blend) | Tobin | **[10.0/10 (r03)](audit/massing_campus_edge_343e3d8/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/massing_campus_edge_343e3d8/) |
| 146 | [Herrick Laboratories (HERL)](modular/buildings/massing_herrick_laboratories_2138103.blend) | Rossen | Remaining |
| 147 | [Harrison Street Parking Garage](modular/buildings/massing_harrison_street_parking_garage_823c7d2.blend) | Tobin | **[10.0/10 (r02)](audit/massing_harrison_street_parking_garage_823c7d2/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_harrison_street_parking_garage_823c7d2/) |
| 148 | [National Soil Erosion Laboratory](modular/buildings/national_soil_erosion_laboratory.blend) | Rossen | Remaining |
| 149 | [Owen Hall](modular/buildings/owen_hall.blend) | Tobin | **[10.0/10 (r03)](audit/owen_hall/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/owen_hall/) |
| 150 | [Chauncey Cooperative](modular/buildings/massing_chauncey_cooperative_fid805.blend) | Rossen | Remaining |
| 151 | [Slayter Center for Performing Arts](modular/buildings/massing_slayter_center_for_performing_arts_f45259b.blend) | Tobin | **[10.0/10 (r03)](audit/massing_slayter_center_for_performing_arts_f45259b/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/massing_slayter_center_for_performing_arts_f45259b/) |
| 152 | [Hanley Hall](modular/buildings/massing_hanley_hall_c8a4551.blend) | Rossen | Remaining |
| 153 | [Hockmeyer Hall of Structural Biology (HOCK)](modular/buildings/massing_hockmeyer_hall_of_structural_biology_hock_4d524ab.blend) | Tobin | **[10.0/10 (r02)](audit/massing_hockmeyer_hall_of_structural_biology_hock_4d524ab/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_hockmeyer_hall_of_structural_biology_hock_4d524ab/) |
| 154 | [Drew and Brittany Brees Student Athletic Academic Center](modular/buildings/brees_student_athletic_academic_center.blend) | Rossen | Remaining |
| 155 | [Veterinary Animal Isolation Building 2 (VA2)](modular/buildings/massing_veterinary_animal_isolation_building_2_ebb4142.blend) | Tobin | [9.05/10 ext · 6.75/10 int (r01)](audit/massing_veterinary_animal_isolation_building_2_ebb4142/second_pass/review_r01/result.json) |
| 156 | [Mann Hall](modular/buildings/massing_mann_hall_2b4ebda.blend) | Rossen | Remaining |
| 157 | [Burton D. Morgan Center for Entrepreneurship](modular/buildings/burton_morgan_center.blend) | Tobin | In progress |
| 158 | [Unitarian Universalist Church of Tippecanoe County](modular/buildings/massing_unitarian_universalist_church_of_tippecanoe_county_2a6793d.blend) | Tobin Mac | **[10.0/10 (r03)](audit/massing_unitarian_universalist_church_of_tippecanoe_county_2a6793d/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/massing_unitarian_universalist_church_of_tippecanoe_county_2a6793d/) |
| 159 | [Purdue Police Department (TERY)](modular/buildings/massing_purdue_police_department_19f467e.blend) | Tobin | In progress |
| 160 | [Morgan J. Burke Boilermaker Aquatic Center](modular/buildings/morgan_j_burke_boilermaker_aquatic_center.blend) | Tobin Mac | **[10.0/10 (r02)](audit/morgan_j_burke_boilermaker_aquatic_center/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/morgan_j_burke_boilermaker_aquatic_center/) |
| 161 | [Animal Holding Facility](modular/buildings/massing_animal_holding_facility_4733f46.blend) | Tobin | Remaining |
| 162 | [Smalley Center](modular/buildings/massing_smalley_center_1902608.blend) | Tobin Mac | **[10.0/10 (r03)](audit/massing_smalley_center_1902608/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/massing_smalley_center_1902608/) |
| 163 | [First Street Towers, East (FSTE)](modular/buildings/massing_first_street_towers_east_fste_c9b22d3.blend) | Tobin | Remaining |
| 164 | [Virginia C. Meredith Residence Hall](modular/buildings/massing_meredith_hall_4bb4188.blend) | Tobin Mac | **[10.0/10 (r02)](audit/massing_meredith_hall_4bb4188/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_meredith_hall_4bb4188/) |
| 165 | [Earhart Hall](modular/buildings/massing_earhart_hall_0f14209.blend) | Tobin | Remaining |
| 166 | [Birck Nanotechnology Center](modular/buildings/birck_nanotechnology_center.blend) | Tobin Mac | **[10.0/10 (r03)](audit/birck_nanotechnology_center/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/birck_nanotechnology_center/) |
| 167 | [Turf Recreation Exercise Center (TREC)](modular/buildings/massing_turf_recreation_exercise_center_9622f45.blend) | Tobin | Remaining |
| 168 | [Animal Disease Diagnostic Laboratory](modular/buildings/animal_disease_diagnostic_laboratory.blend) | Tobin Mac | **[10.0/10 (r02)](audit/animal_disease_diagnostic_laboratory/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/animal_disease_diagnostic_laboratory/) |
| 169 | [Shreve Hall](modular/buildings/massing_shreve_hall_06d270a.blend) | Tobin | Remaining |
| 170 | [Veterinary Medicine Isolation Facility](modular/buildings/massing_veterinary_medicine_isolation_facility_66d1305.blend) | Tobin Mac | **[10.0/10 (r03)](audit/massing_veterinary_medicine_isolation_facility_66d1305/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/massing_veterinary_medicine_isolation_facility_66d1305/) |
| 171 | [Gemini Cooperative](modular/buildings/massing_gemini_cooperative_fid825.blend) | Tobin | Remaining |
| 172 | [Bindley Bioscience Center](modular/buildings/bindley_bioscience_center.blend) | Tobin Mac | **[10.0/10 (r02)](audit/bindley_bioscience_center/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/bindley_bioscience_center/) |
| 173 | [Purdue Fire Department](modular/buildings/massing_purdue_fire_department_520430b.blend) | Tobin | Remaining |
| 174 | [First Street Towers, Central (FSTC)](modular/buildings/massing_first_street_towers_central_fstc_929924d.blend) | Tobin Mac | **[10.0/10 (r02)](audit/massing_first_street_towers_central_fstc_929924d/second_pass/review_r02/result.json)** · [Gallery](finished_buildings/massing_first_street_towers_central_fstc_929924d/) |
| 175 | [David and Bonnie Brunner Farm Animal Hospital](modular/buildings/david_and_bonnie_brunner_farm_animal_hospital.blend) | Tobin | Remaining |
| 176 | [Sigma Chi](modular/buildings/massing_sigma_chi_fid828.blend) | Tobin Mac | **[10.0/10 (r03)](audit/massing_sigma_chi_fid828/second_pass/review_r03/result.json)** · [Gallery](finished_buildings/massing_sigma_chi_fid828/) |
| 177 | [Marwood Cooperative](modular/buildings/massing_marwood_cooperative_fid827.blend) | Tobin | Remaining |
| 178 | [Beta Theta Pi](modular/buildings/massing_beta_theta_pi_fid826.blend) | Tobin Mac | Remaining |
| 179 | [Purdue Football Performance Complex (Kozuch Football Performance Center)](modular/buildings/massing_purdue_football_performance_complex_f106c29.blend) | Tobin | Remaining |
| 180 | Flex Lab — **asset unavailable** (`modular/buildings/flex_lab.blend`) | Rossen | Remaining |
| 181 | [Bob & Trudy Hull “All-American” Marching Band Complex](modular/buildings/massing_hull_all_american_marching_band_complex_665bcb7.blend) | Tobin | Remaining |
| 182 | [Phi Kappa Sigma](modular/buildings/massing_phi_kappa_sigma_fid829.blend) | Tobin Mac | [10.0/10 ext · 9.4/10 int (r02)](audit/massing_phi_kappa_sigma_fid829/second_pass/review_r02/result.json) |
| 183 | [West Lafayette Junior-Senior High School](modular/buildings/massing_west_lafayette_junior_senior_high_school_fa45bd1.blend) | Tobin | Remaining |
| 184 | [Utility Plant Office Facility](modular/buildings/massing_utility_plant_office_facility_e219ef5.blend) | Tobin Mac | [7.2/10 ext · 6.6/10 int (r01)](audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r01/result.json) |
| 185 | [Hillenbrand Hall](modular/buildings/massing_hillenbrand_hall_a71e418.blend) | Tobin | Remaining |
| 186 | [Sigma Alpha Epsilon](modular/buildings/massing_sigma_alpha_epsilon_fid849.blend) | Tobin Mac | Remaining |
| 187 | [Kappa Delta Rho](modular/buildings/massing_house_1089876362_14ecd2c.blend) | Tobin | Remaining |
| 188 | [First Street Towers, West (FSTW)](modular/buildings/massing_first_street_towers_west_fstw_b6c3bbe.blend) | Tobin Mac | Remaining |
| 189 | [Purdue Village Administration Building](modular/buildings/massing_purdue_village_administration_building_3faae6c.blend) | Tobin | Remaining |
| 190 | [Mccutcheon Hall](modular/buildings/mccutcheon_hall.blend) | Tobin Mac | Remaining |
| 191 | [South Hall](modular/buildings/south_hall.blend) | Tobin | Remaining |
| 192 | [SAMARA (John and Catherine Christian House)](modular/buildings/massing_samara_f6b8e61.blend) | Tobin Mac | Remaining |
| 193 | [Benjamin Harrison Hall](modular/buildings/benjamin_harrison_hall.blend) | Tobin | Remaining |
| 194 | [Delta Delta Delta](modular/buildings/massing_house_301841333_affe21e.blend) | Tobin Mac | Remaining |
| 195 | [Delta Zeta](modular/buildings/massing_house_301841601_7ae6159.blend) | Tobin | Remaining |
| 196 | [Faith West Community Center](modular/buildings/massing_faith_west_community_center_84aa829.blend) | Tobin Mac | Remaining |
| 197 | [Niswonger Aviation Tech](modular/buildings/niswonger_aviation_tech.blend) | Tobin | Remaining |
| 198 | [Redeemer Lutheran Church](modular/buildings/massing_redeemer_lutheran_church_2e5ce2f.blend) | Tobin Mac | Remaining |
| 199 | [Sigma Nu](modular/buildings/massing_house_301841330_f58ae87.blend) | Tobin | Remaining |
| 200 | [Alpha Phi](modular/buildings/massing_house_301841331_735e92f.blend) | Tobin Mac | Remaining |
| 201 | [3rd and West](modular/buildings/massing_3rd_and_west_ffa3d05.blend) | Tobin | Remaining |
| 202 | [Alpha Chi Omega](modular/buildings/alpha_chi_omega_fid765.blend) | Tobin Mac | Remaining |
| 203 | [Alpha Gamma Delta](modular/buildings/massing_house_301841608_d56a4c4.blend) | Tobin | Remaining |
| 204 | [Chi Psi](modular/buildings/chi_psi.blend) | Tobin Mac | Remaining |
| 205 | [Crosswalk Commons](modular/buildings/massing_crosswalk_commons_7c01ecd.blend) | Tobin | Remaining |
| 206 | [Fairway Cooperative](modular/buildings/massing_fairway_cooperative_2101b77.blend) | Tobin Mac | Remaining |
| 207 | [Northwest Chiller Plant](modular/buildings/northwest_chiller_plant.blend) | Tobin | Remaining |
| 208 | [Convergence Center for Innovation and Collaboration](modular/buildings/convergence_center.blend) | Tobin Mac | Remaining |
| 209 | [Alpha Sigma Phi](modular/buildings/massing_house_301841603_654031c.blend) | Tobin | Remaining |
| 210 | Alpha Epsilon Pi — **asset unavailable** (`modular/buildings/alpha_epsilon_pi.blend`) | Rossen | Remaining |
| 211 | [Circle Pines](modular/buildings/massing_house_301841609_c6c9ac4.blend) | Tobin | Remaining |
| 212 | [Gamma Phi Beta](modular/buildings/gamma_phi_beta.blend) | Tobin Mac | Remaining |
| 213 | [Phi Kappa Tau](modular/buildings/massing_phi_kappa_tau_139b9d7.blend) | Tobin | Remaining |
| 214 | [Alpha Omicron Pi](modular/buildings/massing_house_970455277_a3fb72a.blend) | Tobin Mac | Remaining |
| 215 | [Delta Upsilon](modular/buildings/massing_house_301841256_1cc7641.blend) | Tobin | Remaining |
| 216 | [Evans Scholars House](modular/buildings/massing_house_301841610_b6ad6ed.blend) | Tobin Mac | Remaining |
| 217 | [Pete Dye Clubhouse](modular/buildings/massing_the_pete_dye_clubhouse_a3a9641.blend) | Tobin | Remaining |
| 218 | [Phi Kappa Psi / Indiana Delta](modular/buildings/phi_kappa_psi_fid856.blend) | Tobin Mac | Remaining |
| 219 | [Purdue Center for Regional Development (Schowe House)](modular/buildings/massing_purdue_center_for_regional_development_scho_a2375c9.blend) | Tobin | Remaining |
| 220 | [Theta Chi](modular/buildings/massing_house_301841328_39f169f.blend) | Tobin Mac | Remaining |
| 221 | [Zeta Beta Tau](modular/buildings/massing_house_301841332_9b3bd1f.blend) | Tobin | Remaining |
| 222 | [Purdue University Daniel Turf Center](modular/buildings/massing_purdue_university_daniel_turf_center_e69b7da.blend) | Tobin Mac | Remaining |
| 223 | [Joyful Journeys](modular/buildings/massing_joyful_journeys_abaf5c3.blend) | Tobin | Remaining |
| 224 | [Zundo Family Dentistry](modular/buildings/zundo_family_dentistry.blend) | Tobin Mac | Remaining |
| 225 | [Riverside Covenant Church](modular/buildings/massing_riverside_covenannt_church_3a60684.blend) | Tobin | Remaining |
| 226 | [The Caretaker’s Cottage](modular/buildings/massing_the_caretaker_s_cottage_6b24af9.blend) | Tobin Mac | Remaining |
| 227 | [Provenance Apartments 005](modular/buildings/massing_provenance_apartments_005_960f6b0.blend) | Tobin | Remaining |
| 228 | [Family Express](modular/buildings/massing_family_express_a07e1fb.blend) | Tobin Mac | Remaining |
| 229 | [West Lafayette Intermediate School](modular/buildings/massing_west_lafayette_intermediate_school_d72f0fa.blend) | Tobin | Remaining |
| 230 | [Village Bottle Shoppe](modular/buildings/massing_village_bottle_shoppe_6a17e23.blend) | Tobin Mac | Remaining |
| 231 | [Horizon Bank](modular/buildings/massing_horizon_bank_debc8f2.blend) | Tobin | Remaining |
| 232 | [Felix Haas Hall](modular/buildings/felix_haas_hall.blend) | Rossen | [8.35/10 ext (front_r05)](audit/felix_haas_hall/second_pass/review_r05/result.json) |
<!-- building-upgrades-table:end -->

---

## 2. Master Blend Position & Alignment Verification (Tobin Only)

> [!CAUTION]
> **Tobin Only:** If you are **not `Tobin`** (including **`Rossen`** and **`Tobin Mac`**), **do not edit `purdue_campus_master.blend` and do not perform any building position/alignment verification.**

Every building linked in [`purdue_campus_master.blend`](purdue_campus_master.blend) is assigned solely to **Tobin** (232 / 232) to verify exact XY placement, heading/rotation, ground elevation (`Z = 0`), and clean clearance from adjacent roads and buildings. Placement metadata is sourced from [`modular/manifest.json`](modular/manifest.json). Mark each row `Verified` (with brief notes) once checked in `purdue_campus_master.blend`, then run `python3 scripts/update_readme_10_of_10.py`.

<!-- alignment-progress:start -->
**Last updated:** 2026-12-08 — **77 / 232 building positions verified in `purdue_campus_master.blend` (155 remaining; Tobin-only).**

| Scope | Total buildings | Position verified | Remaining to verify | Complete |
| --- | ---: | ---: | ---: | ---: |
| **Tobin only** (all campus buildings — no other user may edit master or alignment) | **232** | **77** | **155** | **33.2%** |
<!-- alignment-progress:end -->

<!-- alignment-table:start -->
| Rank | Building / asset | Owner | Master placement | Position status | Notes |
| ---: | --- | --- | --- | --- | --- |
| 1 | [Walc](modular/buildings/walc.blend) | Tobin | local (`28.9, -1.2`) | Pending | — |
| 2 | [Mechanical Engineering](modular/buildings/mechanical_engineering.blend) | Tobin | local (`66.3, 86.5`) | Pending | — |
| 3 | [Bell Tower](modular/buildings/bell_tower.blend) | Tobin | local (`-31.1, -13.0`) | Verified | Aligned to Purdue GIS FID 290 (BELL, 325 Centennial Mall Dr) & Esri aerial; wall center err 0.004m (100% slice <=0.30m), rot +0.05 deg (39.36 deg CCW diamond), flush Z=0.000m, roads 28.8m & neighbors >36m clear. Placement_bell_tower (-31.122, -12.984) verified in master; no fix needed (note stale manifest local_bounds_m). |
| 4 | [R. B. Wetherill Laboratory of Chemistry](modular/buildings/wetherill_laboratory_of_chemistry.blend) | Tobin | local (`51.0, -103.1`) | Pending | — |
| 5 | [University Hall](modular/buildings/university_hall.blend) | Tobin | local (`-119.1, -236.5`) | Verified | Aligned to Purdue GIS FID 213 (UNIV, 672 Oval Dr) & Esri aerial; wall/plinth center err <=0.04m (Z=5m slice 0.13m, 99.7% <=0.30m), rot +0.09 deg (+1.12 deg CCW), exterior plinth/stairs flush Z=0.000m (Int_Ironwork -3.9mm internal), Oval Dr clear 4.68m from east stairs / 10.61m from walls, neighbors >10.6m. Placement_university_hall (-119.095, -236.530) verified; no fix needed. |
| 6 | [Hovde Hall](modular/buildings/hovde_hall.blend) | Tobin | local (`-49.8, 78.2`) | Pending | — |
| 7 | [Electrical Engineering](modular/buildings/electrical_engineering.blend) | Tobin | local (`143.8, 135.0`) | Verified | Aligned to Purdue GIS FID 292/661 & 109/302 (BHEE, 465 Northwestern Ave) & Esri aerial; wall center err 0.026m (99.7% <=0.30m), rot +0.05 deg (+39.2 deg CCW), exterior walls flush Z=0.00m (intentional -0.18m entry pavers/walkways, -0.14m interior slabs), roads clear (3.65m ground / 0.57m SW canopy), neighbors clear (ME 12.2m, MSEE 16.8m, KNOY 25.8m). Placement_electrical_engineering (143.850, 135.000) verified; no fix needed. |
| 8 | [Potter Engineering](modular/buildings/potter_engineering.blend) | Tobin | local (`77.4, -10.0`) | Pending | — |
| 9 | [Stanley Coulter Hall](modular/buildings/stanley_coulter_hall.blend) | Tobin | local (`-57.6, -99.1`) | Verified | Aligned to Purdue GIS FID 56 (SC, 640 Oval Dr) & Esri aerial; wall center err 0.015m (foundation ring 0.00m, 99.7% <=0.30m), rot 0.00 deg (+0.89 deg CCW), intentional -0.20m foundation plinth skirt / -0.15m basement (exterior grade/doors flush Z=0.00m), roads clear 5.94m from N service enclosure / 8.76m from walls, neighbors >=9.0m. Placement_stanley_coulter_hall (-57.557, -99.148) verified; no fix needed. |
| 10 | [Lambertus Hall](modular/buildings/lambertus_hall.blend) | Tobin | local (`164.5, 23.3`) | Pending | — |
| 11 | [Beering Hall](modular/buildings/beering_hall.blend) | Tobin | local (`-201.3, -206.1`) | Verified | Aligned to Purdue GIS FID 251 (BRNG, 100 N University St) & Esri aerial; wall center err 0.012m (99.8% <=0.30m), rot <=0.14 deg on 75m west wall, exterior walls/doors flush Z=0.00m (intentional -0.25m interior Floor 1 slab/stairwell footings), N service drive 1.40m clear (matches GIS), neighbors >=15.4m, superseded massing hidden in master. Placement_beering_hall (-201.350, -206.150) verified; no fix needed. |
| 12 | [Materials Science and Electrical Engineering](modular/buildings/materials_science_and_electrical_engineering_msee.blend) | Tobin | local (`87.4, 216.0`) | Pending | — |
| 13 | [Purdue Memorial Union](modular/buildings/purdue_memorial_union.blend) | Tobin | local (`205.8, -271.7`) | Verified | Aligned to Purdue GIS FID 644/403 (PMU, 101 N Grant St) & Esri aerial; wall center err 0.202m (N/E/W <=0.06m, S tower buttress -0.47m; 97.4% <=0.30m), rot +0.12 deg, exterior walls flush Z=0.00m (intentional -0.20m interior terrazzo slab & sunken terrace aprons), roads clear (0.61m NE service drive), joins PMUC cleanly at SE wing. Placement_purdue_memorial_union (205.750, -271.650) verified; no fix needed. |
| 14 | [Forney Hall of Chemical Engineering](modular/buildings/massing_forney_hall_of_chemical_engineering_frny_d94ba3a.blend) | Tobin | world | Pending | — |
| 15 | [Dudley Hall](modular/buildings/dudley_hall.blend) | Tobin | world | Verified | Aligned to Purdue GIS FID 432/35 (DUDL, 363 N Grant St) & Esri aerial; wall center err 0.053m (97.9% <=0.30m), straight-wall rot ~0.25 deg, clean Z_min=0.000m flush, Grant St 21.66m clear, north wall cleanly meets connected Gateway partner LMBS at shared GIS seam. World-space library linked in master; no fix needed. |
| 16 | [Stewart Center](modular/buildings/stewart_center.blend) | Tobin | local (`91.0, -253.4`) | Pending | — |
| 17 | [Armory](modular/buildings/armory.blend) | Tobin | local (`-208.8, 68.3`) | Verified | Aligned to live Purdue GIS FID 587 (AR, 812 3rd St) & aerial; wall center err 0.03m, rot -0.31 deg, flush Z=0.00m, roads >=1.63m curb / 8.25m asphalt, neighbors >=10.4m clear. Placement_armory (-208.775, 68.350) verified in master; no fix needed. |
| 18 | [Neil Armstrong Hall](modular/buildings/neil_armstrong_hall.blend) | Tobin | local (`-109.0, 400.2`) | Pending | — |
| 19 | [Stone Hall (STON)](modular/buildings/massing_stone_hall_ston_d3f479a.blend) | Tobin | world | Verified | Aligned to live Purdue GIS FID 553 (STON, 700 Mitch Daniels Blvd) & aerial; masonry center err 0.014m (95% walls <=0.015m), rot +0.01 deg, flush Z=0.00m, roads >=10.17m asphalt, neighbors clear. Linked in master; no fix needed. |
| 20 | [Knoy Hall](modular/buildings/knoy_hall.blend) | Tobin | local (`218.4, 44.1`) | Pending | — |
| 21 | [Hall of Data Science and AI](modular/buildings/massing_hall_of_data_science_and_ai_dsai_c8a41cc.blend) | Tobin | world | Verified | Aligned to live Purdue GIS FID 467 (DSAI, 475 Stadium Mall Dr) & aerial; wall center err 0.088m (p90 0.075m), rot -0.02 deg, flush Z=0.00m, roads >=0.57m curb / 2.34m asphalt, neighbors >21m clear. Linked in master; no geometry fix needed (manifest cached bounds_world_m stale). |
| 22 | [American Railway Building](modular/buildings/american_railway_building.blend) | Tobin | local (`83.0, 60.0`) | Pending | — |
| 23 | [Brown Laboratory of Chemistry](modular/buildings/brown_laboratory_of_chemistry.blend) | Tobin | local (`145.6, -90.7`) | Verified | Aligned to Purdue GIS FID 247/568 (BRWN, 425 Central Dr) & Esri aerial; wall center err 0.023m (99.6% <=0.30m), rot +0.14 deg, clean Z_min=0.000m flush, pedestrian core (>44m to roads), ground level 3.0m clear of WTHR while elevated skybridge joins WTHR cleanly at Z=3.8..18.5m. Placement_brown_laboratory_of_chemistry (145.599, -90.651) verified; no fix needed. |
| 24 | [Psychological Sciences Building](modular/buildings/psychological_sciences.blend) | Tobin | local (`-106.7, -48.3`) | Pending | — |
| 25 | [Class Of 1950](modular/buildings/class_of_1950.blend) | Tobin | local (`-107.7, -117.0`) | Verified | Aligned to Purdue GIS FID 230 (CL50, 648 Oval Dr) & Esri aerial; wall center err 0.07m (100% slice <=0.30m, max 0.19m), rot +0.12 deg, flush Z=0.000m, Oval Dr 34.8m clear, SC 9.0m clear, north wall cleanly meets connected Peirce Hall at real-world GIS/aerial interface. Placement_class_of_1950 (-107.690, -116.995) verified; no fix needed. |
| 26 | [Lawson Hall](modular/buildings/lawson_hall.blend) | Tobin | local (`-282.5, 44.0`) | Pending | — |
| 27 | [Grissom Hall](modular/buildings/massing_grissom_hall_01fd0e0.blend) | Tobin | world | Verified | Aligned to Purdue GIS FID 236/545 (GRIS, 315 N Grant St) & Esri aerial; brick shell center err 0.053m (Z=5m slice 0.85m solely from decorative south entry portico), rot 0.00 deg (+0.61 deg CCW), exterior brick walls flush Z=0.00m (intentional -0.04m plinth skirt/slab, -0.07m interior stair), Oval Dr 11.81m clear, neighbors >12m. World-space library linked in master; no fix needed (note stale manifest bounds included AssetRoot empty at origin). |
| 28 | [Hicks Library](modular/buildings/hicks_library.blend) | Tobin | local (`88.2, -317.2`) | Pending | — |
| 29 | [Helen B. Schleman Hall](modular/buildings/massing_schleman_hall_schm_ad4b05b.blend) | Tobin | world | Verified | Aligned to live Purdue GIS FID 522 (SCHM, 656 Oval Dr / former Recitation) & aerial; wall center err 0.016m (all 16 GIS verts <=0.085m), rot 0.00 deg, intentional -0.15m plinth foundation skirt (thresholds flush Z=0.00m), Oval Dr >=10.20m clear, neighbors >=9.2m. No fix needed. |
| 30 | [Math Sciences](modular/buildings/math_sciences.blend) | Tobin | local (`-181.1, -126.9`) | Pending | — |
| 31 | [Physics Building](modular/buildings/physics_building_phys_3bf42f3.blend) | Tobin | local (`20.7, 300.3`) | Verified | Aligned to live Purdue GIS FID 621 (PHYS, 525 Northwestern Ave) & aerial; wall center err 0.04m (p90 0.083m), rot -0.02 deg, walls flush Z=0.00m (intentional -0.18m entry/courtyard aprons, -0.14m slab underside), public streets >=2.86m clear (SW site service spur crosses GIS poly), neighbors >=15.8m (skybridge meets MSEE cleanly). Placement_physics_building (20.732, 300.324) verified; no fix needed. |
| 32 | [Union Club Hotel](modular/buildings/massing_union_club_hotel_0d22460.blend) | Tobin | world | Pending | location proxy |
| 33 | [Hampton Hall of Civil Engineering (HAMP)](modular/buildings/massing_hampton_hall_of_civil_engineering_hamp_9715f0e.blend) | Tobin | world | Verified | Aligned to live Purdue GIS (HAMP, 550 Stadium Mall Dr) & aerial; brick wall center err 0.017m (p90 0.015m), rot 0.00 deg, flush Z=0.00m, roads >=3.27m curb / 5.04m asphalt, neighbors >=16.2m clear. Linked in master; no fix needed. |
| 34 | [Peirce Hall](modular/buildings/peirce_hall.blend) | Tobin | local (`-115.2, -85.3`) | Pending | — |
| 35 | [Wang Hall](modular/buildings/massing_wang_hall_wang_0dac5ab.blend) | Tobin | local (`98.3, 339.9`) | Verified | Location proxy resolved (516 Northwestern Ave): Esri aerial confirms OSM way 301932787 matches true walls (Purdue GIS WANG is ~4.1m SE-shifted into alley). Wall center err 0.035m (p90 0.00m), rot +0.17 deg, flush Z=0.00m, roads >=3.83m curb / 6.01m asphalt, neighbors >=16.3m clear. Placement_massing_wang_hall_wang_0dac5ab (98.295, 339.910) visible & exact in master; no geometry fix needed (stale manifest metadata flagged). |
| 36 | [Matthews Hall (MTHW)](modular/buildings/massing_matthews_hall_mthw_9326885.blend) | Tobin | world | Pending | — |
| 37 | [Heine Pharmacy](modular/buildings/heine_pharmacy.blend) | Tobin | local (`-193.8, 259.6`) | Verified | Aligned to Purdue GIS FID 606 (RHPH, 575 Stadium Mall Dr) & Esri aerial; Z=2m wall center err 0.12m (97.8% <=0.30m), rot 0.00 deg, exterior brick/colonnade flush Z=0.00m (intentional -0.25m foundation skirt), W service apron 0.94m clear (matches GIS), neighbors clear (PUSH 11.3m, JNSN 14.0m). Placement_heine_pharmacy (-193.842, 259.605) verified; no fix needed. |
| 38 | [Agricultural Administration Building](modular/buildings/agricultural_administration_building.blend) | Tobin | local (`-57.7, -443.7`) | Pending | — |
| 39 | [University Lutheran Church](modular/buildings/massing_university_lutheran_church_20903f1.blend) | Tobin | local (`223.4, 170.3`) | Verified | Location proxy resolved (ULu, 460 Northwestern Ave — private church absent from Purdue GIS): live OSM Way 301932784 & Esri aerial confirm exact footprint (Z=5m wall center err 0.034m, 97.4% <=0.30m, rot +0.05 deg at +19.40 deg). 1F Fuel Coffee & entries flush Z=0.00m (intentional walkable Basement Fellowship Hall Z=-2.60..0.00m, slab -2.84m); roads >=2.57m & neighbors clear. Placement verified; no fix needed. |
| 40 | [Yue-Kong Pao Hall](modular/buildings/massing_yue_kong_pao_hall_a3cb766.blend) | Tobin | world | Pending | location proxy |
| 41 | [Marriott Hall](modular/buildings/massing_marriot_hall_7cd3eb5.blend) | Tobin | world | Verified | Aligned to Purdue GIS FID 862 (MRRT, 900 Mitch Daniels Blvd) & Esri aerial; wall center err 0.034m (south covered veranda piers match aerial roof), rot 0.00 deg (+0.23 deg CCW), base flush Z=0.00m (skirt -0.02m), Mitch Daniels Blvd >15m & S University St >6m clear (campus_site W service-alley mesh clips official GIS FID 862 by 0.4m; real alley curb ~1.5m W), neighbors >5.1m. Linked in master; no fix needed. |
| 42 | [Purdue Graduate Student Center](modular/buildings/massing_purdue_graduate_student_center_af9c5c7.blend) | Tobin | local (`153.0, 261.4`) | Pending | — |
| 43 | [Student Health Center (PUSH)](modular/buildings/massing_student_health_center_push_1200c3b.blend) | Tobin | world | Verified | Aligned to Purdue GIS FID 274 (PUSH, 601 Stadium Mall Dr) & Esri aerial; wall center err 0.029m (98.0% <=0.30m), rot +0.06 deg (39.34 deg rotated L), clean Z_min=0.000m flush, structural walls 2.14m clear of SW patient drop-off loop (porte-cochere spans drop-off edge per aerial), neighbors clear (RHPH 11.3m, ARMS 14.5m). Linked in master; no fix needed. |
| 44 | [Ralph & Bettye Bailey Hall (BALY)](modular/buildings/massing_ralph_bettye_bailey_hall_406c4db.blend) | Tobin | local (`308.0, -22.7`) | Pending | — |
| 45 | [Krannert Building](modular/buildings/krannert_building.blend) | Tobin | local (`234.5, -412.7`) | Verified | Aligned to Purdue GIS FID 54 (KRAN, 403 Mitch Daniels Blvd) & Esri aerial; 99.9% of Z=2m wall slice <=0.30m of GIS (X span match 0.025m), rot -0.49 deg, ground brick/doors flush Z=0.00m (intentional -0.20m concrete footings), roads >=3.32m clear, elevated 2F E skybridge joins Rawls Hall over Grant St cleanly. Placement_krannert_building (234.535, -412.719) verified; no fix needed. |
| 46 | [Triangle](modular/buildings/massing_triangle_fraternity_8477ad9.blend) | Tobin | world | Pending | — |
| 47 | [St. Thomas Aquinas Center](modular/buildings/massing_st_thomas_aquinas_5535390.blend) | Tobin | local (`21.3, -412.2`) | Verified | Aligned to Purdue GIS FID 852/826 (SOTAC, 535 Mitch Daniels Blvd) & Esri aerial; Z=2m wall center err 0.080m (95.2% <=0.30m, p95 0.29m), rot +0.39 deg, clean Z_min=0.000m flush, roads clear (0.92m Waldron St), neighbors >23m. Placement_massing_st_thomas_aquinas_5535390 (21.328, -412.214) verified; no fix needed. |
| 48 | Native American Educational and Cultural Center — **asset unavailable** (`modular/buildings/native_american_educational_and_cultural_center_nacc.blend`) | Tobin | unavailable | Pending | asset unavailable in Git |
| 49 | [Pi Kappa Phi (Omega)](modular/buildings/massing_pi_kappa_phi_50e4645.blend) | Tobin | world | Verified | Aligned to Purdue GIS FID 799/721 (SOPKF, 330 N Grant St) & Esri aerial; wall center err 0.219m (E/N/S <=0.002m, W bay porch -0.44m; 95.7% <=0.30m, p95 0.12m), rot 0.00 deg (+0.55 deg CCW), clean Z_min=0.000m flush, roads >=11.0m & neighbors >19m clear. Linked in master; no fix needed. |
| 50 | [Johnson Hall of Nursing (JNSN)](modular/buildings/massing_johnson_hall_of_nursing_jnsn_823fca7.blend) | Tobin | world | Pending | — |
| 51 | [Delta Tau Delta](modular/buildings/massing_delta_tau_delta_e06b0b5.blend) | Tobin | world | Verified | Location proxy resolved (DTD, 400 Northwestern Ave — private fraternity absent from Purdue GIS): Esri Wayback 2025-03 z=20 leaf-off ortho confirms exact wall/roof registration (<0.10m, cardinal heading <0.7 deg; OSM Way 860901808 volunteer trace is shifted ~1.5m W/1.4m S into lawn). Clean Z_min=0.000m flush; walls 0.15m clear of campus_site E alley (real alley curb ~1.0m E; two ground stoops touch over-wide site alley edge); neighbors >=8.7m clear. Linked in master; no fix needed. |
| 52 | [University Church](modular/buildings/massing_university_church_84b2a1b.blend) | Tobin | local (`323.9, -140.8`) | Pending | — |
| 53 | [Shoemaker Cooperative](modular/buildings/massing_shoemaker_cooperative_2159ea4.blend) | Tobin | world | Verified | Location proxy resolved (SOSH, 351 Northwestern Ave): verified against Purdue GIS FID 800/723 & Esri z=19 aerial (Z=2m wall err 0.006m, Z=5m err 0.054m, 100% <=0.30m, rot 0.00 deg at 38.56 deg). 1F porch/sign/foundation flush Z=0.00m (intentional walkable basement Z=-2.34..0.00m); Northwestern Ave >7m clear (campus_site over-wide W alley mesh clips official GIS NW tip by 0.72m; real alley ~1.5m W); neighbors clear (DSP 3.22m SE). Linked in master; no fix needed. |
| 54 | Zeta Tau Alpha — **asset unavailable** (`modular/buildings/zeta_tau_alpha.blend`) | Tobin | unavailable | Pending | asset unavailable in Git |
| 55 | [Phi Delta Theta](modular/buildings/massing_phi_delta_theta_258cddd.blend) | Tobin | world | Verified | Aligned to Purdue GIS FID 796/714 (SOFDH, 503 Mitch Daniels Blvd) & Esri aerial; Z=2m wall center err 0.033m (100% <=0.30m, p95 0.00m), rot -0.01 deg (+0.82 deg CCW), clean Z_min=0.000m flush, roads >=4.94m & neighbors >23m clear. Linked in master; no fix needed (note stale manifest.json z_min=-0.028 & origin empty in bounds). |
| 56 | [Purdue Lutheran Ministry](modular/buildings/massing_purdue_lutheran_ministry_5425b3c.blend) | Tobin | local (`345.8, 45.9`) | Pending | location proxy |
| 57 | [Delta Sigma Phi](modular/buildings/massing_house_860826641_2c90f97.blend) | Tobin | local (`357.7, -73.8`) | Verified | Aligned to live Purdue GIS FID 719 (Delta Sigma Phi / SODSF, 341 Northwestern Ave) & Esri z19 aerial; masonry center err 0.023m, rot 0.00 deg, flush Z=0.00m, roads >=2.57m curb / 2.75m asphalt, SOSH 3.22m clear. Placement_massing_house_860826641_2c90f97 (357.740, -73.830) verified in master; no fix needed. |
| 58 | [The Church of Jesus Christ of Latter-day Saints Institute of Religion](modular/buildings/massing_the_church_of_jesus_christ_of_latter_day_saints_6f2a451.blend) | Tobin | world | Pending | location proxy |
| 59 | [Lilly Hall of Life Sciences](modular/buildings/massing_lilly_hall_e7fc13e.blend) | Tobin | world | Verified | Aligned to live Purdue GIS FID 278 (LILY, 915 Mitch Daniels Blvd) & Esri z18 aerial; brick wall center err 0.096m (p90 0.079m), rot 0.00 deg, walls flush Z=0.00m (intentional -0.25m subgrade skirt on LILY_Ext_Stairs_Ramp_Mech), roads >=3.03m curb / 3.21m asphalt, LSPS connector & neighbors clear. Linked in master; no fix needed. |
| 60 | [Twin Pines Cooperative](modular/buildings/massing_twin_pines_cooperative_8f606f9.blend) | Tobin | world | Pending | location proxy |
| 61 | [Hillel](modular/buildings/massing_hillel_36d2ba1.blend) | Tobin | world | Verified | Location proxy resolved: confirmed true site 912 Mitch Daniels Blvd / 912 W State St (SOHIL, purduehillel.org + live Purdue GIS FID 729 + Esri z19 aerial). Limestone shell center err 0.024m (p90 0.069m), rot +0.04 deg, exterior shell/terrace flush Z=0.00m (intentional modeled lower-level basement to Z=-3.12m), public streets >15m & east alley walls 0.184m clear (only Z>=2.74m roof eave overhangs curb), neighbors >=5.1m. Linked in master; no geometry fix needed (stale manifest bounds_world_m noted). |
| 62 | [Kappa Delta](modular/buildings/kappa_delta.blend) | Tobin | local (`379.1, -12.4`) | Pending | location proxy |
| 63 | [Telecommunications Building (TEL)](modular/buildings/massing_telecommunications_building_tel_8dfaccf.blend) | Tobin | world | Verified | Aligned to live Purdue GIS FID 473 (TEL, 191 N University St) & Esri z19 aerial; exterior shell center err 0.006m (p90 0.001m), rot -0.04 deg, flush Z=0.00m, roads >=2.56m curb / 2.74m asphalt, neighbors >=9.2m clear. Linked in master; no fix needed. |
| 64 | [Glenwood Cooperative](modular/buildings/massing_house_301841249_f827941.blend) | Tobin | world | Pending | location proxy |
| 65 | [Hansen Life Sciences](modular/buildings/hansen_life_sciences.blend) | Tobin | local (`-288.0, -570.0`) | Verified | Aligned to live Purdue GIS FID 547 (HANS, 201 S University St) & Esri z19 aerial; masonry shell center err 0.007m (p90 0.029m), rot 0.00 deg, ground colonnade/towers/dock flush Z=0.00m (intentional modeled below-grade basement vivarium to Z=-4.262m), roads >=1.28m asphalt / 1.85m curb, neighbors >=6.13m clear. Placement_hansen_life_sciences (-288.0, -570.0) verified in master; no fix needed. |
| 66 | [The Moosehead Lounge](modular/buildings/massing_the_moosehead_lounge_f81529e.blend) | Tobin | world | Pending | location proxy |
| 67 | [Hawkins Hall](modular/buildings/massing_hawkins_hall_282335f.blend) | Tobin | world | Verified | Location proxy resolved: confirmed true site 430 W Wood St (HAWK, purdue.edu + live Purdue GIS + orthoimagery). Wall+canopy err 0.157m (p90 0.010m), rot 0.00 deg, flush Z=0.00m, brick tower clears drop-off loop (0.12m) while curved porte-cochere canopy intentionally spans drop-off loop per GIS/aerial (public streets >18m, neighbors >=36.7m). Linked in master; no geometry fix needed (refresh stale manifest bounds). |
| 68 | [University Book Store](modular/buildings/massing_university_book_store_717bf2c.blend) | Tobin | local (`306.4, -351.9`) | Pending | location proxy |
| 69 | [Alpha Xi Delta](modular/buildings/massing_house_301841248_fe939c7.blend) | Tobin | world | Verified | Aligned to live Purdue GIS (Alpha Xi Delta / SOAXD, 519 N University St) & Esri z20 aerial; Ext_Walls center err 0.0009m (p90 0.062m), rot 0.00 deg, flush Z=0.00m, roads >=4.44m curb / 4.62m asphalt, south neighbor 3.84m clear. Linked in master; no fix needed. |
| 70 | [Smith Hall](modular/buildings/massing_smith_hall_4c2018f.blend) | Tobin | world | Pending | — |
| 71 | [Asian American and Asian Resource and Cultural Center](modular/buildings/asian_american_resource_and_cultural_center.blend) | Tobin | local (`-335.3, 192.4`) | Verified | Aligned to live Purdue GIS (AACC, 915 5th St) & Esri z20 aerial; AAARCC_Exterior err 0.038m (p90 0.055m, all GIS verts <=0.111m), rot 0.00 deg, flush Z=0.00m, roads >=4.91m curb / 6.69m asphalt, south wall clears LCC by 2.76m (rear ramp 0.53m). Placement_asian_american_resource_and_cultural_center (-335.251, 192.380) verified; no fix needed. |
| 72 | [Kappa Sigma](modular/buildings/massing_kappa_sigma_c1b36ec.blend) | Tobin | world | Pending | — |
| 73 | [Cary Quadrangle East (CQE)](modular/buildings/massing_cary_quadrangle_east_cqe_230c813.blend) | Tobin | world | Verified | Aligned to live Purdue GIS (CQE, 1000-1016 W Stadium Ave) & orthophoto; CQE_Exterior_Masonry err 0.000m (all GIS verts <=0.25m), rot 0.00 deg, authentic 1928 English-basement grounding (entry steps/trim flush Z=0.00m, daylit basement windows above grade, modeled English basement to Z=-1.83m), roads >=6.28m curb / 6.46m asphalt, neighbors clear (CQNE 9.76m, CQS 15.7m). Linked in master; no geometry fix needed (refresh stale manifest bounds). |
| 74 | [Alpha Kappa Lambda](modular/buildings/massing_alpha_kappa_lambda_88dda6c.blend) | Tobin | world | Pending | — |
| 75 | [Chi Omega](modular/buildings/massing_chi_omega_a9eb08d.blend) | Tobin | world | Verified | Aligned to live Purdue GIS (Chi Omega / SOCO, 402 Waldron St) & Indiana ortho; CO_ExteriorShell err 0.0008m (p95 0.000m), rot 0.00 deg, base/portico/steps flush Z=0.00m (intentional -0.25m subgrade plinth skirt), Waldron & 4th St >=2.59m curb / 2.77m asphalt, neighbors >=27m clear. Linked in master; no geometry fix needed (note campus_site Third_Street_Promenade procedural slab erroneously extends to X=-650 at Y=115..135; refresh stale manifest bounds). |
| 76 | [Delta Gamma](modular/buildings/massing_house_301840872_582df9d.blend) | Tobin | world | Pending | — |
| 77 | [Mackey Arena](modular/buildings/mackey_arena.blend) | Tobin | local (`-209.6, 671.8`) | Verified | Aligned to Purdue GIS FID 873 (MACK, 900 N John R Wooden Dr) & Esri aerial; rot +0.15 deg, flush Z=0.000m, zero real overlap with Brees Center. Placement_mackey_arena (-209.590, 671.838) verified; unlinked superseded legacy OSM duplicate Asset_massing_house_195521218_d6f2648 from master and fresh-open verified (master_fresh_open.png). |
| 78 | [Roy L. Whistler Hall of Agricultural Research (WSLR)](modular/buildings/massing_whistler_hall_6f6bf8d.blend) | Tobin | local (`-156.3, -497.0`) | Pending | — |
| 79 | [University Street Parking Garage](modular/buildings/massing_university_street_parking_garage_pgu_be81bec.blend) | Tobin | local (`-303.9, -72.8`) | Verified | Aligned to Purdue GIS FID 260 (PGU, 201 N University St) & Esri aerial; wall center err 0.223m, rot -0.03 deg, flush Z=0.000m, roads >=4.88m (W edge meets garage entry/exit lane), neighbors >=15.3m clear. Placement (-303.866, -72.763) verified and cleared stale manifest master_visibility. |
| 80 | [Agricultural and Biological Engineering](modular/buildings/agricultural_and_biological_engineering_abe.blend) | Tobin | local (`-246.7, -632.9`) | Pending | — |
| 81 | [Marc and Sharon Hagle Hall (HAGL)](modular/buildings/massing_marc_and_sharon_hagle_hall_hagl_071ffd6.blend) | Tobin | world | Verified | Aligned to Purdue GIS FID 430 (HAGL, 1091 3rd St) & Esri aerial; Z=2m/5m wall center err 0.088m (97.6% <=0.30m), rot +0.07 deg (-1.66 deg), limestone base & NW drum rotunda flush Z=0.00m (intentional -0.38m foundation skirt, -0.24m stair footings), roads >=3.61m & neighbors >=15.3m clear. Linked in master; no fix needed. |
| 82 | [Biochemistry Building](modular/buildings/biochemistry_building.blend) | Tobin | local (`-233.0, -509.5`) | Pending | — |
| 83 | [Alpha Gamma Rho](modular/buildings/massing_house_301841253_f0b3be3.blend) | Tobin | world | Verified | FIXED 445.9m world-origin displacement (was piled on WALC at 0,0): translated world-space .blend to Purdue GIS FID 792 (Alpha Gamma Rho / SOAGR, 607 N University St) & Esri aerial; Z=2m wall err 0.025m, rot -0.22 deg, portico/steps flush Z=0.00m (walkable basement -3.05m), roads >=2.0m & neighbors >16m clear. Fresh-open verified in master (master_fresh_open.png) & manifest bounds refreshed. |
| 84 | [Bechtel Innovation Design Center](modular/buildings/bechtel_innovation_design_center_bidc.blend) | Tobin | local (`-431.5, 14.8`) | Pending | — |
| 85 | [Phi Mu](modular/buildings/massing_house_301836574_fff1661.blend) | Tobin | world | Verified | Location conflict resolved: true site confirmed 201 Waldron St (Phi Mu / SOFM, phimu.org + live Purdue GIS + Esri z20 aerial); conflict flag came from transposed bounds_world_m in manifest.json. Live .blend & master walls match GIS within 0.0004m, rot 0.00 deg, flush Z=0.00m, roads >=4.32m curb / 4.50m asphalt, north neighbor 3.26m clear. No geometry fix needed (fix transposed manifest bounds). |
| 86 | [Sigma Pi](modular/buildings/massing_house_301836568_0fbca0e.blend) | Tobin | world | Pending | — |
| 87 | [Islamic Society of Greater Lafayette (ISGL)](modular/buildings/massing_islamic_societyof_greater_lafayette_0130012.blend) | Tobin | world | Verified | Location proxy resolved (ISGL / SOMSA, 1022 First St): verified against Purdue GIS FID 771 & Esri aerial (main walls 0.001m, rot -0.01 deg, flush Z=0.000m, roads >=4.17m clear). Unlinked superseded legacy OSM gazebo cube Asset_massing_house_1089328580_bcd08c0 from master and fresh-open verified (master_fresh_open.png). |
| 88 | [Rawls Hall](modular/buildings/rawls_hall.blend) | Tobin | local (`323.7, -409.6`) | Pending | — |
| 89 | [Grant Street Parking Garage (PGG)](modular/buildings/massing_grant_street_parking_garage_pgg_f46c894.blend) | Tobin | world | Verified | Aligned to live Purdue GIS FID 603 (PGG, 120 N Grant St) & Esri z18 aerial; exterior brick/lime err 0.157m (p90 0.269m), rot +0.03 deg, exterior piers flush Z=0.00m (intentional subgrade internal deck/column footings -0.28..-0.14m), Grant St >=6.05m clear (N/S site asphalt stubs are intentional garage entry/exit lanes), neighbors clear. Linked in master; no fix needed. |
| 90 | [Beta Sigma Psi](modular/buildings/massing_house_301841254_29ab02d.blend) | Tobin | world | Pending | — |
| 91 | [Black Cultural Center](modular/buildings/black_cultural_center.blend) | Tobin | local (`-493.9, 14.1`) | Verified | Aligned to live Purdue GIS FID 405 (BCC, 1100 3rd St) & Esri z19 aerial; BCC_Exterior err 0.03m X / 0.43m total (projecting south portal planters), rot +0.19 deg, flush Z=0.00m, roads >=5.05m curb / 5.23m asphalt, zero wall overlap with Winifred Parker (5.19m clear) & neighbors. Placement_black_cultural_center (-493.868, 14.068) verified; no fix needed. |
| 92 | [Kappa Kappa Gamma](modular/buildings/massing_house_301840871_5d1bc06.blend) | Tobin | world | Pending | — |
| 93 | [Ward L. Lambert Fieldhouse and Gymnasium](modular/buildings/lambert_fieldhouse.blend) | Tobin | local (`-190.0, 531.7`) | Verified | Aligned to live Purdue GIS FID 597 (LAMB, 800 W Stadium Ave) & Esri z18 aerial; main walls match GIS within 0.025m X / 0.34m center (south entry steps, median GIS vert dist 0.019m), rot 0.00 deg, flush Z=0.00m, roads >=7.21m curb / 7.39m asphalt / 10.49m bike lane, neighbors clear (Mackey 19m, CQE 25.9m). Placement_lambert_fieldhouse (-190.035, 531.692) verified; no fix needed. |
| 94 | [Honors College and Residences South](modular/buildings/massing_honors_college_and_residences_south_c663781.blend) | Tobin | world | Pending | location proxy |
| 95 | [Baptist Student Foundation](modular/buildings/massing_baptist_student_foundation_c3d8114.blend) | Tobin | world | Verified | Aligned to live Purdue GIS FID 657 (SOBSF, 200 N Russell St) & Esri z19 aerial; Ext_Walls err 0.405m (Z=2-5m wall 0.106m), rot +0.43 deg, 1F entry/plinth/sign flush Z=0.00m (intentional modeled lower-level basement ACE Food Pantry to Z=-1.85m), roads >=6.46m curb / 6.64m asphalt, neighbors clear (210 Russell 4.32m, Phi Mu 17.1m). Linked in master; no fix needed. |
| 96 | [Honors College and Residences North](modular/buildings/massing_honors_college_and_residences_north_3de3b7c.blend) | Tobin | world | Pending | location proxy |
| 97 | [Cary Quadrangle South (CQS)](modular/buildings/massing_cary_quadrangle_south_cqs_7ee2283.blend) | Tobin | world | Verified | Aligned to live Purdue GIS FID 429 (CQS, 1016 W Stadium Ave) & Esri z18 aerial; 170m wing matches GIS within 0.202m (p90 0.153m), rot +0.02 deg, flush Z=0.00m, W Stadium Ave >=24.96m clear (NE campus_site service-drive stub clips official GIS poly itself; curb 0.59m clear), neighbors clear (CQE 15.0m, CQW 18.1m). Linked in master; no fix needed. |
| 98 | [Acacia](modular/buildings/massing_house_301841251_8a9a05b.blend) | Tobin | local (`-325.7, 363.0`) | Pending | — |
| 99 | [Pi Beta Phi](modular/buildings/massing_house_301838781_891384f.blend) | Tobin | local (`-429.6, -311.9`) | Verified | Aligned to Purdue GIS FID 774/668 (Pi Beta Phi / SOPBF, 1012 W State St) & Esri aerial; Z=2m wall center err 0.157m (100% <=0.30m), rot +0.01 deg, exterior walls/porches flush Z=0.000m (intentional walkable basement Z=-2.77..0.00m), roads >=1.48m & neighbors >=6.0m clear. Placement_massing_house_301838781_891384f (-429.578, -311.880) verified; no fix needed. |
| 100 | [Our Saviour Lutheran Church](modular/buildings/massing_our_saviour_lutheran_church_118afa2.blend) | Tobin | world | Pending | location proxy |
| 101 | [McDonald's](modular/buildings/massing_mcdonald_s_ab77b70.blend) | Tobin | world | Verified | Location proxy resolved (McDonald's, 605 Stadium Ave — private retail absent from Purdue GIS): live OSM Way 256640455 & Esri z=19 aerial confirm exact site (100% Z=2m walls <=0.30m, E/S walls <=0.07m, full-mesh center err 0.545m incl. NW corral, rot +0.08 deg at 37.90 deg). Clean Z_min=0.000m flush, drive-thru loop wraps cleanly (>=0.37m clear), neighbors clear. Linked in master; no fix needed. |
| 102 | [Windsor Halls](modular/buildings/massing_windsor_halls_80aeb51.blend) | Tobin | local (`-617.8, -96.6`) | Pending | location proxy |
| 103 | [Frieda Parker Hall](modular/buildings/frieda_parker_hall.blend) | Tobin | local (`-499.7, 97.5`) | Verified | Aligned to Purdue GIS FID 409/12 (PKRF, 401 N Russell St) & Esri aerial; Z=5m wall center err 0.031m, main-wall rot -0.02 deg, exterior walls flush Z=0.000m (intentional precast footings/slabs/pavers -0.24..0.00m), vehicular roads >=2.72m clear, neighbors clear (Winifred Parker >15m across courtyard). Placement_frieda_parker_hall (-499.725, 97.475) verified; no fix needed. |
| 104 | [Alpha Tau Omega](modular/buildings/massing_house_301840870_c45a5f4.blend) | Tobin | world | Pending | — |
| 105 | [Horticulture Building](modular/buildings/horticulture_building.blend) | Tobin | local (`-61.8, -630.9`) | Verified | Aligned to Purdue GIS FID 232/539 (HORT, 625 Agriculture Mall Dr) & Esri aerial; wall center err 0.023m (100% <=0.30m), rot -0.06 deg, clean Z_min=0.000m flush, turnaround loop clear (2.09m walls / 0.62m SW steps), neighbors >=11.2m clear. Placement_horticulture_building (-61.825, -630.923) verified; no fix needed. |
| 106 | [Life Science Plant and Soils Laboratory](modular/buildings/life_science_plant_and_soils_laboratory.blend) | Tobin | local (`-426.8, -466.4`) | Pending | — |
| 107 | [Alpha Chi Rho](modular/buildings/massing_alpha_chi_rho_0cb591a.blend) | Tobin | world | Verified | Aligned to Purdue GIS FID 775/670 (SOACR, 27 N Russell St) & Esri aerial; Z=5m wall center err 0.33m (E/W/S walls <=0.08m, N brick chimney +0.67m), rot -0.06 deg, exterior walls & east portico flush Z=0.000m (intentional walkable basement Z=-2.75..0.00m), roads 12.30m & neighbors >18m clear. Linked in master; no fix needed. |
| 108 | [Pi Kappa Alpha (Pike)](modular/buildings/massing_house_301841252_e4f8f05.blend) | Tobin | world | Pending | — |
| 109 | [FarmHouse Fraternity, Purdue Chapter](modular/buildings/massing_farmhouse_fraternity_purdue_chapter_0b8908b.blend) | Tobin | world | Verified | Location proxy resolved: confirmed true site 1028 Mitch Daniels Blvd / 1028 W State St (FarmHouse 2016 rebuild, purduefarmhousefraternity.com + live OSM Way 301923755 + 6-in Indiana leaf-off ortho; old GIS FID 778 is demolished 1966 house). Center err 0.047m (live OSM vert med 0.049m / max 0.327m), rot -0.17 deg, SE porch/plinth/steps flush Z=0.00m (intentional walkable Basement B1 to Z=-3.25m), roads >=2.19m curb / 2.37m asphalt, zero neighbor overlaps. Linked in master; no fix needed. |
| 110 | [Winifred Parker Hall](modular/buildings/winifred_parker_hall.blend) | Tobin | local (`-544.2, 42.4`) | Pending | — |
| 111 | [Lyles-Porter Hall](modular/buildings/lyles_porter_hall.blend) | Tobin | local (`-257.7, -717.5`) | Verified | Aligned to live Purdue GIS (LYLE, 715 Clinic Dr) & Indiana ortho; all 4 main facades trace 132-vert GIS polygon (p50 0.00m, med vert dist 0.43m, -0.90m Y bbox solely from south planter retaining wall), rot 0.00 deg, flush Z=0.00m, public streets clear (NW garage access stub passes under NW enclosed connector to Harrison St Garage), zero building overlaps. Placement_lyles_porter_hall (-257.675, -717.457) verified; no fix needed. |
| 112 | [Sigma Phi Epsilon](modular/buildings/massing_house_301841250_d63b09a.blend) | Tobin | world | Pending | — |
| 113 | [Ernest C. Young Hall (YONG)](modular/buildings/massing_young_hall_yong_cae1b95.blend) | Tobin | world | Verified | FIXED 566.76m world-origin displacement (was piled on WALC at 0,0): translated world-space .blend to live Purdue GIS FID 70 (YONG, 155 S Grant St) & Esri z20 aerial; 0.000m center err, rot -0.01 deg OBB, flush Z=0.00m, Grant St bike lane 4.74m & neighbors clear (Krannert 4.3m, Rawls 6.6m, Wood St Garage 19.8m). Fresh-open verified in master (master_fresh_open.png) & manifest bounds refreshed. |
| 114 | [Dauch Alumni Center](modular/buildings/dauch_alumni_center.blend) | Tobin | local (`241.2, -618.2`) | Pending | — |
| 115 | [Philip E. Nelson Hall of Food Science (NLSN)](modular/buildings/massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b.blend) | Tobin | world | Verified | Aligned to live Purdue GIS (NLSN, 745 Agriculture Mall Dr) & Esri z20 aerial; NLSN_Exterior_Masonry err 0.029m (all GIS verts <=0.164m), rot 0.00 deg, flush Z=0.00m, Agriculture Mall Dr & bike lane >=5.36m clear (SE loading-dock service stub meets GIS notch), MRI1 neighbor 0.88m south. Linked in master; no fix needed. |
| 116 | [MRI Modular Facility (MRI1 / PMRI)](modular/buildings/massing_mri_modular_facility_mri1_a93e22b.blend) | Tobin | world | Pending | location proxy |
| 117 | [Sigma Kappa](modular/buildings/massing_house_301840869_1b80ace.blend) | Tobin | world | Verified | Aligned to live Purdue GIS (Sigma Kappa / SOSK, 427 N Russell St) & Esri z20 aerial; main walls lock onto GIS (p50 0.00m, med vert dist 0.25m, 1.25m bbox shift solely from east lawn monument piers & west patio wall), rot 0.00 deg, portico/steps/facade flush Z=0.00m (intentional walkable lower-level basement to Z=-2.35m), Russell St & west alley clear (campus_site south parking strip clips official GIS south wall itself), zero neighbor overlaps. Linked in master; no fix needed. |
| 118 | [Delta Chi](modular/buildings/delta_chi.blend) | Tobin | local (`-496.7, 238.5`) | Pending | location proxy |
| 119 | [Wiley Dining Court (WDCT)](modular/buildings/massing_wiley_dining_court_wdct_8a6c669.blend) | Tobin | local (`-597.6, 124.8`) | Verified | Aligned to Purdue GIS FID 649/413 (WDCT, 498 N Martin Jischke Dr) & Esri aerial; Z=2m wall center err 0.017m (99.1% <=0.30m), rot +0.03 deg, clean Z_min=0.000m flush (note stale manifest.json z_min=0.10), zero road overlap (east service stub clear; master_snapshot 13.46 m2 was SE recess convex-hull artifact), neighbors >12.7m. Placement (-597.574, 124.804) verified; no fix needed. |
| 120 | [Life Science Ranges Greenhouse & Service Building (LSR)](modular/buildings/massing_life_science_ranges_greenhouse_and_service_building_c96231f.blend) | Tobin | local (`-440.1, -545.2`) | Pending | — |
| 121 | [FUSE](modular/buildings/massing_fuse_39cf4b5.blend) | Tobin | excluded (world) | Verified | Location proxy resolved & master exclusion confirmed (FUSE, 720 Northwestern Ave — private residential excluded from master per scope): standalone .blend matches live OSM Way 256639574 & Esri aerial (Z=5m err 0.097m, 96.5% <=0.30m, rot -0.01 deg), 1F storefronts flush Z=0.000m (intentional 2-level underground parking garage to Z=-6.52m), roads >=3.40m clear; confirmed cleanly absent/excluded in purdue_campus_master.blend. |
| 122 | [Cary Quadrangle West (CQW)](modular/buildings/massing_cary_quadrangle_west_cqw_3d47a7d.blend) | Tobin | world | Pending | — |
| 123 | [Wiley Hall](modular/buildings/wiley_hall.blend) | Tobin | local (`-447.6, 234.1`) | Verified | Location conflict resolved: true site confirmed 500 N Martin Jischke Dr (WILY, purdue.edu + live Purdue GIS + Esri z19 aerial between Tarkington & WDCT); conflict flag came from local X offset (-147.8m) + stale r1 manifest bounds. Live Placement_wiley_hall (-447.585, 234.070) lands directly on GIS (wall err 0.39m, rot 0.00 deg); authentic 1958 split-level grounding (stairs/grade Z=0.00m, basement -1.15m); roads >=3.36m, NW pavilion abuts Tarkington per aerial. No geometry fix needed (refresh stale manifest bounds). |
| 124 | [Von’s Shops](modular/buildings/massing_von_s_d207e41.blend) | Tobin | world | Pending | location proxy |
| 125 | [Hi Vine](modular/buildings/massing_hi_vine_dbdf0c5.blend) | Tobin | world | Verified | Location proxy resolved (Hi ViNE, 302 Vine St — private mixed-use absent from Purdue GIS): live OSM Way 860826644 & Esri aerial confirm exact site (Z=5m err 0.063m, Z=2m 0.239m, 96.7% <=0.30m, rot -0.15 deg), clean Z_min=0.000m flush, roads >=3.69m & neighbors clear. Linked in master; no fix needed. |
| 126 | [Kappa Alpha Theta](modular/buildings/massing_house_301840865_cbf7de2.blend) | Tobin | local (`-496.9, 343.6`) | Pending | — |
| 127 | [Phi Gamma Delta](modular/buildings/massing_house_301837281_58ead22.blend) | Tobin | world | Verified | Aligned to Purdue GIS FID 787/695 (Phi Gamma Delta / SOFGD, 640 N Russell St) & Esri aerial + 2026 South Lyles Addition plans: historic 1926 masonry house (Y>=397.5m) matches GIS within 0.056m (rot +0.39 deg), south wing (Y=384.6..398.0m) is documented 2026 Lyles Addition; exterior walls/porches flush Z=0.000m (intentional basement Z=-3.27..0.00m); public streets (Stadium >15m, Russell >10m, E alley >1.8m) & neighbors >9.8m clear (site road overlap is outdated pre-2026 private parking stub under 2026 addition). Linked in master; no fix needed. |
| 128 | [Krach Leadership Center](modular/buildings/krach_leadership_center.blend) | Tobin | local (`-639.9, 22.4`) | Pending | — |
| 129 | [Frances M. Shealy Residence Hall](modular/buildings/massing_shealy_frances_m_residence_hall_a210e50.blend) | Tobin | world | Pending | — |
| 130 | [Tarkington Hall](modular/buildings/tarkington_hall.blend) | Tobin | local (`-591.6, 348.0`) | Pending | — |
| 131 | [Latino Cultural Center (current, FID 925)](modular/buildings/massing_latino_cultural_center_lcc_9cc71b3.blend) | Tobin | world | Verified | Location conflict resolved: true current address confirmed 426 Waldron St (LCCP/426W, purdue.edu + live Purdue GIS + Esri z20 aerial); demolished 600 N Russell St site properly excluded in manifest. LCC_Exterior_Walls err 0.148m (all GIS verts <=0.178m), rot 0.00 deg, flush Z=0.00m, Waldron St >=9.68m curb / 9.86m asphalt, AARCC north 2.76m from wall (0.57m from NW ADA ramp). Linked in master; no geometry fix needed (refresh stale manifest bounds/z_min). |
| 132 | [Purdue Drug Discovery Facility](modular/buildings/massing_purdue_drug_discovery_facility_fc72a4a.blend) | Tobin | local (`-325.6, -622.8`) | Pending | location proxy |
| 133 | [Duhme (Ophelia) Residence Hall](modular/buildings/massing_duhme_ophelia_residence_hall_1bb4e9c.blend) | Tobin | world | Pending | location proxy |
| 134 | [Martin C. Jischke Hall of Biomedical Engineering](modular/buildings/massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a.blend) | Tobin | world | Pending | — |
| 135 | [France A. Córdova Recreational Sports Center](modular/buildings/massing_france_a_c_rdova_recreational_sports_center_ae69df0.blend) | Tobin | world | Pending | — |
| 136 | [Henni's Hair Shop](modular/buildings/massing_henni_s_hair_shop_57f732b.blend) | Tobin | world | Pending | location proxy |
| 137 | [Maclure Cooperative](modular/buildings/maclure_cooperative.blend) | Tobin | local (`588.7, -56.9`) | Pending | location proxy |
| 138 | [Ray W. Herrick Laboratories](modular/buildings/ray_w_herrick_laboratories.blend) | Tobin | local (`-532.0, -569.1`) | Pending | — |
| 139 | [Stewart Cooperative House](modular/buildings/massing_house_1089875810_8c9b95d.blend) | Tobin | world | Pending | location proxy |
| 140 | [Ross Ade](modular/buildings/ross_ade.blend) | Tobin | local (`-403.2, 805.2`) | Pending | — |
| 141 | [Jimmy John's](modular/buildings/massing_jimmy_john_s_12edba1.blend) | Tobin | world | Verified | Location proxy resolved (Jimmy John's, 311 W State St — private retail absent from Purdue GIS): verified against Indiana 2018 LiDAR OID 443017, live OSM Way 116427223, & Esri aerial (wall err 0.325m, rot 0.00 deg at -10.32 deg), clean Z_min=0.000m flush, W State St >3m & W alley >=0.83m clear, neighbors >=7.37m. Linked in master; no fix needed. |
| 142 | [Veterinary Pathology Building](modular/buildings/massing_veterinary_pathology_building_48b5a5b.blend) | Tobin | world | Pending | — |
| 143 | [Creighton Hall of Animal Sciences](modular/buildings/massing_creighton_hall_of_animal_sciences_crtn_a88d450.blend) | Tobin | world | Verified | Location proxy resolved (CRTN, 270 S Russell St): verified against Purdue GIS FID 914 & Esri aerial (97.3% Z=2m walls <=0.30m, exterior shell err 0.193m, rot -0.04 deg at -0.97 deg), clean Z_min=0.000m flush, S Russell St >=7.66m clear, joins Land O'Lakes Center cleanly on south. Linked in master; no fix needed. |
| 144 | [Wood Street Parking Garage](modular/buildings/massing_wood_street_garage_pgw_2fa056e.blend) | Tobin | local (`313.5, -503.9`) | Pending | — |
| 145 | [Campus Edge](modular/buildings/massing_campus_edge_343e3d8.blend) | Tobin | excluded (world) | Pending | location proxy; excluded from master (residential scope) |
| 146 | [Herrick Laboratories (HERL)](modular/buildings/massing_herrick_laboratories_2138103.blend) | Tobin | world | Pending | — |
| 147 | [Harrison Street Parking Garage](modular/buildings/massing_harrison_street_parking_garage_823c7d2.blend) | Tobin | world | Pending | — |
| 148 | [National Soil Erosion Laboratory](modular/buildings/national_soil_erosion_laboratory.blend) | Tobin | local (`-548.3, -674.4`) | Pending | — |
| 149 | [Owen Hall](modular/buildings/owen_hall.blend) | Tobin | local (`-591.1, 537.6`) | Pending | — |
| 150 | [Chauncey Cooperative](modular/buildings/massing_chauncey_cooperative_fid805.blend) | Tobin | local (`476.0, -651.3`) | Pending | location proxy |
| 151 | [Slayter Center for Performing Arts](modular/buildings/massing_slayter_center_for_performing_arts_f45259b.blend) | Tobin | world | Pending | — |
| 152 | [Hanley Hall](modular/buildings/massing_hanley_hall_c8a4551.blend) | Tobin | world | Pending | location proxy |
| 153 | [Hockmeyer Hall of Structural Biology (HOCK)](modular/buildings/massing_hockmeyer_hall_of_structural_biology_hock_4d524ab.blend) | Tobin | world | Pending | — |
| 154 | [Drew and Brittany Brees Student Athletic Academic Center](modular/buildings/brees_student_athletic_academic_center.blend) | Tobin | local (`-243.4, 746.0`) | Pending | location proxy |
| 155 | [Veterinary Animal Isolation Building 2 (VA2)](modular/buildings/massing_veterinary_animal_isolation_building_2_ebb4142.blend) | Tobin | world | Pending | — |
| 156 | [Mann Hall](modular/buildings/massing_mann_hall_2b4ebda.blend) | Tobin | world | Pending | location proxy |
| 157 | [Burton D. Morgan Center for Entrepreneurship](modular/buildings/burton_morgan_center.blend) | Tobin | local (`-775.8, -404.6`) | Pending | — |
| 158 | [Unitarian Universalist Church of Tippecanoe County](modular/buildings/massing_unitarian_universalist_church_of_tippecanoe_county_2a6793d.blend) | Tobin | world | Verified | Location proxy resolved (UUCTC, 333 Meridian St — private church absent from Purdue GIS): Esri World Imagery ortho confirms L-shaped flat roof & 45-deg NE sanctuary wing lock directly onto real roof (<0.25 deg), clean Z_min=0.000m flush, curving Meridian St >=8.0m clear, neighbors >=7.3m. Linked in master; no fix needed. |
| 159 | [Purdue Police Department (TERY)](modular/buildings/massing_purdue_police_department_19f467e.blend) | Tobin | world | Pending | — |
| 160 | [Morgan J. Burke Boilermaker Aquatic Center](modular/buildings/morgan_j_burke_boilermaker_aquatic_center.blend) | Tobin | local (`-808.7, 80.3`) | Verified | FIXED off-site context prop overlap (removed 21 schematic props extending into CoRec & 3rd St roundabout): cleaned .blend (1,069 architectural meshes preserved) matches Purdue GIS FID 896 (AQUA, 1226 3rd St) & Esri aerial (Z=2m err 0.226m, rot -0.05 deg), exterior brick flush Z=0.00m (authentic Olympic diving well Z=-5.00m), 0 road overlaps, meets CoRec cleanly at shared east corridor. Placement (-808.683, 80.337) fresh-open verified in master (master_fresh_open.png) & manifest bounds refreshed. |
| 161 | [Animal Holding Facility](modular/buildings/massing_animal_holding_facility_4733f46.blend) | Tobin | world | Pending | — |
| 162 | [Smalley Center](modular/buildings/massing_smalley_center_1902608.blend) | Tobin | world | Verified | Location proxy resolved: confirmed true site 1225 Third St (SMLY, purdue.edu + live Purdue GIS FID 524 + Esri z19 aerial). All GIS verts <=0.000m of walls (p90 0.175m; 0.496m bbox center shift from W monument sign/dock), rot -0.18 deg OBB (+1.02 deg full), flush Z=0.00m (Z_max=7.60m; refresh stale manifest z_max=3.8m), roads >=3.52m curb / 3.70m asphalt, zero neighbor overlaps. Linked in master; no fix needed. |
| 163 | [First Street Towers, East (FSTE)](modular/buildings/massing_first_street_towers_east_fste_c9b22d3.blend) | Tobin | world | Pending | — |
| 164 | [Virginia C. Meredith Residence Hall](modular/buildings/massing_meredith_hall_4bb4188.blend) | Tobin | world | Verified | Aligned to live Purdue GIS FID 581 (MRDH, 201 N Martin Jischke Dr) & Esri z19 aerial; X-plan walls match GIS within 0.0001m (all GIS verts <=0.091m), rot 0.000 deg, exterior walls flush Z=0.00m (intentional -0.13m foundation skirt), zero real road overlaps (>=4.51m curb / 4.59m asphalt; master_snapshot 218.6 m2 was X-courtyard convex-hull artifact), neighbors clear. Linked in master; no fix needed. |
| 165 | [Earhart Hall](modular/buildings/massing_earhart_hall_0f14209.blend) | Tobin | world | Pending | location proxy |
| 166 | [Birck Nanotechnology Center](modular/buildings/birck_nanotechnology_center.blend) | Tobin | local (`-927.2, -525.4`) | Verified | FIXED +0.20m floating error (lowered all 110 objects dZ=-0.20m): Z=[0.0000, 16.0000]m flush; matches Purdue GIS FID 322 (BRK, 1205 Mitch Daniels Blvd) & Esri aerial (err 0.0003m, rot 0.01 deg), zero road overlap, joins Bindley skybridge cleanly. Placement (-927.154, -525.430) fresh-open verified in master (master_fresh_open.png) & manifest bounds refreshed. |
| 167 | [Turf Recreation Exercise Center (TREC)](modular/buildings/massing_turf_recreation_exercise_center_9622f45.blend) | Tobin | world | Pending | — |
| 168 | [Animal Disease Diagnostic Laboratory](modular/buildings/animal_disease_diagnostic_laboratory.blend) | Tobin | local (`-196.4, -1028.4`) | Verified | FIXED +0.05m plinth gap (lowered all 8 objects dZ=-0.05m): Z=[0.0000, 17.6736]m flush; matches Purdue GIS FID 555 (ADDL, 406 S University St) & Esri aerial (err 0.003m, rot 0.00 deg), roads >=3.26m & neighbors >=18.8m clear. Placement (-196.356, -1028.367) fresh-open verified in master (master_fresh_open.png) & manifest bounds refreshed. |
| 169 | [Shreve Hall](modular/buildings/massing_shreve_hall_06d270a.blend) | Tobin | world | Pending | location proxy |
| 170 | [Veterinary Medicine Isolation Facility](modular/buildings/massing_veterinary_medicine_isolation_facility_66d1305.blend) | Tobin | world | Verified | FIXED 1,049.24m world-origin displacement (was piled on WALC at 0.33, -1.40): translated all 145 world-space objects to Purdue GIS FID 237 (VMIF, 402 S University St) & Esri aerial; 0.0001m center err, rot 0.00 deg, flush Z=0.000m, roads >=13.95m & neighbors >=38.6m clear. Fresh-open verified in master (master_fresh_open.png) & manifest bounds refreshed. |
| 171 | [Gemini Cooperative](modular/buildings/massing_gemini_cooperative_fid825.blend) | Tobin | local (`832.9, -335.7`) | Pending | location proxy |
| 172 | [Bindley Bioscience Center](modular/buildings/bindley_bioscience_center.blend) | Tobin | local (`-826.0, -512.0`) | Verified | Aligned to Purdue GIS FID 605/324 (BIND, 1203 Mitch Daniels Blvd) & Esri aerial; Z=2m/5m err 0.383m (main shell 0.03m X; south canopy & ~0.45m projecting glass bay windows match architecture), rot -0.08 deg, clean Z_min=0.000m flush, roads >=8.46m & neighbors >=20.6m clear (joins Birck-Bindley skybridge cleanly). Placement (-825.972, -512.008) verified; no fix needed. |
| 173 | [Purdue Fire Department](modular/buildings/massing_purdue_fire_department_520430b.blend) | Tobin | local (`-873.3, 36.0`) | Pending | location proxy |
| 174 | [First Street Towers, Central (FSTC)](modular/buildings/massing_first_street_towers_central_fstc_929924d.blend) | Tobin | world | Verified | Aligned to live Purdue GIS FID 452 (FSTC, 1250 1st St) & Esri z19 aerial; wall center err 0.0001m (GIS vert med 0.082m), rot 0.00 deg, flush Z=0.00m, roads >=23.3m clear, zero neighbor overlaps (FSTE >8m E, FSTW >9m W). Linked in master; no fix needed. |
| 175 | [David and Bonnie Brunner Farm Animal Hospital](modular/buildings/david_and_bonnie_brunner_farm_animal_hospital.blend) | Tobin | local (`221.0, -1035.0`) | Pending | — |
| 176 | [Sigma Chi](modular/buildings/massing_sigma_chi_fid828.blend) | Tobin | world | Verified | Updated 5.29 MB 10/10 asset verified (Sigma Chi / SOSC, 202 Littleton St, live Purdue GIS FID 778 & Esri z19 aerial): walls match GIS within 0.001m, rot -0.14 deg, flush Z=0.00m (Z_max=16.96m), zero road/neighbor overlaps. Fresh-open verified in master (master_fresh_open.png) & manifest bounds refreshed. |
| 177 | [Marwood Cooperative](modular/buildings/massing_marwood_cooperative_fid827.blend) | Tobin | world | Pending | location proxy |
| 178 | [Beta Theta Pi](modular/buildings/massing_beta_theta_pi_fid826.blend) | Tobin | world | Pending | — |
| 179 | [Purdue Football Performance Complex (Kozuch Football Performance Center)](modular/buildings/massing_purdue_football_performance_complex_f106c29.blend) | Tobin | local (`-5.6, 0.0`) | Pending | location conflict (priority check) |
| 180 | Flex Lab — **asset unavailable** (`modular/buildings/flex_lab.blend`) | Tobin | unavailable | Pending | asset unavailable in Git |
| 181 | [Bob & Trudy Hull “All-American” Marching Band Complex](modular/buildings/massing_hull_all_american_marching_band_complex_665bcb7.blend) | Tobin | local (`-893.4, 74.9`) | Pending | location proxy |
| 182 | [Phi Kappa Sigma](modular/buildings/massing_phi_kappa_sigma_fid829.blend) | Tobin | world | Verified | Updated 4.9 MB 10/10 asset verified (Phi Kappa Sigma / SOFKS, 234 Littleton St, live Purdue GIS FID 829 & Esri aerial): 13-vertex -22.7 deg L-shaped footprint matches GIS within 0.017m (X to 0.000m), rot 0.00 deg, flush Z=0.000m (Z_max=10.72m), zero road/neighbor overlaps (Sigma Chi 32.1m S). Fresh-open verified in master (master_fresh_open.png) & manifest bounds refreshed. |
| 183 | [West Lafayette Junior-Senior High School](modular/buildings/massing_west_lafayette_junior_senior_high_school_fa45bd1.blend) | Tobin | world | Pending | location proxy |
| 184 | [Utility Plant Office Facility](modular/buildings/massing_utility_plant_office_facility_e219ef5.blend) | Tobin | world | Pending | — |
| 185 | [Hillenbrand Hall](modular/buildings/massing_hillenbrand_hall_a71e418.blend) | Tobin | world | Pending | location proxy |
| 186 | [Sigma Alpha Epsilon](modular/buildings/massing_sigma_alpha_epsilon_fid849.blend) | Tobin | world | Pending | — |
| 187 | [Kappa Delta Rho](modular/buildings/massing_house_1089876362_14ecd2c.blend) | Tobin | world | Pending | — |
| 188 | [First Street Towers, West (FSTW)](modular/buildings/massing_first_street_towers_west_fstw_b6c3bbe.blend) | Tobin | world | Pending | — |
| 189 | [Purdue Village Administration Building](modular/buildings/massing_purdue_village_administration_building_3faae6c.blend) | Tobin | world | Pending | — |
| 190 | [Mccutcheon Hall](modular/buildings/mccutcheon_hall.blend) | Tobin | local (`-1215.0, -260.0`) | Pending | — |
| 191 | [South Hall](modular/buildings/south_hall.blend) | Tobin | local (`-1091.7, -131.2`) | Pending | — |
| 192 | [SAMARA (John and Catherine Christian House)](modular/buildings/massing_samara_f6b8e61.blend) | Tobin | world | Pending | location proxy |
| 193 | [Benjamin Harrison Hall](modular/buildings/benjamin_harrison_hall.blend) | Tobin | local (`-1110.0, -260.0`) | Pending | location proxy |
| 194 | [Delta Delta Delta](modular/buildings/massing_house_301841333_affe21e.blend) | Tobin | local (`-855.2, 694.7`) | Pending | — |
| 195 | [Delta Zeta](modular/buildings/massing_house_301841601_7ae6159.blend) | Tobin | world | Pending | — |
| 196 | [Faith West Community Center](modular/buildings/massing_faith_west_community_center_84aa829.blend) | Tobin | world | Pending | location proxy |
| 197 | [Niswonger Aviation Tech](modular/buildings/niswonger_aviation_tech.blend) | Tobin | local (`-1325.0, -1229.5`) | Pending | — |
| 198 | [Redeemer Lutheran Church](modular/buildings/massing_redeemer_lutheran_church_2e5ce2f.blend) | Tobin | world | Pending | location proxy |
| 199 | [Sigma Nu](modular/buildings/massing_house_301841330_f58ae87.blend) | Tobin | world | Pending | — |
| 200 | [Alpha Phi](modular/buildings/massing_house_301841331_735e92f.blend) | Tobin | world | Pending | — |
| 201 | [3rd and West](modular/buildings/massing_3rd_and_west_ffa3d05.blend) | Tobin | world | Pending | location proxy |
| 202 | [Alpha Chi Omega](modular/buildings/alpha_chi_omega_fid765.blend) | Tobin | local (`-1081.1, 817.2`) | Pending | — |
| 203 | [Alpha Gamma Delta](modular/buildings/massing_house_301841608_d56a4c4.blend) | Tobin | world | Pending | — |
| 204 | [Chi Psi](modular/buildings/chi_psi.blend) | Tobin | local (`-923.8, 794.7`) | Pending | location proxy |
| 205 | [Crosswalk Commons](modular/buildings/massing_crosswalk_commons_7c01ecd.blend) | Tobin | world | Pending | location proxy |
| 206 | [Fairway Cooperative](modular/buildings/massing_fairway_cooperative_2101b77.blend) | Tobin | world | Pending | location proxy |
| 207 | [Northwest Chiller Plant](modular/buildings/northwest_chiller_plant.blend) | Tobin | local (`-995.0, 200.2`) | Pending | — |
| 208 | [Convergence Center for Innovation and Collaboration](modular/buildings/convergence_center.blend) | Tobin | local (`-1131.7, -405.5`) | Pending | location proxy |
| 209 | [Alpha Sigma Phi](modular/buildings/massing_house_301841603_654031c.blend) | Tobin | local (`-1021.4, 852.6`) | Pending | — |
| 210 | Alpha Epsilon Pi — **asset unavailable** (`modular/buildings/alpha_epsilon_pi.blend`) | Tobin | unavailable | Pending | location conflict (priority check); asset unavailable in Git |
| 211 | [Circle Pines](modular/buildings/massing_house_301841609_c6c9ac4.blend) | Tobin | world | Pending | — |
| 212 | [Gamma Phi Beta](modular/buildings/gamma_phi_beta.blend) | Tobin | local (`-1030.3, 706.9`) | Pending | — |
| 213 | [Phi Kappa Tau](modular/buildings/massing_phi_kappa_tau_139b9d7.blend) | Tobin | world | Pending | location conflict (priority check) |
| 214 | [Alpha Omicron Pi](modular/buildings/massing_house_970455277_a3fb72a.blend) | Tobin | local (`308.7, -720.0`) | Pending | location conflict (priority check) |
| 215 | [Delta Upsilon](modular/buildings/massing_house_301841256_1cc7641.blend) | Tobin | local (`-1057.4, 496.6`) | Pending | — |
| 216 | [Evans Scholars House](modular/buildings/massing_house_301841610_b6ad6ed.blend) | Tobin | local (`-812.0, 865.1`) | Pending | location proxy |
| 217 | [Pete Dye Clubhouse](modular/buildings/massing_the_pete_dye_clubhouse_a3a9641.blend) | Tobin | world | Pending | location conflict (priority check) |
| 218 | [Phi Kappa Psi / Indiana Delta](modular/buildings/phi_kappa_psi_fid856.blend) | Tobin | local (`-1116.8, 605.2`) | Pending | location proxy |
| 219 | [Purdue Center for Regional Development (Schowe House)](modular/buildings/massing_purdue_center_for_regional_development_scho_a2375c9.blend) | Tobin | local (`-393.1, 1320.3`) | Pending | location proxy |
| 220 | [Theta Chi](modular/buildings/massing_house_301841328_39f169f.blend) | Tobin | world | Pending | — |
| 221 | [Zeta Beta Tau](modular/buildings/massing_house_301841332_9b3bd1f.blend) | Tobin | world | Pending | location proxy |
| 222 | [Purdue University Daniel Turf Center](modular/buildings/massing_purdue_university_daniel_turf_center_e69b7da.blend) | Tobin | world | Pending | location proxy |
| 223 | [Joyful Journeys](modular/buildings/massing_joyful_journeys_abaf5c3.blend) | Tobin | world | Pending | location proxy |
| 224 | [Zundo Family Dentistry](modular/buildings/zundo_family_dentistry.blend) | Tobin | local (`-702.4, 2039.8`) | Pending | location proxy |
| 225 | [Riverside Covenant Church](modular/buildings/massing_riverside_covenannt_church_3a60684.blend) | Tobin | world | Pending | location proxy |
| 226 | [The Caretaker’s Cottage](modular/buildings/massing_the_caretaker_s_cottage_6b24af9.blend) | Tobin | world | Pending | location proxy |
| 227 | [Provenance Apartments 005](modular/buildings/massing_provenance_apartments_005_960f6b0.blend) | Tobin | excluded (world) | Pending | location proxy; excluded from master (residential scope) |
| 228 | [Family Express](modular/buildings/massing_family_express_a07e1fb.blend) | Tobin | world | Pending | location proxy |
| 229 | [West Lafayette Intermediate School](modular/buildings/massing_west_lafayette_intermediate_school_d72f0fa.blend) | Tobin | world | Pending | location proxy |
| 230 | [Village Bottle Shoppe](modular/buildings/massing_village_bottle_shoppe_6a17e23.blend) | Tobin | world | Pending | location proxy |
| 231 | [Horizon Bank](modular/buildings/massing_horizon_bank_debc8f2.blend) | Tobin | world | Pending | location proxy |
| 232 | [Felix Haas Hall](modular/buildings/felix_haas_hall.blend) | Tobin | local (`-214.8, -64.0`) | Pending | — |
<!-- alignment-table:end -->
---

<a id="campus-environment-realism-plan"></a>
## 3. Campus Environment, Roads, Vegetation & Realism Plan

Building upgrades alone leave Purdue sitting on a sparse baseline ground plane. Today, [`modular/site/campus_site.blend`](modular/site/campus_site.blend) contains a coarse 40×35 terrain grid, simplified ribbon roads, basic sidewalks, and the Loeb/Engineering fountains, while only one mall has an upgraded site prototype ([`modular/site/engineering_mall_groundwork_patch.blend`](modular/site/engineering_mall_groundwork_patch.blend), audited at **8.4/10** in [`audit/engineering_precinct/foliage_evaluation.md`](audit/engineering_precinct/foliage_evaluation.md)). That prototype proved the OSM + Purdue Arboretum + linked-library approach works, but also surfaced four blockers we must solve before scaling campus-wide:

1. **Performance bottleneck:** Its single broadleaf proxy ([`modular/site/foliage_library/engineering_foliage_library.blend`](modular/site/foliage_library/engineering_foliage_library.blend)) has 148,509 faces per tree—unusable across ~4,000+ campus trees without distance LODs and species-family variety.
2. **Incomplete road & pedestrian geometry:** Arterial corridors (Mitch Daniels Blvd / State St, W Stadium Ave, Northwestern Ave, Grant St, University St, Martin Jischke Dr, Harrison St) lack real lane counts, turn bays, roundabouts, medians, ADA curb ramps, crosswalk striping, green/protected cycle tracks, traffic signals, and striped parking lots.
3. **Missing campus-wide hardscape, vegetation & street furniture:** Outside Engineering Mall, campus lacks Purdue's signature red brick/architectural concrete plaza ratios (documented in [`street_view_pavement_audit.md`](street_view_pavement_audit.md)), Indiana Bedford limestone seatwalls, sunken bioswales/rain gardens, calibrated Midwest turf, athletic fields, historic fluted acorn lampposts, benches, bike racks, blue-light emergency phones, CityBus shelters, and campus monuments/statues.
4. **Monolithic site file contention:** Parallel swarm workers cannot safely edit `campus_site.blend` or `purdue_campus_master.blend` directly without overwriting each other.

### 3.1 Target Architecture — Four Non-Colliding Modular Layers

To let a large Antigravity swarm work in parallel with zero merge conflicts, zero seam cracks, and strict visual consistency, campus environment work is partitioned into **four orthogonal layers** backed by **shared read-only Wave 0 foundations**:

1. **Wave 0 — Shared Foundations (Built, independently approved, then frozen for downstream builders):**
   - **Geospatial & Reference Pack (`research/campus_environment/`):** Single authoritative snapshot in project XY meters (`origin 40.4274, -86.9137`; `M_PER_LAT = 111040.0`, `M_PER_LON = 111412.84 * cos(radians(40.4274))`):
     - Full campus OpenStreetMap Overpass extract (roads, lanes, surfaces, cycleways, footways, plazas, parking, grass/woods/water, crossings).
     - Complete **Purdue Campus Arboretum Open Data** tree & shrub inventory (~4,000+ georeferenced records with species, habit, DBH, spread, height).
     - **Building footprint clearance mask** (`building_footprints_mask.json`) compiled from [`modular/manifest.json`](modular/manifest.json) + [`audit/official_footprints_reference.blend`](audit/official_footprints_reference.blend) so every road, walk, curb, prop, and tree automatically stays clear of all 232 buildings.
     - IndianaMap / Tippecanoe County 1 m LiDAR DEM reference metadata + curated street-level/aerial reference index per precinct (building on [`street_view_pavement_audit.md`](street_view_pavement_audit.md)).
   - **Multi-Species, Multi-LOD Foliage Library (`modular/site/libraries/campus_foliage_library.blend`):** CC0/original packed Blender Asset Browser library organized by Purdue botanical family and strict 3-tier LODs:
     - `LOD0` (25k–45k faces): Hero specimen trees framing core plazas (WALC, Bell Tower, Engineering Fountain, Memorial Mall, PMU).
     - `LOD1` (6k–15k faces, textured leaf-card clusters with translucent shading): Default campus core canopy.
     - `LOD2` (1k–3k faces): Perimeter streets, residential quarters, and Wabash River woods.
     - Species families: Mature Indiana Broadleaf (Red/White/Shumard Oak, Sycamore/London Plane, Sugar/Red Maple, Elm), Feather-Canopy Mall Trees (Honey Locust, Ginkgo, Bald Cypress), Ornamentals (Crabapple, Eastern Redbud, Serviceberry/Dogwood), Conifers (White Pine, Norway Spruce, Arborvitae/Juniper), Shrubs & Hedges, Native Rain-Garden Perennials / Bioswale Grasses, and Mulch Rings / Cast-Iron Tree Grates.
   - **Calibrated Campus Materials Library (`modular/site/libraries/campus_materials_library.blend`):** Packed, meter-scaled PBR materials using consistent campus object-space coordinates so adjacent precincts join with zero color or scale seams:
     - Fresh & weathered roadway asphalt, crack/wear variation, thermoplastic lane/crosswalk paint, green bike-lane acrylic, Third Street Purdue branding decals (Motion "P", Boilermaker Special, Bell Tower, typography).
     - Broom-finished architectural concrete (5×5 ft sawcut grid), weathered curb concrete, exposed-aggregate plaza concrete.
     - Purdue signature red clay pavers (herringbone & Flemish bond + soldier-course borders) and Indiana Bedford limestone (dressed coping & split-face seatwall veneer).
     - Vibrant calibrated Midwest turf (fixing the desaturated brown grass noted in the v1 audit), striped athletic field turf, dark hardwood mulch/rain-garden soil, gravel, Wabash River water, and riprap stone.
   - **Purdue Street Furniture & Infrastructure Kit (`modular/site/libraries/campus_props_library.blend`):** Local-origin collection instances for Purdue-authentic fixtures: historic black fluted acorn lampposts, modern LED street/pedestrian poles, black steel-slat & teak-slat benches, modular 18–24" limestone-capped seatwalls, granite/steel bollards, blue-light emergency phones, branded trash/recycling stations, U/wave bike racks, CityBus shelters, mast-arm traffic signals, pedestrian signal heads, street-name blades, campus wayfinding monoliths, storm grates, and fire hydrants.
   - **Automated Site QA Tool (`scripts/site_tools/verify_site_module.py`):** Headless Blender 5.3 checker validating clean reopen, portable `//...` relative links, zero building-footprint clipping, Z-stack compliance, instance-only foliage/props, and face/LOD budgets.

2. **Layer A — Base Terrain & Wabash River (`modular/site/terrain/campus_terrain.blend`):**
   - Continuous subgrade (`Z = -0.020 m` under flat campus pads) eliminating sky-bleed gaps between mapped polygons.
   - **Strict `Z = 0.000 m` Building-Pad Lock:** Every building footprint and core quad pad remains flush at `Z = 0.000 m` so zero buildings float or sink.
   - Smooth, realistic topographic transitions outside flat pads: Slayter Hill amphitheater slope, State Street Hill descent east of Chauncey into the Wabash River valley, Wabash River channel with realistic water & riparian banks, and upgraded bridge decks/piers/railings for the John T. Myers Pedestrian Bridge, Columbia/State St Bridge, and Harrison St Bridge.

3. **Layer B — Arterial Road Corridors & Surface Parking (`modular/site/roads/`):**
   - Built as **5 seamless corridor modules** from shared intersection anchor coordinates (preventing broken lanes or misaligned curbs at precinct edges):
     - `roads_mitch_daniels_state` (Mitch Daniels Blvd / W State St / Chauncey gateway, medians, protected cycle track, turn bays, bus pullouts)
     - `roads_stadium_northwestern` (W Stadium Ave, Northwestern Ave, Stadium Mall Dr, roundabouts & intersections)
     - `roads_central_ns` (University St, Grant St, Sheetz St, Russell St, Oval Dr)
     - `roads_west_south` (Martin Jischke Dr, MacArthur Dr, McCormick Rd, Harrison St, Wood St)
     - `roads_parking_service` (Surface parking lots with painted stalls, islands, ADA spaces, service drives, loading aprons)
   - Each road builder exports its finalized outer curb rings to `research/campus_environment/road_curbs.json` so Wave 2/3 precinct builders terminate sidewalks, lawns, and curb ramps cleanly against road edges.

4. **Layer C — 12 Non-Overlapping Campus Precincts (`modular/site/precincts/`):**
   - Strictly non-overlapping, gap-free rectangular partition of `X: [-1500, 1900]`, `Y: [-1250, 1200]` (**8.33 km²**) aligned to real campus arterial seams (`X = -700, -160, +280`; `Y = -370, -130, +90, +380`).
   - Each precinct owns `modular/site/precincts/<id>.blend`, `modular/site/precincts/build_<id>.py`, `audit/site/<id>/`, and curated renders in `finished_site/<id>/`.
   - Builds precinct hardscape (walkways, plazas, brick bands, steps, ramps, seatwalls, sunken bioswales), places georeferenced Purdue Arboretum trees/shrubs and evidence-backed rain gardens/lawns using Wave 0 collection instances, and places street furniture and local landmarks (e.g., Purdue Arch, Unfinished Block P, Neil Armstrong Statue, Boilermaker Statue, Amelia Earhart Statue, John Purdue Grave).

5. **Layer D — Master Integration (Tobin Only):**
   - [`scripts/rebuild_master_clean_53.py`](scripts/rebuild_master_clean_53.py) links every approved terrain, road, and precinct module via portable `//modular/site/...` paths into `purdue_campus_master.blend` and incrementally retires superseded legacy objects from `campus_site.blend` while preserving existing fountains (`Engineering`, `Loeb`) and cameras. Non-Tobin contributors (including `Tobin Mac` and `Rossen`) never touch `purdue_campus_master.blend`.

### 3.2 Spatial, Z-Stack & Performance Contracts

Every builder script in Waves 1–3 MUST enforce these invariants (checked automatically by `verify_site_module.py`):

| Elevation (relative to local `Z_ground`) | Layer / Feature | Rule |
| ---: | --- | --- |
| `-0.35 to -0.20 m` | Sunken bioswales & rain gardens | Recessed soil/mulch pockets framed by retaining curbs/seatwalls |
| `-0.020 m` | Continuous terrain / turf subgrade | Prevents blue-sky cracks between mapped polygons |
| `0.000 m` | Building ground plane & road gutter | Road asphalt crowns gently to `+0.025 m` at centerline |
| `+0.008 m` | Road paint & markings | Thermoplastic stripes, crosswalk bars, green bike paint, Third St graphics (zero Z-fighting) |
| `+0.015 m` | Mapped lawn parcels & athletic fields | Calibrated Midwest turf & striped sports fields |
| `+0.030 m` | Flush pedestrian walkways & plazas | Brick/concrete malls, entrance aprons, plaza inlays |
| `+0.150 m` | Raised 6-inch road curbs & curb walks | Vertical concrete curbs & medians; ramp smoothly to `0.00–0.03 m` at ADA crosswalks & building entries |
| `+0.46 to +0.61 m` | Tiered seatwalls & raised planters | 18–24" Indiana Bedford limestone coping over brick/stone veneer |

- **Building Clearance:** Load `research/campus_environment/building_footprints_mask.json`; subtract all building footprints from paved/turf geometry and keep curbs/props `≥ 0.5 m` and tree trunks `≥ 1.5–2.5 m` clear of walls so zero objects clip inside any building.
- **Boundary Clipping:** Every precinct clips all generated polygons, ribbons, and plant placements strictly inside `[min_x, max_x) × [min_y, max_y)` (shared seam lines owned by the west/south precinct) so adjacent precincts never double-place geometry or Z-fight.
- **Instancing & Budget:** All trees, shrubs, lampposts, benches, racks, bollards, and signals MUST be linked collection instances from `modular/site/libraries/` (zero duplicated mesh datablocks); static hardscape stays under `150k` faces per precinct; textures stay packed inside shared libraries with relative `//...` links.

### 3.3 Swarm Execution Waves & Role Topology

Per [`AGENT.md`](AGENT.md), spawn **Gemini** workers only (**never SOL agents**):
- **Coordinator:** Assigns modules wave-by-wave, enforces strict per-module file ownership, and rotates idle workers onto the next ready module.
- **Builders (4–6 parallel):** Each owns exactly one module (`.blend`, `build_<id>.py`, `audit/site/<id>/`). Never edits shared libraries after Wave 0, never touches building `.blend`s, and never edits `purdue_campus_master.blend`.
- **Independent Visual Reviewers (2–3 parallel):** Separate from the builder; opens the exact saved `.blend` (verifying SHA-256 + clean Blender 5.3 reopen), runs `verify_site_module.py`, compares multi-angle renders against real Purdue aerial & Street View references, and writes `audit/site/<id>/review_rNN/result.json`. Builders cannot self-approve; any score below threshold loops back for targeted fixes and a fresh independent regrade.
- **Serialized Committer (1 worker):** Runs `git pull --rebase --autostash origin master`, commits strictly scoped module files + curated renders (`finished_site/<id>/`) + updated Section 3 table row, and pushes immediately to `origin/master` so parallel workers never collide on git locks.

**Wave Order & Exit Gates:**
- **Wave 0 (Foundation Gate):** 4 parallel builders (`env_data_pack`, `lib_foliage`, `lib_materials`, `lib_props`) + 1 independent reviewer. *Exit gate:* All 4 assets independently verified **10.0/10** with swatch/turntable sheets, LOD face-count checks, and `verify_site_module.py` passing.
- **Wave 1 (Terrain & Arterial Road Spine):** 6 parallel builders (`terrain_campus_wabash` + 5 road corridors) + 2 independent reviewers. *Exit gate:* All 6 pass **≥9.5/10** with verified intersection stitching and exported `road_curbs.json`.
- **Wave 2 (Tier 1 Hero Core Precincts — 10.0/10 Target):** 4 parallel builders (`precinct_centennial_walc`, `precinct_engineering_mall`, `precinct_memorial_mall_union`, `precinct_third_street_promenade`) + 2 independent reviewers. *Exit gate:* All 4 reach independently verified **10.0/10**.
- **Wave 3 (Tier 2 & 3 Campus-Wide Precincts — ≥9.5/10 Target):** Remaining 8 precincts built and reviewed in parallel batches of 4–6 builders + 2–3 reviewers until all 8 pass **≥9.5/10**.
- **Wave 4 (Master Integration & Campus Tour QA — Tobin Only):** Update [`scripts/rebuild_master_clean_53.py`](scripts/rebuild_master_clean_53.py) to link all verified site modules, retire superseded legacy `campus_site.blend` meshes, verify cross-precinct seams & clearance across all 232 buildings, and render a full-campus aerial + street-level verification showcase.

### 3.4 Independent Visual Review Rubric (10-Point Scale)

Every site module is graded from its exact saved `.blend` using **at least 1 top-down orthophoto comparison, ≥4 eye-level pedestrian/street-view cameras, and ≥2 close-up material/junction renders** compared against real Purdue imagery:

| Criterion | Max Points | What the Reviewer Verifies |
| --- | ---: | --- |
| Geographic, GIS/OSM & Arboretum Alignment + Building Clearance | 2.0 | Exact road/walk/tree XY vs. aerial orthophotos & Arboretum data; zero building clipping |
| Roadway, Plaza & Cross-Section Realism | 2.5 | True lane/walk widths, 6" curbs, ADA ramps, crosswalks, bike lanes, brick/concrete ratios, seatwalls, bioswales |
| Vegetation Realism, Species Habit & Canopy Density | 2.0 | Realistic species/habit variety, natural scale/rotation variance, lush Midwest turf, rain-garden beds, proper LODs |
| Street Furniture, Signage & Campus Landmarks | 1.5 | Accurate Purdue acorn lampposts, benches, bike racks, blue lights, bollards, traffic signals, bus shelters, monuments |
| Material Calibration, Seamless Boundaries & Performance | 1.0 | Meter-scaled packed PBRs, zero Z-fighting, clean seam contact with roads/neighbors, LOD & instancing budgets |
| Whole-Module Photorealism & Multi-Angle Consistency | 1.0 | Reads unmistakably like actual Purdue West Lafayette across aerial, street-level, and close-up views |
| **Total** | **10.0** | **Acceptance bar: `10.0/10` for Wave 0 & Tier 1 Hero Precincts; `≥9.5/10` for Terrain, Roads & Tier 2/3 Precincts** |

**Hard Pass/Fail Gates (mandatory regardless of score):** zero building intersections/clipping, zero floating or sunken assets, zero Z-fighting, 100% portable `//...` relative links, clean headless Blender 5.3 reopen, LOD compliance, and curated proof renders saved in `finished_site/<module_id>/`.

### 3.5 Site Realism Modules & Progress Tracker

<!-- site-realism-table:start -->
| Wave | Module ID | Target Asset Path | Scope / Bounds (`X`, `Y` in campus m) | Target | Status |
| --- | --- | --- | --- | ---: | --- |
| Wave 0 | `env_data_pack` | `research/campus_environment/` | Full campus OSM, Purdue Arboretum (~4k+ plants), building clearance mask, LiDAR & Street View refs | 10.0/10 | **[10.0/10 (r02)](audit/site/env_data_pack/review_r02/result.json)** · [Gallery](finished_site/env_data_pack/) |
| Wave 0 | `lib_foliage` | `modular/site/libraries/campus_foliage_library.blend` | Multi-species LOD0/LOD1/LOD2 Purdue trees, shrubs, bioswale grasses, mulch rings & grates | 10.0/10 | **[10.0/10 (r01)](audit/site/lib_foliage/review_r01/result.json)** · [Gallery](finished_site/lib_foliage/) |
| Wave 0 | `lib_materials` | `modular/site/libraries/campus_materials_library.blend` | Calibrated meter-scaled asphalt, markings, concrete, red brick pavers, Bedford limestone, turf, water | 10.0/10 | **[10.0/10 (r01)](audit/site/lib_materials/review_r01/result.json)** · [Gallery](finished_site/lib_materials/) |
| Wave 0 | `lib_props` | `modular/site/libraries/campus_props_library.blend` | Purdue acorn lampposts, LEDs, benches, seatwalls, bollards, racks, blue lights, signals, bus shelters | 10.0/10 | **[10.0/10 (r01)](audit/site/lib_props/review_r01/result.json)** · [Gallery](finished_site/lib_props/) |
| Wave 1 | `terrain_campus_wabash` | `modular/site/terrain/campus_terrain.blend` | Full terrain subgrade (`Z=0` building pads), Slayter/State St slopes, Wabash River & 3 bridges | ≥9.5/10 | **[9.8/10 (r01)](audit/site/terrain_campus_wabash/review_r01/result.json)** · [Gallery](finished_site/terrain_campus_wabash/) |
| Wave 1 | `roads_mitch_daniels_state` | `modular/site/roads/roads_mitch_daniels_state.blend` | Mitch Daniels Blvd / W State St / Chauncey arterial corridor, medians, cycle track, crosswalks | ≥9.5/10 | **[9.7/10 (r02)](audit/site/roads_mitch_daniels_state/review_r02/result.json)** · [Gallery](finished_site/roads_mitch_daniels_state/) |
| Wave 1 | `roads_stadium_northwestern` | `modular/site/roads/roads_stadium_northwestern.blend` | W Stadium Ave, Northwestern Ave, Stadium Mall Dr, roundabouts & signalized intersections | ≥9.5/10 | **[9.7/10 (r02)](audit/site/roads_stadium_northwestern/review_r02/result.json)** · [Gallery](finished_site/roads_stadium_northwestern/) |
| Wave 1 | `roads_central_ns` | `modular/site/roads/roads_central_ns.blend` | University St, Grant St, Sheetz St, Russell St, Oval Dr corridors & intersections | ≥9.5/10 | **[9.7/10 (r01)](audit/site/roads_central_ns/review_r01/result.json)** · [Gallery](finished_site/roads_central_ns/) |
| Wave 1 | `roads_west_south` | `modular/site/roads/roads_west_south.blend` | Martin Jischke Dr, MacArthur Dr, McCormick Rd, Harrison St, Wood St corridors | ≥9.5/10 | **[9.6/10 (r02)](audit/site/roads_west_south/review_r02/result.json)** · [Gallery](finished_site/roads_west_south/) |
| Wave 1 | `roads_parking_service` | `modular/site/roads/roads_parking_service.blend` | Campus surface parking lots, painted stalls, islands, ADA spaces, service drives & loading bays | ≥9.5/10 | **[9.7/10 (r01)](audit/site/roads_parking_service/review_r01/result.json)** · [Gallery](finished_site/roads_parking_service/) |
| Wave 2 | `precinct_centennial_walc` | `modular/site/precincts/precinct_centennial_walc.blend` | `X[-160, 280] × Y[-130, 90]` — Centennial Mall, WALC forecourt, Bell Tower Plaza, Potter Quad, Wetherill | 10.0/10 | **[10.0/10 (r03)](audit/site/precinct_centennial_walc/review_r03/result.json)** · [Gallery](finished_site/precinct_centennial_walc/) |
| Wave 2 | `precinct_engineering_mall` | `modular/site/precincts/precinct_engineering_mall.blend` | `X[-160, 280] × Y[90, 380]` — Engineering Mall, Fountain Plaza, MSEE/Hovde/EE/Armstrong apron | 10.0/10 | **[10.0/10 (r02)](audit/site/precinct_engineering_mall/review_r02/result.json)** · [Gallery](finished_site/precinct_engineering_mall/) |
| Wave 2 | `precinct_memorial_mall_union` | `modular/site/precincts/precinct_memorial_mall_union.blend` | `X[-160, 280] × Y[-370, -130]` — Memorial Mall, Oval Dr, Loeb/Founders Park, PMU, Stewart, Hicks, Purdue Arch | 10.0/10 | **[10.0/10 (r02)](audit/site/precinct_memorial_mall_union/review_r02/result.json)** · [Gallery](finished_site/precinct_memorial_mall_union/) |
| Wave 2 | `precinct_third_street_promenade` | `modular/site/precincts/precinct_third_street_promenade.blend` | `X[-700, -160] × Y[-130, 90]` — Third St branded cycle track & bioswales, Krach, Lawson, Bechtel, Armory | 10.0/10 | **[10.0/10 (r01)](audit/site/precinct_third_street_promenade/review_r01/result.json)** · [Gallery](finished_site/precinct_third_street_promenade/) |
| Wave 3 | `precinct_west_academic_beering` | `modular/site/precincts/precinct_west_academic_beering.blend` | `X[-700, -160] × Y[-370, -130]` — Beering, Math, Felix Haas, Honors South, Stone/Matthews/Schleman | ≥9.5/10 | **[9.8/10 (r01)](audit/site/precinct_west_academic_beering/review_r01/result.json)** · [Gallery](finished_site/precinct_west_academic_beering/) |
| Wave 3 | `precinct_north_central_quads` | `modular/site/precincts/precinct_north_central_quads.blend` | `X[-700, -160] × Y[90, 380]` — Heine Pharmacy, Wiley Hall, Wiley Dining, Tarkington south, central lawns | ≥9.5/10 | **[9.9/10 (r01)](audit/site/precinct_north_central_quads/review_r01/result.json)** · [Gallery](finished_site/precinct_north_central_quads/) |
| Wave 3 | `precinct_north_athletics` | `modular/site/precincts/precinct_north_athletics.blend` | `X[-700, 280] × Y[380, 1200]` — Ross-Ade, Mackey Arena, Lambert, Cary Quad, athletic plazas & tailgating | ≥9.5/10 | **[9.7/10 (r01)](audit/site/precinct_north_athletics/review_r01/result.json)** · [Gallery](finished_site/precinct_north_athletics/) |
| Wave 3 | `precinct_south_campus_ag` | `modular/site/precincts/precinct_south_campus_ag.blend` | `X[-700, 280] × Y[-1250, -370]` — Krannert, Ag Admin, Lilly, Hansen, Horticulture Gardens, Vet Med, ABE | ≥9.5/10 | **[9.7/10 (r01)](audit/site/precinct_south_campus_ag/review_r01/result.json)** · [Gallery](finished_site/precinct_south_campus_ag/) |
| Wave 3 | `precinct_west_res_corec` | `modular/site/precincts/precinct_west_res_corec.blend` | `X[-1500, -700] × Y[-370, 380]` — Co-Rec, Aquatic Center, Earhart/Shreve/Hillenbrand/McCutcheon, intramurals | ≥9.5/10 | **[9.6/10 (r01)](audit/site/precinct_west_res_corec/review_r01/result.json)** · [Gallery](finished_site/precinct_west_res_corec/) |
| Wave 3 | `precinct_discovery_park` | `modular/site/precincts/precinct_discovery_park.blend` | `X[-1500, -700] × Y[-1250, -370]` — Birck, Bindley, Burton Morgan, Convergence, stormwater ponds & prairie beds | ≥9.5/10 | **[10.0/10 (r01)](audit/site/precinct_discovery_park/review_r01/result.json)** · [Gallery](finished_site/precinct_discovery_park/) |
| Wave 3 | `precinct_slayter_north_res` | `modular/site/precincts/precinct_slayter_north_res.blend` | `X[-1500, -700] × Y[380, 1200]` — Slayter Hill & Center, north intramural fields, NW residential/Greek edge | ≥9.5/10 | **[9.7/10 (r01)](audit/site/precinct_slayter_north_res/review_r01/result.json)** · [Gallery](finished_site/precinct_slayter_north_res/) |
| Wave 3 | `precinct_chauncey_riverfront` | `modular/site/precincts/precinct_chauncey_riverfront.blend` | `X[280, 1900] × Y[-1250, 1200]` — Chauncey Village, Rawls, State St Hill, Tapawingo Park, Wabash Heritage Trail | ≥9.5/10 | **[9.9/10 (r01)](audit/site/precinct_chauncey_riverfront/review_r01/result.json)** · [Gallery](finished_site/precinct_chauncey_riverfront/) |
<!-- site-realism-table:end -->
