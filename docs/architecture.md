# Architecture

## Host

- Raspberry Pi 4 (64-bit) running Home Assistant OS, wired to the LAN.
- One machine carries Home Assistant Core, the reverse proxy, the media stack and the energy tooling, all as Home Assistant apps ([ADR-0001](adr/0001-single-pi-hosts-everything.md)).
- A GPIO-switched fan cools the Pi, driven by a generic thermostat on the CPU temperature ([ADR-0009](adr/0009-pi-fan-generic-thermostat.md)).
- Recorder uses the default SQLite database.

## Other machines on the network

| Machine | Role |
| --- | --- |
| Pi-hole (dedicated device) | DNS for the LAN, split-horizon answers for `cerbrus.nl` |
| Server Pi | Hobby web apps and SuggestArr ([ADR-0026](adr/0026-suggestarr-on-the-server-pi.md)), proxied through the same Nginx Proxy Manager |
| Test Pi | Spare for hardware tests, usually powered off |
| 3D printer host | OctoPrint, often powered off |

### State of the other Pis

Home Assistant reads the state of the server Pi, the Pi-hole Pi and the test Pi over SSH every five minutes ([ADR-0037](adr/0037-read-pi-state-over-ssh.md)). `scripts/pi_state.py` connects with a key that each Pi binds to one command: `scripts/pi_state_agent.py`, installed there as `/usr/local/bin/pi-state`. It answers with CPU use and temperature, memory, disk, load, boot time, the undervoltage and throttling flags, the number of pending OS updates and how many of them are security updates, whether a reboot is waiting, the failed systemd units and the containers. The entities are listed in [automations.md](automations.md#helpers-and-template-sensors), the view in [dashboards.md](dashboards.md).

The key, the SSH configuration (one host alias per Pi: `server-pi`, `pi-hole`, `test-pi`) and the known host keys are in `/ssl/pi-state/` on the Home Assistant Pi, not in this repository.

To add a Pi, or to bring a changed script onto one:

1. Copy `scripts/pi_state_agent.py` to `/usr/local/bin/pi-state` on the Pi, owned by root and executable.
2. Add the public key from `/ssl/pi-state/` to the `authorized_keys` of the login user, with `restrict,command="/usr/local/bin/pi-state"` in front of it.
3. Add a host alias to `/ssl/pi-state/config` and the Pi's host key to `/ssl/pi-state/known_hosts`.
4. Add a `command_line` sensor for the alias and a block of template sensors, copied from an existing Pi.

The pending updates are only as fresh as the Pi's package lists: `APT::Periodic::Update-Package-Lists` has to be on. The containers are listed when the login user may run `docker ps` through `sudo` without a password, and left out otherwise.

#### Security updates

Each Pi installs security updates by itself with `unattended-upgrades`, without rebooting ([ADR-0038](adr/0038-install-security-updates-on-the-pis.md)):

- **Server Pi and test Pi:** `/etc/apt/apt.conf.d/52unattended-upgrades-local` clears the default origins (`#clear Unattended-Upgrade::Origins-Pattern;`) and allows only `origin=Debian,codename=${distro_codename}-security,label=Debian-Security`, with `Unattended-Upgrade::Automatic-Reboot "false"`. `20auto-upgrades` turns the daily run on. On the server Pi a drop-in, `/etc/systemd/system/apt-daily-upgrade.service.d/docker-update-lock.conf`, runs `apt.systemd.daily install` under `flock /run/lock/docker-update.lock`, the lock of the container update timers.
- **Pi-hole Pi:** keeps the `unattended-upgrades` setup of Raspberry Pi OS, which installs all updates. Raspbian has no security suite, so `pi-state-debsecan.timer` runs `debsecan --only-fixed --format packages` at 02:30 as `nobody` and writes `/var/lib/pi-state/debsecan`.

The state script counts a pending update as a security update when it comes from a `-security` suite or when `/var/lib/pi-state/debsecan` names it. It keeps the time each one was first seen in its cache, so Home Assistant can tell how long it has been waiting. To check what would be installed: `sudo unattended-upgrade --dry-run --debug`.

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
| `proxy`, `pihole` | Admin UIs | LAN only |

Errors that the proxy itself produces, such as the 403 of a LAN only host or the 502 of an app that is down, show the matching page of `error.cerbrus.nl` in place, with the original address and status code. Error responses of the apps are passed through ([ADR-0030](adr/0030-proxy-error-pages-in-place.md)).

### Hardening

Decided in [ADR-0029](adr/0029-harden-public-logins.md):

- Every proxy host has Force SSL and HSTS on. Block Common Exploits is on everywhere except Plex.
- A request that matches no proxy host (the bare domain, a request by address) is redirected to `https://error.cerbrus.nl/404`. Unknown subdomains are redirected to the 404 page as well. Both redirects come from snippets and settings of the proxy ([apps.md](apps.md#shared-nginx-snippets)).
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
