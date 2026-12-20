"""Tests unitaires pour le contrôleur intelligent, la sécurité et la simulation."""

from src.controller import compute_commands
from src.safety import clamp, validate_sensors
from src.simulate import compare_scenarios, run_simulation


def test_clamp_bounds() -> None:
    assert clamp(10.0, 0.0, 3000.0) == 10.0
    assert clamp(-5.0, 0.0, 3000.0) == 0.0
    assert clamp(5000.0, 0.0, 3000.0) == 3000.0


def test_validate_sensors_fault_and_valid() -> None:
    ok, temp, co2 = validate_sensors(None, 800.0)
    assert ok is False
    assert temp == 19.0
    assert co2 == 800.0

    ok_valid, temp_valid, co2_valid = validate_sensors(21.0, 650.0)
    assert ok_valid is True
    assert temp_valid == 21.0
    assert co2_valid == 650.0


def test_controller_failsafe_and_eco_mode() -> None:
    power_safe, vent_safe, _, mode_safe = compute_commands(20.0, 700.0, 12, False)
    assert mode_safe == "SECOURS"
    assert power_safe == 1500.0
    assert vent_safe == 0.5

    power_eco, _, _, mode_eco = compute_commands(15.0, 500.0, 2, True, False)
    assert mode_eco == "ECO"
    assert power_eco == 2500.0


def test_simulation_and_comparison() -> None:
    res_a = run_simulation("A")
    res_b = run_simulation("B")
    assert len(res_a["history"]) == 96
    assert len(res_b["history"]) == 96

    report = compare_scenarios(output_plot=None)
    assert "energy_savings_pct" in report
