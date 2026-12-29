"""Descriptions of the sensors computed from one or more source sensors."""

from custom_components.weatherstation.const import ATTR_PERIOD_HOURS
from custom_components.weatherstation.logic import Source
from custom_components.weatherstation.logic.formulas import COMPASS_POINTS
from homeassistant.components.sensor import SensorDeviceClass, SensorStateClass
from homeassistant.const import UnitOfPrecipitationDepth, UnitOfPressure, UnitOfTemperature, UnitOfVolumetricFlux

from .entity import WeatherstationSensorEntityDescription

RATE_UNITS: dict[str, str] = {
    UnitOfPrecipitationDepth.MILLIMETERS: UnitOfVolumetricFlux.MILLIMETERS_PER_HOUR,
    UnitOfPrecipitationDepth.CENTIMETERS: UnitOfVolumetricFlux.MILLIMETERS_PER_HOUR,
    UnitOfPrecipitationDepth.INCHES: UnitOfVolumetricFlux.INCHES_PER_HOUR,
}

ENTITY_DESCRIPTIONS: tuple[WeatherstationSensorEntityDescription, ...] = (
    WeatherstationSensorEntityDescription(
        key="apparent_temperature",
        translation_key="apparent_temperature",
        sources=(Source.TEMPERATURE, Source.HUMIDITY, Source.WIND_SPEED),
        unit_source=Source.TEMPERATURE,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        suggested_display_precision=1,
        value_fn=lambda data: data.apparent_temperature,
    ),
    WeatherstationSensorEntityDescription(
        key="temperature_min_24h",
        translation_key="temperature_min_24h",
        sources=(Source.TEMPERATURE,),
        unit_source=Source.TEMPERATURE,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        suggested_display_precision=1,
        value_fn=lambda data: data.temperature_min,
    ),
    WeatherstationSensorEntityDescription(
        key="temperature_max_24h",
        translation_key="temperature_max_24h",
        sources=(Source.TEMPERATURE,),
        unit_source=Source.TEMPERATURE,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        suggested_display_precision=1,
        value_fn=lambda data: data.temperature_max,
    ),
    WeatherstationSensorEntityDescription(
        key="pressure_change",
        translation_key="pressure_change",
        sources=(Source.PRESSURE,),
        unit_source=Source.PRESSURE,
        device_class=SensorDeviceClass.ATMOSPHERIC_PRESSURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfPressure.HPA,
        suggested_display_precision=1,
        value_fn=lambda data: data.pressure_change,
        attributes_fn=lambda coordinator: {ATTR_PERIOD_HOURS: coordinator.pressure_change_hours},
    ),
    WeatherstationSensorEntityDescription(
        key="precipitation_rate",
        translation_key="precipitation_rate",
        sources=(Source.PRECIPITATION,),
        unit_source=Source.PRECIPITATION,
        unit_map=RATE_UNITS,
        device_class=SensorDeviceClass.PRECIPITATION_INTENSITY,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfVolumetricFlux.MILLIMETERS_PER_HOUR,
        suggested_display_precision=1,
        value_fn=lambda data: data.precipitation_rate,
    ),
    WeatherstationSensorEntityDescription(
        key="precipitation_today",
        translation_key="precipitation_today",
        sources=(Source.PRECIPITATION,),
        unit_source=Source.PRECIPITATION,
        device_class=SensorDeviceClass.PRECIPITATION,
        state_class=SensorStateClass.TOTAL_INCREASING,
        native_unit_of_measurement=UnitOfPrecipitationDepth.MILLIMETERS,
        suggested_display_precision=1,
        value_fn=lambda data: data.precipitation_today,
    ),
    WeatherstationSensorEntityDescription(
        key="precipitation_yesterday",
        translation_key="precipitation_yesterday",
        sources=(Source.PRECIPITATION,),
        unit_source=Source.PRECIPITATION,
        device_class=SensorDeviceClass.PRECIPITATION,
        native_unit_of_measurement=UnitOfPrecipitationDepth.MILLIMETERS,
        suggested_display_precision=1,
        value_fn=lambda data: data.precipitation_yesterday,
    ),
    WeatherstationSensorEntityDescription(
        key="precipitation_week",
        translation_key="precipitation_week",
        sources=(Source.PRECIPITATION,),
        unit_source=Source.PRECIPITATION,
        device_class=SensorDeviceClass.PRECIPITATION,
        state_class=SensorStateClass.TOTAL_INCREASING,
        native_unit_of_measurement=UnitOfPrecipitationDepth.MILLIMETERS,
        suggested_display_precision=1,
        value_fn=lambda data: data.precipitation_week,
    ),
    WeatherstationSensorEntityDescription(
        key="wind_direction_name",
        translation_key="wind_direction_name",
        sources=(Source.WIND_DIRECTION,),
        device_class=SensorDeviceClass.ENUM,
        options=list(COMPASS_POINTS),
        value_fn=lambda data: data.wind_direction_name,
    ),
)
