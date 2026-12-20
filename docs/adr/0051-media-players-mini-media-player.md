# ADR-0051: Show the media players with Mini Media Player

- **Status:** Accepted
- **Date:** 2026-12-20
- **Origin:** Recorded at decision time

## Context

The Media view's Now playing column showed the LG TV, the bedroom TV's Chromecast and Spotify with the built-in media control card. The owner found it poor and asked for alternatives. Several cards were tried side by side on the view before one was kept.

## Decision

The three media players on the Media view use Mini Media Player (`kalkih/mini-media-player`), one card per player. The LG TV and Spotify cards have a source dropdown: the TV's apps and inputs, and the devices Spotify can play on.

## Alternatives considered

- The built-in media control card: the starting point, which the owner found poor.
- Mushroom media player card and Bubble Card's media player (both already installed): tried next to it, not better in the owner's view.
- Yet Another Media Player (`jianyu-li/yet-another-media-player`): one card for all players with chips to switch between them; tried and found disappointing, then uninstalled.
- LG WebOS Remote Control (`madmicio/LG-WebOS-Remote-Control`): a full LG remote card, tried under the media players and removed at the owner's request, then uninstalled.

## Consequences

- One more Marketplace download to keep up to date ([ADR-0019](0019-lean-marketplace.md)).
- No card browses Spotify's library; a playlist or album is picked through Browse media in the Spotify player's more-info dialog.
- Spotify names its devices after the names in their own apps, so the Chromecast shows there under its Google Home name, not as Bedroom TV.
