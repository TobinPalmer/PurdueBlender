# Mann Hall r01 independent review

**Exterior 9.05/10 · Interior 8.32/10.** The revision falls below the 10.0/10 threshold for both. The second-floor elevator doors open over the atrium without a landing. Glazing and signature rotunda finishes also differ from the references. [Evaluator result](result.json)

I independently reopened SHA-256 `f3e306073fe90dc1af517ad5e65ce442a070b47c766efb676dcefa164b3d3d3c` in Blender 5.3.0. The synced library, revision render metadata and independent renders identify that same file. The expected collection is present in the expected scene with an identity root. The export contains 29 objects and six meshes, eight packed textures, no external assets and no materialless meshes. I inspected all 22 saved r01 views and generated 14 independent views, including the four principal faces, four obliques, full roof and interior details. [Reopen](reopen.json) · [Saved render metadata](../revision_r01/metadata.json) · [Independent camera metadata](review_views.json)

## Exterior

| Criterion | Award |
| --- | ---: |
| Windows and openings | 2.76 / 3.00 |
| Signature architecture | 2.30 / 2.50 |
| Proportions, roof and silhouette | 1.93 / 2.00 |
| Materials, color and depth | 1.17 / 1.50 |
| Whole-building consistency | 0.89 / 1.00 |

- Preserve the north brick wing's six by three window grid and lower its sill toward the limestone datum. The saved reconstruction puts the sill at 1.38 m, 0.52 m above the 0.86 m plinth. The 2007 photo shows the window directly above the stone. The west curtain wall and recessed entry rhythm are recognizable, with simplified door and transom details. Verify the hidden east courts and south openings with closer source views. [Principal views](principal_contact.jpg) · [Sources and model](ext_pairs.jpg) · [Purdue 2007 north and east](../sources/P01_purdue_uns_2007_ne_east_north_full.jpg) · [Brenner west view](../sources/P02_brenner_nw_west_elevated.jpg)
- The tilted drum, sloped monitor, stepped east wings and west metal panels are recognizable. The newer canopy looks compact relative to the aerial footprint. The dossier's approximate 6.0 × 2.95 m canopy is larger than the builder's 5.60 m span and 2.40 m nominal depth. P01 predates the canopy. P04 shows part of the west curtain wall in the background and does not establish the supports or soffit. Check the canopy outline and the small pale element on the north brick tower against current evidence. [Independent canopy view](cornice_curtainwall.jpg) · [Roof](roof.jpg) · [2023 orthophoto](../sources/A01_igio_2023_3in_leafoff_ortho.jpg) · [P04](../sources/P04_purdue_uns_2009_mcginley_dedication_nw.jpg)
- In neutral daylight the glass still reads milky and pale with unusually visible interiors. The west and northeast photographs show deeper green-blue glass and strong differences between reflection and view through the pane. The silver composite panels also render with stronger clouding and texture than the smooth satin photographed finish. The broad masonry, stone and roof colors are identifiable. Match selected panes with a closer camera and more consistent lighting when tuning the finishes. [West curtain-wall close-up](cornice_curtainwall.jpg) · [Exterior pairs](ext_pairs.jpg)

## Interior

| Criterion | Award |
| --- | ---: |
| Floor levels and slabs | 2.55 / 3.00 |
| Layout follows evidence | 2.62 / 3.00 |
| Signature interior spaces | 1.53 / 2.00 |
| Materials, ceilings, lighting and glazing | 1.62 / 2.00 |

- **Connect the F2 elevator threshold to an evidenced walkable landing.** The door is near x = −759.84 m at nominal floor elevation 4.57 m. Across 25 points 0.16–1.36 m outside the leaves, all downward rays hit F1 at 0.099 m. The F1 controls all found the correct level. The independent atrium view shows the F2 portal on the wall above the atrium. The test identifies absent floor support and does not establish the real elevator configuration. [Rotunda and exposed F2 portal](rotunda.jpg) · [Exact asset floor probes](elevator_approach.json) · [Saved cutaway](../revision_r01/renders/cut_02_floor2.png)
- Restore P05's darker reflective slate, saturated segmented light bars, dark unlit bars and framed niches. P08 shows a darker cherry pod with a closely spaced bank of glazed lights and articulated vertical rods. The saved pod has separated pale windows and simplified rods. The photographed open metal mesh in P06 and P07 reads as a largely opaque pale infill in the model. Adjust material and detail to retain its visual openness. [Reference pairs](int_pairs.jpg) · [Stair](nw_stair.jpg) · [Pod](elevator_pod.jpg) · [Mezzanine](mezzanine.jpg)
- The mezzanine carpet in P07 uses dense interlocking rectangular tan, brown and slate-blue bands. The saved material uses large pale areas with irregular rounded spots. The visible furnishing, plant shapes, cool glazing and bright lighting also simplify the source character. Lab, office, seminar, kitchen and restroom contents are plausible from room use records, with insufficient room documentation to verify their layouts and furniture. [P07 source](../sources/P07_brenner_interior_clerestory_mezzanine.jpg) · [Other saved interiors](interior_other.jpg)

The modern south elevation and inner east courts lack direct close photographs. The documented basement and subterranean loading area exclusions apply. Misidentified archival images cited in the dossier were excluded. The review covered the exported building collection and did not inspect campus placement.
