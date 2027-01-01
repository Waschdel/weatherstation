import { LitElement, css, html, nothing, svg } from "./lit-core-3.3.3.min.js";

const DOMAIN = "weatherstation";
const CARD_TYPE = "weatherstation-card";
const DASH = "–";
const MINUS = "−";

const COMPUTED_VALUES = [
  "apparent_temperature",
  "temperature_max_24h",
  "temperature_min_24h",
  "pressure_change",
  "precipitation_rate",
  "precipitation_today",
  "precipitation_yesterday",
  "precipitation_week",
];

// The measured sensors take their name from the device class, so that is what identifies them.
const MEASURED_VALUES = {
  temperature: "temperature",
  humidity: "humidity",
  atmospheric_pressure: "pressure",
  wind_speed: "wind_speed",
  wind_direction: "wind_direction",
};

const VALUES = [...Object.values(MEASURED_VALUES), ...COMPUTED_VALUES];

const TEXTS = {
  en: {
    name: "Weather station",
    description: "Shows all values of a weather station.",
    temperature: "Temperature",
    apparent_temperature: "Feels like",
    humidity: "Humidity",
    last_24h: "24 h",
    max: "Max",
    min: "Min",
    wind: "Wind",
    pressure: "Air pressure",
    precipitation: "Precipitation",
    today: "Today",
    yesterday: "Yesterday",
    week: "Week",
    compass_letters: "N,E,S,W",
    compass_names: "North,Northeast,East,Southeast,South,Southwest,West,Northwest",
    falling: "Falling",
    rising: "Rising",
    steady: "Steady",
    in_hours: "in {hours} h",
    dry: "Dry",
    light: "Light",
    moderate: "Moderate",
    heavy: "Heavy",
    humidity_graphic: "Humidity as a filled drop",
    wind_graphic: "Compass with the current wind direction",
    pressure_graphic: "Barometer with the air pressure and its change",
    precipitation_graphic: "Cloud, the number of drops shows the intensity",
    editor_device: "Weather station",
    editor_colored_temperature: "Color the temperature",
    editor_colored_temperature_helper: "The color follows the value, from violet for frost to red for heat.",
    editor_entities: "Use other entities",
    editor_device_helper: "Provides all values. Entities selected below replace its own.",
    editor_temperature_max_24h: "Maximum temperature (24 h)",
    editor_temperature_min_24h: "Minimum temperature (24 h)",
    editor_apparent_temperature: "Apparent temperature",
    editor_wind_speed: "Wind speed",
    editor_wind_direction: "Wind direction",
    editor_pressure_change: "Air pressure change",
    editor_precipitation_rate: "Precipitation rate",
    editor_precipitation_today: "Precipitation today",
    editor_precipitation_yesterday: "Precipitation yesterday",
    editor_precipitation_week: "Precipitation this week",
  },
  de: {
    name: "Wetterstation",
    description: "Zeigt alle Werte einer Wetterstation.",
    temperature: "Temperatur",
    apparent_temperature: "Gefühlt",
    humidity: "Luftfeuchte",
    last_24h: "24 Std.",
    max: "Max",
    min: "Min",
    wind: "Wind",
    pressure: "Luftdruck",
    precipitation: "Niederschlag",
    today: "Heute",
    yesterday: "Gestern",
    week: "Woche",
    compass_letters: "N,O,S,W",
    compass_names: "Nord,Nordost,Ost,Südost,Süd,Südwest,West,Nordwest",
    falling: "Fallend",
    rising: "Steigend",
    steady: "Stabil",
    in_hours: "in {hours} Std.",
    dry: "Trocken",
    light: "Leicht",
    moderate: "Mäßig",
    heavy: "Stark",
    humidity_graphic: "Luftfeuchte als gefüllter Tropfen",
    wind_graphic: "Windrose mit aktueller Windrichtung",
    pressure_graphic: "Barometer mit Luftdruck und seiner Veränderung",
    precipitation_graphic: "Wolke, Anzahl der Tropfen zeigt die Intensität",
    editor_device: "Wetterstation",
    editor_colored_temperature: "Temperatur einfärben",
    editor_colored_temperature_helper: "Die Farbe folgt dem Wert, von Violett bei Frost bis Rot bei Hitze.",
    editor_entities: "Andere Entitäten verwenden",
    editor_device_helper: "Liefert alle Werte. Darunter gewählte Entitäten ersetzen ihre eigenen.",
    editor_temperature_max_24h: "Maximaltemperatur (24 h)",
    editor_temperature_min_24h: "Minimaltemperatur (24 h)",
    editor_apparent_temperature: "Gefühlte Temperatur",
    editor_wind_speed: "Windgeschwindigkeit",
    editor_wind_direction: "Windrichtung",
    editor_pressure_change: "Luftdruckänderung",
    editor_precipitation_rate: "Niederschlagsrate",
    editor_precipitation_today: "Niederschlag heute",
    editor_precipitation_yesterday: "Niederschlag gestern",
    editor_precipitation_week: "Niederschlag diese Woche",
  },
};

const HPA_PER_UNIT = {
  hPa: 1,
  mbar: 1,
  Pa: 0.01,
  kPa: 10,
  cbar: 10,
  bar: 1000,
  mmHg: 1.333224,
  inHg: 33.86389,
  psi: 68.94757,
  atm: 1013.25,
  "inH₂O": 2.490889,
  mPa: 0.00001,
};
const MM_PER_HOUR_PER_UNIT = { "mm/h": 1, "in/h": 25.4, "mm/d": 1 / 24, "in/d": 25.4 / 24 };

const PRESSURE_DIGITS = { kPa: 1, cbar: 1, bar: 3, inHg: 2, psi: 2, atm: 3, "inH₂O": 1 };
const PRESSURE_CHANGE_DIGITS = { mPa: 0, atm: 4, Pa: 0, kPa: 2, cbar: 2, bar: 4, inHg: 2, psi: 2 };
const PRECIPITATION_DIGITS = { cm: 2, in: 2, "in/h": 2, "in/d": 2 };
const WIND_SPEED_DIGITS = { "m/s": 1 };

// Each color, and every mix of two neighbors, has a contrast of at least 4.5 to the card's background.
const TEMPERATURE_COLORS = [
  { celsius: -10, light: "#5b3fb5", dark: "#a99bf5" },
  { celsius: 0, light: "#1f5fbf", dark: "#6fb0ff" },
  { celsius: 10, light: "#0b7a75", dark: "#4fc9bf" },
  { celsius: 18, light: "#3d7a1f", dark: "#8fd06a" },
  { celsius: 25, light: "#a86400", dark: "#f2b84b" },
  { celsius: 30, light: "#c2470f", dark: "#ff9a62" },
  { celsius: 35, light: "#b3202c", dark: "#ff7b7b" },
];

const PRESSURE_MIN = 970;
const PRESSURE_MIDDLE = 1010;
const PRESSURE_MAX = 1050;
const PRESSURE_DEGREES = 270 / (PRESSURE_MAX - PRESSURE_MIN);

const DROP = "M23 2 C23 2 3 24 3 38 A20 20 0 0 0 43 38 C43 24 23 2 23 2 Z";

const localize = (language, key) => {
  const texts = TEXTS[language] ?? TEXTS[language?.split("-")[0]] ?? TEXTS.en;
  return texts[key] ?? TEXTS.en[key];
};

const numberLocale = (locale) => {
  switch (locale?.number_format) {
    case "comma_decimal":
    case "none":
      return "en-US";
    case "decimal_comma":
      return "de";
    case "space_comma":
      return "fr";
    case "quote_decimal":
      return "de-CH";
    case "system":
      return undefined;
    default:
      return locale?.language;
  }
};

const point = (radius, degrees) => {
  const angle = ((degrees - 90) * Math.PI) / 180;
  return `${(63 + radius * Math.cos(angle)).toFixed(2)} ${(63 + radius * Math.sin(angle)).toFixed(2)}`;
};

const ticks = (count, start, step, longEvery) =>
  Array.from({ length: count }, (_, index) => {
    const degrees = start + index * step;
    return `M${point(61, degrees)} L${point(index % longEvery === 0 ? 53 : 57, degrees)}`;
  }).join(" ");

const WIND_TICKS = ticks(36, 0, 10, 9);
const PRESSURE_TICKS = ticks(21, -135, 13.5, 10);

const angleBetween = (a, b) => Math.abs(((((a - b + 180) % 360) + 360) % 360) - 180);

const pressureAngle = (hpa) =>
  (Math.min(PRESSURE_MAX, Math.max(PRESSURE_MIN, hpa)) - PRESSURE_MIDDLE) * PRESSURE_DEGREES;

/** Convert a reading, or return null without a value or for a unit that is not in the table. */
const toKnownUnit = ({ value, unit }, factors) =>
  value === null || factors[unit] === undefined ? null : value * factors[unit];

const toCelsius = ({ value, unit }) => {
  if (unit === "°F") return ((value - 32) * 5) / 9;
  return unit === "K" ? value - 273.15 : value;
};

const mixColors = (from, to, share) =>
  `#${[1, 3, 5]
    .map((start) => {
      const [first, second] = [from, to].map((color) => parseInt(color.slice(start, start + 2), 16));
      return Math.round(first + (second - first) * share)
        .toString(16)
        .padStart(2, "0");
    })
    .join("")}`;

const temperatureColor = (celsius, mode) => {
  const index = TEMPERATURE_COLORS.findIndex((stop) => celsius < stop.celsius);
  if (index === 0) return TEMPERATURE_COLORS[0][mode];
  if (index === -1) return TEMPERATURE_COLORS.at(-1)[mode];
  const [from, to] = TEMPERATURE_COLORS.slice(index - 1, index + 1);
  return mixColors(from[mode], to[mode], (celsius - from.celsius) / (to.celsius - from.celsius));
};

/** Estimate a text's width in em. Digits are equally wide in every font the card is likely to get. */
const textWidth = (text) =>
  [...text].reduce((width, char) => {
    if (".,".includes(char)) return width + 0.25;
    if (char === "°") return width + 0.38;
    if (char === "%") return width + 0.73;
    return width + (/\s/.test(char) ? 0.25 : 0.56);
  }, 0);

/** Shrink the font of a text that would be wider than the space it has. */
const fontSize = (text, size, space) => Math.min(size, space / textWidth(text)).toFixed(1);

class WeatherstationCard extends LitElement {
  static properties = {
    hass: { attribute: false },
    _config: { state: true },
  };

  static getStubConfig(hass) {
    const entity = Object.values(hass.entities).find((entry) => entry.platform === DOMAIN && entry.device_id);
    return entity ? { device: entity.device_id } : {};
  }

  static getConfigForm() {
    const text = (key) => localize(document.querySelector("home-assistant")?.hass?.locale?.language, key);
    return {
      schema: [
        { name: "device", selector: { device: { filter: { integration: DOMAIN } } } },
        { name: "colored_temperature", default: true, selector: { boolean: {} } },
        {
          name: "entities",
          type: "expandable",
          title: text("editor_entities"),
          schema: VALUES.map((name) => ({ name, selector: { entity: { filter: { domain: "sensor" } } } })),
        },
      ],
      computeLabel: ({ name }) => text(TEXTS.en[`editor_${name}`] ? `editor_${name}` : name),
      computeHelper: ({ name }) => text(`editor_${name}_helper`),
    };
  }

  setConfig(config) {
    const entities = config.entities ?? {};
    if (typeof entities !== "object" || Array.isArray(entities)) {
      throw new Error("'entities' must map values to entity IDs");
    }
    const unknown = Object.keys(entities).filter((key) => !VALUES.includes(key));
    if (unknown.length) {
      throw new Error(`Unknown entry in 'entities': ${unknown.join(", ")}. Possible: ${VALUES.join(", ")}`);
    }
    this._config = config;
  }

  getCardSize() {
    return 7;
  }

  getGridOptions() {
    return { columns: 12, rows: "auto", min_columns: 3 };
  }

  shouldUpdate(changed) {
    if (!this._config || !this.hass) return false;
    const previous = changed.get("hass");
    if (changed.has("_config") || !previous) return true;
    return (
      ["locale", "entities", "themes"].some((key) => previous[key] !== this.hass[key]) ||
      this._watchedEntityIds().some((entityId) => previous.states[entityId] !== this.hass.states[entityId])
    );
  }

  /** List the entities the card depends on, including those that do not have a state yet. */
  _watchedEntityIds() {
    return [...this._deviceEntities().map((entry) => entry.entity_id), ...Object.values(this._config.entities ?? {})];
  }

  _deviceEntities() {
    const { device } = this._config;
    if (this._registry !== this.hass.entities || this._device !== device) {
      this._registry = this.hass.entities;
      this._device = device;
      this._entries = device
        ? Object.values(this.hass.entities).filter((entry) => entry.platform === DOMAIN && entry.device_id === device)
        : [];
    }
    return this._entries;
  }

  _readings() {
    const entityIds = {};
    for (const { entity_id: entityId, translation_key: translationKey } of this._deviceEntities()) {
      const key = translationKey ?? MEASURED_VALUES[this.hass.states[entityId]?.attributes.device_class];
      if (VALUES.includes(key)) entityIds[key] = entityId;
    }
    for (const [key, entityId] of Object.entries(this._config.entities ?? {})) {
      if (entityId) entityIds[key] = entityId;
    }
    return Object.fromEntries(
      VALUES.map((key) => {
        const state = this.hass.states[entityIds[key]];
        const value = state?.state.trim() ? Number(state.state) : NaN;
        return [
          key,
          {
            entityId: state?.entity_id,
            value: Number.isFinite(value) ? value : null,
            unit: state?.attributes.unit_of_measurement ?? "",
            attributes: state?.attributes ?? {},
          },
        ];
      })
    );
  }

  _text(key) {
    return localize(this.hass.locale?.language, key);
  }

  _number(value, digits, signDisplay = "negative") {
    if (value === null) return DASH;
    return new Intl.NumberFormat(numberLocale(this.hass.locale), {
      minimumFractionDigits: digits,
      maximumFractionDigits: digits,
      useGrouping: false,
      signDisplay,
    })
      .format(value)
      .replace("-", MINUS);
  }

  _degrees({ value, unit }) {
    return value === null ? DASH : `${this._number(value, 1)}${unit === "K" ? "" : "°"}`;
  }

  _percent({ value }) {
    if (value === null) return DASH;
    const spaced = /\s/.test(new Intl.NumberFormat(this.hass.locale?.language, { style: "percent" }).format(1));
    return `${this._number(value, 0)}${spaced ? "\u00a0" : ""}%`;
  }

  _amount({ value, unit }) {
    return value === null ? DASH : `${this._number(value, PRECIPITATION_DIGITS[unit] ?? 1)} ${unit}`;
  }

  _temperatureStyle(temperature) {
    if (temperature.value === null || this._config.colored_temperature === false) return nothing;
    const mode = this.hass.themes?.darkMode ? "dark" : "light";
    return `--temperature-color: ${temperatureColor(toCelsius(temperature), mode)}`;
  }

  render() {
    const readings = this._readings();
    return html`
      <ha-card>
        <div class="frame">
          <div
            class="content ${this.hass.themes?.darkMode ? "dark" : ""}"
            style=${this._temperatureStyle(readings.temperature)}
            @click=${this._showDetails}
            @keydown=${this._handleKey}
          >
            ${this._renderTemperatures(readings)}
            <div class="divider"></div>
            <div class="columns">
              ${this._renderWind(readings)} ${this._renderPressure(readings)} ${this._renderPrecipitation(readings)}
            </div>
          </div>
        </div>
      </ha-card>
    `;
  }

  /** Turn each part marked with the value it shows into a button, if there is an entity behind it. */
  updated() {
    const readings = this._readings();
    for (const part of this.renderRoot.querySelectorAll("[data-value]")) {
      const state = this.hass.states[readings[part.dataset.value].entityId];
      if (state) {
        const value = this.hass.formatEntityState?.(state) ?? state.state;
        part.setAttribute("role", "button");
        part.setAttribute("tabindex", "0");
        part.setAttribute("aria-label", `${state.attributes.friendly_name ?? state.entity_id}: ${value}`);
      } else {
        ["role", "tabindex", "aria-label"].forEach((name) => part.removeAttribute(name));
      }
    }
  }

  _showDetails(event) {
    const part = event.target.closest("[data-value]");
    const entityId = part && this._readings()[part.dataset.value].entityId;
    if (!entityId) return;
    this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId }, bubbles: true, composed: true }));
  }

  _handleKey(event) {
    if (event.key !== "Enter" && event.key !== " ") return;
    event.preventDefault();
    this._showDetails(event);
  }

  _renderTemperatures(readings) {
    const { humidity } = readings;
    const temperature = this._degrees(readings.temperature);
    const apparent = this._degrees(readings.apparent_temperature);
    const max = this._degrees(readings.temperature_max_24h);
    const min = this._degrees(readings.temperature_min_24h);
    const percent = this._percent(humidity);
    const fillY = humidity.value === null ? null : 58 - (56 * Math.min(100, Math.max(0, humidity.value))) / 100;

    const label = (key) => 13 * textWidth(this._text(key));
    const width =
      60 * textWidth(temperature) +
      12 +
      34 +
      14 * Math.max(textWidth(max), textWidth(min)) +
      16 +
      Math.max(label("apparent_temperature"), 32 * textWidth(apparent)) +
      16 +
      58 +
      Math.max(label("humidity"), 32 * textWidth(percent));

    return html`
      <div class="temperatures" style="--fit: ${Math.min(1, 430 / width).toFixed(3)}">
        <div class="stack">
          <div class="label">${this._text("temperature")}</div>
          <div class="current">
            <div class="temperature ${temperature === DASH ? "muted" : ""}" data-value="temperature">${temperature}</div>
            <div class="extremes">
              <div class="period">${this._text("last_24h")}</div>
              <div class="extreme" data-value="temperature_max_24h">
                <span class="muted">${this._text("max")}</span> <span>${max}</span>
              </div>
              <div class="extreme" data-value="temperature_min_24h">
                <span class="muted">${this._text("min")}</span> <span>${min}</span>
              </div>
            </div>
          </div>
        </div>
        <div class="stack" data-value="apparent_temperature">
          <div class="label">${this._text("apparent_temperature")}</div>
          <div class="value">${apparent}</div>
        </div>
        <div class="humidity" data-value="humidity">
          <svg class="drop" viewBox="0 0 46 60" role="img" aria-label=${this._text("humidity_graphic")}>
            <defs>
              <clipPath id="drop"><path d=${DROP}></path></clipPath>
            </defs>
            <g clip-path="url(#drop)">
              <rect width="46" height="60" fill="var(--soft)"></rect>
              ${fillY === null ? nothing : svg`<rect y=${fillY} width="46" height="60" fill="var(--water)"></rect>`}
            </g>
            <path d=${DROP} fill="none" stroke="var(--water)" stroke-width="2"></path>
          </svg>
          <div class="stack">
            <div class="label">${this._text("humidity")}</div>
            <div class="value">${percent}</div>
          </div>
        </div>
      </div>
    `;
  }

  _renderWind({ wind_speed: speed, wind_direction: direction }) {
    const degrees = direction.value;
    const covered = (letter) =>
      degrees !== null && (angleBetween(degrees, letter) < 24 || angleBetween(degrees + 180, letter) < 14);
    const positions = [
      [63, 25],
      [108, 67],
      [63, 110],
      [18, 67],
    ];
    const letters = this._text("compass_letters").split(",");
    const names = this._text("compass_names").split(",");

    return html`
      <div class="column">
        <div class="label">${this._text("wind")}</div>
        <div data-value="wind_speed"><svg class="dial" viewBox="0 0 126 126" role="img" aria-label=${this._text("wind_graphic")}>
          <path class="ticks" d=${WIND_TICKS}></path>
          <g class="letters">
            ${letters.map((letter, index) =>
              covered(index * 90)
                ? nothing
                : svg`<text x=${positions[index][0]} y=${positions[index][1]}>${letter}</text>`
            )}
          </g>
          ${
            degrees === null
              ? nothing
              : svg`<g transform="rotate(${degrees} 63 63)">
                  <path d="M63 29 L54 4 L63 9 L72 4 Z" fill="var(--water)"></path>
                  <path d="M63 101 V120" stroke="var(--water)" stroke-width="3" stroke-linecap="round"></path>
                </g>`
          }
          ${this._renderDialValue(this._number(speed.value, WIND_SPEED_DIGITS[speed.unit] ?? 0), speed.unit)}
        </svg></div>
        <div data-value="wind_direction">
          <div class="summary">
            ${degrees === null ? DASH : names[Math.round((((degrees % 360) + 360) % 360) / 45) % 8]}
          </div>
          <div class="detail">${degrees === null ? "\u00a0" : `${this._number(degrees, 0)}°`}</div>
        </div>
      </div>
    `;
  }

  _renderPressure({ pressure, pressure_change: change }) {
    const factor = HPA_PER_UNIT[pressure.unit];
    const hpa = toKnownUnit(pressure, HPA_PER_UNIT);
    const changeHpa = toKnownUnit(change, HPA_PER_UNIT);
    // Rounded like the number shown, so that "−0.5" never reads as steady.
    const trend = changeHpa === null ? null : Math.round(changeHpa * 10) / 10;
    const digits = PRESSURE_DIGITS[pressure.unit] ?? 0;
    const scale = [
      [36, 113, PRESSURE_MIN],
      [63, 36, PRESSURE_MIDDLE],
      [90, 113, PRESSURE_MAX],
    ];

    const angle = hpa === null ? null : pressureAngle(hpa);
    const arc =
      hpa === null || trend === null ? null : [pressureAngle(hpa - trend), angle].sort((first, second) => first - second);
    const [name, rotation] = trend <= -0.5 ? ["falling", 45] : trend >= 0.5 ? ["rising", -45] : ["steady", 0];
    const hours = change.attributes.period_hours;

    return html`
      <div class="column">
        <div class="label">${this._text("pressure")}</div>
        <div data-value="pressure"><svg class="dial" viewBox="0 0 126 126" role="img" aria-label=${this._text("pressure_graphic")}>
          <path class="ticks" d=${PRESSURE_TICKS}></path>
          ${
            arc === null
              ? nothing
              : svg`<path
                  d="M${point(57, arc[0])} A57 57 0 ${arc[1] - arc[0] > 180 ? 1 : 0} 1 ${point(57, arc[1])}"
                  fill="none" stroke="var(--water)" stroke-width="8" opacity="0.5"
                ></path>`
          }
          ${
            angle === null
              ? nothing
              : svg`<path
                  d="M63 4 V21" transform="rotate(${angle} 63 63)"
                  stroke="var(--water)" stroke-width="3.5" stroke-linecap="round"
                ></path>`
          }
          <g class="scale">
            ${
              factor &&
              scale.map(([x, y, value]) => {
                const text = this._number(value / factor, digits);
                return svg`<text x=${x} y=${y} style="font-size: ${fontSize(text, 12, 48)}px">${text}</text>`;
              })
            }
          </g>
          ${this._renderDialValue(this._number(pressure.value, digits), pressure.unit)}
        </svg></div>
        <div data-value="pressure_change">
          <div class="summary">
            ${
              trend === null
                ? DASH
                : html`<svg class="trend" viewBox="0 0 18 18" aria-hidden="true">
                      <path d="M3 9 H15 M10 4 L15 9 L10 14" transform="rotate(${rotation} 9 9)"></path>
                    </svg>
                    ${this._text(name)}`
            }
          </div>
          <div class="detail">
            ${
              trend === null
                ? "\u00a0"
                : `${this._number(change.value, PRESSURE_CHANGE_DIGITS[change.unit] ?? 1, "exceptZero")} ${change.unit} ${
                    hours ? this._text("in_hours").replace("{hours}", hours) : ""
                  }`
            }
          </div>
        </div>
      </div>
    `;
  }

  _renderDialValue(value, unit) {
    return svg`
      <text class="dial-value" x="63" y="71" style="font-size: ${fontSize(value, 34, 84)}px">${value}</text>
      <text class="dial-unit" x="63" y="86">${value === DASH ? "" : unit}</text>
    `;
  }

  _renderPrecipitation(readings) {
    const rate = readings.precipitation_rate;
    const totals = {
      today: readings.precipitation_today,
      yesterday: readings.precipitation_yesterday,
      week: readings.precipitation_week,
    };
    const intensity = toKnownUnit(rate, MM_PER_HOUR_PER_UNIT);
    const level = intensity === null || intensity <= 0 ? 0 : intensity < 2.5 ? 1 : intensity < 10 ? 2 : 3;
    const opacity = (from) => (level >= from ? 1 : 0.2);

    return html`
      <div class="column">
        <div class="label">${this._text("precipitation")}</div>
        <div class="precipitation">
          <div class="amounts">
            <div class="cloud" data-value="precipitation_rate">
            <svg viewBox="5 -4 74 80" role="img" aria-label=${this._text("precipitation_graphic")}>
              <path
                d="M22 40 A14 14 0 0 1 21 12.5 A20 20 0 0 1 58 10 A15.5 15.5 0 0 1 62 40 Z"
                fill="var(--soft)"
                stroke="var(--mute)"
                stroke-width="1.75"
                stroke-linejoin="round"
              ></path>
              <g stroke="var(--water)" stroke-width="3" stroke-linecap="round">
                <path d="M26 49 L23 57 M43 49 L40 57 M60 49 L57 57" opacity=${opacity(1)}></path>
                <path d="M34 58 L31 66 M51 58 L48 66" opacity=${opacity(2)}></path>
                <path d="M22 66 L19 74 M41 66 L38 74 M58 66 L55 74" opacity=${opacity(3)}></path>
              </g>
            </svg></div>
            <div class="totals">
              ${Object.entries(totals).map(
                ([key, amount]) =>
                  html`<div data-value="precipitation_${key}">
                    <div class="total-label">${this._text(key)}</div>
                    <div class="total">${this._amount(amount)}</div>
                  </div>`
              )}
            </div>
          </div>
          <div class="rate" data-value="precipitation_rate">
            ${this._number(rate.value, PRECIPITATION_DIGITS[rate.unit] ?? 1)}
            ${rate.value === null ? nothing : html`<span>${rate.unit}</span>`}
          </div>
        </div>
        <div class="summary" data-value="precipitation_rate">
          ${intensity === null ? DASH : this._text(["dry", "light", "moderate", "heavy"][level])}
        </div>
      </div>
    `;
  }

  // --u is one pixel of the 480 px wide design (478 px inside the border). Every size is a multiple of it, so a
  // narrow card shrinks as a whole and nothing moves to another row.
  static styles = css`
    .frame {
      container-type: inline-size;
    }
    .content {
      --u: min(1px, 100cqi / 478);
      --ink: var(--primary-text-color);
      --mute: var(--secondary-text-color);
      --warm: var(--weatherstation-card-warm-color, var(--temperature-color, #c2470f));
      --water: var(--weatherstation-card-water-color, #0277b5);
      --soft: var(--weatherstation-card-soft-color, #e3eff6);
      box-sizing: border-box;
      width: calc(478 * var(--u));
      margin: 0 auto;
      padding: calc(20 * var(--u)) calc(24 * var(--u));
      display: flex;
      flex-direction: column;
      gap: calc(16 * var(--u));
      color: var(--ink);
      font-variant-numeric: tabular-nums;
      white-space: nowrap;
    }
    .content.dark {
      --warm: var(--weatherstation-card-warm-color, var(--temperature-color, #ff9a62));
      --water: var(--weatherstation-card-water-color, #4db8ee);
      --soft: var(--weatherstation-card-soft-color, #263742);
    }
    svg {
      display: block;
      flex: none;
    }
    [data-value][role="button"] {
      cursor: pointer;
      border-radius: calc(4 * var(--u));
      -webkit-tap-highlight-color: transparent;
    }
    [data-value]:focus {
      outline: none;
    }
    [data-value]:focus-visible {
      outline: 2px solid var(--primary-color, var(--water));
      outline-offset: 2px;
    }
    .divider {
      height: 1px;
      background: var(--divider-color);
    }
    .label {
      font-size: calc(13 * var(--s, var(--u)));
      line-height: calc(18 * var(--s, var(--u)));
      color: var(--mute);
    }
    .muted {
      color: var(--mute);
    }

    .temperatures {
      --s: calc(var(--u) * var(--fit));
      height: calc(77 * var(--u));
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
    }
    .temperatures .label {
      line-height: calc(15 * var(--s));
    }
    .stack {
      display: flex;
      flex-direction: column;
      gap: calc(6 * var(--s));
    }
    .current,
    .humidity {
      display: flex;
      align-items: flex-end;
      gap: calc(12 * var(--s));
    }
    .temperature {
      font-size: calc(60 * var(--s));
      line-height: calc(56 * var(--s));
      letter-spacing: calc(-2 * var(--s));
      color: var(--warm);
    }
    .temperature.muted {
      color: var(--mute);
    }
    .extremes {
      font-size: calc(14 * var(--s));
      line-height: calc(18 * var(--s));
    }
    .extreme {
      display: flex;
      justify-content: space-between;
      gap: calc(6 * var(--s));
    }
    .period {
      font-size: calc(12 * var(--s));
      color: var(--mute);
    }
    .value {
      font-size: calc(32 * var(--s));
      line-height: calc(36 * var(--s));
    }
    .drop {
      width: calc(46 * var(--s));
      height: calc(60 * var(--s));
    }

    .columns {
      display: grid;
      grid-template-columns: calc(126 * var(--u)) calc(126 * var(--u)) minmax(0, 1fr);
      gap: calc(20 * var(--u));
    }
    .column {
      display: flex;
      flex-direction: column;
      gap: calc(8 * var(--u));
      min-width: 0;
    }
    .dial {
      width: calc(126 * var(--u));
      height: calc(126 * var(--u));
    }
    .dial text {
      text-anchor: middle;
      font-size: 12px;
      fill: var(--mute);
    }
    .dial .letters text {
      font-weight: 500;
      fill: var(--ink);
    }
    .dial .dial-value {
      font-size: 34px;
      letter-spacing: -1px;
      fill: var(--ink);
    }
    .ticks {
      stroke: var(--mute);
      stroke-width: 1.25;
      opacity: 0.6;
    }
    .summary {
      display: flex;
      align-items: center;
      gap: calc(5 * var(--u));
      font-size: calc(15 * var(--u));
      line-height: calc(20 * var(--u));
      font-weight: 500;
    }
    .detail {
      font-size: calc(13 * var(--u));
      line-height: calc(18 * var(--u));
      color: var(--mute);
    }
    .trend {
      width: calc(16 * var(--u));
      height: calc(16 * var(--u));
      fill: none;
      stroke: var(--water);
      stroke-width: 2;
      stroke-linecap: round;
      stroke-linejoin: round;
    }

    .precipitation {
      height: calc(126 * var(--u));
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }
    .amounts {
      height: calc(80 * var(--u));
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: calc(8 * var(--u));
    }
    .cloud {
      flex: 0 1 auto;
      min-width: 0;
      width: calc(74 * var(--u));
      height: calc(80 * var(--u));
    }
    .cloud svg {
      width: 100%;
      height: 100%;
    }
    .totals {
      flex: none;
      display: flex;
      flex-direction: column;
      gap: calc(2 * var(--u));
      margin-top: calc(-2 * var(--u));
    }
    .total-label {
      font-size: calc(12 * var(--u));
      line-height: calc(14 * var(--u));
      color: var(--mute);
    }
    .total {
      font-size: calc(14 * var(--u));
      line-height: calc(17 * var(--u));
    }
    .rate {
      font-size: calc(34 * var(--u));
      line-height: calc(26 * var(--u));
      letter-spacing: calc(-1 * var(--u));
    }
    .rate span {
      font-size: calc(13 * var(--u));
      letter-spacing: 0;
      color: var(--mute);
    }
  `;
}

if (!customElements.get(CARD_TYPE)) {
  customElements.define(CARD_TYPE, WeatherstationCard);
  window.customCards = window.customCards ?? [];
  window.customCards.push({
    type: CARD_TYPE,
    name: localize(navigator.language, "name"),
    description: localize(navigator.language, "description"),
    preview: true,
    documentationURL: "https://github.com/Waschdel/weatherstation/blob/main/docs/user/EXAMPLES.md",
  });
}
