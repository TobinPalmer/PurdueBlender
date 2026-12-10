# Master blend integration handoffs

This file is reserved for independently passing non-Tobin assets (`Tobin Mac` / `Rossen`) that need Tobin's master integration (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py` to link the renamed `detailed_world` asset and remove any superseded `massing_*` collection in `purdue_campus_master.blend`).

Building-specific uncertainty and any remaining research or quality improvements stay documented in the corresponding audit records and the [README](README.md).

## Pending Master Integration (Tobin only)

### R182 — Phi Kappa Sigma Fraternity (`phi_kappa_sigma_fid829`, renamed from `massing_phi_kappa_sigma_fid829`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r04` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/phi_kappa_sigma_fid829/second_pass/review_r04/result.json`](audit/phi_kappa_sigma_fid829/second_pass/review_r04/result.json)
- **Curated Gallery:** [`finished_buildings/phi_kappa_sigma_fid829/`](finished_buildings/phi_kappa_sigma_fid829/) (12 renders)
- **Asset Path:** [`modular/buildings/phi_kappa_sigma_fid829.blend`](modular/buildings/phi_kappa_sigma_fid829.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `57bd05da72ffb51914f442aa02dfb443725bdc29300fa9c857d73d751619fcfa` (pre-rename certified SHA-256: `4c5a5f50602b14532924dd799e259a78e5ef001905c95f1d54a587b2545c327b`)
- **Manifest Contract:** `id: "phi_kappa_sigma_fid829"`, `kind: "detailed_world"`, `scene: "Building_phi_kappa_sigma_fid829"`, `collection: "Asset_phi_kappa_sigma_fid829"`, `root: "AssetRoot_phi_kappa_sigma_fid829"`, `object_count: 69`, world bounds `X=[875.563965, 912.590698]`, `Y=[-218.82692, -178.519104]`, `Z=[0.0, 10.72]`, 5/5 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Relink `modular/buildings/phi_kappa_sigma_fid829.blend` (`Asset_phi_kappa_sigma_fid829`) in `purdue_campus_master.blend`, remove superseded `Asset_massing_phi_kappa_sigma_fid829` reference, update Section 2 alignment table link for R182, and verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`).

### R184 — Utility Plant Office Facility (`utility_plant_office_facility_e219ef5`, renamed from `massing_utility_plant_office_facility_e219ef5`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r04` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/result.json`](audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/result.json)
- **Curated Gallery:** [`finished_buildings/utility_plant_office_facility_e219ef5/`](finished_buildings/utility_plant_office_facility_e219ef5/) (12 renders)
- **Asset Path:** [`modular/buildings/utility_plant_office_facility_e219ef5.blend`](modular/buildings/utility_plant_office_facility_e219ef5.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `7d6b85d212d5c04a87ea0e239129d95c3277d6fa8d3017e4e00596787db9b3f6` (pre-rename certified SHA-256: `ff108cdf4ad527c38c758edd02a0fbf8d8de0cf0690f663e7e36776627cdb6f8`)
- **Manifest Contract:** `id: "utility_plant_office_facility_e219ef5"`, `kind: "detailed_world"`, `scene: "Building_utility_plant_office_facility_e219ef5"`, `collection: "Asset_utility_plant_office_facility_e219ef5"`, `root: "AssetRoot_utility_plant_office_facility_e219ef5"`, `object_count: 60`, world bounds `X=[95.572922, 116.757828]`, `Y=[-1064.210571, -1040.131348]`, `Z=[0.0, 10.662318]`, 25/25 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Relink `modular/buildings/utility_plant_office_facility_e219ef5.blend` (`Asset_utility_plant_office_facility_e219ef5`) in `purdue_campus_master.blend`, remove superseded `Asset_massing_utility_plant_office_facility_e219ef5` reference, update Section 2 alignment table link for R184, and verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`).

### R186 — Sigma Alpha Epsilon Fraternity (`sigma_alpha_epsilon_fid849`, renamed from `massing_sigma_alpha_epsilon_fid849`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r03` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/sigma_alpha_epsilon_fid849/second_pass/review_r03/result.json`](audit/sigma_alpha_epsilon_fid849/second_pass/review_r03/result.json)
- **Curated Gallery:** [`finished_buildings/sigma_alpha_epsilon_fid849/`](finished_buildings/sigma_alpha_epsilon_fid849/) (12 renders)
- **Asset Path:** [`modular/buildings/sigma_alpha_epsilon_fid849.blend`](modular/buildings/sigma_alpha_epsilon_fid849.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `81b700d12cee048bd7ef5f034abfb68eacdf34054c607ca126fb9135004ff559` (pre-rename certified SHA-256: `9401facfc6217de5da0173c6bf8fba98c60858c008011fd8a6086ceca1a29b0b`)
- **Manifest Contract:** `id: "sigma_alpha_epsilon_fid849"`, `kind: "detailed_world"`, `scene: "Building_sigma_alpha_epsilon_fid849"`, `collection: "Asset_sigma_alpha_epsilon_fid849"`, `root: "AssetRoot_sigma_alpha_epsilon_fid849"`, `object_count: 79`, world bounds `X=[983.325012, 1017.061157]`, `Y=[48.392395, 100.43795]`, `Z=[0.0, 12.6]`, 4/4 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Relink `modular/buildings/sigma_alpha_epsilon_fid849.blend` (`Asset_sigma_alpha_epsilon_fid849`) in `purdue_campus_master.blend`, remove superseded `Asset_massing_sigma_alpha_epsilon_fid849` reference, update Section 2 alignment table link for R186, and verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`).

### R178 — Beta Theta Pi Fraternity (`beta_theta_pi_fid826`, renamed from `massing_beta_theta_pi_fid826`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r04` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/beta_theta_pi_fid826/second_pass/review_r04/result.json`](audit/beta_theta_pi_fid826/second_pass/review_r04/result.json)
- **Curated Gallery:** [`finished_buildings/beta_theta_pi_fid826/`](finished_buildings/beta_theta_pi_fid826/) (12 renders)
- **Asset Path:** [`modular/buildings/beta_theta_pi_fid826.blend`](modular/buildings/beta_theta_pi_fid826.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `d69c4a27a62e6e1a95b2817221bdbeeba80f64eb2ed2c9c4c0f25bbed7223551` (pre-rename certified SHA-256: `f318e9bea6bae558311d805895136183b7fff4d18a2ae11d2007710b73deb339`)
- **Manifest Contract:** `id: "beta_theta_pi_fid826"`, `kind: "detailed_world"`, `scene: "Building_beta_theta_pi_fid826"`, `collection: "Asset_beta_theta_pi_fid826"`, `root: "AssetRoot_beta_theta_pi_fid826"`, `object_count: 74`, world bounds `X=[805.953613, 827.34021]`, `Y=[-417.74472, -375.297028]`, `Z=[-0.12, 15.0]`, 8/8 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Relink `modular/buildings/beta_theta_pi_fid826.blend` (`Asset_beta_theta_pi_fid826`) in `purdue_campus_master.blend`, remove superseded `Asset_massing_beta_theta_pi_fid826` reference, update Section 2 alignment table link for R178, and verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`).

### R188 — First Street Towers, West (`first_street_towers_west_fstw_b6c3bbe`, renamed from `massing_first_street_towers_west_fstw_b6c3bbe`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r03` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/first_street_towers_west_fstw_b6c3bbe/second_pass/review_r03/result.json`](audit/first_street_towers_west_fstw_b6c3bbe/second_pass/review_r03/result.json)
- **Curated Gallery:** [`finished_buildings/first_street_towers_west_fstw_b6c3bbe/`](finished_buildings/first_street_towers_west_fstw_b6c3bbe/) (12 renders)
- **Asset Path:** [`modular/buildings/first_street_towers_west_fstw_b6c3bbe.blend`](modular/buildings/first_street_towers_west_fstw_b6c3bbe.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `2abcd077ef781d17bf82e5c441f53f844764f1dc2aa0690e83fe7ed67b43d267` (pre-rename certified SHA-256: `e2613054500111348a402d74bd3365739dbf0a6fb671f2d58dc73fc3a7f47eef`)
- **Manifest Contract:** `id: "first_street_towers_west_fstw_b6c3bbe"`, `kind: "detailed_world"`, `scene: "Building_first_street_towers_west_fstw_b6c3bbe"`, `collection: "Asset_first_street_towers_west_fstw_b6c3bbe"`, `root: "AssetRoot_first_street_towers_west_fstw_b6c3bbe"`, `object_count: 298`, world bounds `X=[-1005.016724, -967.534607]`, `Y=[-316.804626, -242.270599]`, `Z=[-0.1, 23.996]`, 14/14 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Relink `modular/buildings/first_street_towers_west_fstw_b6c3bbe.blend` (`Asset_first_street_towers_west_fstw_b6c3bbe`) in `purdue_campus_master.blend`, remove superseded `Asset_massing_first_street_towers_west_fstw_b6c3bbe` reference, update Section 2 alignment table link for R188, and verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`).

### R192 — SAMARA (John and Catherine Christian House) (`samara_f6b8e61`, renamed from `massing_samara_f6b8e61`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/samara_f6b8e61/second_pass/review_r02/result.json`](audit/samara_f6b8e61/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/samara_f6b8e61/`](finished_buildings/samara_f6b8e61/) (12 renders)
- **Asset Path:** [`modular/buildings/samara_f6b8e61.blend`](modular/buildings/samara_f6b8e61.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `3cc2b7c69b5cc5b1e8c275cd7be55f8452815219009518f1ef542d71dae23a82` (pre-rename certified SHA-256: `3c43d7a50b47ee1547dead84fe27776465682f249e357806887296aa55cd211f`)
- **Manifest Contract:** `id: "samara_f6b8e61"`, `kind: "detailed_world"`, `scene: "Building_samara_f6b8e61"`, `collection: "Asset_samara_f6b8e61"`, `object_count: 24`, world bounds `X=[-261.922607, -233.463974]`, `Y=[1227.950195, 1254.812134]`, `Z=[0.0, 5.195]`, 22/22 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Relink `modular/buildings/samara_f6b8e61.blend` (`Asset_samara_f6b8e61`) in `purdue_campus_master.blend`, remove superseded `Asset_massing_samara_f6b8e61` reference, update Section 2 alignment table link for R192, and verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`).

### R196 — Faith West Community Center (`faith_west_community_center_84aa829`, renamed from `massing_faith_west_community_center_84aa829`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r03` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/faith_west_community_center_84aa829/second_pass/review_r03/result.json`](audit/faith_west_community_center_84aa829/second_pass/review_r03/result.json)
- **Curated Gallery:** [`finished_buildings/faith_west_community_center_84aa829/`](finished_buildings/faith_west_community_center_84aa829/) (12 renders)
- **Asset Path:** [`modular/buildings/faith_west_community_center_84aa829.blend`](modular/buildings/faith_west_community_center_84aa829.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `75bb9adb74ccf42c1ae317e65c5cb7e7320911a966283fa6642db84b9dc50cd1` (pre-rename certified SHA-256: `403019e4725ce4a38b61be09cbbb4bffef0ff1a0d13db089d1c5942cc332e183`)
- **Manifest Contract:** `id: "faith_west_community_center_84aa829"`, `kind: "detailed_world"`, `scene: "Building_faith_west_community_center_84aa829"`, `collection: "Asset_faith_west_community_center_84aa829"`, `root: "AssetRoot_faith_west_community_center_84aa829"`, `object_count: 135`, world bounds `X=[-701.71405, -634.425049]`, `Y=[2139.630127, 2225.858398]`, `Z=[0.0, 15.88]`, 12/12 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Relink `modular/buildings/faith_west_community_center_84aa829.blend` (`Asset_faith_west_community_center_84aa829`) in `purdue_campus_master.blend`, remove superseded `Asset_massing_faith_west_community_center_84aa829` reference, update Section 2 alignment table link for R196, and verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`).

### R190 — McCutcheon Hall (`mccutcheon_hall`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/mccutcheon_hall/second_pass/review_r02/result.json`](audit/mccutcheon_hall/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/mccutcheon_hall/`](finished_buildings/mccutcheon_hall/) (12 renders)
- **Asset Path:** [`modular/buildings/mccutcheon_hall.blend`](modular/buildings/mccutcheon_hall.blend) (no `massing_` prefix; verified 0 `massing` datablocks)
- **Verified Asset SHA-256:** `68fc1d252cc9a91f39cee4860e772620f93afdb94c22ea8c31a5926bb59b2eca`
- **Manifest Contract:** `id: "mccutcheon_hall"`, `kind: "detailed"` (local coordinates), `scene: "Building_mccutcheon_hall"`, `collection: "Asset_mccutcheon_hall"`, `root: "AssetRoot_mccutcheon_hall"`, `object_count: 97`, local bounds `X=[-37.743904, 33.692486]`, `Y=[-43.910091, 42.608089]`, `Z=[-0.03, 25.950001]`, 23/23 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Re-verify linked `modular/buildings/mccutcheon_hall.blend` (`Asset_mccutcheon_hall`) placement & fresh-open in `purdue_campus_master.blend` (note solar screen & entrances corrected 180° to true West McCutcheon Dr orientation — confirm master placement marker rotation/alignment and update Section 2 alignment table for R190 via `scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`).

### R200 — Alpha Phi Sorority (`house_301841331_735e92f`, renamed from `massing_house_301841331_735e92f`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/house_301841331_735e92f/second_pass/review_r02/result.json`](audit/house_301841331_735e92f/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/house_301841331_735e92f/`](finished_buildings/house_301841331_735e92f/) (12 renders)
- **Asset Path:** [`modular/buildings/house_301841331_735e92f.blend`](modular/buildings/house_301841331_735e92f.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `47e2123cf52ec30ca68f29af1cc758bb83647bfcee8dccdf8f01c534d8085c56` (pre-rename certified SHA-256: `33b4ffed8c471f0f958c1a552bcb1bfd75172007c3c3e0a0f1774c9c53966a55`)
- **Manifest Contract:** `id: "house_301841331_735e92f"`, `kind: "detailed_world"`, `scene: "Building_house_301841331_735e92f"`, `collection: "Asset_house_301841331_735e92f"`, `root: "AssetRoot_house_301841331_735e92f"`, `object_count: 96`, world bounds `X=[-1138.119873, -1094.398193]`, `Y=[750.414307, 781.849548]`, `Z=[-0.1, 14.84]`, 12/12 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Relink `modular/buildings/house_301841331_735e92f.blend` (`Asset_house_301841331_735e92f`) in `purdue_campus_master.blend`, remove superseded `Asset_massing_house_301841331_735e92f` reference, update Section 2 alignment table link for R200, and verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`).

### R202 — Alpha Chi Omega Sorority (`alpha_chi_omega_fid765`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/alpha_chi_omega_fid765/second_pass/review_r02/result.json`](audit/alpha_chi_omega_fid765/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/alpha_chi_omega_fid765/`](finished_buildings/alpha_chi_omega_fid765/) (12 renders)
- **Asset Path:** [`modular/buildings/alpha_chi_omega_fid765.blend`](modular/buildings/alpha_chi_omega_fid765.blend) (no `massing_` prefix; verified 0 `massing` datablocks)
- **Verified Asset SHA-256:** `409a6c9da2448c77ea2bb5dfbaf0f8b898a8e6233bbe082c901c22e386d98c23`
- **Manifest Contract:** `id: "alpha_chi_omega_fid765"`, `kind: "detailed"` (local coordinates), `scene: "Building_alpha_chi_omega_fid765"`, `collection: "Asset_alpha_chi_omega_fid765"`, `root: "AssetRoot_alpha_chi_omega_fid765"`, `object_count: 71`, local bounds `X=[-17.235458, 19.883476]`, `Y=[-20.04142, 17.105021]`, `Z=[0.0, 12.14]`, 12/12 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Re-verify linked `modular/buildings/alpha_chi_omega_fid765.blend` (`Asset_alpha_chi_omega_fid765`) placement & fresh-open in `purdue_campus_master.blend`, and update Section 2 alignment table for R202 (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`).

### R194 — Delta Delta Delta Sorority (`house_301841333_affe21e`, renamed from `massing_house_301841333_affe21e`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/house_301841333_affe21e/second_pass/review_r02/result.json`](audit/house_301841333_affe21e/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/house_301841333_affe21e/`](finished_buildings/house_301841333_affe21e/) (12 renders)
- **Asset Path:** [`modular/buildings/house_301841333_affe21e.blend`](modular/buildings/house_301841333_affe21e.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `7416e2b2cccd42054b9907e2eaf6c817877da953bf61a9eae2865ab8ab106e67` (pre-rename certified SHA-256: `e79634be43bf7265be8dc7d6cf73069de8ce0e14357e8bf6478d6f961b92588f`)
- **Manifest Contract:** `id: "house_301841333_affe21e"`, `kind: "detailed"` (local coordinates), `scene: "Building_house_301841333_affe21e"`, `collection: "Asset_house_301841333_affe21e"`, `root: "AssetRoot_house_301841333_affe21e"`, `object_count: 57`, local bounds `X=[-29.728266, 30.000635]`, `Y=[-18.229616, 16.40328]`, `Z=[0.0, 11.53]`, 4/4 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Relink `modular/buildings/house_301841333_affe21e.blend` (`Asset_house_301841333_affe21e`) onto the `Placement_house_301841333_affe21e` marker in `purdue_campus_master.blend`, remove superseded `Asset_massing_house_301841333_affe21e` reference, update Section 2 alignment table link for R194, and verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`).

### R198 — Redeemer Lutheran Church (`redeemer_lutheran_church_2e5ce2f`, renamed from `massing_redeemer_lutheran_church_2e5ce2f`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r03` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/redeemer_lutheran_church_2e5ce2f/second_pass/review_r03/result.json`](audit/redeemer_lutheran_church_2e5ce2f/second_pass/review_r03/result.json)
- **Curated Gallery:** [`finished_buildings/redeemer_lutheran_church_2e5ce2f/`](finished_buildings/redeemer_lutheran_church_2e5ce2f/) (12 renders)
- **Asset Path:** [`modular/buildings/redeemer_lutheran_church_2e5ce2f.blend`](modular/buildings/redeemer_lutheran_church_2e5ce2f.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `1e6d602efffcf818c9ae87fa31acad48f14c7a40db8dfa0f26b3b275d2641c97` (pre-rename certified SHA-256: `57776b7cbc6099c808405f7eac9fa80213cec77aca1b7307d77e223b1480c199`)
- **Manifest Contract:** `id: "redeemer_lutheran_church_2e5ce2f"`, `kind: "detailed_world"` (world coordinates), `scene: "Building_redeemer_lutheran_church_2e5ce2f"`, `collection: "Asset_redeemer_lutheran_church_2e5ce2f"`, `root: "AssetRoot_redeemer_lutheran_church_2e5ce2f"`, `object_count: 26`, world bounds `X=[-25.970612, 7.294704]`, `Y=[2065.107666, 2112.908447]`, `Z=[-0.024665, 8.175928]`, 5/5 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Relink `modular/buildings/redeemer_lutheran_church_2e5ce2f.blend` (`Asset_redeemer_lutheran_church_2e5ce2f`) in `purdue_campus_master.blend` (replacing superseded `Asset_massing_redeemer_lutheran_church_2e5ce2f`), verify placement & fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R198.

### R204 — Chi Psi Fraternity Lodge (`chi_psi`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/chi_psi/second_pass/review_r02/result.json`](audit/chi_psi/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/chi_psi/`](finished_buildings/chi_psi/) (12 renders)
- **Asset Path:** [`modular/buildings/chi_psi.blend`](modular/buildings/chi_psi.blend) (no `massing_` prefix; verified 0 `massing` datablocks)
- **Verified Asset SHA-256:** `6d79fe5039b01d45b8ec5302fca46b99ff0b9a49c47c2d130641d956df29ba4a`
- **Manifest Contract:** `id: "chi_psi"`, `kind: "detailed"` (local coordinates, `placement_origin_xy_m: [-923.833154, 794.711836]`), `scene: "Building_chi_psi"`, `collection: "Asset_chi_psi"`, `object_count: 37`, local bounds `X=[-14.431238, 17.854576]`, `Y=[-16.485882, 15.765306]`, `Z=[0.0, 10.874]`, 16/16 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Re-verify linked `modular/buildings/chi_psi.blend` (`Asset_chi_psi`) placement & fresh-open in `purdue_campus_master.blend`, and update Section 2 alignment status for R204 (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`).

### R208 — Convergence Center for Innovation and Collaboration (`convergence_center`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/convergence_center/second_pass/review_r02/result.json`](audit/convergence_center/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/convergence_center/`](finished_buildings/convergence_center/) (12 renders)
- **Asset Path:** [`modular/buildings/convergence_center.blend`](modular/buildings/convergence_center.blend) (no `massing_` prefix; verified 0 `massing` datablocks)
- **Verified Asset SHA-256:** `5fd681c7b63f6aa06d25603db4a827fd7b276d12f89fec9c9f1a3b988533eb25`
- **Manifest Contract:** `id: "convergence_center"`, `kind: "detailed"` (local coordinates, `placement_origin_xy_m: [-1131.698568664057, -405.52500592356535]`), `scene: "Scene"`, `collection: "Asset_convergence_center"`, `root: "AssetRoot_convergence_center"`, `object_count: 89`, local bounds `X=[-20.4, 23.65]`, `Y=[-51.5, 44.400002]`, `Z=[0.0, 23.450001]`, 30/30 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Re-verify linked `modular/buildings/convergence_center.blend` (`Asset_convergence_center`) placement & fresh-open in `purdue_campus_master.blend`, and update Section 2 alignment status for R208 (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`).

### R216 — Purdue University Evans Scholars House (`house_301841610_b6ad6ed`, renamed from `massing_house_301841610_b6ad6ed`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/house_301841610_b6ad6ed/second_pass/review_r02/result.json`](audit/house_301841610_b6ad6ed/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/house_301841610_b6ad6ed/`](finished_buildings/house_301841610_b6ad6ed/) (12 renders)
- **Asset Path:** [`modular/buildings/house_301841610_b6ad6ed.blend`](modular/buildings/house_301841610_b6ad6ed.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `5bfb0872f2428d38ed3e0ea617f779f143a5508cd70d7b6e029c5d189694e07d` (pre-rename certified SHA-256: `b9f6f88681d1f1d09b951bc67fa5bf9c4a86c39a297345b0c99a344ecb69a49d`)
- **Manifest Contract:** `id: "house_301841610_b6ad6ed"`, `kind: "detailed"` (local coordinates, `placement_origin_xy_m: [-811.9594174329835, 865.1373550740957]`), `scene: "Building_house_301841610_b6ad6ed"`, `collection: "Asset_house_301841610_b6ad6ed"`, `root: "AssetRoot_house_301841610_b6ad6ed"`, `object_count: 53`, local bounds `X=[-27.783716, 28.296305]`, `Y=[-20.056845, 21.187723]`, `Z=[0.0, 11.78]`, 6/6 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Relink `modular/buildings/house_301841610_b6ad6ed.blend` (`Asset_house_301841610_b6ad6ed`) onto the `Placement_house_301841610_b6ad6ed` marker in `purdue_campus_master.blend` (replacing superseded `Asset_massing_house_301841610_b6ad6ed`), verify placement & fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R216.

### R206 — Fairway Cooperative / Beta Upsilon Chi (`fairway_cooperative_2101b77`, renamed from `massing_fairway_cooperative_2101b77`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/fairway_cooperative_2101b77/second_pass/review_r02/result.json`](audit/fairway_cooperative_2101b77/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/fairway_cooperative_2101b77/`](finished_buildings/fairway_cooperative_2101b77/) (12 renders)
- **Asset Path:** [`modular/buildings/fairway_cooperative_2101b77.blend`](modular/buildings/fairway_cooperative_2101b77.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `2621ec1b20a182c3e4fb20045491a297598ebf6d742305c4de91704ae7198dfc` (pre-rename certified SHA-256: `fcda1194f84329b21352c17adf5c65e332aad5a713274c0400fa0f0e361951f2`)
- **Manifest Contract:** `id: "fairway_cooperative_2101b77"`, `kind: "detailed_world"` (world coordinates), `scene: "Building_fairway_cooperative_2101b77"`, `collection: "Asset_fairway_cooperative_2101b77"`, `root: "AssetRoot_fairway_cooperative_2101b77"`, `object_count: 81`, world bounds `X=[-1151.555298, -1116.710449]`, `Y=[488.032288, 533.537842]`, `Z=[0.0, 13.79]`, 11/11 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Relink `modular/buildings/fairway_cooperative_2101b77.blend` (`Asset_fairway_cooperative_2101b77`) in `purdue_campus_master.blend` (replacing superseded `Asset_massing_fairway_cooperative_2101b77`), verify placement & fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R206.

### R214 — Alpha Omicron Pi Sorority — Phi Upsilon Chapter (`house_970455277_a3fb72a`, renamed from `massing_house_970455277_a3fb72a`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r03` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/house_970455277_a3fb72a/second_pass/review_r03/result.json`](audit/house_970455277_a3fb72a/second_pass/review_r03/result.json)
- **Curated Gallery:** [`finished_buildings/house_970455277_a3fb72a/`](finished_buildings/house_970455277_a3fb72a/) (12 renders)
- **Asset Path:** [`modular/buildings/house_970455277_a3fb72a.blend`](modular/buildings/house_970455277_a3fb72a.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `e6d82aeb612050ed4614a1f8788e96304a44f4a61426ddd2c8e7ea6c9fe0e551` (pre-rename certified SHA-256: `6c11b22eb3ecc6bedf654b1748ea069f188133f220f062c14f7231972806b3f9`)
- **Manifest Contract:** `id: "house_970455277_a3fb72a"`, `kind: "detailed"` (local coordinates, current manifest `placement_origin_xy_m: [308.7021179199219, -719.9722595214844]`), `scene: "Building_house_970455277_a3fb72a"`, `collection: "Asset_house_970455277_a3fb72a"`, `root: "AssetRoot_house_970455277_a3fb72a"`, `object_count: 70`, local bounds `X=[-13.23, 17.200001]`, `Y=[-19.299999, 17.468]`, `Z=[-0.03, 15.57]`, 15/15 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration & Location Conflict Resolution Needed (Tobin only):**
  - **Relocate marker `33.6 m` south:** Move `Placement_house_970455277_a3fb72a` (replacing superseded `Asset_massing_house_970455277_a3fb72a`) from legacy OSM Way `970455277` `(308.7, -720.0)` to **`(307.5, -753.6)`** (true 242 S. Grant St Krittenbrink Architecture / Purdue GIS `FID 929` `PR88` / OSM Way `970455222` footprint).
  - **Exclude/replace overlapping massing:** Exclude/replace `massing_house_970455222_90fa014` in `purdue_campus_master.blend` during master sync so it does not collide with `Asset_house_970455277_a3fb72a` at `(307.5, -753.6)`.
  - Verify placement & fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`) and update Section 2 alignment status for R214.

### R212 — Gamma Phi Beta Sorority — Delta Iota Chapter (`gamma_phi_beta`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/gamma_phi_beta/second_pass/review_r02/result.json`](audit/gamma_phi_beta/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/gamma_phi_beta/`](finished_buildings/gamma_phi_beta/) (12 renders)
- **Asset Path:** [`modular/buildings/gamma_phi_beta.blend`](modular/buildings/gamma_phi_beta.blend) (no `massing_` prefix)
- **Verified Asset SHA-256:** `b9e3accb8cf3daf3a82139863117dfee8b8a202f549ad2c6af15b3ae45a7df94`
- **Manifest Contract:** `id: "gamma_phi_beta"`, `kind: "detailed"` (local coordinates, `placement_origin_xy_m: [-1030.3176174569167, 706.9364654213132]`), `scene: "Building_gamma_phi_beta"`, `collection: "Asset_gamma_phi_beta"`, `root: "AssetRoot_gamma_phi_beta"`, `object_count: 69`, local bounds `X=[-17.251398, 17.255207]`, `Y=[-21.053003, 21.785364]`, `Z=[-0.32, 12.58]`, 12/12 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Re-link/refresh `Asset_gamma_phi_beta` in `purdue_campus_master.blend` at `Placement_gamma_phi_beta` (`(-1030.32, 706.94)` / Purdue GIS `FID 759` 810 David Ross Rd), verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R212.

### R136 — Henni's Hair Shop (`henni_s_hair_shop_57f732b`, renamed from `massing_henni_s_hair_shop_57f732b`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/henni_s_hair_shop_57f732b/second_pass/review_r02/result.json`](audit/henni_s_hair_shop_57f732b/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/henni_s_hair_shop_57f732b/`](finished_buildings/henni_s_hair_shop_57f732b/) (12 renders)
- **Asset Path:** [`modular/buildings/henni_s_hair_shop_57f732b.blend`](modular/buildings/henni_s_hair_shop_57f732b.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `fc3a3e79c8a57d4c93f1c5ab422238366940e35a42488c04f5ee65a3dc5f3059` (pre-rename certified SHA-256: `3fee19b4ee1f54e11769711baa72a2d167bddc8df62244bb4be391dfd8815f2f`)
- **Manifest Contract:** `id: "henni_s_hair_shop_57f732b"`, `kind: "detailed_world"` (campus world coordinates, identity transform `(0,0,0)` on OSM `way/116427257`), `scene: "Building_henni_s_hair_shop_57f732b"`, `collection: "Asset_henni_s_hair_shop_57f732b"`, `root: "AssetRoot_henni_s_hair_shop_57f732b"`, `object_count: 23`, world bounds `X=[462.097473, 475.714508]`, `Y=[-309.901672, -302.482605]`, `Z=[0.0, 9.638441]`, 23/23 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Replace superseded `Asset_massing_henni_s_hair_shop_57f732b` with `Asset_henni_s_hair_shop_57f732b` in `purdue_campus_master.blend` (world-coordinate identity placement at 121 Northwestern Ave), verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R136.

### R132 — Purdue Drug Discovery Facility (`DRUG`) (`purdue_drug_discovery_facility_fc72a4a`, renamed from `massing_purdue_drug_discovery_facility_fc72a4a`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/purdue_drug_discovery_facility_fc72a4a/second_pass/review_r02/result.json`](audit/purdue_drug_discovery_facility_fc72a4a/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/purdue_drug_discovery_facility_fc72a4a/`](finished_buildings/purdue_drug_discovery_facility_fc72a4a/) (12 renders)
- **Asset Path:** [`modular/buildings/purdue_drug_discovery_facility_fc72a4a.blend`](modular/buildings/purdue_drug_discovery_facility_fc72a4a.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `b6649adad9f6e325f10de587239dcb4b4769caf7c4c2d06503bccb3c0af8d4f9` (pre-rename certified SHA-256: `32228744da1e7bd7b10d6e101a0e650f51de269bbc879f9f9c2f4ddf1f49d4ba`)
- **Manifest Contract:** `id: "purdue_drug_discovery_facility_fc72a4a"`, `kind: "detailed"` (local coordinates, `placement_origin_xy_m: [-325.6112823486328, -622.8134460449219]`), `scene: "Building_purdue_drug_discovery_facility_fc72a4a"`, `collection: "Asset_purdue_drug_discovery_facility_fc72a4a"`, `root: "AssetRoot_purdue_drug_discovery_facility_fc72a4a"`, `object_count: 87`, local bounds `X=[-22.570339, 20.611931]`, `Y=[-26.230316, 25.315695]`, `Z=[0.0, 20.280001]`, 4/4 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Link `Asset_purdue_drug_discovery_facility_fc72a4a` in `purdue_campus_master.blend` at `Placement_purdue_drug_discovery_facility_fc72a4a` (`(-325.61, -622.81)` / 720 Clinic Dr), replacing superseded `Asset_massing_purdue_drug_discovery_facility_fc72a4a` (and any legacy `purdue_drug_discovery_facility` placeholder if present), verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R132.

### R138 — Ray W. Herrick Laboratories (`HLAB`) (`ray_w_herrick_laboratories`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/ray_w_herrick_laboratories/second_pass/review_r02/result.json`](audit/ray_w_herrick_laboratories/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/ray_w_herrick_laboratories/`](finished_buildings/ray_w_herrick_laboratories/) (12 renders)
- **Asset Path:** [`modular/buildings/ray_w_herrick_laboratories.blend`](modular/buildings/ray_w_herrick_laboratories.blend) (no `massing_` prefix)
- **Verified Asset SHA-256:** `ad06bd364f751862130df3a398a1d810d1068c0360400e8dc3eba4504af3b871`
- **Manifest Contract:** `id: "ray_w_herrick_laboratories"`, `kind: "detailed"` (local coordinates, `placement_origin_xy_m: [-531.9590659304099, -569.0631943790936]`), `scene: "Scene"`, `collection: "Asset_ray_w_herrick_laboratories"`, `root: "AssetRoot_ray_w_herrick_laboratories"`, `object_count: 56`, local bounds `X=[-23.16, 23.16]`, `Y=[-39.030003, 39.030003]`, `Z=[0.0, 16.67]`, 6/6 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Re-link/refresh `Asset_ray_w_herrick_laboratories` in `purdue_campus_master.blend` at `Placement_ray_w_herrick_laboratories` (`(-531.96, -569.06)` / Purdue GIS `FID 878` 177 S. Russell St), verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R138.

### R144 — Wood Street Parking Garage (`PGW`) (`wood_street_garage_pgw_2fa056e`, renamed from `massing_wood_street_garage_pgw_2fa056e`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/wood_street_garage_pgw_2fa056e/second_pass/review_r02/result.json`](audit/wood_street_garage_pgw_2fa056e/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/wood_street_garage_pgw_2fa056e/`](finished_buildings/wood_street_garage_pgw_2fa056e/) (12 renders)
- **Asset Path:** [`modular/buildings/wood_street_garage_pgw_2fa056e.blend`](modular/buildings/wood_street_garage_pgw_2fa056e.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `1bee0b6f720acf369beae759f5e900edf71851edac51ea4bfd74424c0d561c88` (pre-rename certified SHA-256: `dfb9a3c1d2f0c614663c8ac321bb300647728320843e8e416ff6f8f68fc1aa66`)
- **Manifest Contract:** `id: "wood_street_garage_pgw_2fa056e"`, `kind: "detailed"` (local coordinates, `placement_origin_xy_m: [313.53060833992083, -503.85230334816924]`), `scene: "Building_wood_street_garage_pgw_2fa056e"`, `collection: "Asset_wood_street_garage_pgw_2fa056e"`, `root: "AssetRoot_wood_street_garage_pgw_2fa056e"`, `object_count: 131`, local bounds `X=[-19.392759, 19.418941]`, `Y=[-60.446911, 60.456734]`, `Z=[0.0, 27.950001]`, 7/7 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Link `Asset_wood_street_garage_pgw_2fa056e` in `purdue_campus_master.blend` at `Placement_wood_street_garage_pgw_2fa056e` (`(313.53, -503.85)` / Purdue GIS `FID 254` 120 S. Grant St), replacing superseded `Asset_massing_wood_street_garage_pgw_2fa056e` (and any legacy `wood_street_garage_pgw` placeholder if present), verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R144.

### R134 — Martin C. Jischke Hall of Biomedical Engineering (`MJIS`) (`martin_c_jischke_hall_of_biomedical_engineering_1a34d6a`, renamed from `massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/martin_c_jischke_hall_of_biomedical_engineering_1a34d6a/second_pass/review_r02/result.json`](audit/martin_c_jischke_hall_of_biomedical_engineering_1a34d6a/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/martin_c_jischke_hall_of_biomedical_engineering_1a34d6a/`](finished_buildings/martin_c_jischke_hall_of_biomedical_engineering_1a34d6a/) (12 renders)
- **Asset Path:** [`modular/buildings/martin_c_jischke_hall_of_biomedical_engineering_1a34d6a.blend`](modular/buildings/martin_c_jischke_hall_of_biomedical_engineering_1a34d6a.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `e782763fa17583c5b4d9c9cd6da3b577ea52946828e8bcc6ec58b30561b596f0` (pre-rename certified SHA-256: `875dead8d014f90447e3e8f8fe38f06a0c60e2753bfa1e4ad6a5ec6378e35a2d`)
- **Manifest Contract:** `id: "martin_c_jischke_hall_of_biomedical_engineering_1a34d6a"`, `kind: "detailed_world"` (campus world coordinates, identity transform `(0,0,0)` on Purdue GIS `FID 407`), `scene: "Building_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a"`, `collection: "Asset_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a"`, `root: "AssetRoot"`, `object_count: 54`, world bounds `X=[-657.415222, -569.995178]`, `Y=[-610.40686, -549.96814]`, `Z=[-0.197828, 19.950001]`, 15/15 packed RGBA textures, 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Replace superseded `Asset_massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a` with `Asset_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a` in `purdue_campus_master.blend` (world-coordinate identity placement at 206 S. Martin Jischke Dr), verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R134.

### R140 — Ross-Ade Stadium (`STDM`, `ross_ade`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r03` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/ross_ade/second_pass/review_r03/result.json`](audit/ross_ade/second_pass/review_r03/result.json)
- **Curated Gallery:** [`finished_buildings/ross_ade/`](finished_buildings/ross_ade/) (12 renders)
- **Asset Path:** [`modular/buildings/ross_ade.blend`](modular/buildings/ross_ade.blend)
- **Verified Asset SHA-256:** `1e8e7d42505f0392dfa344d9b1c10a4815edbe57fd0f3139edb2581e6ece600e` (no `massing_` prefix; 0 `massing` datablocks)
- **Manifest Contract:** `id: "ross_ade"`, `kind: "detailed"` (`local_coordinates: true`, preserved `placement_origin_xy_m: [-403.20001220703125, 805.2000122070312]`, `+15.19°` CCW stadium orientation), `scene: "Building_ross_ade"`, `collection: "Asset_ross_ade"`, `root: "AssetRoot_ross_ade"`, `object_count: 76` (12 batched meshes + 63 ray-invisible AREA lights + root), local bounds `X=[-131.679169, 128.18219]`, `Y=[-152.843109, 132.826233]`, `Z=[0.0, 46.540001]`, world bounds `X=[-534.879181, -275.017822]`, `Y=[652.356903, 938.026245]`, `Z=[0.0, 46.540001]`, 17/17 packed RGBA textures (`//textures/RA_*.png`), 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Relink/refresh `Asset_ross_ade` in `purdue_campus_master.blend` at preserved local-coordinate placement `(-403.200012, 805.200012, 0.0)`, exclude the 12 overlapping legacy OSM sub-footprint `massing_house_*` assets documented in [`research/second_pass/buildings/ross_ade/README.md`](research/second_pass/buildings/ross_ade/README.md) §1.3 (`massing_house_1095763307_9bc177c`, `massing_house_1095763308_1207499`, `massing_house_1095763309_5a378e2`, `massing_house_1095763310_0819a80`, `massing_house_1095763311_e597f1c`, `massing_house_1095763312_0b46f63`, `massing_house_1095763313_928099c`, `massing_house_1095763314_3ae3005`, `massing_house_1095763315_77ff7a6`, `massing_house_1122575972_943bd44`, `massing_house_1193765873_b32830c`, and `massing_house_301840194_9aa9f0c`), verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R140.

### R148 — National Soil Erosion Research Laboratory (`SOIL` / USDA-ARS `NSERL`, `national_soil_erosion_laboratory`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/national_soil_erosion_laboratory/second_pass/review_r02/result.json`](audit/national_soil_erosion_laboratory/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/national_soil_erosion_laboratory/`](finished_buildings/national_soil_erosion_laboratory/) (12 renders)
- **Asset Path:** [`modular/buildings/national_soil_erosion_laboratory.blend`](modular/buildings/national_soil_erosion_laboratory.blend)
- **Verified Asset SHA-256:** `ac46ea3c5781ef34386670dee5acb50ff78cfe69d8d68544eb3670db3e1950dc` (no `massing_` prefix; 0 `massing` datablocks)
- **Manifest Contract:** `id: "national_soil_erosion_laboratory"`, `kind: "detailed"` (`local_coordinates: true`, preserved `placement_origin_xy_m: [-548.283, -674.398]` on Purdue GIS `FID 242`), `scene: "Scene"`, `collection: "Asset_national_soil_erosion_laboratory"`, `root: "AssetRoot"`, `object_count: 33` (7 semantic meshes + 25 camera-invisible AREA lights + root), local bounds `X=[-32.460178, 32.464401]`, `Y=[-25.586922, 25.586733]`, `Z=[0.0, 13.1]`, world bounds `X=[-580.743178, -515.818599]`, `Y=[-699.984922, -648.811267]`, `Z=[0.0, 13.1]`, 4/4 packed RGBA textures (`//textures/nserl_*.png`), 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Relink/refresh `Asset_national_soil_erosion_laboratory` in `purdue_campus_master.blend` at preserved local-coordinate placement `(-548.283, -674.398, 0.0)`, verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R148.

### R150 — Chauncey Cooperative (`chauncey_cooperative_fid805`, renamed from `massing_chauncey_cooperative_fid805`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/chauncey_cooperative_fid805/second_pass/review_r02/result.json`](audit/chauncey_cooperative_fid805/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/chauncey_cooperative_fid805/`](finished_buildings/chauncey_cooperative_fid805/) (12 renders)
- **Asset Path:** [`modular/buildings/chauncey_cooperative_fid805.blend`](modular/buildings/chauncey_cooperative_fid805.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `53212086b4e5468ee9d069cbfb9381026fc45402eeb6a65d474f1c0f46274de3` (pre-rename certified SHA-256: `935d63145c3fcf328c3d8e2070a457fcaea28dfc34b8e0c58272ea5496089090`)
- **Manifest Contract:** `id: "chauncey_cooperative_fid805"`, `kind: "detailed"` (`local_coordinates: true`, preserved `placement_origin_xy_m: [476.038305, -651.340747]` on Purdue GIS `FID 805`), `scene: "Building_chauncey_cooperative_fid805"`, `collection: "Asset_chauncey_cooperative_fid805"`, `root: "AssetRoot_chauncey_cooperative_fid805"`, `object_count: 36` (15 semantic meshes + 20 ray-invisible AREA lights + root), local bounds `X=[-12.15, 12.4]`, `Y=[-7.92, 4.25]`, `Z=[0.0, 12.46]`, world bounds `X=[463.888305, 488.438305]`, `Y=[-659.260747, -647.090747]`, `Z=[0.0, 12.46]`, 8/8 packed RGBA textures (`//textures/CC_*.png`), 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Replace superseded `Asset_massing_chauncey_cooperative_fid805` with `Asset_chauncey_cooperative_fid805` in `purdue_campus_master.blend` at preserved local-coordinate placement `(476.038305, -651.340747, 0.0)`, verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R150.

### R146 — Herrick Laboratories / Herrick Acoustics (`HERL`, `herrick_laboratories_2138103`, renamed from `massing_herrick_laboratories_2138103`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r03` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/herrick_laboratories_2138103/second_pass/review_r03/result.json`](audit/herrick_laboratories_2138103/second_pass/review_r03/result.json)
- **Curated Gallery:** [`finished_buildings/herrick_laboratories_2138103/`](finished_buildings/herrick_laboratories_2138103/) (12 renders)
- **Asset Path:** [`modular/buildings/herrick_laboratories_2138103.blend`](modular/buildings/herrick_laboratories_2138103.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `a9f8f4a014bd5ce8df9ff4cb926d22694a6b1bb41849faed18fc3baaad055819` (pre-rename certified SHA-256: `db26d9121879ab376ae048d0f67ae6ad7e386fb7f20c36e0615492db0a0bca09`)
- **Manifest Contract:** `id: "herrick_laboratories_2138103"`, `kind: "detailed_world"` (campus world coordinates, identity transform `(0,0,0)` on Purdue GIS `FID 246`), `scene: "Building_herrick_laboratories_2138103"`, `collection: "Asset_herrick_laboratories_2138103"`, `root: "AssetRoot_herrick_laboratories_2138103"`, `object_count: 37` (8 semantic meshes + 28 ray-invisible AREA lights + root), world bounds `X=[-651.825012, -573.22998]`, `Y=[-536.265015, -452.470001]`, `Z=[0.0, 14.55]`, 30/30 packed RGBA textures (`//textures/...`), 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Replace superseded `Asset_massing_herrick_laboratories_2138103` with `Asset_herrick_laboratories_2138103` in `purdue_campus_master.blend` (world-coordinate identity placement at 140 S. Martin Jischke Dr, distinct from `HLAB` / `ray_w_herrick_laboratories`), verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R146.

### R142 — Veterinary Pathology Building (`VPTH`, `veterinary_pathology_building_48b5a5b`, renamed from `massing_veterinary_pathology_building_48b5a5b`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/veterinary_pathology_building_48b5a5b/second_pass/review_r02/result.json`](audit/veterinary_pathology_building_48b5a5b/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/veterinary_pathology_building_48b5a5b/`](finished_buildings/veterinary_pathology_building_48b5a5b/) (12 renders)
- **Asset Path:** [`modular/buildings/veterinary_pathology_building_48b5a5b.blend`](modular/buildings/veterinary_pathology_building_48b5a5b.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `5364796e032ed8ef565384ddd2045f7844db4d88f60afab3d0a9355686786e67` (pre-rename certified SHA-256: `fac177dcfe60e9a6fd0599c4026c3774c3b942648f3d836a9575e12692bae147`)
- **Manifest Contract:** `id: "veterinary_pathology_building_48b5a5b"`, `kind: "detailed"` (`local_coordinates: true`, preserved centroid-local `placement_origin_xy_m: [-162.821246, -816.256784]` on Purdue GIS `FID 220` / `OBJECTID 165`), `scene: "Building_veterinary_pathology_building_48b5a5b"`, `collection: "Asset_veterinary_pathology_building_48b5a5b"`, `root: "AssetRoot_veterinary_pathology_building_48b5a5b"`, `object_count: 85` (8 semantic meshes + 76 camera-invisible AREA lights + root), local bounds `X=[-19.919849, 35.241005]`, `Y=[-24.427416, 20.613014]`, `Z=[0.0, 15.37]`, world bounds `X=[-182.741095, -127.580241]`, `Y=[-840.6842, -795.64377]`, `Z=[0.0, 15.37]`, 12/12 packed RGBA textures (`//textures/tex_vpth_*.png`), 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Replace superseded `Asset_massing_veterinary_pathology_building_48b5a5b` with `Asset_veterinary_pathology_building_48b5a5b` in `purdue_campus_master.blend` at preserved centroid-local placement `(-162.821246, -816.256784, 0.0)`, verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R142.

### R154 — Drew and Brittany Brees Student-Athlete Academic Center + Holloway Gymnasium (`BRES`, `brees_student_athletic_academic_center`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/brees_student_athletic_academic_center/second_pass/review_r02/result.json`](audit/brees_student_athletic_academic_center/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/brees_student_athletic_academic_center/`](finished_buildings/brees_student_athletic_academic_center/) (12 renders)
- **Asset Path:** [`modular/buildings/brees_student_athletic_academic_center.blend`](modular/buildings/brees_student_athletic_academic_center.blend)
- **Verified Asset SHA-256:** `6b327329a8a1fb301a1ce8f4242200cf8bd4a3d68497099b89d62a561faeb16d` (no `massing_` prefix; 0 `massing` datablocks)
- **Manifest Contract:** `id: "brees_student_athletic_academic_center"`, `kind: "detailed"` (`local_coordinates: true`, preserved `placement_origin_xy_m: [-243.35271339058767, 745.9921385884661]` on Purdue GIS `FID 255`), `scene: "Scene"`, `collection: "Asset_brees_student_athletic_academic_center"`, `root: "AssetRoot_brees_student_athletic_academic_center"`, `object_count: 58` (11 semantic meshes + 46 ray-invisible AREA lights + root), local bounds `X=[-38.28595, 40.140697]`, `Y=[-38.745632, 41.000378]`, `Z=[0.0, 16.799999]`, world bounds `X=[-281.638663, -203.212016]`, `Y=[707.246507, 786.992517]`, `Z=[0.0, 16.799999]`, 25/25 packed RGBA textures (`//textures/BRES_*.png`), 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Relink/refresh `Asset_brees_student_athletic_academic_center` in `purdue_campus_master.blend` at preserved local-coordinate placement `(-243.352713, 745.992139, 0.0)`, verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R154.

### R152 — Bill and Sally Hanley Hall (`HNLY`, `hanley_hall_c8a4551`, renamed from `massing_hanley_hall_c8a4551`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/hanley_hall_c8a4551/second_pass/review_r02/result.json`](audit/hanley_hall_c8a4551/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/hanley_hall_c8a4551/`](finished_buildings/hanley_hall_c8a4551/) (12 renders)
- **Asset Path:** [`modular/buildings/hanley_hall_c8a4551.blend`](modular/buildings/hanley_hall_c8a4551.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `ea81f4c7aca49a11c5bf1b49d2ca01d7f3f1aea1cb2b19b9259f09e1b896c5c6` (pre-rename certified SHA-256: `c97a56e2ba164934002ed8d139037dddce3a02b3efb58c81184984cbfdeaab91`)
- **Manifest Contract:** `id: "hanley_hall_c8a4551"`, `kind: "detailed_world"` (campus world coordinates, identity transform `(0,0,0)` on Purdue GIS `OBJECTID 310`), `scene: "Building_hanley_hall_c8a4551"`, `collection: "Asset_hanley_hall_c8a4551"`, `root: "AssetRoot_hanley_hall_c8a4551"`, `object_count: 88` (9 semantic meshes + 78 ray-invisible AREA lights + root), world bounds `X=[-805.793457, -752.8396]`, `Y=[-318.566925, -278.571136]`, `Z=[0.0, 15.762656]`, 9/9 packed RGBA textures (`//textures/hnly_*.png`), 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Replace superseded `Asset_massing_hanley_hall_c8a4551` with `Asset_hanley_hall_c8a4551` in `purdue_campus_master.blend` (world-coordinate identity placement at 1202 Mitch Daniels Blvd), verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R152.

### R218 — Phi Kappa Psi / Indiana Delta (`phi_kappa_psi_fid856`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/phi_kappa_psi_fid856/second_pass/review_r02/result.json`](audit/phi_kappa_psi_fid856/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/phi_kappa_psi_fid856/`](finished_buildings/phi_kappa_psi_fid856/) (12 renders)
- **Asset Path:** [`modular/buildings/phi_kappa_psi_fid856.blend`](modular/buildings/phi_kappa_psi_fid856.blend)
- **Verified Asset SHA-256:** `f824c689f13e247888a9d596ae8f20df20e3d0b544ee9fad9449194a6af91cde` (no `massing_` prefix; 0 `massing` datablocks)
- **Manifest Contract:** `id: "phi_kappa_psi_fid856"`, `kind: "detailed"` (`local_coordinates: true`, preserved `placement_origin_xy_m: [-1116.752906, 605.237879]` on Purdue GIS `FID 856`, 180° Tower Drive orientation corrected), `scene: "Building_phi_kappa_psi_fid856"`, `collection: "Asset_phi_kappa_psi_fid856"`, `root: "AssetRoot_phi_kappa_psi_fid856"`, `object_count: 34` (7 semantic meshes + 26 ray-invisible AREA lights + root), local bounds `X=[-19.371824, 18.544443]`, `Y=[-15.380257, 15.901863]`, `Z=[0.0, 17.690001]`, world bounds `X=[-1136.12473, -1098.208463]`, `Y=[589.857622, 621.139742]`, `Z=[0.0, 17.690001]`, 4/4 packed RGBA textures (`//textures/pkp_*.png`), 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Relink/refresh `Asset_phi_kappa_psi_fid856` in `purdue_campus_master.blend` at preserved local-coordinate placement `(-1116.752906, 605.237879, 0.0)`, verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R218.

### R222 — Purdue University Daniel Turf Center (`DANL`, `purdue_university_daniel_turf_center_e69b7da`, renamed from `massing_purdue_university_daniel_turf_center_e69b7da`)
- **Contributor:** Tobin Mac
- **Revision / Score:** `revision_r02` — **10.0/10.0 exterior + 10.0/10.0 interior** (`accepted: true`)
- **Review Record:** [`audit/purdue_university_daniel_turf_center_e69b7da/second_pass/review_r02/result.json`](audit/purdue_university_daniel_turf_center_e69b7da/second_pass/review_r02/result.json)
- **Curated Gallery:** [`finished_buildings/purdue_university_daniel_turf_center_e69b7da/`](finished_buildings/purdue_university_daniel_turf_center_e69b7da/) (12 renders)
- **Asset Path:** [`modular/buildings/purdue_university_daniel_turf_center_e69b7da.blend`](modular/buildings/purdue_university_daniel_turf_center_e69b7da.blend)
- **Verified Asset SHA-256 (post-rename / datablock cleanup):** `d2e9a15236ea2b16f02ec8ac64ee8433ad4964fc88f84e3dc7eb2405acb5e9a0` (pre-rename certified SHA-256: `a9fd04b6f4074054daf74331b450142c858708f616804e7c11842b621c86f1b9`)
- **Manifest Contract:** `id: "purdue_university_daniel_turf_center_e69b7da"`, `kind: "detailed_world"` (campus world coordinates, identity transform `(0,0,0)` on Purdue GIS `FID 208`), `scene: "Building_purdue_university_daniel_turf_center_e69b7da"`, `collection: "Asset_purdue_university_daniel_turf_center_e69b7da"`, `root: "AssetRoot_purdue_university_daniel_turf_center_e69b7da"`, `object_count: 39` (5 semantic meshes + 33 ray-invisible AREA lights + root), world bounds `X=[-1409.199951, -1363.776001]`, `Y=[1609.348999, 1627.97998]`, `Z=[0.0, 6.49]`, 25/25 packed RGBA textures (`//textures/danl_*.png`), 0 external libraries, 0 `massing` mentions.
- **Master Integration Needed (Tobin only):** Replace superseded `Asset_massing_purdue_university_daniel_turf_center_e69b7da` with `Asset_purdue_university_daniel_turf_center_e69b7da` in `purdue_campus_master.blend` (world-coordinate identity placement at 1340 Cherry Lane), verify fresh-open (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`), and update Section 2 alignment status for R222.

- [ ] **R226 The Caretaker's Cottage (1903 Grand View Cemetery Lodge / 2024 Local History Center, 1496/1513 N. Salisbury St.) (`the_caretaker_s_cottage_6b24af9`, `massing_` removed)** — Independently certified **10.0/10.0** (`10.0` exterior / `10.0` interior, `revision_r02`, `review_r02` by `verifier-3`; `audit/the_caretaker_s_cottage_6b24af9/second_pass/review_r02/result.json`). Asset: `modular/buildings/the_caretaker_s_cottage_6b24af9.blend` (post-rename verified SHA-256 `f8a93617fd99f916712644931b0f7dcc82d430ab7cddccb2575261c5f8bd84ae`, `18` objects, `29/29` packed RGBA, `detailed_world` identity campus-world coordinates, bounds `X=[382.65, 405.48]`, `Y=[1462.88, 1483.00]`, `Z=[0.00, 6.62]`); gallery: `finished_buildings/the_caretaker_s_cottage_6b24af9/` (`12` renders). **Master integration needed by Tobin:** relink `purdue_campus_master.blend` from `modular/buildings/massing_the_caretaker_s_cottage_6b24af9.blend` (`Asset_massing_the_caretaker_s_cottage_6b24af9`) to `modular/buildings/the_caretaker_s_cottage_6b24af9.blend` (`Asset_the_caretaker_s_cottage_6b24af9`), verify campus-world placement (`identity`), and clear stale `massing_` reference.

- [ ] **R224 Zundo Family Dentistry (1827 Northwestern Ave) (`zundo_family_dentistry`, internal `massing_` cleaned)** — Independently certified **10.0/10.0** (`10.0` exterior / `10.0` interior, `revision_r02`, `review_r02` by `verifier-1`; `audit/zundo_family_dentistry/second_pass/review_r02/result.json`). Asset: `modular/buildings/zundo_family_dentistry.blend` (post-cleanup verified SHA-256 `2594d6307de6e3c4eec4a0ee76ff3372bea9bc371962a14ec3ba3f903956c5b5`, `34` objects, `13/13` packed RGBA, `detailed` centroid-local at `[-702.407752, 2039.75127]`, world bounds `X=[-710.05, -691.58]`, `Y=[2025.00, 2052.40]`, `Z=[-0.04, 5.76]`); gallery: `finished_buildings/zundo_family_dentistry/` (`12` renders). **Master integration needed by Tobin:** relink `purdue_campus_master.blend` collection instance from `Asset_massing_zundo_family_dentistry_f840e2b` to `Asset_zundo_family_dentistry` inside `modular/buildings/zundo_family_dentistry.blend` at placement origin `[-702.407752, 2039.75127]` and remove any obsolete `massing_zundo_family_dentistry_f840e2b` link.
