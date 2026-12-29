# Dashboards and sidebar

Dashboards are edited in the UI (storage mode). A redacted clone of their configuration is kept in [`dashboards/`](../dashboards) ([ADR-0020](adr/0020-redacted-dashboard-clone.md)).

## Clone

`python tools/export_dashboards.py <user@pi>` copies every `lovelace*` storage file from the Pi to `dashboards/*.yaml`. Coordinates become `REDACTED` and calendar entity ids become `calendar.redacted_N`. Run it after each dashboard change and commit the result. The clone is a reference for review and history, not a restorable backup.

## Dashboards

| Dashboard | Path | Access | Type |
| --- | --- | --- | --- |
| Home | `cerbrus-home` | Everyone | Main dashboard with the views Home, Energy, Heating, Weather, Media, System, Pis and Security |
| House | `house-map` | Everyone | 3D map of the house, see [House](#house) |
| House (trial) | `house-trial` | Admin | The same house drawn by our own House Card, see [house-map.md](house-map.md#house-card-trial) |
| Map | `map` | Everyone, hidden from the sidebar | Built-in map |
| Plex | `pl-ex` | Admin | Iframe |
| Requests - Seerr | `se-err` | Admin | Iframe |
| Suggestions - SuggestArr | `suggest-arr` | Admin | Iframe |
| Movies - Radarr | `rad-arr` | Admin | Iframe |
| TV - Sonarr | `son-arr` | Admin | Iframe |
| Subtitles - Bazarr | `baz-arr` | Admin | Iframe |
| Indexers - Prowlarr | `prowl-arr` | Admin | Iframe |
| Nginx Proxy Manager | `nginx-proxy-manager` | Admin | Iframe |

The Home view opens its middle column with the front door: the eufy camera card shows the doorbell's last still, starts a 60 second live view on its play button and lists the recordings on the HomeBase. Live view is never started automatically, since each start wakes the doorbell, and the card's settings tab is hidden. Under the shutters in the first column, "Open shutters between" is a Range Slider Card with two handles for the minimum and maximum temperature at which the shutters open: -10 to 30 °C in whole degrees, a gradient towards red, and a handle pushes the other along instead of stopping at it ([ADR-0047](adr/0047-shutter-temperatures-range-slider-card.md)). Its Media section starts with an LG TV tile: the icon switches the TV on (through Wake on LAN) and off, the buttons change the volume.

The graphs on the Energy, Heating, Media, System and Pis views are Statistics Graph Chart Cards wrapped in Config Template Card. Each of those views has its own period helper, picked from pills in the view's header, from 15 min to 48 h ([ADR-0045](adr/0045-heating-graphs-statistics-graph-chart-card.md), [ADR-0048](adr/0048-graphs-statistics-graph-chart-card-on-every-view.md)). Related values share one graph.

The Energy view opens with the power flow card and the tariff. Its Prices section for the dynamic contract has one step graph of the all-in electricity price and the return price, how this hour compares with the rest of the day, the cheapest and the most expensive hour, and today's gas price ([ADR-0024](adr/0024-energy-cost-energyzero-plus-markup.md)). The first column also holds, under a Power heading below the tariff, one graph of grid usage, grid return (drawn below zero), solar output (filled) and the solar forecast (dashed), all in kW, and one graph of the three phases.

The Media view shows what the media stack is doing without opening the apps, in three columns: first what is playing (the number of Plex streams, the LG TV, its Chromecast and Spotify), then upcoming episodes and movies from the Sonarr and Radarr calendars, then one graph of Transmission's download and upload speed with torrent counts and switches. The three players are Mini Media Player cards ([ADR-0051](adr/0051-media-players-mini-media-player.md)): a slim row while a player is off, with artwork as background and the controls while it plays. The LG TV's card has a dropdown of the TV's apps and inputs, Spotify's one of the devices it can play on. Under the LG TV's card four app logos (Plex, Prime Video, Spotify, YouTube) run `script.lg_tv_open_app`, which also turns the TV on. They are picture cards without text, each logo in its own card with 8 px padding. Through card-mod, hovering a logo makes it grow slightly and gives its card a glow in the app's colour, and a tap presses the card in, so touch screens show the tap as well. The logos are square images in `www/icons/`: Plex, Spotify and YouTube from the same icon set as the media stack logos, Prime Video from its Microsoft Store listing. The image URLs carry a `?v=` number to raise when a logo file is replaced, so browsers do not keep the old one. Transmission's speeds have no state class, so their graph reads raw history.

The Pis view has one section per Raspberry Pi: the server Pi, Pi-hole 1, Pi-hole 2 and, last, the Home Assistant Pi. Every section has the same compact layout. The heading carries badges for whether the Pi answers (icon only), its uptime and its board (`Pi 3B+`; the full model on a tap). Below it, one full-width graph of CPU use and memory, then the CPU temperature with a six hour trend and disk use as a gauge, two tiles per row (a tile cannot be narrower than half a section). One glance card below them shows free disk space, load, the pending OS updates and the cooling fan side by side; a Pi without a fan leaves it out ([ADR-0041](adr/0041-cool-the-pis-between-45-and-55.md)). Load is the five-minute load average per core as a percentage: 100% means every core is busy, above that work is waiting ([ADR-0043](adr/0043-show-load-per-core.md)). The glance icons are green, orange or red: free space by disk use (75% and 90%), load (70% and 100%), updates (orange while any wait, red while a security update waits) and the fan by CPU temperature (55 °C and 70 °C). An icon of a value that is unavailable keeps its default colour. card-mod colours them, with the thresholds in the macros of `custom_templates/pi.jinja`, since the glance card itself cannot colour an icon by value. The other tiles only show when something needs attention, so a calm Pi shows none of them: the security updates once there are any (red once they wait longer than the daily install should take, [ADR-0038](adr/0038-install-security-updates-on-the-pis.md)), the power supply on undervoltage or throttling (now or since the boot), a waiting reboot and failed services. Which flags are set and which services failed is shown on a tap, in the attributes. The Home Assistant Pi reads its values from System Monitor and has no pending updates, reboot or failed services tiles; the others read theirs over SSH ([ADR-0037](adr/0037-read-pi-state-over-ssh.md)). The server Pi also has a Containers heading with how many containers run (`Running · 5 / 5`); every container always has a tile with Docker's status text (`Up 2 hours`, `Exited (1) 5 minutes ago`), green while it runs. Apart from the graphs, the view uses built-in cards, plus card-mod for the icon colours.

The System view has the Pi-hole display picture top left with one Pi-hole Card, "Pi-holes", under it for both Pi-holes: it shows how many of them are active and combines their numbers with `aggregation: mode: mirrored`, which sums the queries and averages the blocked domains, as nebula-sync keeps both block lists the same. Its switches act on each Pi-hole; its pause has no Pi-hole selector (`disable_group_pausing`), so a pause always covers both. The middle column holds a graph of the network throughput, tiles for whether the internet, the gateway, the access points and the switches answer a ping, with the latency to the internet ([ADR-0052](adr/0052-watch-the-network-with-ping.md)), and the config repository, the right column the backups and printers.

The Security view shows the probing traffic that the proxy refused or redirected to an error page ([ADR-0031](adr/0031-probe-log-and-security-view.md), [ADR-0036](adr/0036-log-requests-before-the-redirect.md)): today's count, the count per hour over the last seven days as a line chart, the total of the last 24 hours with, apart, the requests that came from blocked addresses ([ADR-0049](adr/0049-refuse-blocked-addresses-on-unknown-subdomains.md)), and for the last 24 hours the most probed host names, the most active addresses, the most requested paths, the countries with the most probes and the latest 15 bursts. A burst is a run of requests from one address with no more than two minutes between them; its row shows the start time, the duration, the host names and the most requested path. Behind the path stands the number of requests (`×170`); a burst of one request shows `-` as duration. When a burst holds more than one kind of request, the path is a link that opens a Bubble Card pop-up with every request in it (path, host name, status, count). There is one pop-up per row position, `#burst-0` to `#burst-14`, in a section of their own at the end of the view; a pop-up follows its position, so it shows the next burst when a new one arrives while it is open. The table and the pop-ups read `sensor.proxy_probe_bursts`. Each address is followed by the flag of its country from `www/flags/`, the country's name and its city ([ADR-0033](adr/0033-locate-probing-addresses-online.md)). Next to the latest bursts, a Certificates section shows the days left on every certificate that the proxy serves, soonest first. Below them a Bans section two columns wide lists the addresses that Home Assistant banned, the addresses blocked at the proxy with the reason and end of their block, and when the ban and block notifications fired. The Home view carries a badge with the days left on the soonest one: green, and red with the host name once 14 days or less are left; tapping it opens the Security view. Everything comes from `sensor.proxy_probes_today` and its attributes, rendered with built-in tile, statistics graph, markdown and activity cards; the addresses are in the sensor, not in the dashboard configuration.

### House

The House dashboard is one full-width view with a 3D map of the house, with a slider that cuts it open at the attic, the first floor or the ground floor ([ADR-0054](adr/0054-house-map-in-3d-with-our-own-renderer.md)). A cube next to the zoom buttons picks the side to look from. The map is lit by the sun of that moment and by the lamps that are on; a button shows it at another time or day, and a switch turns the lighting off ([ADR-0057](adr/0057-light-the-house-map-with-the-sun-and-the-lamps.md)). A door opens and closes with a click on its handle, and another switch does all doors at once. How it is made, changed and published is in [house-map.md](house-map.md).

| On the map | Shows | Tap |
| --- | --- | --- |
| Lights: office, bedroom, front entrance | Yellow when on | Switches the light; holding it opens the details |
| Gateway, modem (the internet connection), access points, switches | Green when they answer a ping, red when not | Details |
| Raspberry Pis | Green when they answer, red when not; the Home Assistant Pi is always green | The Pis view |
| Freezer socket | Green when on, red when off | Details |
| Doorbell | Green when available | The picture of the last event |
| Radiators and the bathroom's floor heating | Orange while the boiler heats, dull otherwise. There is one heating zone, so they all change together | Thermostat |
| Thermostat | Measured temperature, with the set temperature next to it | Thermostat |
| Living room windows | The shutters, closed as far as they really are, with how far they are open in percent | Shutter details |
| Chromecast | Marker on the TV's screen, above the one of the TV at its foot | Details |
| TV, office printer, 3D printer | The TV's screen turns blue when it is on; a printer is grey when it is unavailable. The 3D printer shows its state while it is available | Details |
| Solar inverter | Current solar power | Details |
| Smart meter | Power taken from the grid now | Details |
| Boiler | Supply temperature | Details |
| HomeBase | Its state, green when available, red while its alarm goes off | The alarm panel |
| Bathroom fan, one marker for each vent (shower and toilet) | Blue when the fan's switch is on | Runs `script.toggle_bathroom_fan`; holding it opens the details |

Everything else is decoration. The KlikAanKlikUit hub has a marker without an entity. The view of the whole house has the front door's doorbell and light and the shutters; a marker hides while its wall faces away. The markers of a floor appear once the slider has cut the house open at that floor.

### Iframe dashboards

The iframe dashboards use the `iframe` dashboard strategy and load the app's `cerbrus.nl` host name. Their paths contain a hyphen because Home Assistant requires one in dashboard paths. The Radarr, Sonarr, Prowlarr, Bazarr and SuggestArr host names are LAN only ([ADR-0028](adr/0028-media-admin-apps-lan-only.md)), so those dashboards stay empty when Home Assistant is opened from outside the home.

Radarr, Sonarr and Prowlarr redirect a logged-out visitor to an `http://` login URL, which a browser refuses to show inside the HTTPS Home Assistant page (blank frame). Their proxy hosts in Nginx Proxy Manager therefore carry `proxy_redirect http://$host/ https://$host/;` in the custom Nginx configuration. A new arr-style app in an iframe needs the same line.

## Sidebar

The sidebar is the main navigation ([ADR-0006](adr/0006-sidebar-as-main-navigation.md)). Three parts work together:

1. **Sidebar Organizer** (Marketplace frontend module, loaded through `frontend.extra_module_url` in `configuration.yaml`) groups the entries. Its configuration is `www/sidebar-organizer.yaml`.
2. **Custom panels** in `_yaml/panel_custom.yaml` add shortcuts to settings pages: Integrations, Devices, Entities, Helpers, Apps, Marketplace, Logs.
3. **Iframe dashboards** and app ingress panels bring the apps into the sidebar.

| Group | Entries | Collapsed by default |
| --- | --- | --- |
| Daily | Calendar | No |
| Media | Plex, Seerr, SuggestArr, Radarr, Sonarr, Bazarr, Prowlarr, Transmission, Media browser | Yes |
| Energy | Energy dashboard, DSMR Reader | Yes |
| Apps & Devices | Integrations, Devices, Entities, Helpers, Apps, Marketplace | Yes |
| Tools | Studio Code Server, Terminal, pgAdmin, Nginx Proxy Manager, Tailscale, Google Drive Backup | Yes |
| Activity | Logbook, History, Logs | Yes |

The Seerr app's own ingress panel is off in the app's settings ("Show in sidebar"): an ingress panel takes its title from the app and cannot be renamed, so the "Requests - Seerr" iframe dashboard replaces it. There is no To-do panel, since no to-do lists are in use.

List only panels that exist in `www/sidebar-organizer.yaml`, also under `hidden_items`: the module logs "Config is not valid" in the browser console for any other entry.

After a Sidebar Organizer update, bump the `hacstag` value in `configuration.yaml` so browsers load the new file.
