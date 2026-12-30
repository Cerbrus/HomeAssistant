# ADR-0059: Correct the 2D drawing of the card instead of replacing it

- **Status:** Superseded by [ADR-0063](0063-show-the-house-with-house-card.md)
- **Date:** 2026-12-28
- **Origin:** Recorded at decision time

## Context

2D on the house map is drawn by Easy Floorplan. It draws every wall as a line of at most 10 cm with round ends, so thick walls did not meet each other or the rooms. The furniture is see-through and in the order of the configuration, so lines ran through each other.

## Decision

The card keeps drawing 2D. `plan.js` replaces its walls with one shape at their true thickness, sorts the furniture by height and makes the fills solid in the same tint.

## Alternatives considered

- **Our own renderer, looking straight down**: correct by nature, and built as a trial, but it looks like the 3D view. The owner likes the style of the card's 2D drawing and only wanted the walls and the overlaps to make sense.
- **Thicker lines in the card**: it caps the thickness at 10 cm, and cuts its doors and windows for that size.

## Consequences

- `plan.js` depends on class names of the card (`fp-wall-neon`, `fp-furniture`), so an update of Easy Floorplan can break it. `npm run check` covers it.
- If our renderer switches itself off, the card's own walls return.
