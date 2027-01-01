"""Descriptions of the sensors that pass on a source sensor's reading."""

from custom_components.weatherstation.logic import Source
from homeassistant.components.sensor import SensorDeviceClass, SensorStateClass
from homeassistant.const import (
    DEGREE,
    UnitOfPrecipitationDepth,
    UnitOfPressure,
    UnitOfRatio,
    UnitOfSpeed,
    UnitOfTemperature,
)

from .entity import WeatherstationSensorEntityDescription

ENTITY_DESCRIPTIONS: tuple[WeatherstationSensorEntityDescription, ...] = (
    WeatherstationSensorEntityDescription(
        key="temperature",
        sources=(Source.TEMPERATURE,),
        unit_source=Source.TEMPERATURE,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        suggested_display_precision=1,
        value_fn=lambda data: data.temperature,
    ),
    WeatherstationSensorEntityDescription(
        key="humidity",
        sources=(Source.HUMIDITY,),
        device_class=SensorDeviceClass.HUMIDITY,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfRatio.PERCENTAGE,
        suggested_display_precision=0,
        value_fn=lambda data: data.humidity,
    ),
    WeatherstationSensorEntityDescription(
        key="pressure",
        sources=(Source.PRESSURE,),
        unit_source=Source.PRESSURE,
        device_class=SensorDeviceClass.ATMOSPHERIC_PRESSURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfPressure.HPA,
        suggested_display_precision=1,
        value_fn=lambda data: data.pressure,
    ),
    WeatherstationSensorEntityDescription(
        key="precipitation",
        translation_key="precipitation",
        sources=(Source.PRECIPITATION,),
        unit_source=Source.PRECIPITATION,
        device_class=SensorDeviceClass.PRECIPITATION,
        state_class=SensorStateClass.TOTAL_INCREASING,
        native_unit_of_measurement=UnitOfPrecipitationDepth.MILLIMETERS,
        suggested_display_precision=1,
        value_fn=lambda data: data.precipitation,
    ),
    WeatherstationSensorEntityDescription(
        key="wind_speed",
        sources=(Source.WIND_SPEED,),
        unit_source=Source.WIND_SPEED,
        device_class=SensorDeviceClass.WIND_SPEED,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfSpeed.METERS_PER_SECOND,
        suggested_display_precision=1,
        value_fn=lambda data: data.wind_speed,
    ),
    WeatherstationSensorEntityDescription(
        key="wind_direction",
        sources=(Source.WIND_DIRECTION,),
        device_class=SensorDeviceClass.WIND_DIRECTION,
        state_class=SensorStateClass.MEASUREMENT_ANGLE,
        native_unit_of_measurement=DEGREE,
        suggested_display_precision=0,
        value_fn=lambda data: data.wind_direction,
    ),
)
