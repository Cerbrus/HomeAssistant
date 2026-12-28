# ADR-0058: Shade only what is seen on the house map, and fewer pixels while it turns

- **Status:** Accepted
- **Date:** 2026-12-28
- **Origin:** Recorded at decision time

## Context

Since the lighting ([ADR-0057](0057-light-the-house-map-with-the-sun-and-the-lamps.md)) every pixel of the house map loops over up to 25 lamps. Turning the map felt slow. Measured on the owner's laptop, in Chromium and Firefox, with all lamps lit:

- a frame took 14 to 18 ms, of which the lamps were about half;
- the lookups in the shadow maps, the textures and the 4x anti-aliasing cost nothing that could be measured;
- most of the lamp work was spent on surfaces that were painted over afterwards: rooms behind walls, floors and the roof.

## Decision

Draw the solid parts of the house twice: first only their depth, then their colours, so that the lighting is only worked out for the pixels that stay in sight (`shade` in `view.js`). And while the camera moves, draw on at most 1.8 million pixels (`MOVING_PIXELS`) and let the browser enlarge the picture; 0.2 seconds after the last move (`SHARP_MS`) the map is drawn sharp again.

## Alternatives considered

- **Fewer lamps per pixel**, by sending only the lamps of the storeys in view: about 2 ms is left for the lamps after the depth pass, so little to gain. Kept for when it is needed.
- **Lamp shadows without lookups, simpler textures, no anti-aliasing**: no measurable gain, and each changes the look.
- **A fixed smaller scale while turning** (half, or two thirds): too soft on a normal screen and too little on a large sharp one. A number of pixels follows the cost.
- **Only the depth pass**: brings a frame to 8 to 9 ms, which holds 60 frames per second but not the 120 of the laptop screen. The owner chose both.

## Consequences

- Measured while turning, all lamps lit: 4 to 8 ms per frame, down from 9 to 20 in the same runs.
- The picture at rest is the same as before: 48 views compared per browser, equal in Firefox, and in Chromium one view differs by one step of brightness in five pixels.
- While the map turns it is less sharp on a large screen with a high pixel density. On a screen that already has fewer pixels than the limit nothing changes.
- The canvas changes size at the start and the end of a move. Everything that works in canvas pixels must use `ratio` of the view, not `devicePixelRatio`.
- The solid parts are sent to the graphics card twice. That costs less than what it saves, as long as their shading stays the expensive part.
- Only parts with the lit, opaque material take part in the depth pass (`shade`). A new opaque kind of material is drawn as before until it is added there.
