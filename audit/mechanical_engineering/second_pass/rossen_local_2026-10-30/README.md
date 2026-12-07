# Rossen local r1–r5 (2026-10-30): read-only reference import

This folder is a **read-only reference copy** of Rossen's earlier second-pass work on Mechanical Engineering. That work was **never committed**: it lived only in a local worktree on Rossen's machine. It is imported here so the current batch (`second_pass_rossen_next30`) can compare it with Tobin's run on master and start from the better base. Nothing here is the official asset, and nothing here was changed except the format conversions listed below.

| | |
| --- | --- |
| Imported | 2026-12-07 (by the Rossen second-pass agent for `mechanical_engineering`) |
| Source worktree | `C:\Users\gotse\Documents\PurdueBlender-rossen-1-30\.claude\worktrees\readme-mackey-armstrong-haas-7a783b\` |
| Source folder | `audit\mechanical_engineering\second_pass\` (200 files) |
| Source builder | `modular\buildings\build_mechanical_engineering_second_pass.py` (63,103 bytes, mtime 2026-10-30 17:24, SHA-256 `352e20d3ffeb7dcd2d6b1d712e987ee2d68b90b583f6f9c538d6f5727e3de189`) |
| Source asset | `modular\buildings\mechanical_engineering.blend` (1,180,849 bytes, mtime 2026-10-30 17:25) |
| Status of the source | uncommitted local work; never pushed, never on master |
| Source modified? | no (read only) |

## What is here

| Path | Content |
| --- | --- |
| `rossen_local_r5_reference.blend` | Byte-identical copy of the local r5 asset. **SHA-256 `3fdad4c3601eab430733d55ea3ebc51fa8489476b719a12ef92b41ed1eca5ef3`** (verified after copy). Reference only; it is not the official asset. **Not in git:** the repository `.gitignore` (line 10, `audit/**/*.blend`) excludes it, and `git_sync` only adds non-ignored files, so it exists in this working copy and as a cache copy (`cache/mechanical_engineering/assets/rossen_local_r5_3fdad4c3601e.blend`); the SHA-256 above identifies it. |
| `build_mechanical_engineering_second_pass_rossen_local_r5.py` | Byte-identical copy of the local builder that produced r5 (renamed so it cannot be confused with Tobin's builder on master). It reads `volumes.json` from the original `audit/mechanical_engineering/second_pass/` location, so paths inside it refer to the source layout. |
| `README_source_local.md` | The source folder's own `README.md`, unchanged (renamed so this file can hold the provenance). |
| `change_log.md`, `coverage_matrix.md`, `discrepancy_checklist.md`, `lidar_profiles.md`, `reference_index.json`, `volumes.json`, `comparison_pairs.json`, `*.py` | Copied unchanged. |
| `baseline/`, `r1/` … `r5/`, `comparisons_r1/` … `comparisons_r5/` | Renders, ortho tops, render settings, LiDAR stats and reopen validations per revision. |
| `review_r01/` | The independent review of local r1 (asset SHA-256 `78ad49c8…85f7`): **5.90 / 10, not accepted** (reference-coverage and material-discrepancy gates failed; that review used a 9.9 threshold). |
| `import_manifest.json` | Per-file record: source path, destination path, action, source pixel size and byte counts, and SHA-256 for every file copied unchanged. |

## File counts and conversions

| Source type | Files | Action |
| --- | ---: | --- |
| `.png` | 99 | converted to JPEG (quality 85, long edge ≤ 1600 px; transparency flattened on white); same stem, `.jpg` extension |
| `.jpg` | 54 | 10 copied unchanged (already ≤ 1600 px and ≤ 2 MB); 44 re-encoded to JPEG q85, long edge ≤ 1600 px |
| `.json` | 26 | copied unchanged |
| `.py` | 13 | copied unchanged |
| `.md` | 6 | copied unchanged (`README.md` renamed to `README_source_local.md`) |
| `.npy` | 2 | copied unchanged (`review_r01/rv_lidar.npy`, `rv_model_dsm.npy`; 437 KB each, numeric DSM grids) |
| **Total** | **200** | + builder + blend + this README + `import_manifest.json` = 204 files on disk, about 28 MB; 203 committed (the blend is git-ignored) |

Markdown and JSON files that mention `*.png` names now refer to the `*.jpg` files with the same stem.

## Revision history of the local line (from `README_source_local.md`)

| Rev | Asset SHA-256 | Roof vs 2018 LiDAR (MAE / within 1 m) | Independent score |
| --- | --- | --- | --- |
| r0 (first pass, commit 546c12c) | `06dd926bcd5c71edcb54a9f7a2073f88048b31664e7e423b9b64bcfed54d561b` | 4.05 m / 27.5 % | — |
| r1 | `78ad49c8ba0d34ae346430ee037d0807dd3316706f4c64466d1d63f4a55185f7` | 0.51 m / 91.7 % | 5.90 / 10 (not accepted) |
| r2 | `9ec68a182b326fa15f84abca92a8f523e912c6fe1a6f163245981efe2fa3b2c6` | 0.53 m / 91.3 % | not reviewed |
| r3 | `baf4e77d6c75cdc6b7eeaf2ba9d2715d5423b85540838ab925f2b341c8c87a91` | 0.53 m / 91.3 % | not reviewed |
| r4 | `caba5cd3d46bdc1e127aa54a0b223e461f52d917fb83c15c1e9b3b134ef78779` | 0.52 m / 91.5 % | not reviewed |
| r5 | `3fdad4c3601eab430733d55ea3ebc51fa8489476b719a12ef92b41ed1eca5ef3` | 0.52 m / 91.5 % | not reviewed |

Note: local r2–r5 carry plan regularisations that Rossen gave by hand on 2026-10-30 (walls at 0/45/90° to the 1932 bar, equal hip bands), and r5 adds the detached American Railway Building block (GIS FID 107), which the campus master models as a separate asset (`american_railway_building`). The current batch decides independently whether to keep those choices; see `../change_log.md`.
