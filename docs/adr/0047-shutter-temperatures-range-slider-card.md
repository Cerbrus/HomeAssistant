# ADR-0047: Set the shutter temperatures with Range Slider Card

- **Status:** Accepted
- **Date:** 2026-12-08
- **Origin:** Recorded at decision time

## Context

"Shutters - Automate open" only opens the shutters when the Buienradar temperature is between a minimum and a maximum. Both became helpers (`input_number.shutters_minimum_temperature`, `input_number.shutters_maximum_temperature`) so they can be changed from the Home view. The owner wanted one slider with two handles for the pair instead of two separate values. Home Assistant has no such card built in, and none of the widely used slider cards (slider-entity-row, Slider Button Card, My Cards, Mushroom, Custom Features for Home Assistant Cards) has a second handle.

## Decision

The shutter temperatures are set with Range Slider Card (`baghamut/range-slider-card`) under the shutters on the Home view. The choice between the two-handle cards was the owner's visual preference.

## Alternatives considered

- Entity Range Slider (`mm98/ha-entity-range-slider`): looks like the built-in number slider; the owner preferred the look of Range Slider Card.
- Flex Slider Card (`marsoupilami25/flex-slider-card`) and its origin range-slider-card (`Gasp96/range-slider-card`): the most downloaded and the most starred two-handle cards, but not preferred.
- A glance with the two helpers: no extra card, but two separate values instead of one range.
- The thermostat card in heat/cool mode: has two handles, but needs a climate entity.

## Consequences

- None of the two-handle cards was proven when this was chosen: Range Slider Card had no stars and under 50 downloads. If it stops working, the glance with the two helpers is the fallback.
- Both helpers have the same range, -10 to 35 °C, so neither handle can set a value its helper refuses.
- The card keeps the handles at least 1 °C apart; a handle pushes the other along. A value set elsewhere, such as in a helper's own dialog, is not checked against the other.
