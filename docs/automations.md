# Automations, scripts and helpers

## Automations

All automations are created in the UI and stored in `automations.yaml`.

| Automation | Triggers | Conditions | Action |
| --- | --- | --- | --- |
| HA Boot - Notify Discord | Home Assistant start | | Runs `script.ha_online_notify_discord` |
| Shutters - Automate close | Phone leaves zone Goor; 30 minutes after sunset; midnight | | Sets each shutter to position 10 when it is above 10 |
| Shutters - Automate open | Phone enters zone Home; 30 minutes after sunrise; 08:00; Buienradar temperature rises above `input_number.shutters_minimum_temperature` | Buienradar temperature between `input_number.shutters_minimum_temperature` and `input_number.shutters_maximum_temperature`, phone is home, before sunset, after 03:00; the temperature trigger only counts from 08:00 | Sets each shutter to position 75 when it is below 40 |
| Shutters - Automate open (backup) | Disabled. Copy of the previous version: every 10 minutes between 08:00 and 10:00 instead of the 08:00 and temperature triggers | As above, without the 08:00 rule, with the fixed 5 and 25 °C instead of the helpers | As above |
| Light - Turn on front door light at sunset | Sunset | | Turns the front entrance switch on |
| Light - Turn off front door light at sunrise | Sunrise | | Turns the front entrance switch off |
| Notifications - Dismiss failed login from trusted network | The "Login attempt failed" notification (`http-login`) is created or replaced | The address in the notification starts with the value of `input_text.login_notification_trusted_prefix` | Dismisses that notification |
| Heating - Away mode by presence | Direction of travel changes; distance from home rises above `input_number.heating_away_distance` or drops below `input_number.heating_return_distance`; person enters zone Goor | | Away mode on when moving away and further than the away distance; off when back in Goor, or when heading home outside any zone within the return distance and 1 km closer than where the trip home began. Retries until the switch confirms ([ADR-0044](adr/0044-heating-follows-distance-and-direction.md)) |
| Notifications - Freezer socket off or unreachable | Freezer socket off for a minute; unreachable for 15 minutes | | Off: critical alert on the phone. Unreachable: time-sensitive notification |
| Notifications - Boiler needs attention | Refill needed; system pressure below 1 bar for 10 minutes; a blocking or locking fault code; a maintenance request | | Critical alert on the phone with the sensor and its value; the maintenance request as a normal notification |
| Notifications - Heating unreachable | Thermostat unavailable for 30 minutes | | Notifies the phone that the thermostat sends no data, with the fix for a crossed-out globe on its display: lift it off its wall plate for a moment. Tapping it opens the Heating view |
| Notifications - Doorbell not charging or battery low | Doorbell battery below 30 %; doorbell not charging for 24 hours | | Notifies the phone with the battery level |
| Notifications - Address banned | The "Too many login attempts" notification (`ip-ban`) is created or replaced | | Time-sensitive notification on the phone with the banned address |
| Security - Lift ban on trusted network | The "Too many login attempts" notification (`ip-ban`) is created or replaced | The banned address starts with the value of `input_text.login_notification_trusted_prefix` | Runs `shell_command.unban_address` for that address, notifies the phone, dismisses the notification and restarts Home Assistant ([ADR-0032](adr/0032-lift-bans-on-the-home-network.md)) |
| Security - Address blocked at proxy | The most recently blocked address in `sensor.proxy_blocked_addresses` changes | | Time-sensitive notification with the address, its country, the host name and the number of refused logins ([ADR-0034](adr/0034-block-password-guessing-at-the-proxy.md)). Blocks for request volume are not notified ([ADR-0039](adr/0039-block-probing-volume-at-the-proxy.md)) |
| Security - Unusual probing volume | The last hour holds more than 5000 refused requests from addresses that are not blocked, for six minutes | | Notifies the phone. Informs only; a single busy address is blocked instead ([ADR-0039](adr/0039-block-probing-volume-at-the-proxy.md)). Requests from addresses that are blocked by the time of counting do not count, also those from before the block; the six minutes let the count after a block take its burst out ([ADR-0050](adr/0050-rate-limit-unknown-host-names.md)) |
| Security - Monitoring broken | The probes sensor unavailable or not updated for 30 minutes; 23:55; a block that cannot be written for five minutes; the blocked addresses sensor unavailable for 30 minutes; the certificate sensor unavailable for 26 hours | At 23:55 only when no probe was counted that day | Notifies the phone what broke |
| Notifications - Certificate expiring | 10:00 | The soonest certificate has 14 days or less left | Time-sensitive notification with the host names and the days left ([ADR-0035](adr/0035-check-the-certificates-that-are-served.md)) |
| Notifications - Updates pending | 10:00 | It is Saturday and at least one update is waiting | Notifies the phone how many updates wait and which; tapping it opens the updates page |
| Notifications - Pi needs attention | A Pi's security updates become overdue; a Pi's reboot has been waiting an hour; 10:00 | At least one Pi has overdue security updates or a waiting reboot | Time-sensitive notification per Pi with the overdue packages or the waiting reboot; tapping it opens the Pis view. Repeats at 10:00 while it lasts ([ADR-0038](adr/0038-install-security-updates-on-the-pis.md)) |
| Notifications - Network device offline | An access point or network switch has not answered a ping for five minutes | The internet is up | Time-sensitive notification listing every access point and switch that is offline; a newer one replaces it. Tapping it opens the System view ([ADR-0052](adr/0052-watch-the-network-with-ping.md)) |
| Notifications - Internet was down | The internet has been back for a minute | The outage lasted at least two minutes | Notifies the phone how long the internet was down, from when to when ([ADR-0052](adr/0052-watch-the-network-with-ping.md)) |
| Notifications - Waste pickup tomorrow | 19:00 | A Twente Milieu pickup date is tomorrow | Notifies the phone which bins go out |
| Media - Remove fake downloads | Every minute | | Runs `shell_command.arr_guard`; writes a logbook entry when something was removed |
| Media - Protect indexers | 04:30 | | Runs `shell_command.arr_guard_indexers`; writes a logbook entry when an indexer was changed |
| Media - Wake LG TV | Turn on requested for `media_player.lg_tv` | | Presses `button.lg_tv_wake` |
| Media - Search missing | Monday 03:00 | | Runs `shell_command.arr_guard_search`, which starts a search for all missing monitored items in Sonarr and Radarr; writes a logbook entry |
| Herinnering energieleverancier 5 januari 2027 | 09:00 | The date is 4 or 5 January 2027 | Notifies the phone to compare energy suppliers again. One-off; delete it afterwards |
| Herinnering NS abonnement opzeggen 16 december 2026 | 09:00 | The date is 16 December 2026 | Notifies the phone to cancel the NS subscription. One-off; delete it afterwards |
| Notifications - Backups stale | The Google Drive Backup app reports stale backups | | Notifies the phone |

Notes:

- Shutter position 10 counts as closed, 75 as open. The "above 10" and "below 40" checks skip a shutter that is already in place.
- The temperature condition keeps the shutters shut on hot days (sun shading) and on cold days (insulation). Both limits are helpers, set with one two-handle slider on the Home view under the shutters ([ADR-0047](adr/0047-shutter-temperatures-range-slider-card.md)).
- The temperature trigger opens the shutters later in the day once it gets warmer than the minimum. Before 08:00 it is ignored, so a warm night does not open them; the 08:00 trigger picks that case up.
- The backup automation is kept disabled until the new triggers have proven themselves, see [open items](open-items.md).
- Away mode follows the Proximity sensors `sensor.home_cerbrus_distance` and `sensor.home_cerbrus_direction_of_travel` ([ADR-0044](adr/0044-heating-follows-distance-and-direction.md)). Trips that stay within the away distance, such as to the stables, leave the heating alone. Heading home within the return distance (30 km) switches away mode off once the phone is 1 km closer than where it started heading home, so the house warms up during the trip, also straight from work. The kilometre filters out GPS jitter: the direction sensor keeps its last value between location updates, so a time limit would not. A change of direction inside a zone such as Work or Stables is ignored. Standing still changes nothing; turning away again cancels the wait. When the phone stops reporting its location while away, away mode stays on until it reports again. The Heating view shows the switch, and under Presence the distance, the direction of travel and both distance helpers.
- The thermostat runs one program, Default; office days are handled by away mode. Vacation is chosen by hand and left alone.
- The away mode switch goes through the Bosch cloud. When it is unavailable, the automation waits up to two hours for it to return and sends the command again, until the switch reports the new state (at most five attempts). A newer trigger cancels a pending retry. A Home Assistant restart during the wait drops it.
- Phone notifications go through the `notify.mobile_app_iphone_michiel` action, not the notify entity: only the action accepts the `push` data that makes an alert critical or time-sensitive.
- An unreachable freezer socket is not treated as a power loss. The Tuya devices can lose their address after a DHCP renewal ([ADR-0017](adr/0017-tuya-dynamic-leases-until-new-modem.md)), and the socket keeps its power then.
- The doorbell runs on a battery that the doorbell wire keeps full. The 24 hour "not charging" timer starts again after a Home Assistant restart or a moment of the doorbell being unavailable, so the battery threshold is the alert that always comes.
- Home Assistant bans an address after three failed logins ([ADR-0029](adr/0029-harden-public-logins.md)). The ban notification goes to the phone because a ban can hit an own device; how to lift one is in [architecture.md](architecture.md#hardening).
- The threshold of the volume notification is an estimate: since redirected requests are logged, a normal day has 7000 to 15000 refused requests, and the busiest hour seen had about 3200.
- A day without a single probe means the probe log is not being written, not that nobody knocked.
- The updates notification only reports. Nothing is installed automatically.
- Home Assistant has no setting to leave addresses out of the "Login attempt failed" notification, so the dismiss automation removes it afterwards. The warning from `homeassistant.components.http.ban` stays in the log. The trusted prefix is IPv4 only and lives in a UI helper, which keeps the address out of this repository.

## Scripts

| Script | Purpose |
| --- | --- |
| `script.toggle_bathroom_fan` | Switches the fan's power off, waits one second, switches it on. Resets the fan's hardware timer; this is intended, see [devices.md](devices.md#bathroom-fan) |
| `script.lg_tv_open_app` | Opens an app or input on the LG TV (field `source`, the name in the TV's source list). Turns the TV on first when it is off and waits up to 45 seconds for it; mode `restart`, so a second app tapped while the TV starts wins |
| `script.ha_online_notify_discord` | Posts an embed to Discord with HA version, update status, addresses and disk usage |

## Climate

`climate.rpi_cooling_fan_controller` is a generic thermostat in cooling mode: target 50 °C on `sensor.cpu_temperature` with five degrees tolerance, so the fan switches on at 55 °C and off at 45 °C, minimum cycle of five minutes, switching `switch.rpi_cooling_fan` ([ADR-0041](adr/0041-cool-the-pis-between-45-and-55.md)). It has no dashboard control on purpose: the target is right as configured.

## Helpers and template sensors

| Entity | Defined in | Purpose |
| --- | --- | --- |
| `sensor.non_recyclable_waste_pickup_date`, `sensor.organic_waste_pickup_date`, `sensor.packages_waste_pickup_date` | `_yaml/templates.yaml` | "Nd (date)" text until the next pickup, using the `pickup_state` macro in `custom_templates/waste.jinja` |
| `sensor.non_recyclable_waste_pickup_progress`, `sensor.organic_waste_pickup_progress`, `sensor.packages_waste_pickup_progress` | UI template helpers | Percentage of the pickup cycle elapsed (cycles of 4, 2 and 3 weeks) |
| `sensor.cpu_temperature` | `_yaml/command_line.yaml` | CPU temperature of the Pi |
| `sensor.external_ip_address` | `_yaml/command_line.yaml` | Public address, refreshed every five minutes |
| `sensor.proxy_probes_today` | `_yaml/command_line.yaml` | Requests from outside addresses that the proxy answered with a 4xx status or redirected for lack of a matching host name today, from `scripts/probe_stats.py` every five minutes. Requests that an address sent while it was blocked at the proxy are left out of the state and of every attribute but `blocked_today` and `blocked_24h`, which count them ([ADR-0049](adr/0049-refuse-blocked-addresses-on-unknown-subdomains.md)). `unblocked_hour` counts the last hour without any address that is blocked now, also its requests from before the block; the volume notification uses it ([ADR-0050](adr/0050-rate-limit-unknown-host-names.md)). Attributes: the last 24 hours in total, per host name, per address, per path and per country, each address with its country and city, and the banned addresses ([ADR-0031](adr/0031-probe-log-and-security-view.md)) |
| `sensor.proxy_probe_bursts` | `_yaml/command_line.yaml` | Number of bursts in the last 24 hours, from `scripts/probe_bursts.py` every five minutes. Attribute `bursts`: the latest 15 with start, duration, address, location and every request in them. Left out of the recorder (`_yaml/recorder.yaml`): the attribute is too large to store and nothing needs its history |
| `sensor.proxy_blocked_addresses` | `_yaml/command_line.yaml` | Number of addresses blocked at the proxy, from `scripts/proxy_block.py` every minute. Attributes: the blocked addresses with host name, reason (`login` or `volume`), count and end of the block, `last_blocked` (the latest login block only), and the error when a block could not be written |
| `sensor.proxy_certificate_days_left` | `_yaml/command_line.yaml` | Days left on the soonest expiring certificate that the proxy serves, from `scripts/proxy_certificates.py` once a day. Attributes: its host names, and all certificates with their days left |
| `sensor.server_pi_state`, `sensor.pi_hole_1_state`, `sensor.pi_hole_2_state` | `_yaml/command_line.yaml` | `online` or `offline`, from `scripts/pi_state.py` every five minutes. Attributes: everything the Pi answered, and the error when it did not ([ADR-0037](adr/0037-read-pi-state-over-ssh.md)) |
| `sensor.<pi>_cpu`, `_cpu_temperature`, `_memory`, `_disk`, `_disk_free`, `_load`, `_board`, `_last_boot`, `_pending_updates`, `_failed_services` | `_yaml/templates.yaml` | One value each from the state sensor of that Pi (`server_pi`, `pi_hole_1`, `pi_hole_2`); the load is per core, in %; the board is a short name (`Pi 3B+`, macro `pi_board` in `custom_templates/pi.jinja`) with the full model in its `model` attribute; unavailable while the Pi is offline. The failed services sensor names the units in its `services` attribute |
| `sensor.home_assistant_pi_load` | `_yaml/templates.yaml` | The Home Assistant Pi's five-minute load from System Monitor per core, in %; its four cores are written in the template |
| `sensor.home_assistant_pi_board` | `_yaml/command_line.yaml` | The Home Assistant Pi's board from `/proc/device-tree/model`, read once a day; short name as state, full model in `model` |
| `sensor.<pi>_security_updates` | `_yaml/templates.yaml` | How many of the pending updates are security updates, with their names in `packages` and the time the oldest was first seen in `since` ([ADR-0038](adr/0038-install-security-updates-on-the-pis.md)) |
| `binary_sensor.<pi>_online`, `_power_supply`, `_reboot_required` | `_yaml/templates.yaml` | Whether the Pi answers; a problem when it reports undervoltage or throttling now or since its boot, with the flags in the `detail` attribute; whether a newer kernel is installed than the one that runs |
| `binary_sensor.<pi>_fan` | `_yaml/templates.yaml` | Whether the Pi's fan runs, with the thresholds in `on_at` and `off_at`; unavailable on a Pi without a fan ([ADR-0041](adr/0041-cool-the-pis-between-45-and-55.md)) |
| `binary_sensor.<pi>_security_updates_overdue` | `_yaml/templates.yaml` | A problem when security updates have been waiting more than 36 hours, so the daily install did not take them ([ADR-0038](adr/0038-install-security-updates-on-the-pis.md)) |
| `sensor.server_pi_containers_running` | `_yaml/templates.yaml` | How many of the server Pi's container sensors below are on, as `5 / 5` |
| `binary_sensor.server_pi_container_barcode_scanner`, `_barcode_scanner_hardware_agent`, `_card_scanner`, `_suggestarr`, `_error_pages` | `_yaml/templates.yaml` | Whether that container on the server Pi runs, with Docker's status text in the `status` attribute (`Missing` when the container does not exist). The containers are listed by name: a new container needs a sensor here and a tile on the Pis view |
| `input_number.zero_value` | `_yaml/input_number.yaml` | Constant zero for dashboard cards |
| `sensor.boiler_state` | UI template helper | The Bosch boiler status code in plain words: Idle, Pausing, Heating, Hot water, Starting, Venting air, Pump exercise, Test, Low pressure. Every other code, faults and codes not mapped yet, reads Fault; the code itself stays in `sensor.boiler_boiler_status`. Shown in the Boiler heading on the Heating view |
| `sensor.heating_zone_temperature_while_heating` | UI template helper | The room temperature of `climate.heating_zone` while the thermostat calls for heat, 0 otherwise; unavailable when the thermostat reports no temperature. It always has a value, so the graph holds it between changes instead of seeing gaps. The thermostat graph on the Heating view fills the area under it and keeps it out of the tooltip, hides the 0 and reads raw history (`data_source: history`), so the heating periods reach exactly up to the room temperature. No state class, so the zeros stay out of the statistics |
| `input_select.heating_graph_period` | UI helper | Period of every graph on the Heating view, from 15 min to 48 h; picked from the pills at the top of the view |
| `input_select.energy_graph_period`, `input_select.media_graph_period`, `input_select.system_graph_period`, `input_select.pis_graph_period` | UI helper | Period of every graph on the Energy, Media, System and Pis view, the same options; starts at 24 h, 6 h, 1 h and 6 h ([ADR-0048](adr/0048-graphs-statistics-graph-chart-card-on-every-view.md)) |
| `input_number.heating_away_distance` | UI helper | Distance from home in km beyond which moving away turns the heating's away mode on: 10 km, just past the stables |
| `input_number.heating_return_distance` | UI helper | Distance from home in km within which heading home turns the heating's away mode off: 30 km |
| `input_number.shutters_minimum_temperature` | UI helper | Buienradar temperature above which the shutters open: 0 °C; range -10 to 35 °C |
| `input_number.shutters_maximum_temperature` | UI helper | Buienradar temperature below which the shutters open: 25 °C; range -10 to 35 °C |
| `sensor.home_cerbrus_distance`, `sensor.home_cerbrus_direction_of_travel` | Proximity integration | Distance from zone Home in km and the direction of travel (`towards`, `away_from`, `stationary`, `arrived`) |
| `input_text.login_notification_trusted_prefix` | UI helper | Start of the addresses whose failed login notification is dismissed and whose ban is lifted automatically |
| `input_number.energy_price_electricity_purchase_fee`, `input_number.energy_price_gas_purchase_fee` | UI helpers | The supplier's purchase fee per kWh and per m³, including VAT |
| `input_number.energy_price_electricity_energy_tax`, `input_number.energy_price_gas_energy_tax` | UI helpers | Energy tax per kWh and per m³, including VAT |
| `sensor.energy_price_electricity_all_in`, `sensor.energy_price_gas_all_in` | UI template helpers | EnergyZero market price plus purchase fee and energy tax; the Energy dashboard's consumption prices |
| `sensor.energy_price_electricity_return` | UI template helper | EnergyZero market price without additions; the Energy dashboard's return price |

## Blueprints

Only the stock blueprints that ship with Home Assistant. None are in use and the folder is not tracked.
