# Architecture Overview

This document describes the technical architecture of the Weatherstation custom component for Home Assistant.

## Directory Structure

```text
custom_components/weatherstation/
├── __init__.py              # Setup, unload and removal of an entry
├── config_flow.py           # Config flow entry point
├── const.py                 # Option keys and defaults
├── data.py                  # Runtime data type
├── diagnostics.py           # Diagnostic data for troubleshooting
├── icons.json               # Entity icons
├── manifest.json            # Integration metadata
├── logic/                   # Computation, without Home Assistant
│   ├── model.py             # Source and WeatherData
│   ├── formulas.py          # Apparent temperature, compass point
│   ├── history.py           # Rolling extremes, sampled history
│   ├── precipitation.py     # Amounts from the precipitation counter
│   └── station.py           # Combines all of it into one snapshot
├── coordinator/
│   ├── base.py              # Listeners, storage, handing over snapshots
│   └── recorded.py          # Past states from the recorder
├── config_flow_handler/
│   ├── config_flow.py       # User setup and reconfigure
│   ├── options_flow.py      # Options flow
│   ├── schemas/             # probatio schemas
│   └── validators/          # Checks on the selected sensors
├── entity/                  # Base entity
├── entity_utils/
│   └── sources.py           # Which entities the selected sensors allow
├── utils/
│   ├── readings.py          # Reading a source state, unit conversion
│   └── units.py             # Units a station can show its values in
├── binary_sensor/           # Precipitation active
├── sensor/                  # Measured and computed sensors
└── translations/            # en.json, de.json
```

There is no `api/`: the integration fetches nothing and computes from other entities' states.

## Core Components

### Data Update Coordinator

**Directory:** `coordinator/`

`WeatherstationDataUpdateCoordinator` has no polling interval. It recomputes when

- a source sensor changes state (`async_track_state_change_event`), and
- a minute begins (`async_track_time_change`), because values leave the 24-hour and 60-minute windows, the precipitation ends
  and a new day starts without any sensor changing.

An unchanged snapshot is not handed to the entities. When a source sensor's entity ID changes, the coordinator updates
the entry and reloads it.

**Storage:** The histories are kept in `.storage/weatherstation.<entry_id>`. They are written at most 15 minutes after
a change, when Home Assistant stops, and when the entry unloads. The file records which entity each history came from;
a history whose source sensor was replaced is not restored.

**Recorded history:** For a source without a stored history, at setup or after its sensor was replaced,
`coordinator/recorded.py` reads its past states once from the recorder and `WeatherStation.replay()` runs them through
the same computation as live readings. Nothing is read from the recorder afterwards, so the integration also works
without it.

### Logic

**Directory:** `logic/`

No `homeassistant` import, no I/O and no clock: every time is a parameter. `WeatherStation` takes readings in °C, %,
hPa, mm, m/s and degrees and returns a `WeatherData` snapshot.

- `RollingExtremes` keeps only samples that can still become the minimum or maximum.
- `SampledHistory` keeps one pressure sample per five minutes for 24 hours, whatever period is configured, so a longer
  period has its history right away. It interpolates holes of up to 30 minutes.
- `PrecipitationTracker` compares counter readings. A drop is a restarted counter, not precipitation. If the old level returns in one
  step, the drop was a glitch and only the rise above that level counts. Precipitation after an interruption counts for the day
  and the week; for the rate only if the interruption was shorter than an hour; never as active now.

### Units

Everything is computed and handed over in the native units of `WeatherData`. The units selected in the flow are only
suggested to Home Assistant, which converts the state. Because Home Assistant stores a suggested unit once, when it
first registers a sensor, `sensor/__init__.py` updates the stored one when the selection changes.

### Config Flow

**Directory:** `config_flow_handler/`

Implements the configuration UI for adding and configuring the integration. The package
is organized modularly to support complex flows without becoming monolithic.

The selected sensors are stored in `entry.data`, keyed by `Source`; the options, including the units, in `entry.options`. An entry has no
unique ID, because a station combined from other sensors has none; a second entry with exactly the same sensors is
refused instead.

**Key classes:**

- `WeatherstationConfigFlowHandler` (user setup, reconfigure)
- `WeatherstationOptionsFlow` (options)

### Base Entity

**Package:** `entity/`

Provides common functionality for all entities in the integration:

- Device information
- Unique ID generation
- Coordinator integration
- Availability tracking

**Key class:** `WeatherstationEntity` (in `entity/base.py`)

## Platform Organization

Each platform (sensor, binary_sensor, switch, etc.) follows this pattern:

```text
<platform>/
├── __init__.py              # Platform setup: async_setup_entry()
└── <entity_name>.py         # Individual entity implementation
```

Platform entities inherit from both:

1. Home Assistant platform base (e.g., `SensorEntity`)
2. `WeatherstationEntity` for common functionality

## Data Flow

```text
source sensors ──state change──┐
                               ▼
clock ──every minute──► Coordinator ──readings──► logic/WeatherStation
                               │                          │
                               │◄──────WeatherData────────┘
                               ▼
                      coordinator.data ──► sensor, binary_sensor
```

## AI Agent Context

Agent-facing content is layered so each piece is loaded only when it is relevant:

| Layer                             | Loaded                      | Contains                                          |
| --------------------------------- | --------------------------- | ------------------------------------------------- |
| `AGENTS.md`                       | always                      | project identity, workflow rules, validation loop |
| `.agents/instructions/*.md`       | per touched file            | passive style rules for one file type             |
| `.agents/skills/*/SKILL.md`       | when a task matches         | active procedures for a specific kind of work     |
| `docs/development/`, `docs/user/` | when a human or agent reads | explanations, decisions, guides — this document   |

Style rules belong in `.agents/instructions/`, procedures belong in a skill, explanations belong in `docs/`.

One copy of each instruction file serves two agents: GitHub Copilot and VS Code match its `applyTo` glob string,
Claude Code matches the same patterns via `paths` (a YAML list, one pattern per item) and reaches the same files
through the `.claude/rules/instructions` symlink. Codex and OpenCode have no comparable file-triggered mechanism —
their nested `AGENTS.md` support keys off the working directory or the files read, not on file-type patterns — so
they rely on the root `AGENTS.md` plus the pointers each skill carries.

The skill catalogue, the symlink layout that makes one directory work for every agent vendor, and the rules for writing
a new skill are documented in [`.agents/skills/README.md`](../../.agents/skills/README.md).

For working with AI coding agents in this repository, see [`AI_AGENTS.md`](./AI_AGENTS.md).

## Key Design Decisions

Architectural and design decisions made during development are records in [decisions/](decisions/README.md).

## Extension Points

To add new functionality:

### Adding a New Platform

1. Create directory: `custom_components/weatherstation/<platform>/`
2. Implement `__init__.py` with `async_setup_entry()`
3. Create entity classes inheriting from platform base + `WeatherstationEntity`
4. Add platform to `PLATFORMS` in `__init__.py`

### Adding a Computed Value

1. Compute it in `logic/` and add it to `WeatherData`
2. Add an entity description with the `sources` it needs; it is created only when all of them are selected
3. Add its name to `translations/`

### Moving code into a library

Nothing here has to be a separate package from the start. When it should be — Home Assistant Core accepts only
integrations whose device and service communication is a PyPI library, and two integrations may want the same
computation — `api/` and `logic/` move out as they are: neither imports Home Assistant, and `logic/` classes carry no
class prefix to rename. The integration then lists the library in `manifest.json` → `requirements` and imports it in
place of the package.

## Testing Strategy

- **Unit tests:** Test individual functions and classes in isolation
- **Integration tests:** Set up an entry with simulated source sensors
- **Fixtures:** Shared test fixtures in `tests/conftest.py`

Tests mirror the source structure under `tests/`.

## Dependencies

Core dependencies (see `manifest.json`):

- Home Assistant 2026.12.0+ - Platform requirements

Development dependencies (see `requirements_dev.txt`, `requirements_test.txt`).
