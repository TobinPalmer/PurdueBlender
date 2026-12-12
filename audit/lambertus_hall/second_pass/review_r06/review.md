# Lambertus Hall r06 independent review

**Exterior 9.38/10. Interior 9.14/10.** Blender 5.3 independently reopened the frozen asset with SHA-256 `3670518ac2beec4b62dda4c8a6470a1eeb6434546e175333677ebc90a606fe30`. It has 773 collection objects, 244 lights, the original local bounds and identity root transform, and no external file dependencies. The nine west recess rays outside the wall remained clear and all nine interior control rays still hit finished floors. [Reopen checks](fresh_open.json) · [Scored evidence](result.json) · [Evaluator](evaluate.py)

| Exterior | Score |
| --- | ---: |
| Windows and openings | 2.83 / 3.00 |
| Signature architecture | 2.37 / 2.50 |
| Proportions and roof | 1.91 / 2.00 |
| Material, colour and depth | 1.37 / 1.50 |
| Whole-building consistency | 0.90 / 1.00 |

The north facade now reads as five separate stair-side openings and one continuous seven-lite upper curtain wall. The light metal surround, black projecting entrance and Lambertus Hall sign match the main photographic cues. The portal roof appears darker and the return heavier than in the webcam image. The west bay rhythm and darkened glazing hold from the southwest and northwest. Daylight photographs show somewhat stronger exterior reflections and less visible room detail, particularly in the lower glass. [Purdue north webcam](https://engineering.purdue.edu/ECN/WebCam/cam68/2023_06_20_13_40.jpg) · [Purdue west webcam](https://engineering.purdue.edu/ECN/WebCam/cam67/2023_06_20_13_40.jpg) · [Independent north pose](north_webcam_pose.jpg) · [Independent west view](west_cycles.jpg)

The regular bright spots on east brick seen in r05 are absent in the matching r06 Cycles view. The independent r06 sign render in EEVEE completed without a shadow-pool warning. I used 11 principal EEVEE images and three independent Cycles checks, including an unobstructed east view and a pose approximating the north webcam. Comprehensive current outdoor photography of the east elevation is still missing. The west entrance and site approach were compared in context through the ECN photographs, whose adjacent buildings and paths sit outside the isolated library. [Independent east view](east_cycles.jpg) · [Cycles settings](review_render_meta.json) · [Principal EEVEE settings](../r06/renders/render_meta.json)

| Interior | Score |
| --- | ---: |
| Floor levels and slabs | 2.90 / 3.00 |
| Layout follows evidence | 2.82 / 3.00 |
| Signature spaces | 1.71 / 2.00 |
| Materials, ceilings and lighting | 1.71 / 2.00 |

Six Cycles interiors and five clipped floor views confirm the same above-grade room coverage as r05. The north commons passage level change, upper room fit-outs, high-bay deck and service density, alcove glazing weight, and teaching lab fixture and daylight patterns remain below the photograph-supported detail level. East rear coverage and the remaining finish differences leave the reference and material discrepancy gates open. [North commons photograph](../sources/ennead_int0028.jpg) · [High bay render](../r06/interior/high_bay_cross.jpg) · [Alcove photograph](../sources/bsa_n292.jpg) · [Alcove render](../r06/interior/east_alcove.jpg) · [Teaching lab photograph](../sources/ennead_dsc6339.jpg) · [Teaching lab render](../r06/interior/teaching_lab.jpg)
