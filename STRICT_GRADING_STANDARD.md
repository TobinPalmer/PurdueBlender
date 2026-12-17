# Strict public-evidence grading standard

This standard is the acceptance rule for the strict grades in `audit/strict_top50/`. It is deliberately independent of the project's existing photographic score. A strict grade may be lower than the official score and may remain incomplete when public evidence cannot support a claim.

## Scope and completion goal

Apply the standard to ranks 1–50 first, then continue through every ranked building until all 240 buildings have a completed record. A building is complete only when both exterior and interior scores, the evidence index, model hash, review views, limitations, and all gates are recorded for the exact saved `.blend` file.

The working queue is reproducible with:

```bash
python3 scripts/run_strict_top50.py
```

The command performs the evidence-inventory pass for all top-50 rows. It never invents a score. Rows without a completed strict report remain `queued` or `incomplete`.

## Evidence rules

Use public, attributable sources. Prefer Purdue departments and housing, official plans and room schedules, architects, contractors, archives, GIS and dated street-level photography. Record the URL or repository-relative source, publisher, retrieval date, what it establishes, and the uncertainty. A model render, an earlier evaluator assertion, a repeated crop, or an unlabeled estimate is not evidence of an as-built feature.

A plan can establish adjacency, dimensions, entrances, stairs, bathrooms, room names, and published capacity. It cannot establish finishes or furniture that it does not depict. An aerial can establish footprint, roof, massing, and site context. It cannot establish room layout. Public photographs can establish visible materials, openings, fixtures, furniture, and circulation from the photographed viewpoint.

## Required review gates

Every completed record must pass these gates:

1. **Identity** — address, building name, phase, and saved asset are matched.
2. **Coverage** — all accessible exterior elevations, roof/service side, entries, circulation, stairs, representative rooms, and distinct wings are considered. Missing coverage is written down.
3. **Evidence quality** — every awarded criterion has a cited public source or is explicitly marked as an estimate.
4. **Exact file** — the saved `.blend` is reopened in Blender 5.3+, its SHA-256 is recorded, dependencies and bounds are checked, and the hash is stable after review.
5. **Discrepancy log** — each visible mismatch has a source view, model view, severity, confidence, and follow-up decision.
6. **Portability** — relative links work from a clean checkout and no external dependency is silently required.

A gate failure blocks completion. It does not get converted into a low passing score.

## Scoring rubric

Score exterior and interior independently from 0.0 to 10.0 in 0.1 increments. Each side has five criteria. Award only what the evidence supports.

| Exterior criterion | Points | Interior criterion | Points |
|---|---:|---|---:|
| Openings, rhythm, frames, glazing | 3.0 | Spatial layout, levels, circulation | 3.0 |
| Entrances and defining architecture | 2.5 | Distinctive rooms, purpose, features | 2.5 |
| Proportions, wings, setbacks, roof | 2.0 | Furniture, equipment, fixtures | 2.0 |
| Materials, trim, depth | 1.5 | Materials, finishes, lighting | 1.5 |
| Consistency across elevations/obliques | 1.0 | Consistency through walkthrough/floors | 1.0 |

Use these anchors. **9.0–10.0** means close correspondence with complete evidence and only localized uncertainty. **8.0–8.9** means repeated simplification or a meaningful unsupported area. **7.0–7.9** means substantial mismatch or a major evidence gap. **6.0–6.9** means major layout, use, or identity problems. **Below 6.0** means a dominant mismatch or unusable coverage. If a feature cannot be judged, leave the record incomplete instead of awarding a default score.

The combined strict grade is the arithmetic mean of exterior and interior, rounded to one decimal only after calculating the unrounded component scores. A building meets the project goal only when both components are at least 9.0 and all gates pass.

## Record format and review loop

Each completed review must include `asset_sha256`, `reviewed_at`, `exterior`, `interior`, `criteria`, `sources`, `views`, `limitations`, `gates`, `findings`, `reviewer`, and `status`. Keep superseded reports addressable. Re-run the exact-file gate whenever the asset hash changes. Publish the report and README update in the same commit.

The top-50 inventory is a screening pass. It is intentionally conservative. `queued` means the building has been identified and its existing evidence packet indexed, but a strict score has not yet been awarded. The queue is complete only when no top-50 record remains `queued`, `incomplete`, or has a failed gate.
