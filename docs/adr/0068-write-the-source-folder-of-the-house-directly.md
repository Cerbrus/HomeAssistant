# ADR-0068: Write the source folder of the house directly

- **Status:** Accepted
- **Date:** 2027-01-01
- **Origin:** Recorded at decision time

## Context

The generator of the house wrote the configuration of Easy Floorplan, the card that showed the map before House Card. A converter in the repository of House Card turned that into the source folder the card builds from. The owner had that converter removed from the card: Easy Floorplan is no longer relevant to it. The house could then no longer be built.

## Decision

`house.py` writes the source folder of House Card itself, through `source.py`. Nothing in `tools/house-map` has the shape of Easy Floorplan any more, and the build does not use a converter.

## Alternatives considered

- Keep the converter in this repository: it keeps a shape alive that nothing else uses.
- Build with an old version of the card for the converting step: works until the format of the card moves on.
- Put the converter back in the card: undoes what the owner asked for.

## Consequences

- `ground-floor.json` holds the ground floor in the words of House Card: `badges` for what were items, no card options of Easy Floorplan. Its three plain models and the 2D symbol of the stairs, which came from Easy Floorplan's own symbols, are kept there as `models` and `symbols`.
- In the generator a device key (`entity`, `shutterEntity`, `activeColor` and the actions) stays on the wall opening, piece of furniture or lamp it belongs to. `source.py` moves it to the device file of the floor, so the house files hold no entity.
- At the switch the built house was equal to the one before, byte for byte, with the same version.
- A key that is new in House Card can be written by `house.py` right away; there is no converter to teach it.
