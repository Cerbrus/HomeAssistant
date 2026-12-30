export function sampleStates(entities) {
  const states = {};
  const state = (entity_id, value, attributes = {}) => { states[entity_id] = { entity_id, state: value, attributes }; };
  for (const entity of entities) if (entity) state(entity, "on", { current_temperature: 21 });
  state("climate.heating_zone", "heat", { current_temperature: 20.5, temperature: 21, hvac_action: "idle" });
  state("sensor.dsmr_reading_electricity_currently_delivered", "0.234", { unit_of_measurement: "kW" });
  state("alarm_control_panel.homebase", "Armed home");
  state("sensor.boiler_supply_temperature", "35.0", { unit_of_measurement: "°C" });
  state("sensor.solis_inverter_1002020226290079_solis_ac_output_total_power", "1240", { unit_of_measurement: "W" });
  state("weather.forecast_home", "sunny", { cloud_coverage: 0 });
  for (const side of ["front", "back"]) state(`cover.shutter_${side}`, "open", { current_position: 80 });
  return states;
}
