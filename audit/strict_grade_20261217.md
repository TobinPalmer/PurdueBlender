# Strict public-evidence photographic grade · 2026-12-17

This review grades the current saved files in `modular/buildings/` against public photographs, official floor plans, GIS/aerial sources, and public room information. Earlier project scores were treated as claims to re-check. A feature received credit only when it was visible in a public source, measured from a cited plan/GIS source, or clearly labeled as an estimate.

## Summary

| Building | Exterior | Interior | Strict combined result |
|---|---:|---:|---:|
| Lambertus Hall | **8.1/10** | **7.6/10** | **7.9/10** |
| Wiley Hall | **8.7/10** | **7.2/10** | **8.0/10** |
| WALC | **8.9/10** | **8.5/10** | **8.7/10** |

These are photographic-fidelity grades, not technical pass/fail grades. All three assets reopened in Blender 5.3.1 and passed the render-profile mesh QA check with no geometry errors.

## Lambertus Hall

Sources included Purdue GIS FID 433, the BSA project-story plans, Purdue Industrial Engineering material, Ennead and BSA photographs, Brickworks photographs, the Indiana orthophoto, and the public [Ennead project page](https://ennead.com/work/purdue-university-dudley-and-lambertus-hall/), [BSA project page](https://www.bsadesign.com/project/dudley-hall-and-lambertus-hall/), [Purdue IE description](https://engineering.purdue.edu/IE/Research/Gateway%20Labs/lambertus), and [public LMBS room listing](https://boiler.tools/rooms/lmbs).

| Criterion | Exterior | Interior | Strict finding |
|---|---:|---:|---|
| Identity and footprint | 2.0/2.0 | 1.0/1.0 | GIS shell and local footprint match strongly. |
| Floors, roof, and proportions | 1.7/2.0 | 1.8/2.0 | Floors and plan registration are strong. Roof equipment and some high-bay ceiling structure remain simplified. |
| Openings and circulation | 1.8/2.5 | 1.7/2.0 | West upper rhythm is convincing. West L1 mullions do not align to the photographed upper rhythm. The northeast stair is correctly peripheral in the current file. |
| Signature architecture and rooms | 1.5/2.0 | 1.4/2.5 | High bay, lobby, alcoves, labs, and active-learning rooms are represented. North/east facade details and L3/L5 fit-outs have limited direct public photography. |
| Materials, lighting, and consistency | 1.1/1.5 | 1.7/2.5 | Brick and glazing are close but the spandrels read too dark and matte. Interiors are visibly darker and more generic than BSA/Ennead photographs. |
| **Total** | **8.1/10** | **7.6/10** | Prior review's unresolved deductions remain materially relevant. |

The focused L3 table groups improve capacity plausibility. They do not establish canonical seating counts because Purdue does not publish capacities for these active-learning rooms.

## Wiley Hall

Sources included Purdue University Residences, the official Wiley room information and dimensions, Purdue ASC, the official Wiley layout SVG, Purdue GIS OBJECTID 290, Indiana LiDAR, eight street-level views, the official housing photograph, and public [Wiley residence information](https://www.housing.purdue.edu/my-housing/options/residence-halls/wiley.html), [ASC page](https://www.purdue.edu/asc/), and [Wiley layout SVG](https://www.housing.purdue.edu/images/measurements/layouts/svgs/wiley_rmlayout_1.svg).

| Criterion | Exterior | Interior | Strict finding |
|---|---:|---:|---|
| Identity, H-plan, and placement | 2.0/2.0 | 1.0/1.0 | GIS and aerial agreement are strong. |
| Facade, windows, and roof | 1.8/2.0 | 1.0/1.5 | Coral spandrels, limestone base, projecting stair towers, and links are recognizable. Some roof and service details remain inferred. |
| Entries, circulation, and room partitions | 1.8/2.0 | 1.7/2.5 | Exterior entries and corridors read well. The saved interior is a visual interpretation rather than an as-built plan for every bathroom, shaft, and dorm bay. |
| Materials and public-photo match | 1.6/2.0 | 1.5/2.5 | Exterior palette is close. Interior public references show richer, more occupied lounges and more specific corridor/bath finishes than the sparse render suite. |
| Unsupported additions and consistency | 1.5/2.0 | 2.0/2.5 | The new WAR room is spatially coherent and branches beside ASC, but no public Purdue source establishes a canonical WAR room capacity or layout. Its 24 seats are an explicit estimate. |
| **Total** | **8.7/10** | **7.2/10** | Strong exterior reconstruction. Interior should remain below 9 until as-built room plans or more public interior photography support the detailed claims. |

The official Purdue housing page supports 14 × 16 ft standard doubles and the listed amenities. It does not support the full modeled service layout or WAR capacity. The ASC location is supported by Purdue's ASC page, while the WAR-room label and 24-seat count remain unsupported estimates.

## WALC

Sources included Purdue GIS FID 906, Indiana LiDAR, the official WALC classroom plans, Purdue Registrar seating charts, BSA interior/exterior photographs, Turner Construction photographs, Purdue newsroom and library photographs, public aerial imagery, and the public [WALC classroom database](https://www.purdue.edu/registrar/faculty-staff/scheduling/classroom-database/), [BSA Active Learning Center page](https://www.bsadesign.com/project/active-learning-center/), [Turner project page](https://www.turnerconstruction.com/projects/purdue-university-wilmeth-active-learning-center), and [Purdue floor-plan page](https://www.purdue.edu/activelearning/walcrooms1/index.php).

| Criterion | Exterior | Interior | Strict finding |
|---|---:|---:|---|
| Identity, footprint, and height | 2.0/2.0 | 1.0/1.0 | GIS and LiDAR agreement are unusually strong. |
| Openings, roof, and silhouette | 1.9/2.0 | 1.8/2.0 | Roof monitor, wings, brick, limestone, canopies, and major opening rhythms are convincing. Fine facade details remain simplified in places. |
| Signature architecture and spaces | 2.2/2.5 | 2.1/2.5 | Atrium, reading room, theater, stacks, and walkway are all present. Some furniture, acoustic, and service details are modeled representations. |
| Materials and lighting | 1.5/2.0 | 1.5/2.0 | Brick, tile, limestone, glass, and major interior finishes are close. Render lighting is cleaner and less varied than public photographs. |
| Capacity and plan evidence | 1.3/1.5 | 2.1/2.5 | Official Registrar counts support 1018, 1055, 1132, and 2088 capacities. Four accessible markers were added. Basement mechanical and finish details remain estimated. |
| **Total** | **8.9/10** | **8.5/10** | Best of the three on combined public evidence, while still below a strict 9+ interior bar. |

## Technical and evidence notes

- Current files reopened successfully in Blender 5.3.1.
- Current focused QA records are [Lambertus](lambertus_hall/second_pass/focused_qa.json), [Wiley](wiley_hall/second_pass/focused_qa.json), and [WALC](walc/second_pass/focused_qa.json).
- The review does not treat generated renders, prior evaluator assertions, or unsupported room labels as public evidence.
- Lambertus has the largest direct-evidence gap on north/east exterior details and unphotographed L3/L5 interiors.
- Wiley has the largest interior evidence gap, especially for the detailed bathroom/service assumptions and the new WAR room.
- WALC has the strongest official plan and capacity evidence, with remaining uncertainty concentrated in basement details and small service zones.
