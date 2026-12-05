# ADR-0045: Draw the Heating view's graphs with Statistics Graph Chart Card

- **Status:** Accepted
- **Date:** 2026-12-05
- **Origin:** Recorded at decision time

## Context

The graphs on the Heating view used the built-in history graph card. Its lines are jagged, and its titles are larger than a tile's name. The owner asked for smoother graphs and compared alternatives side by side on the view.

## Decision

Every graph on the Heating view is a Statistics Graph Chart Card, wrapped in Config Template Card so its period follows `input_select.heating_graph_period`. The choice was the owner's visual preference.

## Alternatives considered

- mini-graph-card: compared side by side; the owner preferred the look of Statistics Graph Chart Card. It was removed again.
- apexcharts-card: archived, and the Marketplace refuses to download it.
- The built-in history graph card, restyled with card-mod: still jagged.

## Consequences

- Statistics Graph Chart Card is closed source under a proprietary licence; it is kept as long as it works.
- The heating periods on the thermostat graph come from `sensor.heating_zone_temperature_while_heating`, which only exists for that graph.
- A fill colour must be a hex value; a CSS variable renders grey.
- card-mod stays installed for styling that the cards' own options cannot do, such as the period pills next to the title in the view's header.
