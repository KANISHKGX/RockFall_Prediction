"""
Simulation Routes - What-If Simulation Engine
Integrated into main backend
"""
from fastapi import APIRouter
from .models import SimulationInput, ScenarioComparisonInput
from .simulation import run_simulation

router = APIRouter()


@router.post("/simulate")
def simulate(data: SimulationInput):
    """
    Run What-If simulation with given parameters
    
    Returns simulation output including:
    - failure_probability
    - risk_category
    - fos_statistics
    - fos_range
    - most_sensitive_factors
    - forecast
    """
    return run_simulation(data)


@router.post("/compare-scenarios")
def compare_scenarios(data: ScenarioComparisonInput):
    """
    Compare baseline vs modified scenarios
    
    Returns comparison including:
    - baseline results
    - modified results
    - fos_difference
    - probability_difference
    - risk_escalation_percent
    """
    baseline_result = run_simulation(data.baseline)
    modified_result = run_simulation(data.modified)

    fos_diff = round(
        modified_result["fos_statistics"]["mean_fos"]
        - baseline_result["fos_statistics"]["mean_fos"],
        3
    )

    prob_diff = round(
        modified_result["failure_probability"]
        - baseline_result["failure_probability"],
        3
    )

    escalation_percent = 0
    if baseline_result["failure_probability"] > 0:
        escalation_percent = round(
            (prob_diff / baseline_result["failure_probability"]) * 100,
            2
        )

    return {
        "baseline": baseline_result,
        "modified": modified_result,
        "comparison": {
            "fos_difference": fos_diff,
            "probability_difference": prob_diff,
            "risk_escalation_percent": escalation_percent
        }
    }
