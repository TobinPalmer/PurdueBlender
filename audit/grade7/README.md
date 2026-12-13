# Building upgrades and solo visual assessments

Each sheet shows the saved building reopened in Blender 5.3.1. Scores reflect visible exterior detail, coherence, interior coverage, furnishings and circulation. These are provisional judgments by the builder. Room plans, furnishings and added facade features are inferred. No field measurements, accessibility checks or independent certification are implied. Felix Haas retains the prior exterior score.

[Saved file checks and camera coordinates](checks.json) · [Source hashes](sources.json) · [Earlier sheets](../visual_scores/README.md)

To reproduce an upgrade, run Blender in background mode with factory settings and auto-execution disabled, then pass `-P audit/grade7/build.py -- RANK ORIGINAL.blend OUTPUT.blend` using the source hash indicated. Run a fresh background process with `-P audit/grade7/review.py -- OUTPUT.blend` alongside the generated views file. Review lighting and cameras are temporary.

## Rank 232

**Felix Haas Hall** · Exterior 8.35/10 · Interior 7.4/10

The unchanged masonry shell now contains three finished teaching levels. Reception, classrooms, workstations and reading areas are convincing at eye level. Long passages remain sparse and the teaching bays repeat.

![Felix Haas Hall review](232.jpg)

## Rank 124

**Von’s Shops** · Exterior 7.1/10 · Interior 7.3/10

Striped shop canopies, lettering, rear service bays and roof lights give the retail block a street and service side. Book stacks, a checkout and upstairs living spaces read clearly. The glazing remains opaque and departments share similar stock.

![Von’s Shops review](124.jpg)

## Rank 116

**MRI Modular Facility (MRI1 / PMRI)** · Exterior 7.1/10 · Interior 7.6/10

The covered entry and roof plant clarify the small clinical building. The scanner bore, sliding bed, control desks and reception distinguish its rooms. The masonry finish is plain and the equipment is illustrative.

![MRI Modular Facility (MRI1 / PMRI) review](116.jpg)

## Rank 122

**Cary Quadrangle West (CQW)** · Exterior 7.1/10 · Interior 7.2/10

Retained the Gothic entrance and regular masonry bays. Roof plant and capped flues break up the roof. Four levels now include study bedrooms, common rooms, a reception desk and a stair. Repeated furnishings and flat brick color limit realism.

![Cary Quadrangle West (CQW) review](122.jpg)
