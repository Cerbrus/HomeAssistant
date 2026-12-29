# Integrations

## Devices and services

| Integration | Source | Configured in | Used for |
| --- | --- | --- | --- |
| Tuya Local | Marketplace | UI | Shutters, front door light, office lights, bathroom fan, freezer socket ([ADR-0003](adr/0003-tuya-local-over-tuya-cloud.md)) |
| ICS-2000 (KlikAanKlikUit) | Marketplace | `_yaml/light.yaml` | Bedroom light |
| Bosch thermostat (EasyControl CT200, cloud API) | Marketplace | UI | Heating zone, boiler, hot water tank ([ADR-0021](adr/0021-cloud-integrations-bosch-solis.md)) |
| SolisCloud | Marketplace | UI | Solar inverter ([ADR-0021](adr/0021-cloud-integrations-bosch-solis.md)) |
| Anker eufy Home Security | Marketplace | UI | Video doorbell and HomeBase: ring and detection events, live view, alarm panel ([ADR-0027](adr/0027-eufy-via-eufy-home-security.md)) |
| DSMR Reader | Core, over MQTT | UI | Smart meter: electricity and gas |
| MQTT | Core | UI | Mosquitto broker |
| Forecast.Solar | Core | UI | Solar production forecast |
| Google Cast, Android TV Remote | Core | UI | Chromecast on the LG TV |
| LG webOS TV | Core | UI | LG TV in the living room |
| Wake on LAN | Core | UI | Turning the LG TV on from standby (`button.lg_tv_wake`) |
| Spotify | Core | UI | Music playback |
| OctoPrint | Core | UI | 3D printer, unavailable while the printer is off |
| IPP | Core | UI | Printer ink levels |
| Pi-hole | Core | UI | One entry per Pi-hole (Pi-hole 1 and Pi-hole 2): DNS statistics and the blocking switch. The combined Pi-hole Card on the System view pauses blocking on both through it |
| Ping | Core | UI | One entry each for the internet (a public DNS server), the gateway, both access points and both network switches: whether they answer, checked every 30 seconds, plus the average latency to the internet ([ADR-0052](adr/0052-watch-the-network-with-ping.md)) |
| Generic Camera | Core | UI | The screen of the e-paper display on the Pi-hole as a picture, drawn by the display itself with fresh numbers at most every 2 minutes |
| Raspberry Pi GPIO | Marketplace | `_yaml/switch.yaml` | Cooling fan switch |
| Plex Media Server | Core | UI | Number of active streams; a media player per client while it plays |
| Radarr, Sonarr | Core | UI | Upcoming movies and episodes as calendars, health, queue |
| Transmission | Core | UI | Download and upload speed, torrent counts, start/stop and turtle mode switches |
| Mobile App, iOS | Core | UI | Phone presence, notifications |
| Proximity | Core | UI | Distance to zone Home and direction of travel of `person.cerbrus`, tolerance 100 m; drives the heating's away mode ([ADR-0044](adr/0044-heating-follows-distance-and-direction.md)) |

## Information sources

| Integration | Used for |
| --- | --- |
| Buienradar | Weather, temperature condition for the shutters, outdoor temperature on the Home and Heating views (the Bosch value is whole degrees and updates slowly) |
| Met.no | Default weather entity |
| Twente Milieu | Waste pickup dates |
| Google Calendar | Calendars |
| Sun | Sunrise and sunset triggers |
| EnergyZero | Hourly electricity and daily gas market prices for the energy cost ([ADR-0024](adr/0024-energy-cost-energyzero-plus-markup.md)) |

## System

| Integration | Used for |
| --- | --- |
| HA-MCP (File & YAML Tools, Server) | Lets Claude Code manage the instance ([ADR-0014](adr/0014-ha-mcp-in-process-lan-only.md)) |
| Marketplace | Community integrations and cards ([ADR-0015](adr/0015-marketplace-migration.md)) |
| DuckDNS | Keeps the DuckDNS name on the current public address |
| Discord | Boot notification |
| GitHub | Sensors for this repository |
| System Monitor, Version, Time & Date | Values shown in the boot notification and dashboards |
| Backup, Supervisor, Raspberry Pi, Raspberry Pi Power Supply Checker, Bluetooth, go2rtc, Analytics | Defaults from onboarding |

## Energy dashboard

| Source | Entities |
| --- | --- |
| Grid, tariff 1 and 2 | DSMR Reader delivered and returned readings |
| Solar | Solis inverter total energy, with the Forecast.Solar forecast |
| Gas | DSMR Reader gas reading |

Cost is tracked with price entities ([ADR-0024](adr/0024-energy-cost-energyzero-plus-markup.md)):

| Source | Price entity |
| --- | --- |
| Grid consumption, both tariffs | `sensor.energy_price_electricity_all_in` |
| Grid return, both tariffs | `sensor.energy_price_electricity_return` |
| Gas | `sensor.energy_price_gas_all_in` |

No individual device consumption is configured.

## Marketplace frontend downloads

Bubble Card, Mushroom, Power Flow Card Plus, Weather Radar Card, Pi-hole Card, Statistics Graph Chart Card, Config Template Card, card-mod, Range Slider Card, Mini Media Player, Easy Floorplan, House Card (our own, a custom repository) and Sidebar Organizer. Statistics Graph Chart Card draws the smoothed graphs on the Energy, Heating, Media, System and Pis views ([ADR-0045](adr/0045-heating-graphs-statistics-graph-chart-card.md), [ADR-0048](adr/0048-graphs-statistics-graph-chart-card-on-every-view.md)); Config Template Card wraps them so they follow the view's graph period helper. card-mod restyles cards where their own options fall short, such as the period pills next to the title in those views' headers, colours the icons on the Pis view, and pads the TV app logos on the Media view and gives them their hover and tap effects. Range Slider Card sets the shutters' minimum and maximum temperature with one slider ([ADR-0047](adr/0047-shutter-temperatures-range-slider-card.md)). Mini Media Player shows the LG TV, the bedroom TV and Spotify on the Media view ([ADR-0051](adr/0051-media-players-mini-media-player.md)). Easy Floorplan holds the map on the House dashboard; its 3D view is drawn by our own `www/house-map.js` ([ADR-0054](adr/0054-house-map-in-3d-with-our-own-renderer.md)), so an update of this card needs the check in [house-map.md](house-map.md#after-an-update-of-easy-floorplan) first. Only what a dashboard uses is kept; a new card is downloaded after the owner confirms it ([ADR-0019](adr/0019-lean-marketplace.md)).

The eufy camera card and the eufy HomeBase card are not downloads: the Anker eufy Home Security integration serves them and registers their dashboard resources itself.

## Removed on 2026-11-21

Bring!, Tuya (cloud), Shopping list, Radio Browser, Google Translate TTS, and the unconfigured downloads Pirate Weather and Spotcast.
