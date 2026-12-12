# Windsor Halls r06 working checkpoint — 2026-12-11

This diagnostic records the effects of restoring geometry removed in r05. The published building library remains r05 while the dining repairs continue.

Inputs: r04 baseline SHA-256 d62f137c5170d21b3edeb5441a416f079180104f54052661e5e2f8b5e00e4187; published r05 SHA-256 f563066547134fbcb063ea8e47458c84499e14c2d784b0a13acd34acfc418176. Scratch candidate SHA-256 37b19a84839300ed4df404a35a35092b39d4257c10d813578f8250c5784f4192. Both inputs were checked before save. The diagnostic build used both verified files.

The full r04 wall/floor mesh is restored, including the 648 r05-removed faces: gable, upper plaster, ceiling, trusses and lobby slate. Tile is above the original floor. Furniture uses r04 faces, retaining only a subset of r05 removals that is entirely within x=-15.42..12.18, y=22.08..35.42, z=0.30..3.10; 12,588 faces removed versus 13,202 in r05. This is a containment screen, not evidence that each face represents an obsolete complete object. The daylight render exposes residual old counter/sign fragments; this postprocess needs component-level inspection and cleanup before handoff. The r05 guard removals remain. No claims that upper spaces or lobby match reality follow from restoration.

Fresh-opened in Blender 5.3; expected asset collection exists, zero linked libraries, zero unpacked file images. Baseline, r05 and candidate cutaways use the same transient clipping and camera; upper_lobby and upper_close show the inherited upper room, roof liner, truss, and lobby transition. Cuts are visualization only, never saved into the model.

The existing modeled north dining glazing is visibly transparent in daylight_probe.png under a temporary world sky. Rays through modeled centers x=-13.4,-9.2,-5.0 encounter glazing first; the two eastern rays subsequently hit the neighboring modeled building. This shows current model geometry under these render settings, not proof of the real window assignment, spacing, views, or daylight. No exterior geometry was changed; no supported exterior fix was established in this checkpoint.

The Scholer/Denker 2005 project photographs document a past design, not the current arrangement, floor datum, fireplace location or precise mapping of pictured rooms and windows. Current identified photos and dated plans/sections remain needed. The candidate still has hypothetical fireplace placement, low ceiling and generic furnishing arrangement.

[r04 cutaway](r04_upper_lobby.png) · [r05 cutaway](r05_upper_lobby.png) · [Restored cutaway](restored_upper_lobby.png) · [Daylight probe](daylight_probe.png)
