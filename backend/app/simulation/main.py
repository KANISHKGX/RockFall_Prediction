from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .models import SimulationInput, ScenarioComparisonInput
from .simulation import run_simulation

app = FastAPI(title="FoS-Based Rockfall Simulation Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/simulate")
def simulate(data: SimulationInput):
    return run_simulation(data)


@app.post("/compare-scenarios")
def compare_scenarios(data: ScenarioComparisonInput):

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
