# Hicks Undergraduate Library r04

The saved asset is `modular/buildings/hicks_library.blend`, SHA-256 `632112f0b9d6f914b7e8ebeba76d799e8f4c0f869e7a9285423060ca438c4dce`. The builder requires the reviewed r03 baseline `4baa83081fa49493ecbef387f492ee957ddf61b43449d771534745949f0d5cfd`. This is builder evidence. The independent visual review assigns the exterior and interior scores.

## Exterior corrections

- The brick soldier courses now sit flush with the surrounding running bond. The recess soffits meet the brick heads directly across all four façades. This follows the transition visible at the West entrance and northeast corner. [West entrance photo](../sources/lib17_west_1200x1200.jpg) and [northeast photo](../sources/wilcox15_ne_1920x1278.jpg)
- The East fixed storefront uses four nominal 1.189 m bays beyond the south double door. The false 0.45 m sliver is gone. Small white lettering replaces the placeholder door bars, and the unsupported duplicate yellow notice is removed. [East storefront photo](../sources/phys23_ne_corner_616x409.jpg), [West entrance photo](../sources/lib17_west_1200x1200.jpg), and [r03 independent review](../review_r03/review.md)
- The berm face uses warmer terracotta-buff pavers. The cheeks meet the sloped finish and the exposed toe is 85 mm high. A 25 mm limestone end cap seats in the brick toe curb. Brick material color variation is wider than r03. [Northeast photo](../sources/wilcox15_ne_1920x1278.jpg) and [r03 independent review](../review_r03/review.md)
- The site bounds and roof are retained from r03. The external glazing keeps the reviewed tint from outside. Interior views look through the single-sided glazing without the earlier opaque back-side Fresnel reflection.

## Pavilion and Ground stair vestibule

The foyer contains the paired bronze-glazed vestibule doors and illuminated exit lettering, cream end partitions, bronze and oak stairwell guards, central north bridge, warm quarry tile and cocoa runners, cylindrical urns, exposed north brick and ceiling bays with linear troffers. The south approach has a separate vestibule and paired elevator portals. The new stairwells consist of two outward lower flights, two intermediate landings and two inward upper flights. Each flight has 15 risers of 177.8 mm with freestanding dark treads, stringers and oak rail caps. They connect the +0.030 m pavilion with the −5.304 m Ground vestibule. The inherited spiral and associated guards were removed. Two schematic bistro tables and their supports had encroached on the lower flight entries and were removed. [Foyer photos](../sources/earchives_pulibraries_147_149_foyer.jpg), [switchback stair photos](../sources/earchives_pulibraries_240_275_stair_flights.jpg), [Ground emergency plan](../sources/purdue_hiks_g_ees_2026.jpg), and [interior dossier](../../../../research/second_pass/buildings/hicks_library/interior_layout.md)

The dossier estimates the pavilion partition locations from photographs and stair alignment because Purdue did not publish a separate 1F floor plan. The archival murals remain omitted because their current installation is unverified. The reconstructed interior reaches the Ground stair vestibule. The wider Ground and Basement remain represented by the inherited partial model. The documented study commons, basement wings, tunnel connections and south light court are outside this reconstruction.

## Saved-file evidence

- [Build log](build_log.json) records the input and output hashes, rebuilt meshes, materials and storefront schedule.
- [Blender 5.3.0 fresh reopen](fresh_open.json) verifies the named scene, collection, identity root, preserved bounds, and zero missing materials, linked libraries or external images.
- [Pavilion geometry checks](pavilion_geometry.json) record the exact saved asset hash, equal East mullion spacing, 168 successful tread and headroom samples, six successful intermediate landing samples, and the central bridge and Ground vestibule floor checks.
- [Exterior render settings](exterior_final/render_settings.json) document four sides, four obliques, the roof, three details and the existing PHYS23 matched camera. [Interior render settings](interior_final/render_settings.json) document the two archival foyer directions, central bridge, both stair viewpoints, south vestibule and Ground entry.
