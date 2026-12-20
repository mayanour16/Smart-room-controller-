"""Run 24h simulation comparing Scenario A (constant) and Scenario B (smart)."""

from __future__ import annotations

from pathlib import Path

from .controller import compute_commands
from .physics import step_physics
from .safety import clamp, validate_sensors

MAX_HEATER_W = 3000.0
MIN_HEATER_W = 0.0


def run_simulation(scenario: str = "B", dt_hours: float = 0.25) -> dict:
    """Simulate 24 hours for Scenario A ('CONSTANT') or Scenario B ('SMART')."""
    scenario = scenario.upper()
    if scenario not in {"A", "B"}:
        raise ValueError("scenario must be 'A' or 'B'")

    steps = int(24 / dt_hours)
    t_int = 18.0
    co2 = 650.0
    prev_heater_on = False
    energy_kwh = 0.0
    discomfort_hours = 0.0
    history: list[tuple[float, float, float, float, str]] = []

    for i in range(steps):
        time_h = i * dt_hours
        hour = int(time_h) % 24
        t_ext = (
            10.0
            + (5.0 if 10 <= hour <= 17 else 0.0)
            - (3.0 if hour < 6 else 0.0)
        )
        occupancy = 3 if (8 <= hour <= 18) else 1

        raw_t = None if (scenario == "B" and i == 48) else t_int
        ok, t_clean, co2_clean = validate_sensors(raw_t, co2)

        if scenario == "A":
            heater_w, vent, mode = 1500.0, 0.3, "CONSTANT"
        else:
            heater_w, vent, prev_heater_on, mode = compute_commands(
                t_clean, co2_clean, hour, ok, prev_heater_on
            )

        heater_w = clamp(heater_w, MIN_HEATER_W, MAX_HEATER_W)
        vent = clamp(vent, 0.0, 1.0)

        energy_kwh += (heater_w / 1000.0) * dt_hours
        if not (19.0 <= t_int <= 23.0) or co2 > 1000.0:
            discomfort_hours += dt_hours

        t_int, co2 = step_physics(t_int, co2, t_ext, heater_w, vent, occupancy, dt_hours)
        history.append((time_h, t_int, co2, heater_w, mode))

    return {
        "scenario": scenario,
        "energy_kwh": round(energy_kwh, 2),
        "discomfort_hours": round(discomfort_hours, 2),
        "history": history,
    }


def compare_scenarios(output_plot: str | Path | None = "simulation_comparison.png") -> dict:
    """Compare Scenario A vs B and optionally save a matplotlib comparison chart."""
    res_a = run_simulation("A")
    res_b = run_simulation("B")

    savings_pct = 0.0
    if res_a["energy_kwh"] > 0:
        savings_pct = round(
            ((res_a["energy_kwh"] - res_b["energy_kwh"]) / res_a["energy_kwh"]) * 100.0,
            1,
        )

    summary = {
        "scenario_a": res_a,
        "scenario_b": res_b,
        "energy_savings_pct": savings_pct,
    }

    if output_plot is not None:
        try:
            import matplotlib.pyplot as plt
        except ImportError:
            return summary

        times_a = [row[0] for row in res_a["history"]]
        temp_a = [row[1] for row in res_a["history"]]
        co2_a = [row[2] for row in res_a["history"]]

        times_b = [row[0] for row in res_b["history"]]
        temp_b = [row[1] for row in res_b["history"]]
        co2_b = [row[2] for row in res_b["history"]]

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
        ax1.plot(times_a, temp_a, label="Scénario A (Constant)")
        ax1.plot(times_b, temp_b, label="Scénario B (Intelligent)")
        ax1.set_ylabel("Température (°C)")
        ax1.legend()
        ax1.grid(True, alpha=0.3)

        ax2.plot(times_a, co2_a, label="CO2 A (ppm)")
        ax2.plot(times_b, co2_b, label="CO2 B (ppm)")
        ax2.set_xlabel("Temps (heures)")
        ax2.set_ylabel("CO2 (ppm)")
        ax2.legend()
        ax2.grid(True, alpha=0.3)

        fig.tight_layout()
        fig.savefig(output_plot, dpi=150)
        plt.close(fig)

    return summary


if __name__ == "__main__":
    report = compare_scenarios(output_plot=None)
    a = report["scenario_a"]
    b = report["scenario_b"]
    print(f"Scénario A: {a['energy_kwh']} kWh | inconfort: {a['discomfort_hours']} h")
    print(f"Scénario B: {b['energy_kwh']} kWh | inconfort: {b['discomfort_hours']} h")
    print(f"Économie d'énergie: {report['energy_savings_pct']}%")
