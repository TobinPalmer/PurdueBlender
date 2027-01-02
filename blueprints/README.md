# Purdue West Lafayette blueprints

Architectural blueprints, floor plans and construction drawings of buildings on the Purdue West Lafayette campus, collected as modeling references.

## Layout

    blueprints/
      README.md
      INDEX.md       one row per building, with links
      STANDARD.md    the standard plan format
    research/second_pass/buildings/<building_id>/references/
      SOURCE.md
      TOURS.md
      <drawing files>
    research/second_pass/interior_audit/<building_id>.md

- All collected material goes in the building's `references/` folder, not under `blueprints/`. Use the existing `<building_id>` folder if there is one.
- File names: descriptive, with underscores, naming the building and what the drawing shows, plus the year if known.
- Keep the original file as downloaded. Do not upscale or redraw it.

## SOURCE.md

Every references folder needs one, with an entry for each file:

- File name
- Origin URL (the page where the item is described, plus the direct file link if different)
- Collection or archive
- Date accessed (YYYY-MM-DD)
- Rights or usage statement shown by the source, or "none stated"

## What belongs here

- Actual plans, elevations, sections and construction drawings. Photos, artist renderings and campus maps do not count.
- Only material that anyone can open publicly. Nothing from behind a login, and nothing marked confidential or restricted. This repository is public.
- Upload the image files themselves, including scans whose source says "All rights reserved" (owner decision, 2027-01-01). Always record the rights line in SOURCE.md.
