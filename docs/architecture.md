# Architecture

## Host

- Raspberry Pi 4 (64-bit) running Home Assistant OS, wired to the LAN.
- One machine carries Home Assistant Core, the reverse proxy, the media stack and the energy tooling, all as Home Assistant apps ([ADR-0001](adr/0001-single-pi-hosts-everything.md)).
- A GPIO-switched fan cools the Pi, driven by a generic thermostat on the CPU temperature: on at 55 °C, off at 45 °C ([ADR-0041](adr/0041-cool-the-pis-between-45-and-55.md)).
- Recorder uses the default SQLite database.

## Other machines on the network

| Machine | Role |
| --- | --- |
| Pi-hole 1 and Pi-hole 2 (dedicated devices) | DNS for the LAN, split-horizon answers for `cerbrus.nl`. Pi-hole 1 (a Pi 3B+) is the primary DNS server, Pi-hole 2 (a Pi Zero W) the secondary; nebula-sync on Pi-hole 1 copies its settings to Pi-hole 2 every 15 minutes ([ADR-0042](adr/0042-number-the-pi-holes-by-priority.md)) |
| Server Pi | Hobby web apps and SuggestArr ([ADR-0026](adr/0026-suggestarr-on-the-server-pi.md)), proxied through the same Nginx Proxy Manager |
| 3D printer host | OctoPrint, often powered off |

### State of the other Pis

Home Assistant reads the state of the server Pi, Pi-hole 1 and Pi-hole 2 over SSH every five minutes ([ADR-0037](adr/0037-read-pi-state-over-ssh.md)). `scripts/pi_state.py` connects with a key that each Pi binds to one command: `pi/pi_state_agent.py`, installed there as `/usr/local/bin/pi-state`. It answers with CPU use and temperature, the fan, memory, disk, the load per core, boot time, the undervoltage and throttling flags, the number of pending OS updates and how many of them are security updates, whether a reboot is waiting, the failed systemd units and the containers. The entities are listed in [automations.md](automations.md#helpers-and-template-sensors), the view in [dashboards.md](dashboards.md).

The key, the SSH configuration (one host alias per Pi: `server-pi`, `pi-hole-1`, `pi-hole-2`) and the known host keys are in `/ssl/pi-state/` on the Home Assistant Pi, not in this repository.

#### Setting up a Pi

`pi/setup.sh` puts everything Home Assistant expects on a Pi running Raspberry Pi OS ([ADR-0040](adr/0040-set-up-the-pis-with-one-script.md)): the state agent, Home Assistant's public key (`pi/pi-state.pub`) restricted to that agent, the security update settings and the fan. On the Pi, as the login user:

```sh
curl -fsSL https://raw.githubusercontent.com/Cerbrus/HomeAssistant/master/pi/setup.sh | sudo bash -s -- install
```

Run it again to bring a Pi up to date after a change in `pi/` is pushed; it only changes what differs. `uninstall` instead of `install` takes it all off again. Options: `--no-fan` for a Pi without a fan, `--fan-pin`, `--fan-on` and `--fan-off` for another pin or other thresholds, `--user` when the login user is not the one running `sudo`, `--ref` for another branch, `--from <dir>` to install from a local copy of `pi/`. The files it writes start with a `Managed by pi/setup.sh` line; uninstall removes only those. The script never reboots: a change to the boot configuration raises `/run/reboot-required`, which shows as a waiting reboot on the Pis view.

Then, for a new Pi, on the Home Assistant side:

1. Add a host alias to `/ssl/pi-state/config` and the Pi's host key to `/ssl/pi-state/known_hosts`.
2. Add a `command_line` sensor for the alias, a block of template sensors copied from an existing Pi, and its section on the Pis view.

The pending updates are only as fresh as the Pi's package lists; the script turns `APT::Periodic::Update-Package-Lists` on. The containers are listed when the login user may run `docker ps` through `sudo` without a password, and left out otherwise.

#### Security updates

Each Pi installs security updates by itself with `unattended-upgrades`, without rebooting ([ADR-0038](adr/0038-install-security-updates-on-the-pis.md)):

- **Server Pi and Pi-hole 1 (Raspberry Pi OS on Debian):** `/etc/apt/apt.conf.d/52unattended-upgrades-local` clears the default origins (`#clear Unattended-Upgrade::Origins-Pattern;`) and allows only `origin=Debian,codename=${distro_codename}-security,label=Debian-Security`, with `Unattended-Upgrade::Automatic-Reboot "false"`. `21pi-setup` turns the daily run on. On a Pi with Docker a drop-in, `/etc/systemd/system/apt-daily-upgrade.service.d/docker-update-lock.conf`, runs `apt.systemd.daily install` under `flock /run/lock/docker-update.lock`, the lock of the container update timers.
- **Pi-hole 2:** installs all Raspbian and Raspberry Pi updates (`52unattended-upgrades-local`). Raspbian has no security suite, so `pi-state-debsecan.timer` runs `debsecan --only-fixed --format packages` at 02:30 as `nobody` and writes `/var/lib/pi-state/debsecan`.

The state script counts a pending update as a security update when it comes from a `-security` suite or when `/var/lib/pi-state/debsecan` names it. It keeps the time each one was first seen in its cache, so Home Assistant can tell how long it has been waiting. To check what would be installed: `sudo unattended-upgrade --dry-run --debug`.

#### Fans

The server Pi and Pi-hole 1 have a fan board on header pins 2, 4 and 6 (5 V, ground, GPIO 14), like the Home Assistant Pi. `setup.sh` switches each with the kernel's `gpio-fan` overlay, one line in `config.txt`: `dtoverlay=gpio-fan,gpiopin=14,temp=55000,hyst=10000`, on at 55 °C and off 10 degrees lower ([ADR-0041](adr/0041-cool-the-pis-between-45-and-55.md)). GPIO 14 is also the serial port's transmit pin, so the script takes the serial console off it: `console=serial0` out of `cmdline.txt` and `enable_uart` out of `config.txt`. It keeps a copy of both files from before its first change as `*.pi-setup.bak`. The agent reads the fan's state from the `gpio-fan` cooling device and the thresholds from the CPU's active trip point.

## Network path

```mermaid
flowchart LR
    internet((Internet)) -->|HTTPS| modem[Modem]
    modem --> npm[Nginx Proxy Manager]
    lan((LAN clients)) -->|Pi-hole answers cerbrus.nl with the Pi| npm
    npm --> ha[Home Assistant]
    npm --> media[Plex / arr apps / Seerr]
    npm --> other[Server Pi apps, Pi-hole admin]
    tailscale((Tailscale)) -.-> ha
```

- `cerbrus.nl` subdomains point at a DuckDNS name that follows the dynamic public address ([ADR-0002](adr/0002-public-access-duckdns-npm.md)).
- Nginx Proxy Manager is the only service reachable from outside. It terminates TLS with Let's Encrypt certificates per hostname and routes by host name ([ADR-0013](adr/0013-npm-only-public-entry.md)).
- LAN clients resolve `cerbrus.nl` names straight to the Pi through Pi-hole, so they never use the modem's NAT hairpin ([ADR-0012](adr/0012-split-horizon-dns.md)).
- Admin surfaces (proxy admin, Pi-hole admin, HA-MCP) and the media admin apps are LAN only ([ADR-0028](adr/0028-media-admin-apps-lan-only.md)). Tailscale covers remote administration.
- Home Assistant Cloud is not used.

### Host names

| Host name | Service | Reachable from |
| --- | --- | --- |
| `ha` | Home Assistant | Internet |
| `plex`, `stream` | Plex | Internet |
| `requests`, `seerr` | Seerr | Internet |
| `recipes`, `shopping`, `pokemon` | Apps on the server Pi | Internet |
| `404`, `error` | Custom error pages, one per status code (`error.cerbrus.nl/403`) | Internet |
| `movies`, `radarr` | Radarr | LAN only |
| `tv`, `sonarr` | Sonarr | LAN only |
| `subtitles`, `bazarr` | Bazarr | LAN only |
| `indexers`, `prowlarr` | Prowlarr | LAN only |
| `suggestions`, `suggestarr` | SuggestArr on the server Pi | LAN only |
| `proxy` | Proxy admin | LAN only |
| `pihole`, `pihole1` | Pi-hole 1, the primary DNS server | LAN only |
| `pihole2` | Pi-hole 2 | LAN only |

Errors that the proxy itself produces, such as the 403 of a LAN only host or the 502 of an app that is down, show the matching page of `error.cerbrus.nl` in place, with the original address and status code. Error responses of the apps are passed through ([ADR-0030](adr/0030-proxy-error-pages-in-place.md)).

### Hardening

Decided in [ADR-0029](adr/0029-harden-public-logins.md):

- Every proxy host has Force SSL and HSTS on. Block Common Exploits is on everywhere except Plex.
- A request that matches no proxy host (the bare domain, a request by address) is redirected to `https://error.cerbrus.nl/404`. Unknown subdomains are redirected to the 404 page as well, except for a blocked address, whose connection is closed without an answer ([ADR-0049](adr/0049-refuse-blocked-addresses-on-unknown-subdomains.md)). Both redirects come from snippets and settings of the proxy ([apps.md](apps.md#shared-nginx-snippets)).
- Home Assistant bans an address after three failed logins. The setting is `login_attempts_threshold` under **Settings > System > Network**; it is UI-managed and not in `configuration.yaml`. Bans are written to `ip_bans.yaml` in the configuration folder; to lift one, remove the entry over SSH and restart Home Assistant. A ban on an address of the home network is lifted that way automatically ([ADR-0032](adr/0032-lift-bans-on-the-home-network.md)).
- The Home Assistant account that logs in from outside uses an authenticator app as second factor.
- An outside address that gets three logins refused on another public app is blocked at the proxy for seven days ([ADR-0034](adr/0034-block-password-guessing-at-the-proxy.md)), and so is one with 500 refused requests within 24 hours ([ADR-0039](adr/0039-block-probing-volume-at-the-proxy.md)).
- The certificates that the proxy serves are checked daily; 14 days before one expires the phone is notified ([ADR-0035](adr/0035-check-the-certificates-that-are-served.md)).

## Deployment

```mermaid
flowchart LR
    pc[Edit on PC] -->|git push| github[GitHub]
    github -->|Git pull app| pi[/config on the Pi/]
    ui[HA UI edits] --> pi
    pi -->|commit on the Pi, push| github
```

- This repository mirrors the Pi's `/config` directory ([ADR-0004](adr/0004-config-in-git-git-pull-deploy.md)).
- YAML edits go from the PC to GitHub, the Git pull app brings them onto the Pi.
- Changes made in the HA UI (automations, scripts) land in files on the Pi and are committed and pushed from there, with a deploy key for this repository ([ADR-0023](adr/0023-commit-ui-edits-on-the-pi.md)).
- An uncommitted UI edit to a file that a pull also changes stops the Git pull app. Commit on the Pi first, then start the app again.
- Claude Code manages the running instance through HA-MCP ([ADR-0014](adr/0014-ha-mcp-in-process-lan-only.md)).

## Backups

- Home Assistant's automatic backups, copied off-site by the Google Drive Backup app ([ADR-0011](adr/0011-offsite-backups-google-drive.md)).
- The git repository is not a backup: `.storage`, secrets and the database are not in it.
