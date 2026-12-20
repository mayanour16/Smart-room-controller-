"""24-hour thermal and CO2 room physics model (6 x 5 x 3 m = 90 m³)."""

from __future__ import annotations

ROOM_LENGTH_M = 6.0
ROOM_WIDTH_M = 5.0
ROOM_HEIGHT_M = 3.0
ROOM_VOLUME_M3 = ROOM_LENGTH_M * ROOM_WIDTH_M * ROOM_HEIGHT_M
AMBIENT_CO2_PPM = 400.0


def step_physics(
    t_int: float,
    co2: float,
    t_ext: float,
    heater_power_w: float,
    ventilation: float,
    occupancy: int,
    dt_hours: float = 0.25,
) -> tuple[float, float]:
    """Advance room temperature (°C) and CO2 (ppm) by one time step."""
    volume_factor = 90.0 / ROOM_VOLUME_M3
    heat_loss = 0.12 * (t_ext - t_int) * dt_hours * volume_factor
    heat_gain = (heater_power_w / 1000.0) * 0.35 * dt_hours * volume_factor
    next_t_int = t_int + heat_loss + heat_gain

    co2_generation = occupancy * 25.0 * dt_hours
    co2_decay = (co2 - AMBIENT_CO2_PPM) * ventilation * 0.35 * dt_hours
    next_co2 = max(AMBIENT_CO2_PPM, co2 + co2_generation - co2_decay)

    return next_t_int, next_co2
