# Independent review — Mechanical Engineering r09

**Exterior 8.4/10; interior 7.6/10, provisional; not accepted.** Both must be exactly 10.0 and all applicable gates must pass. These judgments include deductions for insufficient evidence and are not a claim of complete review. The lower scores than r08 (9.12/9.06) reflect this reviewer's different treatment of uncovered areas, not a measured regression or a numerical effect of the carpet change.

## Exact assets and inspection

Fresh opened in native Blender 5.3.0: r09 `modular/buildings/mechanical_engineering.blend` SHA-256 `650ff16f338098ab9a29984e77e8e859e85c0b08a813932068d3657580f26f7a`; r08 the frozen r08 library SHA-256 `6373312ecb0852bad399a8e8e3dd73fd26928e238e5ca7ffc297a62463972070`. These are byte-identical copies of the requested temporary source files. Both opened, and the candidate includes `Asset_mechanical_engineering`. The inspector sees 357 data objects including archived/hidden data; no linked libraries or unpacked FILE images. It is not a complete dependency/export or integration audit.

The two captured inventories compare object sets, world matrices, parent names, base mesh vertices/edges/polygon topology, UV coordinates, material slot names, polygon material indices, basic visibility and modifier names/types/display flags. The sole difference among those fields is `ME_SP_Interior_Gatewood_Atrium_carpet`: added slot `ME_R09_Atrium_Upper_Carpet`, assigned to polygons 0–16 at local z=7.9; eight lower faces retain the old slot. The only material datablock difference in the captured node input/link serialization is that new material. This supports the stated upper-carpet scope, but does **not** prove every Blender property, material node attribute, modifier setting, mesh attribute or evaluated geometry identical. `inspect.py` and the compressed JSON files retain the exact checks; no asset was saved or edited.

## Direct visual evidence

`independent_I14_comparison.jpg` pairs the actual Scholer I14 photo (source SHA-256 `e5c3596e0b3857d1597939cecf2b862ec0ef532dbf0c9ed0fb21179cf94fb0ac`) with independently freshly rendered r08/r09, identical approximate camera and artificial lighting. The clock, balcony, rail, lightwell and columns identify the atrium. r09 adds visible noise in the foreground upper carpet, while the photo shows fine, directional tile/weave pattern, including broad directional areas. The model's mottling is not that pattern. The source viewpoint and illumination differ; the dark model and weakly visible glass do not isolate material accuracy. Need closer source and calibrated view/lighting to establish finish scale, transitions and glass. `render.py` records the setup; individual PNGs preserve full resolution.

Fresh `candidate_probe_nw.png` covers Gatewood/front and neighboring wing. The M24 source in [r08 M24 comparison](../review_r08/comparison_M24.jpg) shows the entrance, three levels and a return; the candidate has a broadly recognizable arrangement. Four tall front bay groups before the portal are evident in the render, but perspective and occlusion prevent a reliable return count against M24. Frames look comparatively heavy and masonry smoother, subject to lighting and viewpoint. `candidate_probe_e.png` covers another wing and junction, while `candidate_probe_ne.png` clips a wall and is not a facade verification. `exterior_context.jpg` contains direct Purdue/Pepper/Commons source photographs and aerial plus older r06 all-side/roof renders; these are historical context, not freshly rendered r09 matches. The source photos support the main portal, window rhythm and wing identity, but do not support every rear/courtyard opening, plant, or junction. Fresh comparable frontal/oblique photos and model renders at those faces remain necessary.

`interior_unlocated_evidence.jpg` shows actual I27, I28 and I39 beside historical r07 model views, expressly not verified matched pairs. I27 shows two stacked glazed openings and open glazed stair: its exact location is not established, so do not use the mismatch as proof that a particular modeled stair is wrong. I28's corridor resembles the likely 1929 wing but photo identity remains unconfirmed. I39 is an unlocated corridor and does not prove a ramp or a match to 1023. Reconciliation retains original source links, dates and evidence. Many rooms, floors and connections lack an independently located visual match; prior partial reviews do not close them.

## Rubric and gates

Exterior: openings 2.4/3; signature architecture 2.1/2.5; proportions and roof 1.8/2; materials and depth 1.3/1.5; whole-building consistency 0.8/1. Interior: levels 2.4/3; layout 2.1/3; signature spaces 1.5/2; materials and lighting 1.6/2. `evaluate.py` checks both hashes, sums these independent awards with Decimal, and emits `result.json` with citations, deductions and gates.

Identity, reopen, expected collection existence and basic portability pass. Exterior coverage, unresolved exterior detail, interior evidence/discrepancies fail. No-regression is partial for the exact scope above; master integration is not checked and remains a separate Tobin-only gate. There is no acceptance.

## Concrete next work

1. Obtain an atrium floor close-up and matched lighting/view; implement directional carpet tiles only to the evidence, then render both revisions from the same camera.
2. Acquire close frontal and oblique return, courtyard/rear and rooftop photographs. Match cameras, count openings per floor and check frame/stone profiles and roof services before correcting supported differences.
3. Obtain post-2025 plan/section or location-tagged views for I27 stair, I28 corridor and the ME–Gatewood junction. Confirm room/floor and landing datums before changing those features. Seek additional interior floor/room views and explicitly retain remaining gaps.
4. Reopen the next saved hashed revision for full independent assessment; coordinator handles the separately restricted integration gate.

Run `python3 evaluate.py <exact-r09-asset> <exact-r08-asset>` to reproduce the criterion totals. For the Blender inspection or atrium render, open the exact asset, supply the respective script, and provide a separate output file path after `--`.
