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

The integration brings its own card. It shows all values of a weather station and needs no dashboard resource.

1. Edit your dashboard and select **Add card**
2. Choose "Weather station"
3. Select your weather station

On a narrow screen or in a narrow column, the whole card gets smaller; its parts keep their places. A value your
station does not have is shown as a dash.

Select a value to open the details of its sensor, with its history. In the wind and air pressure columns, the dial opens
the wind speed and the air pressure, and the text below it the wind direction and the change.

The color of the temperature follows its value, from violet for frost through blue, green and orange to red for heat.
Turn off **Color the temperature** for a fixed orange; in YAML, this is `colored_temperature: false`.

Under **Use other entities** you can replace single values. In YAML, this looks as follows; `device` is filled in when
you select the station in the editor:

```yaml
type: custom:weatherstation-card
device: 0123456789abcdef0123456789abcdef
entities:
  temperature: sensor.balcony_temperature
```

Possible entries are `temperature`, `apparent_temperature`, `temperature_max_24h`, `temperature_min_24h`, `humidity`,
`pressure`, `pressure_change`, `wind_speed`, `wind_direction`, `precipitation_rate`, `precipitation_today`,
`precipitation_yesterday` and `precipitation_week`.

A theme can change the colors with `weatherstation-card-warm-color`, `weatherstation-card-water-color` and
`weatherstation-card-soft-color`. The first one replaces the changing color of the temperature.

If the card is missing after an update, restart Home Assistant and reload the page.

## Related documentation

- [Configuration reference](./CONFIGURATION.md)
- [Getting started](./GETTING_STARTED.md)
