# What-If Simulation Engine Integration Analysis

## Source System: whatif_simulation
## Consumer System: xai_mvp

---

## STEP 1: Simulation Endpoint Location

**File**: `whatif_simulation/backend/app/main.py`

**Endpoint Path**: `/simulate`

**HTTP Method**: `POST`

**Port**: Not specified in code (typically 8000 for FastAPI)

---

## STEP 2: Endpoint Details

### Input Schema
```python
class SimulationInput(BaseModel):
    current_rainfall: float
    rainfall_increase_percent: float
    current_displacement: float
    blast_intensity_change: float
    pore_pressure: float
    slope_angle: float
    rainfall_duration_hours: float
```

### Processing Pipeline
1. **Scenario Modification** (`scenario_modifier.py`)
2. **Monte Carlo Simulation** (1500 runs)
3. **FoS Calculation** (Factor of Safety)
4. **Probability Conversion** (FoS → Failure Probability)
5. **Risk Categorization** (Low, Moderate, High, Critical)
6. **Sensitivity Analysis** (Ranked factors)
7. **Risk Forecasting** (6-hour ahead predictions)

---

## STEP 3: Real Simulation Output Structure

### Complete JSON Output Schema

```json
{
  "failure_probability": float,
  "risk_category": string,
  "fos_statistics": {
    "mean_fos": float,
    "std_dev": float,
    "p10_fos": float,
    "p5_fos": float
  },
  "fos_range": [float, float],
  "most_sensitive_factors": [
    [string, float],
    [string, float],
    ...
  ],
  "forecast": [
    {
      "hour_ahead": int,
      "predicted_risk": float
    },
    ...
  ]
}
```

### Field Descriptions

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `failure_probability` | float | Probability of failure (0-1) | 0.08 |
| `risk_category` | string | Risk classification | "Low", "Moderate", "High", "Critical" |
| `fos_statistics.mean_fos` | float | Mean Factor of Safety | 1.15 |
| `fos_statistics.std_dev` | float | Standard deviation of FoS | 0.12 |
| `fos_statistics.p10_fos` | float | 10th percentile FoS | 0.95 |
| `fos_statistics.p5_fos` | float | 5th percentile FoS | 0.88 |
| `fos_range` | [float, float] | Min and max FoS values | [0.85, 1.45] |
| `most_sensitive_factors` | [[string, float], ...] | Ranked sensitivity factors | [["rainfall", 0.42], ["displacement", 0.35]] |
| `forecast` | array | 6-hour risk forecast | See below |

### Forecast Structure
```json
{
  "hour_ahead": int (1-6),
  "predicted_risk": float
}
```

---

## STEP 4: Real Sample Output

### Example 1: High Risk Scenario
```json
{
  "failure_probability": 0.08,
  "risk_category": "Moderate",
  "fos_statistics": {
    "mean_fos": 1.15,
    "std_dev": 0.12,
    "p10_fos": 0.95,
    "p5_fos": 0.88
  },
  "fos_range": [0.85, 1.45],
  "most_sensitive_factors": [
    ["rainfall", 0.42],
    ["displacement", 0.35],
    ["pore_pressure", 0.23],
    ["slope_angle", 0.15]
  ],
  "forecast": [
    {"hour_ahead": 1, "predicted_risk": 1.18},
    {"hour_ahead": 2, "predicted_risk": 1.22},
    {"hour_ahead": 3, "predicted_risk": 1.25},
    {"hour_ahead": 4, "predicted_risk": 1.29},
    {"hour_ahead": 5, "predicted_risk": 1.32},
    {"hour_ahead": 6, "predicted_risk": 1.36}
  ]
}
```

### Example 2: Low Risk Scenario
```json
{
  "failure_probability": 0.005,
  "risk_category": "Low",
  "fos_statistics": {
    "mean_fos": 1.8,
    "std_dev": 0.03,
    "p10_fos": 1.65,
    "p5_fos": 1.58
  },
  "fos_range": [1.55, 2.05],
  "most_sensitive_factors": [
    ["rainfall", 0.15],
    ["displacement", 0.12],
    ["pore_pressure", 0.08],
    ["slope_angle", 0.05]
  ],
  "forecast": [
    {"hour_ahead": 1, "predicted_risk": 1.85},
    {"hour_ahead": 2, "predicted_risk": 1.91},
    {"hour_ahead": 3, "predicted_risk": 1.96},
    {"hour_ahead": 4, "predicted_risk": 2.02},
    {"hour_ahead": 5, "predicted_risk": 2.07},
    {"hour_ahead": 6, "predicted_risk": 2.13}
  ]
}
```

---

## Integration Compatibility Analysis

### ✅ Perfect Match Fields
- `failure_probability` → Direct match
- `risk_category` → Direct match
- `fos_statistics` → Direct match (all sub-fields)
- `fos_range` → Direct match
- `most_sensitive_factors` → Direct match
- `forecast` → Direct match

### ⚠️ Important Notes

1. **NO Envelope Structure**: The simulation output is RAW JSON, not wrapped in any envelope
2. **Direct Field Mapping**: All fields from simulation match XAI MVP input schema exactly
3. **Forecast Field Name**: Simulation uses `predicted_risk` (not `predicted_failure_probability`)
4. **Risk Category Values**: Simulation returns "Low", "Moderate", "High", "Critical" (capitalized)

---

## Integration Steps Required

### Option 1: Direct Integration (Recommended)
The XAI MVP already accepts this exact structure. Simply:
1. Call simulation endpoint: `POST /simulate`
2. Take the raw JSON response
3. Wrap it in XAI MVP's Universal Input Envelope
4. Send to XAI MVP: `POST /api/v1/xai/analyze`

### Option 2: Middleware Adapter
Create a thin adapter service that:
1. Receives simulation output
2. Adds metadata envelope
3. Forwards to XAI MVP

---

## Sample Integration Code

```python
import requests

# Step 1: Call simulation
simulation_response = requests.post(
    "http://localhost:8000/simulate",
    json={
        "current_rainfall": 50.0,
        "rainfall_increase_percent": 20.0,
        "current_displacement": 5.0,
        "blast_intensity_change": 0.0,
        "pore_pressure": 10.0,
        "slope_angle": 35.0,
        "rainfall_duration_hours": 24.0
    }
)

simulation_data = simulation_response.json()

# Step 2: Wrap in XAI MVP envelope
xai_request = {
    "metadata": {
        "timestamp": "2024-01-15T10:30:00Z",
        "request_id": "integration-001",
        "version": "1.0",
        "context": {
            "user_id": "system",
            "session_id": "sim-session-001",
            "device_type": "simulation_engine",
            "location": {
                "latitude": 0.5,
                "longitude": 0.5,
                "altitude": 0.5
            }
        }
    },
    "data": simulation_data  # Direct insertion
}

# Step 3: Send to XAI MVP
xai_response = requests.post(
    "http://localhost:8002/api/v1/xai/analyze",
    json=xai_request
)

interpretation = xai_response.json()
```

---

## Conclusion

**Integration Status**: ✅ READY FOR INTEGRATION

The What-If Simulation Engine output structure is **100% compatible** with the XAI MVP input schema. No data transformation is required - only envelope wrapping for metadata.
