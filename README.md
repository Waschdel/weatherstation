<!-- ha-marketplace:exclude-start -->

# Weatherstation

[![GitHub Release][releases-shield]][releases]
[![GitHub Activity][commits-shield]][commits]
[![License][license-shield]](LICENSE)

![Project Maintenance][maintenance-shield]
[![Checks][checks-shield]][checks]

<!--
Uncomment and customize these badges if you want to use them:

[![BuyMeCoffee][buymecoffeebadge]][buymecoffee]
[![Discord][discord-shield]][discord]
-->

**✨ Develop in the cloud:** Want to contribute or customize this integration? Open it directly in GitHub Codespaces - no local setup required!

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/Waschdel/weatherstation?quickstart=1)

<!-- ha-marketplace:exclude-end -->

<!-- blueprint-origin:start -->
<!-- Optional: move or delete this block. If you keep the seals, leave them unchanged; the sentence is yours.
     The release notes get them from .github/release-notes/footer.md. -->
<a href="https://github.com/jpawlowski/ha-integration-blueprint/blob/main/docs/blueprint/BUILT_ON.md#cared-for">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jpawlowski/ha-integration-blueprint/main/docs/blueprint/assets/cared-for-dark.svg">
    <img src="https://raw.githubusercontent.com/jpawlowski/ha-integration-blueprint/main/docs/blueprint/assets/cared-for-light.svg" alt="Cared for by a person" width="120" height="120" align="right">
  </picture>
</a>
<a href="https://github.com/jpawlowski/ha-integration-blueprint/blob/main/docs/blueprint/BUILT_ON.md#built-to-last">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jpawlowski/ha-integration-blueprint/main/docs/blueprint/assets/built-to-last-dark.svg">
    <img src="https://raw.githubusercontent.com/jpawlowski/ha-integration-blueprint/main/docs/blueprint/assets/built-to-last-light.svg" alt="Built to last, HA Blueprint" width="120" height="120" align="right">
  </picture>
</a>

AI tools help build this. Deciding what goes in and keeping it working still takes a person's time.
<!-- blueprint-origin:end -->

## ✨ Features

Weatherstation combines the weather sensors you already have into one weather station device and computes further
values from them. It works locally, needs no account, and is set up in the UI.

Every sensor is optional. A computed value is created when all the sensors it needs are selected:

| Computed value                         | Needs                             | How it is computed                                                        |
| -------------------------------------- | --------------------------------- | ------------------------------------------------------------------------- |
| Apparent temperature                   | Temperature, humidity, wind speed | Wind chill when cold, Steadman when warm, see [the formula](#the-formula) |
| Minimum and maximum temperature (24 h) | Temperature                       | Over the last 24 hours, not since midnight                                |
| Air pressure change                    | Air pressure                      | Compared with 3 hours ago; 1 to 24 hours can be set                       |
| Precipitation rate                     | Precipitation                     | Amount of the last 60 minutes, in mm/h                                    |
| Precipitation today                    | Precipitation                     | Since midnight                                                            |
| Precipitation yesterday                | Precipitation                     | The whole day before, from midnight to midnight                           |
| Precipitation this week                | Precipitation                     | Since Monday, midnight                                                    |
| Rain                                   | Precipitation                     | On when the rain gauge rises, off after 15 minutes; 1 to 180 can be set   |
| Wind compass point                     | Wind direction                    | One of 16 directions, such as NNE                                         |

The selected sensors themselves also appear on the weather station device. You choose the units for temperature, air
pressure, precipitation and wind speed; values are converted, whatever your sensors report. The interface is available in English and
German.

A dashboard card that shows all of these values is included. Edit a dashboard, select **Add card** and choose "Weather
station".

<!-- ha-marketplace:exclude-start -->

## 🚀 Quick Start

### Step 1: Install the Integration

**Prerequisites:** Home Assistant 2026.12 or newer, which has the Marketplace built in (**Settings** → **Marketplace**).

In the Marketplace, open this repository and select **Download**. It loads right away, without a restart.

Click the button below to open this repository in the Marketplace:

[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=Waschdel&repository=weatherstation&category=integration)

An installation made through HACS earlier carries over to the Marketplace on its own.

> [!NOTE]
> The My Home Assistant redirect will first take you to a landing page. Click the button there to open your Home Assistant instance.

<details>
<summary><strong>Manual Installation (Advanced)</strong></summary>

If you prefer not to use the Marketplace:

1. Download `weatherstation.zip` from the [latest release][releases]
2. Unpack it into a new folder `custom_components/weatherstation/` in your Home Assistant configuration directory; its files are at the root of the archive
3. Restart Home Assistant

</details>

### Step 2: Add a Weather Station

Click the button below to open the configuration dialog:

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=weatherstation)

Or go to **Settings** → **Devices & services**, select **Add integration** and choose "Weatherstation".

Give the station a name and select its sensors. At least one is required. Then select the units.

<!-- ha-marketplace:exclude-end -->

## Requirements for the sensors

- Each sensor reports a number with a unit Home Assistant can convert, such as °C or °F, hPa or inHg, mm or in, km/h
  or m/s. Humidity is in %, wind direction in degrees.
- The precipitation sensor is a rain gauge whose value only ever increases. A sensor that reports the current rain
  rate does not work.

## Good to know

- **After setup**, the values are filled from the history Home Assistant already recorded for your sensors. For a
  sensor without recorded history they build up from then on.
- **Restarts:** Histories and rain amounts are kept. After a crash, up to 15 minutes can be missing.
- **The rain gauge starts over**, for example after a battery change: this does not count as rain.
- **Rain during an outage** counts for today and this week, even if part of it fell earlier. It does not turn on the
  Rain sensor, because the time is unknown.
- **Light rain:** Rain gauges count in steps, so the Rain sensor turns on with the first step. If it switches back and
  forth in light rain, set a longer time.

### The formula

Up to 10 °C, the apparent temperature is the JAG/TI wind chill, with the wind speed v in km/h:

```text
WCT = 13.12 + 0.6215 × T − 11.37 × v^0.16 + 0.3965 × T × v^0.16
```

This formula is made for 4.8 km/h or more. Below that, the value runs evenly from the air temperature in calm air to
the wind chill at 4.8 km/h.

From 15 °C, it is Steadman's apparent temperature in the version without solar radiation, with the wind speed ws in
m/s:

```text
e  = humidity / 100 × 6.105 × exp(17.27 × T / (237.7 + T))
AT = T + 0.33 × e − 0.7 × ws − 4.00
```

Between 10 and 15 °C, one gradually replaces the other, so the value does not jump. T is in °C; other units are
converted first. 20 °C, 50 % and 2 m/s give 18.4 °C; 0 °C and 30 km/h give −6.5 °C.

Both use the mean wind speed of the last 2 minutes, so that a gust is noticeable but a single reading does not make the
value jump. The wind speed sensor itself shows the current reading.

## Changing a station

On the weather station's entry, open the menu:

- **Configure** sets the units, the period of the pressure change and the time after which the rain is over.
- **Reconfigure** selects other sensors and their units. Entities that lose a sensor they need are removed. The values of a replaced
  sensor are computed from the recorded history of the new one.

## Troubleshooting

- **A value is unknown:** one of its sensors is unavailable or reports something that is not a number.
- **A sensor cannot be selected:** it needs a matching device class or unit.

<details>
<summary><strong>Debug logging and diagnostics</strong></summary>

```yaml
logger:
  default: info
  logs:
    custom_components.weatherstation: debug
```

**Download diagnostics** in the menu of the weather station's entry contains the selected entity IDs and the current
values.

</details>

<!-- ha-marketplace:exclude-start -->

## 🤝 Contributing

Contributions are welcome! Please open an issue or pull request if you have suggestions or improvements.

You have three options to set up a development environment — expand below for full details.

<details>
<summary><strong>Development Setup</strong></summary>

Options 1 and 2 provide the same fully-configured dev container with Home Assistant, Python 3.14, Node.js LTS, and all necessary tools; they differ only in where it runs. Option 3 sets up the checkout without a container.

### Option 1: GitHub Codespaces (Recommended) ☁️

Develop directly in your browser without installing anything locally!

1. Click the green **"Code"** button in this repository
2. Switch to the **"Codespaces"** tab
3. Click **"Create codespace on main"**
4. **Wait for setup** (2-3 minutes first time) — everything installs automatically
5. **Create a branch** before you change anything, because the codespace starts on `main`: `git switch -c fix/short-description`

> [!TIP]
> Codespaces gives you **60 hours/month free** for personal accounts. When you start Home Assistant (`script/develop`), port 8123 forwards automatically.

### Option 2: Local Development with VS Code 💻

#### Prerequisites

You'll need these installed locally:

- **A Docker-compatible container engine** — see options by platform:

  | Option                                                                                                                   | 🍎 macOS | 🐧 Linux | 🪟 Windows | Notes                                                                                                                                                                                                                                     |
  | ------------------------------------------------------------------------------------------------------------------------ | :------: | :------: | :--------: | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
  | [Docker Desktop](https://www.docker.com/products/docker-desktop/)                                                        |    ✅    |    ✅    |     ✅     | **Easiest starting point for all platforms.** GUI-based, well-documented, one installer. Uses WSL2 as default backend on Windows (Hyper-V also available). Installation requires admin rights; daily use does not. Free for personal use. |
  | [OrbStack](https://orbstack.dev/) ⭐                                                                                     |    ✅    |    —     |     —      | **Recommended for macOS** once Docker Desktop feels slow. Starts in ~2s, much lighter on RAM/CPU, full Docker API compatibility. Free for personal use.                                                                                   |
  | [Docker CE](https://docs.docker.com/engine/install/) (native) ⭐                                                         |    —     |    ✅    |     —      | **Recommended for Linux.** Install directly via your package manager — no VM, no GUI, no overhead. Free.                                                                                                                                  |
  | [WSL2](https://learn.microsoft.com/windows/wsl/install) + [Docker CE](https://docs.docker.com/engine/install/ubuntu/) ⭐ |    —     |    —     |     ✅     | **Recommended for Windows** once you're comfortable with WSL2. Docker runs natively inside WSL2 — no GUI overhead. Requires one-time WSL2 setup. Free.                                                                                    |
  | [Rancher Desktop](https://rancherdesktop.io/)                                                                            |    ✅    |    ✅    |     ✅     | Open source by SUSE. GUI-based, uses WSL2 on Windows. Good alternative to Docker Desktop. Free.                                                                                                                                           |
  | [Colima](https://github.com/abiosoft/colima)                                                                             |    ✅    |    ✅    |     —      | CLI-only, very lightweight. Good for terminal-focused workflows. Free.                                                                                                                                                                    |

- **VS Code** with the [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)
- **Git** — macOS and Linux usually have it already; see below if not, or to get a newer version:
  - **🍎 macOS:** The system Git (`xcode-select --install`) works fine. Recommended: `brew install git` ([Homebrew](https://brew.sh/)) for a current version.
  - **🐧 Linux:** Usually pre-installed. If not: `sudo apt install git` (or your distro's equivalent).
  - **🪟 Windows + WSL2 ⭐:** Install Git _inside WSL2_ with `sudo apt install git`. Git on Windows itself is not needed — VS Code clones and operates entirely within WSL2.
  - **🪟 Windows + Docker Desktop:** Install via `winget install Git.Git` or download [Git for Windows](https://git-scm.com/download/win).
- **Hardware** — the devcontainer runs a full Home Assistant instance including Python tooling:

  |          | Minimum    | Recommended                           |
  | -------- | ---------- | ------------------------------------- |
  | **RAM**  | 8 GB       | 16 GB or more                         |
  | **CPU**  | 4 cores    | 8 cores or more                       |
  | **Disk** | 10 GB free | 20 GB free (SSD strongly recommended) |

> [!TIP]
> **Not sure which Docker option to pick?** Start with [Docker Desktop](https://www.docker.com/products/docker-desktop/) — it works on all platforms, has a GUI, and needs no extra setup. The ⭐ options are faster alternatives once you're comfortable. macOS and Linux offer the best devcontainer experience — containers run with no extra VM layer and file I/O is fast. Windows works well too; this integration uses named container volumes (files live inside WSL2, not on the Windows drive) to keep performance acceptable.

> [!NOTE]
> **New to Dev Containers?** See the [VS Code Dev Containers documentation](https://code.visualstudio.com/docs/devcontainers/containers#_system-requirements) for system requirements and how to install the extension. **Once the extension is installed, you're done** — this repository already ships a complete devcontainer configuration. You don't need to follow the rest of the VS Code guide; the setup steps below are all that's needed.

#### Setup Steps

1. **Clone in a Dev Container:**

   **🍎 macOS / 🐧 Linux:** Clone the repository and open the folder in VS Code → click **"Reopen in Container"** when prompted (or `F1` → **"Dev Containers: Reopen in Container"**).

   **🪟 Windows:** In VS Code, press `F1` → **"Dev Containers: Clone Repository in Named Container Volume..."** and enter the repository URL. This keeps files inside WSL2 for best I/O performance.

2. Wait for the container to build (2-3 minutes first time)

3. **Create a branch** for your change: `git switch -c fix/short-description`

4. **Start developing**:

   ```bash
   script/develop  # Home Assistant runs at http://localhost:8123
   ```

### Option 3: Without a Dev Container 🧑‍💻

Claude Code, Codex, OpenCode or GitHub Copilot can work on the repository directly — on your machine or in their
cloud environments. When a session starts, the agent's hook prepares the checkout: in a Claude Code cloud session it
installs everything by itself, and Codex cloud picks up the install command from `AGENTS.md`. Nothing has to be
configured in the cloud environment.

On your own machine, the scripts need bash 4.4 or newer, and the setup needs a C compiler (on macOS:
`brew install bash` and `xcode-select --install`), on Linux autoconf as well. Install
[mise](https://mise.jdx.dev/getting-started.html), which provides [uv](https://docs.astral.sh/uv/) and the other tools in
their pinned versions; without mise you have to install them yourself, and the setup stops when uv is missing. Then run:

```bash
script/setup/bootstrap  # Python, the tools from mise.toml, Home Assistant and the test dependencies
script/develop          # Home Assistant runs at http://localhost:8123
```

</details>
<!-- ha-marketplace:exclude-end -->

---

## 🤖 AI-Assisted Development

> [!NOTE]
> **Transparency Notice:** This integration was developed with assistance from AI coding agents (GitHub Copilot,
> Claude, and others). AI assistance by itself neither guarantees nor rules out software quality. To make an informed
> installation decision, review the project's stated maturity, known limitations, automated test coverage, real-device
> testing, and the extent of human review. The maintainer should replace the fields below with accurate project-specific
> details rather than implying checks that were not performed. See the blueprint's [`AI_POLICY.md`](AI_POLICY.md) for
> guidance.
>
> - **AI assistance:** limited / substantial / predominant
> - **Human review:** complete / partial / spot-checked / not performed
> - **Automated tests:** [describe or state "not performed"]
> - **Real-device or service testing:** [describe or state "not performed"]
> - **Work behind it:** [devices or accounts tested, how long it has been maintained, or state "not stated"]
> - **Maturity and known limitations:** [describe]
>
> If you encounter unexpected behavior, please [open an issue](../../issues) on GitHub.
>
> _This section can be removed or modified if AI assistance was not used in your integration's development._

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

<!-- ha-marketplace:exclude-start -->

---

**Made with ❤️ by [@Waschdel][user_profile]**

<!-- ha-marketplace:exclude-end -->

---

[checks]: https://github.com/Waschdel/weatherstation/actions/workflows/lint.yml
[checks-shield]: https://img.shields.io/github/actions/workflow/status/Waschdel/weatherstation/lint.yml?branch=main&label=checks&style=for-the-badge
[commits-shield]: https://img.shields.io/github/commit-activity/y/Waschdel/weatherstation.svg?style=for-the-badge
[commits]: https://github.com/Waschdel/weatherstation/commits/main
[license-shield]: https://img.shields.io/github/license/Waschdel/weatherstation.svg?style=for-the-badge
[maintenance-shield]: https://img.shields.io/badge/maintainer-%40Waschdel-blue.svg?style=for-the-badge
[releases-shield]: https://img.shields.io/github/release/Waschdel/weatherstation.svg?style=for-the-badge
[releases]: https://github.com/Waschdel/weatherstation/releases
[user_profile]: https://github.com/jpawlowski

<!-- Optional badge definitions - uncomment if needed:
[buymecoffee]: https://www.buymeacoffee.com/jpawlowski
[buymecoffeebadge]: https://img.shields.io/badge/buy%20me%20a%20coffee-donate-yellow.svg?style=for-the-badge
[discord]: https://discord.gg/Qa5fW2R
[discord-shield]: https://img.shields.io/discord/330944238910963714.svg?style=for-the-badge
-->
