import numpy as np
import math
from .scenario_modifier import modify_scenario
from .utils import categorize_risk
from .forecast import forecast_risk


def compute_factor_of_safety(rainfall, displacement, pore_pressure, slope_angle, duration):

    theta = math.radians(slope_angle)

    base_cohesion = 60
    friction_angle = 35
    unit_weight = 20

    # Nonlinear rainfall weakening
    weakening = 1 - np.exp(-0.05 * rainfall * (duration / 24))
    cohesion_effective = base_cohesion * (1 - 0.6 * weakening)
    cohesion_effective = max(cohesion_effective, 5)

    normal_stress = unit_weight * math.cos(theta)
    shear_stress = unit_weight * math.sin(theta)

    effective_normal = normal_stress - pore_pressure

    shear_strength = cohesion_effective + effective_normal * math.tan(math.radians(friction_angle))

    shear_stress = shear_stress * (1 + 0.05 * displacement)

    if shear_stress <= 0:
        return 3.0

    fos = shear_strength / shear_stress
    return fos


def monte_carlo_simulation(modified_data, runs=1500):

    fos_results = []

    for _ in range(runs):
        rainfall = np.random.normal(modified_data["rainfall"], 2)
        displacement = np.random.normal(modified_data["displacement"], 0.5)
        pore_pressure = np.random.normal(modified_data["pore_pressure"], 1)

        fos = compute_factor_of_safety(
            rainfall,
            displacement,
            pore_pressure,
            modified_data["slope_angle"],
            modified_data["rainfall_duration_hours"]
        )

        fos_results.append(fos)

    return fos_results


def fos_to_probability(fos_values):

    probabilities = []
    k = 8

    for fos in fos_values:
        p = 1 / (1 + np.exp(k * (fos - 1.2)))
        probabilities.append(p)

    return round(float(np.mean(probabilities)), 3)


def sensitivity_analysis(modified_data):

    baseline_fos = compute_factor_of_safety(
        modified_data["rainfall"],
        modified_data["displacement"],
        modified_data["pore_pressure"],
        modified_data["slope_angle"],
        modified_data["rainfall_duration_hours"]
    )

    impacts = {}
    perturbation = 1.1

    for var in ["rainfall", "displacement", "pore_pressure", "slope_angle"]:
        test_data = modified_data.copy()
        test_data[var] *= perturbation

        new_fos = compute_factor_of_safety(
            test_data["rainfall"],
            test_data["displacement"],
            test_data["pore_pressure"],
            test_data["slope_angle"],
            test_data["rainfall_duration_hours"]
        )

        impacts[var] = baseline_fos - new_fos

    ranked = sorted(impacts.items(), key=lambda x: x[1], reverse=True)

    return ranked


def run_simulation(data):

    modified = modify_scenario(data)
    modified["slope_angle"] = data.slope_angle
    modified["rainfall_duration_hours"] = data.rainfall_duration_hours

    fos_results = monte_carlo_simulation(modified)

    probability = fos_to_probability(fos_results)
    category = categorize_risk(probability)
    forecast_data = forecast_risk(fos_results)

    mean_fos = round(float(np.mean(fos_results)), 3)
    std_fos = round(float(np.std(fos_results)), 3)
    p10_fos = round(float(np.percentile(fos_results, 10)), 3)
    p5_fos = round(float(np.percentile(fos_results, 5)), 3)

    sensitivity = sensitivity_analysis(modified)

    return {
        "failure_probability": probability,
        "risk_category": category,
        "fos_statistics": {
            "mean_fos": mean_fos,
            "std_dev": std_fos,
            "p10_fos": p10_fos,
            "p5_fos": p5_fos
        },
        "fos_range": [
            round(float(min(fos_results)), 3),
            round(float(max(fos_results)), 3)
        ],
        "most_sensitive_factors": sensitivity,
        "forecast": forecast_data
    }
