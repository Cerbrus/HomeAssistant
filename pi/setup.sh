#!/usr/bin/env bash
set -euo pipefail

REPOSITORY="https://raw.githubusercontent.com/Cerbrus/HomeAssistant"
MARKER="Managed by pi/setup.sh in Cerbrus/HomeAssistant"
AGENT=/usr/local/bin/pi-state
APT_PERIODIC=/etc/apt/apt.conf.d/21pi-setup
APT_ORIGINS=/etc/apt/apt.conf.d/52unattended-upgrades-local
DOCKER_LOCK=/etc/systemd/system/apt-daily-upgrade.service.d/docker-update-lock.conf
DEBSECAN_SERVICE=/etc/systemd/system/pi-state-debsecan.service
DEBSECAN_TIMER=/etc/systemd/system/pi-state-debsecan.timer
REBOOT_FLAG=/run/reboot-required

action=""
ref=master
source_dir=""
login_user="${SUDO_USER:-}"
fan=1
fan_pin=14
fan_on=55
fan_off=45

usage() {
    cat <<EOF
Usage: setup.sh install|uninstall [options]

Sets a Raspberry Pi up the way Home Assistant expects it: the pi-state agent
and its restricted key, daily security updates and the GPIO fan.

  --user NAME    login user that Home Assistant connects as (default: the sudo user)
  --no-fan       leave the fan out
  --fan-pin N    GPIO that switches the fan (default 14)
  --fan-on C     switch the fan on at C degrees Celsius (default 55)
  --fan-off C    switch it off again at C degrees Celsius (default 45)
  --ref REF      branch or tag of Cerbrus/HomeAssistant to install from (default master)
  --from DIR     install from a local copy of the pi/ folder instead of GitHub

Run as root. Changes to the fan take effect after a reboot, which this
script never does itself: it raises the reboot-required flag instead.
EOF
    exit "${1:-0}"
}

say() { printf '%s\n' "$*"; }
fail() { printf 'setup.sh: %s\n' "$*" >&2; exit 1; }

while [ $# -gt 0 ]; do
    case "$1" in
        install|uninstall) action="$1" ;;
        --user) login_user="${2:?}"; shift ;;
        --no-fan) fan=0 ;;
        --fan-pin) fan_pin="${2:?}"; shift ;;
        --fan-on) fan_on="${2:?}"; shift ;;
        --fan-off) fan_off="${2:?}"; shift ;;
        --ref) ref="${2:?}"; shift ;;
        --from) source_dir="${2:?}"; shift ;;
        -h|--help) usage ;;
        *) usage 1 ;;
    esac
    shift
done

[ -n "$action" ] || usage 1
[ "$(id -u)" -eq 0 ] || fail "run as root"
[ -n "$login_user" ] || fail "no sudo user found, pass --user"
getent passwd "$login_user" >/dev/null || fail "user $login_user does not exist"
for value in "$fan_pin" "$fan_on" "$fan_off"; do
    [[ "$value" =~ ^[0-9]+$ ]] || fail "fan values must be whole numbers"
done
[ "$fan_on" -gt "$fan_off" ] || fail "--fan-on must be higher than --fan-off"

login_home="$(getent passwd "$login_user" | cut -d: -f6)"
login_group="$(id -gn "$login_user")"
authorized_keys="$login_home/.ssh/authorized_keys"
. /etc/os-release

if [ -d /boot/firmware ]; then boot=/boot/firmware; else boot=/boot; fi
config_txt="$boot/config.txt"
cmdline_txt="$boot/cmdline.txt"

fetch() {
    if [ -n "$source_dir" ]; then
        tr -d '\r' < "$source_dir/$1"
    else
        curl -fsSL "$REPOSITORY/$ref/pi/$1"
    fi
}

managed() { [ -f "$1" ] && grep -qF "$MARKER" "$1"; }

write_managed() {
    local path="$1" comment="$2" content="$3"
    mkdir -p "$(dirname "$path")"
    printf '%s %s\n%s\n' "$comment" "$MARKER" "$content" > "$path"
}

remove_managed() {
    if managed "$1"; then
        rm -f "$1"
        say "Removed $1"
    fi
}

replace_if_changed() {
    local path="$1" content="$2"
    if [ "$(cat "$path")" != "$content" ]; then
        [ -f "$path.pi-setup.bak" ] || cp "$path" "$path.pi-setup.bak"
        printf '%s\n' "$content" > "$path"
        touch "$REBOOT_FLAG"
        say "Changed $path, a reboot is needed"
    fi
}

ensure_packages() {
    local missing=()
    for package in "$@"; do
        dpkg -s "$package" >/dev/null 2>&1 || missing+=("$package")
    done
    if [ ${#missing[@]} -gt 0 ]; then
        apt-get update -qq
        DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends "${missing[@]}"
    fi
}

without_key() {
    local body
    body="$(fetch pi-state.pub | awk '{print $2}')"
    [ -f "$authorized_keys" ] && grep -vF "$body" "$authorized_keys" || true
}

install_state() {
    ensure_packages python3 curl
    local agent key
    agent="$(mktemp)"
    fetch pi_state_agent.py > "$agent"
    install -m 755 -o root -g root "$agent" "$AGENT"
    rm -f "$agent"
    say "Installed $AGENT"

    key="$(fetch pi-state.pub)"
    install -d -m 700 -o "$login_user" -g "$login_group" "$login_home/.ssh"
    { without_key; printf 'restrict,command="%s" %s\n' "$AGENT" "$key"; } > "$authorized_keys.new"
    install -m 600 -o "$login_user" -g "$login_group" "$authorized_keys.new" "$authorized_keys"
    rm -f "$authorized_keys.new"
    say "Authorized the Home Assistant key for $login_user, restricted to $AGENT"
}

install_updates() {
    ensure_packages unattended-upgrades
    write_managed "$APT_PERIODIC" "//" 'APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";'

    if [ "$ID" = raspbian ]; then
        ensure_packages debsecan
        write_managed "$APT_ORIGINS" "//" 'Unattended-Upgrade::Origins-Pattern {
    "origin=Raspbian,codename=${distro_codename},label=Raspbian";
    "origin=Raspberry Pi Foundation,codename=${distro_codename},label=Raspberry Pi Foundation";
};
Unattended-Upgrade::Automatic-Reboot "false";'
        write_managed "$DEBSECAN_SERVICE" "#" '[Unit]
Description=List installed packages with a fixed security issue for pi-state
Wants=network-online.target
After=network-online.target

[Service]
Type=oneshot
User=nobody
StateDirectory=pi-state
StateDirectoryMode=0755
Nice=19
IOSchedulingClass=idle
ExecStart=/bin/sh -c '"'"'debsecan --suite "$$(. /etc/os-release && echo "$$VERSION_CODENAME")" --only-fixed --format packages > /var/lib/pi-state/debsecan.new && mv /var/lib/pi-state/debsecan.new /var/lib/pi-state/debsecan'"'"''
        write_managed "$DEBSECAN_TIMER" "#" '[Unit]
Description=Daily list of packages with a fixed security issue for pi-state

[Timer]
OnCalendar=*-*-* 02:30
RandomizedDelaySec=30min
Persistent=true

[Install]
WantedBy=timers.target'
        systemctl daemon-reload
        systemctl enable --now pi-state-debsecan.timer >/dev/null 2>&1
        say "Installs all Raspbian updates daily, debsecan marks the security fixes"
    else
        write_managed "$APT_ORIGINS" "//" '#clear Unattended-Upgrade::Origins-Pattern;
Unattended-Upgrade::Origins-Pattern {
        "origin=Debian,codename=${distro_codename}-security,label=Debian-Security";
};
Unattended-Upgrade::Automatic-Reboot "false";'
        say "Installs Debian security updates daily, without rebooting"
    fi

    if command -v docker >/dev/null; then
        write_managed "$DOCKER_LOCK" "#" '[Service]
ExecStart=
ExecStart=/usr/bin/flock /run/lock/docker-update.lock /usr/lib/apt/apt.systemd.daily install'
        systemctl daemon-reload
        say "Security updates take the container update lock"
    fi
}

fan_config() {
    if [ "$1" = serial-off ]; then
        sed -E '/^dtoverlay=gpio-fan/d; /^enable_uart=/d' "$config_txt"
    else
        sed -E '/^dtoverlay=gpio-fan/d' "$config_txt"
    fi
}

install_fan() {
    local serial=keep content last_section
    if [ "$fan_pin" = 14 ] || [ "$fan_pin" = 15 ]; then
        serial=serial-off
    fi

    content="$(fan_config "$serial")"
    last_section="$(grep -E '^\[' <<< "$content" | tail -n 1)"
    [ -z "$last_section" ] || [ "$last_section" = "[all]" ] || content+=$'\n[all]'
    content+=$'\n'"dtoverlay=gpio-fan,gpiopin=$fan_pin,temp=$((fan_on * 1000)),hyst=$(((fan_on - fan_off) * 1000))"
    replace_if_changed "$config_txt" "$content"

    if [ "$serial" = serial-off ]; then
        replace_if_changed "$cmdline_txt" "$(sed -E 's/(^| )console=(serial0|serial1|ttyS0|ttyAMA0),[0-9]+//g; s/^ +//' "$cmdline_txt")"
    fi
    say "Fan on GPIO $fan_pin: on at $fan_on °C, off at $fan_off °C"
}

uninstall_fan() {
    replace_if_changed "$config_txt" "$(fan_config keep)"
    say "Removed the fan overlay; the serial console stays off"
}

uninstall_all() {
    rm -f "$AGENT" "$login_home/.cache/pi-state-updates.json" /dev/shm/pi-state-cpu.json
    say "Removed $AGENT"
    if [ -f "$authorized_keys" ]; then
        without_key > "$authorized_keys.new"
        install -m 600 -o "$login_user" -g "$login_group" "$authorized_keys.new" "$authorized_keys"
        rm -f "$authorized_keys.new"
        say "Removed the Home Assistant key for $login_user"
    fi

    if managed "$DEBSECAN_TIMER"; then
        systemctl disable --now pi-state-debsecan.timer >/dev/null 2>&1 || true
        rm -rf /var/lib/pi-state
    fi
    for path in "$APT_PERIODIC" "$APT_ORIGINS" "$DOCKER_LOCK" "$DEBSECAN_SERVICE" "$DEBSECAN_TIMER"; do
        remove_managed "$path"
    done
    rmdir --ignore-fail-on-non-empty "$(dirname "$DOCKER_LOCK")" 2>/dev/null || true
    systemctl daemon-reload

    uninstall_fan
}

case "$action" in
    install)
        install_state
        install_updates
        if [ "$fan" = 1 ]; then install_fan; fi
        ;;
    uninstall)
        uninstall_all
        ;;
esac

if [ -f "$REBOOT_FLAG" ]; then
    say "A reboot is waiting; Home Assistant shows it on the Pis view"
fi
