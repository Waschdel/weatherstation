# Getting Started with Weatherstation

This guide installs Weatherstation and combines your weather sensors into one device.

## Prerequisites

- Home Assistant 2026.12.0 or newer
- At least one sensor for temperature, humidity, air pressure, precipitation, wind speed or wind direction

## Installation

### Via the Marketplace (recommended)

1. Go to **Settings** → **Marketplace**
2. Add this repository as a custom repository: `https://github.com/Waschdel/weatherstation`, category "Integration". The Marketplace asks you to connect a GitHub account for repositories outside its catalog.
3. Open "Weatherstation" and click "Download"

A restart is not needed for the first installation; updates and removal ask for one.

An installation made through HACS earlier carries over to the Marketplace on its own.

### Manual Installation

1. Download `weatherstation.zip` from the [latest release](https://github.com/Waschdel/weatherstation/releases)
2. Unpack it into a new folder `custom_components/weatherstation/` in your Home Assistant configuration directory; its files are at the root of the archive
3. Restart Home Assistant

## Create a weather station

1. Go to **Settings** → **Devices & services** → **Helpers**
2. Select **Create helper** and choose "Weatherstation"
3. Enter a name and select your sensors; leave out what you do not have
4. Select the units to show the values in; the units of your sensors are preselected

The new device shows the selected sensors and every value that can be computed from them. Which value needs which
sensor is listed in the [configuration reference](./CONFIGURATION.md#computed-values).

The values are filled from the history Home Assistant already recorded for your sensors. Without recorded history, the
air pressure change stays unknown until enough has been collected, 3 hours by default.

## Next Steps

- See [CONFIGURATION.md](./CONFIGURATION.md) for detailed configuration options
- See [EXAMPLES.md](./EXAMPLES.md) for more automation examples
- Report issues at [GitHub Issues](https://github.com/Waschdel/weatherstation/issues)

## Support

For help and discussion:

- [GitHub Discussions](https://github.com/Waschdel/weatherstation/discussions)
- [Home Assistant Community Forum](https://community.home-assistant.io/)
