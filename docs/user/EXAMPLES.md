# Examples

The entity IDs belong to a station named "Garden" in an English Home Assistant. Replace them with your own.

## Close the roof window when it starts to rain

```yaml
automation:
  - alias: "Close the roof window in the rain"
    triggers:
      - trigger: state
        entity_id: binary_sensor.garden_rain
        to: "on"
    actions:
      - action: cover.close_cover
        target:
          entity_id: cover.roof_window
```

## Warn when the air pressure falls quickly

```yaml
automation:
  - alias: "Warn about falling air pressure"
    triggers:
      - trigger: numeric_state
        entity_id: sensor.garden_air_pressure_change
        below: -3
    actions:
      - action: notify.send_message
        target:
          entity_id: notify.my_phone
        data:
          message: "The air pressure is falling quickly, the weather may turn."
```

## Water the garden only after a dry day

```yaml
automation:
  - alias: "Water the garden in the evening"
    triggers:
      - trigger: time
        at: "20:00:00"
    conditions:
      - condition: numeric_state
        entity_id: sensor.garden_precipitation_today
        below: 2
    actions:
      - action: switch.turn_on
        target:
          entity_id: switch.sprinkler
```

## Dashboard card

```yaml
type: entities
title: Garden
entities:
  - sensor.garden_temperature
  - sensor.garden_apparent_temperature
  - sensor.garden_minimum_temperature_24_h
  - sensor.garden_maximum_temperature_24_h
  - binary_sensor.garden_rain
  - sensor.garden_precipitation_today
  - sensor.garden_wind_compass_point
```

## Related documentation

- [Configuration reference](./CONFIGURATION.md)
- [Getting started](./GETTING_STARTED.md)
