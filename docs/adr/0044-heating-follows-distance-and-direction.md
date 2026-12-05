# ADR-0044: Switch the heating's away mode on distance and direction of travel, and retry while the Bosch cloud is down

- **Status:** Accepted
- **Date:** 2026-12-05
- **Origin:** Recorded at decision time

## Context

The thermostat ran two programs: Werkweek, low on office days, and At home, which an automation chose at 09:00 when the phone was still home on a workday. Away mode followed zone Goor: on when leaving it, off when entering it.

On 2026-12-05 the phone entered Goor while the Bosch cloud was down. The away mode switch was unavailable, the command to turn it off was lost without an error, and the house stayed in away mode until it was switched off by hand. [ADR-0021](0021-cloud-integrations-bosch-solis.md) accepts the cloud dependency, but the automation had no way to recover from an outage.

Zone Goor was also a blunt measure. A visit to the stables, outside Goor, turned away mode on although the visits are short, and leaving work did nothing until the phone reached Goor.

## Decision

- The thermostat runs one program, Default. Absence, office days included, is handled by away mode alone.
- Away mode follows the Proximity integration on `person.cerbrus` with zone Home: on when moving away and further than `input_number.heating_away_distance`, off when back in Goor, or when moving towards home outside any zone within `input_number.heating_return_distance` and 1 km closer than where the trip home began.
- A command is repeated until the switch reports the new state, waiting up to two hours for the cloud to come back.

## Alternatives considered

- Keep the Werkweek and At home programs: two mechanisms for one question, whether anybody is home.
- A chain of zones along the route to the stables: zones are circles, so it only works for one road.
- Confirm heading home by time, for example ten seconds of `towards`: the direction sensor keeps its last value until the next location update, so a single jittery update passes any time limit.
- A 15 minute delay after leaving Goor: keeps short stables trips quiet, but still does nothing when leaving work.
- Retry by reconciling whenever the switch comes back from unavailable: the Bosch cloud drops out often, and every return would undo away mode that was set by hand.

## Consequences

- The heating starts during the trip home, once the phone is within the return distance (30 km) and a kilometre closer, also straight from work.
- The away distance is set just past the stables (10 km); trips within it never turn away mode on.
- GPS jitter while standing still does not add up to a kilometre, so it does not turn away mode off. A change of direction inside a zone, such as Work, is ignored.
- A Home Assistant restart during a pending retry drops the retry.
- The Away program on the thermostat is unused and can be removed in the Bosch app.
