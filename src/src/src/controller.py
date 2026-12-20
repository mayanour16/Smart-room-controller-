"""Smart room controller with Eco mode, hysteresis, CO2 control, and failsafe."""

from __future__ import annotations

HEATER_POWER_W = 2500.0
SAFE_HEATER_W = 1500.0
SAFE_VENTILATION = 0.5


def compute_commands(
    t_int: float,
    co2: float,
    hour: int,
    sensor_ok: bool,
    prev_heater_on: bool = False,
) -> tuple[float, float, bool, str]:
    """Compute heater power (W), ventilation ratio [0..1], heater state, and mode."""
    if not sensor_ok:
        return SAFE_HEATER_W, SAFE_VENTILATION, prev_heater_on, "SECOURS"

    eco_mode = hour < 6 or hour >= 22
    target_temp = 18.0 if eco_mode else 20.5
    hysteresis = 0.5

    if t_int < target_temp - hysteresis:
        heater_on = True
    elif t_int > target_temp + hysteresis:
        heater_on = False
    else:
        heater_on = prev_heater_on

    heater_power = HEATER_POWER_W if heater_on else 0.0

    if co2 > 1000.0:
        ventilation = 0.8
    elif co2 > 750.0:
        ventilation = 0.4
    else:
        ventilation = 0.2

    mode = "ECO" if eco_mode else "CONFORT"
    return heater_power, ventilation, heater_on, mode
