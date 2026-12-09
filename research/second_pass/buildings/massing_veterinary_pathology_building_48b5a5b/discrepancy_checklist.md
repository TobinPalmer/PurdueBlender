# Discrepancy Checklist — Veterinary Pathology Building (`VPTH`)

- **Baseline Asset:** `buildings/massing_veterinary_pathology_building_48b5a5b.blend` (`sha256: af5322599937769084f6cc3b80fd66e7b6725cbf62914fc773fd09ee604f9aa8`)
- **Baseline Builder & Audits Inspected:** `scripts/build_massing_veterinary_pathology_building_48b5a5b.py` (`440` lines), first-pass `preview_exterior.png`, r1 audit (`7.70/10`), and r2 audit (`8.2/10`).
- **Overall Assessment:** Although first-pass r2 achieved `8.2/10` as a generic procedural red-brick placeholder, it suffers from **severe architectural & volumetric errors** because it extruded the entire `71`-vertex GIS polygon uniformly to `Z = 11.75 m` (`3` identical flat-topped stories + a fictional rectangular flat roof penthouse) and placed geometry at `Z = -1.90 m`.

---

## `[P0]` Critical Massing, Roof, Ground & Contract Discrepancies (Must Fix First)

- [ ] **`D-01` — Uniform `11.75 m` Extrusion Over 1-Story Curved Corridor (`M4`) & 1-Story South Wing (`M2`):**
  - *Baseline:* Extrudes all `71` GIS vertices to a uniform `Z = 11.75 m` (`+0.55 m` parapet = `12.30 m`), turning the `1`-story East curved corridor (`M4`) into a `3`-story curved brick cliff with `3` tiers of windows, and doubling the wall height of the `1`-story South Wing (`M2`).
  - *Reality (`S01`–`S05`, `S08`, `S11`, `S12`):* `VPTH` has four distinct heights: **`M1` North Head Bar** (`eave +10.30 m`, `ridge +15.05 m`), **`M2` South Clinic Wing** (`eave +4.98 m / wall +5.25 m`, `ridge +9.56 m`), **`M3` SE 4S Elevator Shaft** (`eave +14.40 m`, `peak +15.37 m`) + **`1`-story SE Lobby** (`+4.90 m`), and **`M4` 1-Story East Vestibule & Windowless Curved Corridor** (`roof +4.35 m`, `coping +4.80 m`) + **`M4b` Shed** (`+4.19 m`).
- [ ] **`D-02` — Flat Gravel Roof + Fictional `13.45–15.55 m` Penthouse Box Instead of Pitched Standing-Seam Roofs:**
  - *Baseline:* Models a flat membrane roof across the entire building at `Z = 11.75 m` plus an invented `13.6 m × 9.6 m` flat-roofed mechanical box (`Z = 11.75–15.55 m`) in the middle of the footprint.
  - *Reality (`S01`, `S03`, `S07`–`S13`):* `M1` has a **`26.0°` (`~6:12`) 4-sided hip roof** (`ridge +15.05 m`) and `M2` has a **`26.1°` (`~6:12`) N–S gable roof** (`ridge +9.56 m`), both clad in **terracotta/barn-red standing-seam metal** with `0.55 m` overhanging white bracketed boxed eaves; `M3a` (`1E01`) is a `~3.9 × 3.5 m` `4`-story red-brick elevator shaft at the SE re-entrant corner with a pyramidal red metal hip cap (`+15.37 m`).
- [ ] **`D-03` — Sub-Grade Geometry at `Z = -1.90 m` Breaks `SP_Ground`:**
  - *Baseline:* `build_massing_veterinary_pathology_building_48b5a5b.py` creates `VPTH_Floor_0` at `Z = -1.90 m`, causing `sp_render.py` (`SP_Ground` placed at `min_z`) to drop the ground plane `1.90 m` below grade.
  - *Reality / Contract (`AGENT_BRIEF.md` §1.5–1.6):* Enforce **`min_z = 0.000 m` strictly** across all meshes; delete all interior floor slabs and sub-grade geometry (`exterior_only` mode).
- [ ] **`D-04` — Missing `AssetRoot` Hierarchy & Coordinate-Frame Mismatch Check:**
  - *Baseline:* `validation.json` notes `has_asset_root: false` (`7` loose root objects), and r2 centered vertices around `(-162.8213, -816.2568)` while `manifest.json` still records `"placement_transform": "identity"` + world bounds `[-182.11..-127.50, -840.44..-798.74]`.
  - *Fix:* Parent all meshes cleanly under `AssetRoot` and verify world vs local placement with `inspect_blend.py` and `fresh_open_check.py` before saving.
- [ ] **`D-05` — Forbidden Interior Geometry in `exterior_only` Asset:**
  - *Baseline:* Includes `4` interior floor slabs (`Z = -1.90, 3.85, 7.70 m`) and procedural interior partition walls.
  - *Fix:* Remove interior floors/partitions; use shallow dark glass + subtle interior shade backing planes (`0.08 m` behind glazing) for exterior window depth.

---

## `[P1]` Primary Facade Schedule & Architectural Identity Discrepancies

- [ ] **`D-06` — Wrong Story Count (`3` Equal Floors vs `2` Tall Stories + Raised Basement on `M1`):**
  - *Baseline:* Punches `3` equal rows of `1.45 × 2.05 m` windows (`Z = 1.15, 4.95, 8.75 m`) on every wall.
  - *Reality (`S05`, `S07`, `S08`, `S10`, `S11`):* `M1` has **2 tall academic stories** (`F01` sash `Z = 1.90–4.45 m`, `F02` sash `Z = 5.98–8.53 m`, `h = 2.55 m` each) above a **raised basement** (`Z = 0.00–1.42 m` with `0.30–1.06 m` basement windows on N & W and continuous Indiana limestone base plinth + upper water-table).
- [ ] **`D-07` — Missing North Projecting Arched Indiana Limestone Portal & `F02` Iron Balconette (`M1a`):**
  - *Baseline:* Treats `v25..v28` as a plain `3`-story brick bump-out with generic rectangular doors/windows.
  - *Reality (`S05`, `S08`, `S10`, `S11`):* Full-width dressed **Indiana limestone entry pavilion** (`Z = 0.00–5.35 m`) with `7` exterior steps (`0.00–1.35 m`), semicircular limestone arch (`w = 2.65 m`), recessed double bronze doors + fanlight, paired `F02` window (`w = 2.25 m`), and **wrought-iron balconette railing** (`Z = 5.35–6.35 m`).
- [ ] **`D-08` — Missing East & West Semicircular Curved Eyebrow Wall-Dormers, Arched Stair Windows & Lozenges:**
  - *Baseline:* Completely absent; flat parapet at `12.30 m`.
  - *Reality (`S07`, `S11`):* Both `M1` East (`1S02`) and `M1` West (`1S01`) center bays rise through the eave into **semicircular limestone-coped curved eyebrow wall-dormers** (`w = 4.40 m`, crown `+12.40 m`) framing tall **round-arched `2`-mullion stair windows** (`Z = 7.80–11.55 m`), diamond limestone lozenges (`Z = 7.25 m`), and intermediate paired landing windows (`Z = 4.85–6.65 m`).
- [ ] **`D-09` — Missing Stepped Limestone Water-Table Frame Around Recessed West Entrance (`1S01`):**
  - *Baseline:* Places a generic flush door on the South wall instead of the real West & North/East/SE entrances!
  - *Reality (`S05`, `S08`):* `M1` West center bay (`s = 8.20–10.20 m`) has a `1.15 m` deep recessed dark-bronze entrance + sidelight + `3`-lite transom framed by the continuous `0.14 m` Indiana limestone water-table stepping vertically up to `Z = 3.02 m`, plus an aluminum intake louver in basement bay `W5`.
- [ ] **`D-10` — Wrong Window Proportions, Mullions & Lintels on `M1`:**
  - *Baseline:* Generic `2×2` grid mullions (`#E8E4DA` cream frames) with plain rectangular headers.
  - *Reality (`S07`, `S08`):* **Dark architectural bronze frames (`#2E2420`)** divided into **`3` stacked horizontal lights** (`2` horizontal transoms, `0` vertical mullions on `1.63–1.73 m` standard bays), topped by **`0.34 m` triple-keyed splayed Indiana limestone jack arches** and `0.08 m` limestone lug sills.
- [ ] **`D-11` — Wrong `M2` South Wing Fenestration (Missing West Blind Arches, East Schedule & South Gable):**
  - *Baseline:* Uniform `3`-story grid of open windows on all `M2` walls.
  - *Reality (`S05`, `S08`, `S12`, `S13`):* `M2` West has **`1` single + `1` paired open dark-bronze window** at the north end and **`4` recessed (`0.10 m`) brick-infilled blind segmental arches** along the south two-thirds + fenced areaway rail; `M2` East has **`2` wide (`1.94 m`) + `4` narrow (`0.94 m`)** rectangular windows; `M2` South triangular gable wall has **`1` exit door (`1H04`) + `2` `F01` windows + `2` upper gable windows**.

---

## `[P2]` Secondary Roof, Dormer, Chimney & Material Refinements

- [ ] **`D-12` — Missing `M1` Roof Dormers (`3` North Steep Gabled Dormers + `1` South Cross-Gable + `2` Small South Dormers):** Documented in `S01`, `S03`, `S07`, `S09`–`S11`, `S13` (§4 & §6.1/6.4 of `README.md`).
- [ ] **`D-13` — Missing `3` Brick Chimneys (`2` Twin East Chimneys on `M1` at `+14.55 m` + `1` West Chimney & Flue on `M2` at `+10.18 m`):** Documented in `S01`, `S03`, `S07`, `S08`.
- [ ] **`D-14` — Missing Bracketed White Boxed Eaves, Standing-Seam Ribs, Snow Rails & Maroon Downspouts:** Add `0.55 m` white boxed soffits with paired brackets on `M1` (`S07`), standing-seam ribs (`0.45 m` pitch), snow rails (`S08`), and corner maroon gutters/downspouts.
- [ ] **`D-15` — Brick & Roof Albedo Calibration:** Shift brick from overly bright/orange `#9B4B3A` toward measured dark red-brown wire-cut brick **`#84584C`** (`Roughness 0.86`), limestone to pale buff **`#DDD4C3`**, and pitched roofs to muted terracotta/barn-red metal **`#944A42`** (`Roughness 0.42`, `Metallic 0.25`).
