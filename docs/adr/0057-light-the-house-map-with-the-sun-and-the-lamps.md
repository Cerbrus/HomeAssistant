# ADR-0057: Light the house map with the sun and the lamps

- **Status:** Accepted
- **Date:** 2026-12-27
- **Origin:** Recorded at decision time

## Context

The house map ([ADR-0054](0054-house-map-in-3d-with-our-own-renderer.md)) always had the same even light: a lamp that was on only got a yellow marker. The owner wanted a switched light to light up the model, and sunlight at the angle that belongs to the time and the season.

Only three lamps can be switched by Home Assistant, and the map usually shows the house cut open.

## Decision

The map is lit by the calculated position of the sun and by the lamps in the house. An opened floor is lit as if the rest of the house is still on top of it, lamps that Home Assistant does not know are on from sunset to midnight, and the night stays bright enough to read the map. Clouds weaken the sun, another moment can be chosen, and a switch turns all of it off.

## Alternatives considered

- **Let the sun shine into the opened house from above**: lights the rooms evenly, but not where the sun really comes in.
- **A realistic night**: rooms without a lamp would be black, and the markers would float in the dark.
- **Only the lamps Home Assistant knows**: most rooms would stay dark all evening.
- **Read the position from `sun.sun`**: it only knows the present, and the map also shows other moments.
- **The lights of three.js**: they draw their shadows with their own shaders and cannot leave the hidden floors in the shadows. Every extra shader makes Firefox stand still longer ([ADR-0055](0055-wait-for-firefox-shaders-behind-a-fence.md)).

## Consequences

- In the evening the map shows light in rooms where it may be off. The marker of a lamp still shows its real state, and a lamp follows its switch once it gets an `entity`.
- Drawing a frame takes 1 to 3 ms longer by day and 2 to 10 ms in the evening, when all lamps of a floor are on, and the textures appear about 0.3 seconds later in Firefox.
- A model that gives light needs a light source in `house.py` and a part with `glow`.
