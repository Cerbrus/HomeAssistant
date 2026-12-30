# Open items

Loose ends that are known and not yet handled. Remove an item when it is handled.

## Automations

- **Shutters - Automate open (backup)** is the disabled previous version, with the 10-minute polling. Delete it once the temperature trigger has proven itself.
- **Notifications - Pi needs attention** has not fired for real yet: no Pi had a security update pending when it was made. Check the first notification for an overdue security update and for a waiting reboot ([ADR-0038](adr/0038-install-security-updates-on-the-pis.md)).

## Doorbell

- **Ring and detection events** of the eufy doorbell have not been seen in Home Assistant yet. Check `event.doorbell_doorbell` and `event.doorbell_detection` after a ring and a detection ([ADR-0027](adr/0027-eufy-via-eufy-home-security.md)).
- **`binary_sensor.doorbell_charging`** may go off while the battery is full. If it does, drop the 24 hour trigger from "Notifications - Doorbell not charging or battery low".

## Energy

- **Energy price helpers** hold purchase fees from a comparison site and the published 2026 energy tax. Check the four `input_number.energy_price_*` values against an invoice, and whether the all-in gas price matches it ([ADR-0024](adr/0024-energy-cost-energyzero-plus-markup.md)).

## Heating

- **Bosch integration deprecations:** Home Assistant warns that the integration still uses the old temperature properties, which stop working in 2027.11, and reads `DeviceInfo` as a dict, which stops working in 2027.12. Update the integration before upgrading Home Assistant to 2027.11.

## House map

- **House map on a phone:** in House Card 0.1.10, labels at the right edge of the 2D view run out of the picture. With the phone on its side the slider is too short to use, and in 2D the button of the attic falls outside the card.
- **Old house map:** Easy Floorplan, its two dashboard resources, `www/house-map.js`, `tools/house-map/src` and the tools that load the old card stay until 2027-01-06 as a way back ([ADR-0063](adr/0063-show-the-house-with-house-card.md)). After that: remove them, choose what replaces `npm run check`, and take the old map out of [house-map.md](house-map.md).

## Media

- **Disk space sensors** of Radarr and Transmission read 0. Find out why before putting them on the Media view.
- **SuggestArr** has no backup of its configuration yet ([ADR-0026](adr/0026-suggestarr-on-the-server-pi.md)).

## Network

- **Tailscale key** of the Home Assistant Pi expires on 2027-01-25; after that remote administration stops. Disable key expiry for the machine in Tailscale's admin console, or log it in again before then.
- **LG TV on a cable:** at the switch to the new network the TV moves from Wi-Fi to a cable and gets its address on the wired MAC. Change the MAC of the Wake on LAN entry behind `button.lg_tv_wake` to the wired one at the same time (the network guide has it), then turn the TV off and wake it from Home Assistant.
- **Tuya address reservations** wait for the new modem ([ADR-0017](adr/0017-tuya-dynamic-leases-until-new-modem.md)).
