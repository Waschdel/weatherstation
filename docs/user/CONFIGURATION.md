# Configuration Reference

## Sensors

Selected during setup, and changed later with **Reconfigure**. Each is optional, but at least one is required.

| Field          | Accepted units                           | Notes                                                    |
| -------------- | ---------------------------------------- | -------------------------------------------------------- |
| Temperature    | °C, °F, K                                |                                                          |
| Humidity       | %                                        | Relative humidity                                        |
| Air pressure   | Every pressure unit Home Assistant knows |                                                          |
| Precipitation  | mm, cm, in                               | A rain gauge whose value only ever increases, not a rate |
| Wind speed     | Every speed unit Home Assistant knows    |                                                          |
| Wind direction | °                                        | The unit may be missing                                  |

When a sensor is added or replaced, its values are computed from the history Home Assistant recorded for it: the last
24 hours, and for precipitation also the current week. A sensor whose entity ID changes is
followed automatically.

## Options

Entered during setup, and changed later with **Configure**.

| Option                         | Default    | Range    | Effect                                                         |
| ------------------------------ | ---------- | -------- | -------------------------------------------------------------- |
| Period for the pressure change | 3 hours    | 1 to 24  | The current value is compared with the one this many hours ago |
| Dry after                      | 15 minutes | 1 to 180 | Rain is over when the rain gauge has not risen for this long   |

A short time for **Dry after** detects the end of the rain sooner, but makes the sensor switch back and forth in light
rain. A gauge that counts 0.25 mm per step takes this long between two steps:

| Rain     | Time between two steps |
| -------- | ---------------------- |
| 5 mm/h   | 3 minutes              |
| 1 mm/h   | 15 minutes             |
| 0.5 mm/h | 30 minutes             |

## Units

Selected after the sensors, and changed later with **Configure**. The unit of your sensor is preselected.

| Quantity      | Units                                | Also applies to                                                                |
| ------------- | ------------------------------------ | ------------------------------------------------------------------------------ |
| Temperature   | °C, °F, K                            | Apparent, minimum and maximum temperature                                      |
| Air pressure  | hPa, mbar, kPa, bar, mmHg, inHg, psi | Air pressure change                                                            |
| Precipitation | mm, cm, in                           | Today, yesterday and this week; the rate is in in/h for inches, otherwise mm/h |
| Wind speed    | m/s, km/h, mph, kn, ft/s, Beaufort   |                                                                                |

A unit you set on a single entity in its settings takes precedence for that entity.

## Computed values

| Entity                                       | Needs                             | Without a current reading |
| -------------------------------------------- | --------------------------------- | ------------------------- |
| Apparent temperature                         | Temperature, humidity, wind speed | Unknown                   |
| Minimum and maximum temperature (24 h)       | Temperature                       | Keep what was collected   |
| Air pressure change                          | Air pressure                      | Unknown                   |
| Precipitation rate                           | Precipitation                     | Unknown                   |
| Precipitation today, yesterday and this week | Precipitation                     | Keep what was collected   |
| Rain                                         | Precipitation                     | Unknown                   |
| Wind compass point                           | Wind direction                    | Unknown                   |

Precipitation yesterday is also unknown until the station has seen the day before, or finds it in Home Assistant's
recorded history when it is created.

Values update when a sensor changes, and once a minute. The day and the week begin at midnight in Home Assistant's
time zone, the week on Monday.

## Several weather stations

Add the integration again for each station. Two stations cannot use exactly the same sensors.

## Related documentation

- [Getting started](./GETTING_STARTED.md)
- [Examples](./EXAMPLES.md)
