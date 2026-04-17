from pydantic import BaseModel


class SimulationInput(BaseModel):
    current_rainfall: float
    rainfall_increase_percent: float
    current_displacement: float
    blast_intensity_change: float
    pore_pressure: float
    slope_angle: float
    rainfall_duration_hours: float


class ScenarioComparisonInput(BaseModel):
    baseline: SimulationInput
    modified: SimulationInput
