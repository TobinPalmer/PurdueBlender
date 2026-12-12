# Lawson Hall r05 independent review

**Exterior 8.73/10. Interior 8.25/10.** r04 received 8.73 exterior and 7.41 interior. Both r05 scores remain below the 10.00 acceptance threshold.

I reopened SHA-256 `9ae0dfdc844e99be9ba3cb94e65171713970dd78a3e82c40ffefcaa4dbc42491` independently in Blender 5.3.0. The saved asset links the expected scene and collection, keeps an identity root and the r04 bounds, and has no missing mesh materials, unpacked external images or linked libraries. The exterior group fingerprints match r04. I visually checked seven fresh independent cameras and the 12-view r05 render packet. Findings outside the refreshed camera set carry forward from r04. [Exact reopen and probe](fresh_open.json) · [Independent cameras](independent_renders/metadata.json) · [Exterior fingerprints](exterior_r05.json) · [Scored results](result.json)

## Exterior

| Criterion | Award |
| --- | ---: |
| Windows and openings | 2.76 / 3.00 |
| Signature architecture | 2.17 / 2.50 |
| Proportions and roof | 1.82 / 2.00 |
| Materials and colour | 1.12 / 1.50 |
| Whole-building consistency | 0.86 / 1.00 |

The verified exterior retains the six south L2 apertures, ten-by-six curved Commons, raised terrace door and guard, vestibule and five crickets. Brick remains visibly pale, the street-level pavilion trim heavy, and the north and west close views incomplete. [Exterior southeast](../r05/renders/exterior_southeast.jpg) · [Exterior northwest](../r05/renders/exterior_northwest.jpg) · [Actual and modeled exterior](../review_r04/exterior_pairs.jpg)

## Interior

| Criterion | Award |
| --- | ---: |
| Floor levels and slabs | 2.66 / 3.00 |
| Layout follows evidence | 2.36 / 3.00 |
| Signature interior spaces | 1.63 / 2.00 |
| Materials, ceilings, lighting and glazing | 1.60 / 2.00 |

The NE and SW stairwells now connect L1, L2 and L3 in the sampled saved geometry. All 288 tread samples and 24 turn samples hit their expected elevations, and all 24 portal approach rays were clear. One of 1,056 rising flight rays hit an inherited NE lower-flight steel rail at a 1.90 m test offset, at local (9.416, 36.473, 3.238) m. The Commons aperture and its monumental stair remain open at the checked positions. [Independent probe](fresh_open.json) · [NE flight](../r05/renders/ne_enclosed_stair.jpg) · [SW flight](../r05/renders/sw_enclosed_stair.jpg)

The previously floating café tabletops now have bases and pedestals, and the Commons furniture and patterned carpet are closer to the architect’s photo. At six sampled oak chairs, the modeled seat tops and backrest bottoms have a 64 mm separation. The L2 Data Center has a continuous glazed frontage with visible racks and an adjacent open guard. The glass still shows brighter highlights than the photo, and the L1 finishes and blank panels remain simplified. Upper conference and lounge fit-out and most private rooms remain incomplete or poorly evidenced. Fully subterranean basement remains the documented scope exclusion. [Interior changes](interior_changes.jpg) · [Floor and chair detail](independent_renders/commons_floor_unobstructed.jpg) · [Data Center](../r05/renders/data_center.jpg) · [Upper gallery](../r05/renders/commons_gallery.jpg)
