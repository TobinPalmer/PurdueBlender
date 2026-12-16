# Exterior review · 15 December 2026

The [campus tables](../../README.md) now show **233 of 240 exteriors at 9.0 or higher**. Of the 37 graded buildings below 9.0 at the start, 32 reached the target and five remain below. Two more buildings lack enough evidence for official grades. All 238 existing interior grades were retained. The campus total at 9.0 or higher on both measures is 150.

## Remaining photographic gaps

| Row | Building | Exterior | Missing comparison |
| ---: | --- | ---: | --- |
| 155 | [Veterinary Animal Isolation Building 2](revisions/155/exterior9/README.md) | 8.6 | Canopy construction, east plaque and side window spacing |
| 161 | [Animal Holding Facility](revisions/161/exterior9/README.md) | 8.4 | Loading court, high windows, door surrounds and finishes |
| 170 | [Veterinary Medicine Isolation Facility](revisions/170/exterior9/README.md) | 8.8 | Entry and windows along both wings. The archived stall photograph only establishes interior details. |
| 184 | [Utility Plant Office Facility](revisions/184/exterior9/README.md) | 8.4 | East approach, office glazing and service elevation at 419 S Grant Street |
| 224 | [Zundo Family Dentistry](revisions/224/exterior9/README.md) | 8.6 | Patient porch and operatory wall at 1827 Northwestern Avenue |
| 807 | [Well House No. 9](../purdue_well_house_9/exterior9/README.md) | Ungraded | Door, ventilation openings and interior equipment at 550 Service Drive |
| 810 | [Transportation Service Wash Facility](../purdue_transportation_service_wash/exterior9/README.md) | Ungraded | Both ends of the lane and wash equipment at 308 S Russell Street |

The [Purdue event directory](https://events.purdue.edu/api/2/places?pp=100&page=3) lists several of these facilities without a dedicated photograph. The shared university arch displayed on the wash facility, isolation facility and utility office pages is unrelated. Images of the Wade plant, grounds shops and Brunner animal hospital do not establish the elevations of nearby buildings. The [Zundo office page](https://www.zundodental.com/office-location) establishes the address. A historic house sale at 1823 Northwestern cannot confirm the current clinic. Site outlines and roof photographs remain useful for massing.

## New evidence and checks

- The [library annual report](https://wlaf.lib.in.us/wp-content/uploads/2024/11/10-09-2024-West-Lafayette-Public-Library-Board-Minutes-and-Documents.pdf#page=24) resolved the porch and ramp at [Caretaker’s Cottage](revisions/226/exterior9/README.md). The [city parks plan](https://d3n9y02raazwpg.cloudfront.net/westlafayette/a5426554-d05c-11ec-bbb4-0050569183fa-e9e0ba67-222f-4132-8349-5acb9013866a-1656355516.pdf#page=82) supplied the [boathouse](revisions/811/exterior9/README.md) door details.
- Purdue calendar photographs resolved the [Purdue Village office](revisions/189/calendar/README.md) and [ADM teaching wing](revisions/808/calendar/README.md). The county plan, GIS ID 506, 2025 aerial and Studio M street photograph isolated the four residential gables of [Provenance 005](revisions/227/calendar/README.md). These three reports link back to the earlier passes.
- Blender 5.3.1 reopened all 37 revised libraries. The reports link to saved-file Cycles views, camera records, cutaways and SHA-256 values. The [builder](../../scripts/photo_upgrades/exterior9.py) expects the original library hashes. The three follow-up builds also use those original inputs.
- The [runtime results](../../game/readiness.json) cover 2,020 authored and surface targets across those 37 libraries. Every revised library has at least one tested target and a matching hash. This is partial game readiness. The [master check](../master_all_240/check.py) covers library hashes, links, placements and pads separately.
