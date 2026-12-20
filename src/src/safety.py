"""Sensor validation and actuator safety bounds."""

from __future__ import annotations

DEFAULT_TEMP_C = 19.0
DEFAULT_CO2_PPM = 800.0


def clamp(value: float, low: float, high: float) -> float:
    """Clamp a numeric value to the inclusive [low, high] range."""
    return max(low, min(high, value))


def validate_sensors(
    t_int: float | None,
    co2: float | None,
) -> tuple[bool, float, float]:
    """Validate temperature (°C) and CO2 (ppm) readings."""
    if t_int is None or co2 is None:
        return False, DEFAULT_TEMP_C, DEFAULT_CO2_PPM

    if not (-20.0 <= t_int <= 50.0) or not (300.0 <= co2 <= 5000.0):
        return (
            False,
            clamp(t_int, 15.0, 26.0),
            clamp(co2, 400.0, 2000.0),
        )

    return True, float(t_int), float(co2)
