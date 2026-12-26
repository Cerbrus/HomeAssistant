# Devices

## Floors and areas

| Floor | Areas |
| --- | --- |
| Ground floor | Living Room, Front of house, Utility room, Network |
| First floor | Office, Bathroom, Bedroom |
| No floor | Media, System (virtual areas for software entities) |

## Physical devices

| Area | Device | Integration | Notes |
| --- | --- | --- | --- |
| Living Room | Shutter - Back | Tuya Local | `cover.shutter_back` |
| Living Room | Shutter - Front | Tuya Local | `cover.shutter_front` |
| Living Room | LG TV | LG webOS TV, Wake on LAN | 55UJ634V-ZD, an older webOS model. `media_player.lg_tv` (power off, volume, sources, apps), `switch.lg_tv_screen` (disabled by the integration), `button.lg_tv_wake`. In standby the TV does not listen on the network, so turning it on sends a Wake on LAN packet (automation Media - Wake LG TV); this needs **Mobile TV On** switched on in the TV's settings |
| Living Room | Chromecast | Google Cast, Android TV Remote | Chromecast HD on the LG TV. `media_player.chromecast` (Cast: playback and casting), `media_player.chromecast_remote` and `remote.chromecast` (Android TV Remote: remote control, apps). A factory reset gives it a new Cast identity, so Google Cast adds it as a new device, and Android TV Remote has to be paired again |
| Living Room | HomeBase | Anker eufy Home Security | HomeBase 2: alarm panel, siren, storage |
| Front of house | Lights - Front Entrance | Tuya Local | Switched at sunset and sunrise |
| Front of house | Doorbell | Anker eufy Home Security | Video Doorbell Dual, behind the HomeBase. `camera.doorbell`, `event.doorbell_doorbell`, `event.doorbell_detection` |
| Office | Lights - Office | Tuya Local | |
| Office | Printer | IPP | Ink levels |
| Bathroom | Bathroom Fan | Tuya Local | `switch.bathroom_fan`, see below |
| Bedroom | Bedroom Light | ICS-2000 | `light.lamp` |
| Utility room | Power socket - Freezer | Tuya Local | `switch.power_socket_freezer` |
| Utility room | 3D printer | OctoPrint | Usually off |
| Network | Pi-hole 1 | Pi-hole | Entities `*.network_pi_hole_1_*`, blocking switch `switch.network_pi_hole_1` |
| Network | Pi-hole 2 | Pi-hole | Entities `*.network_pi_hole_2_*`, blocking switch `switch.network_pi_hole_2` |
| Network | Pi-hole display | Generic Camera | `camera.pi_hole_display`, shown top left on the System view; a tap opens the picture, a long press draws a new one through `rest_command.pi_hole_display_refresh` |
| Network | Internet, Gateway | Ping | `binary_sensor.internet`, `sensor.internet_round_trip_time_average`, `binary_sensor.gateway` |
| Network | Access point - Living Room, Access point - Attic | Ping | UniFi U7 Lite. `binary_sensor.access_point_living_room`, `binary_sensor.access_point_attic` |
| Network | Switch - Meter cupboard, Switch - Attic | Ping | TP-Link T1600G-28TS and TL-SG108E. `binary_sensor.switch_meter_cupboard`, `binary_sensor.switch_attic` |
| Media | Plex server, Radarr, Sonarr, Transmission | Plex Media Server, Radarr, Sonarr, Transmission | Service devices of the media apps |
| No area | EasyControl gateway, heating zone, boiler, hot water tank | Bosch | |
| No area | Solar inverter | SolisCloud | |
| No area | Smart meter | DSMR Reader | |
| System | Raspberry Pi 4, cooling fan | Raspberry Pi GPIO, command line | Shown on the Pis view |

The server Pi, Pi-hole 1 and Pi-hole 2 are no devices in Home Assistant: their state arrives through `command_line` and template sensors without a device ([architecture.md](architecture.md#state-of-the-other-pis)). The fans of the server Pi and Pi-hole 1 switch themselves; Home Assistant only shows them ([architecture.md](architecture.md#fans)).

### Bathroom fan

The fan is wired to the bathroom light: it starts with the light and keeps running on a 30 minute hardware timer after the light goes off. The Tuya switch only interrupts the fan's power. Cutting the power for a second resets that timer, which is what `script.toggle_bathroom_fan` does ([ADR-0016](adr/0016-bathroom-fan-power-cycle.md)).

### Tuya devices on the network

The Tuya devices are reached by address on the LAN. Only the freezer socket has a fixed address; the others can move after a DHCP renewal and then show as offline in Home Assistant until the entry's host is corrected ([ADR-0017](adr/0017-tuya-dynamic-leases-until-new-modem.md)).

## People and zones

| Item | Details |
| --- | --- |
| Person `Cerbrus` | Tracked by the phone's Mobile App device tracker |
| Person `HA-MCP` | Service account for HA-MCP, no tracker |
| Zone Home | Arrival opens the shutters; the heating's away distance is measured from it |
| Zone Goor | Leaving it closes the shutters; entering it turns the heating's away mode off |
| Zone Work | Inside it, a change of direction does not switch the heating |
| Zone Stables | Inside it, a change of direction does not switch the heating; it lies within the heating's away distance |
| Zone 30km | Passive circle around home that shows the heating's return distance on the map; not used in automations |
