import time
from datetime import datetime
from fastapi import APIRouter, Request
from pydantic import BaseModel
from typing import Dict, Any, Optional
from app.models.schemas import (
    InputEnvelope, 
    OutputEnvelope, 
    OutputMeta, 
    OutputStatus, 
    AnalysisResult,
    OutputContext,
    InterpretationMetadata
)
from app.services.explanation_service import interpret_simulation_output
from app.services.integration_adapter import wrap_simulation_into_xai_envelope

router = APIRouter()


# ============================================================================
# Request Models for Integration Endpoint
# ============================================================================

class SimulationWrapperInput(BaseModel):
    """Input model for /from-simulation endpoint"""
    simulation_response: Dict[str, Any]
    site_id: Optional[str] = None
    location: Optional[Dict[str, float]] = None
    user_id: Optional[str] = None
    session_id: Optional[str] = None


@router.get("/health")
async def health_check() -> dict:
    """Health check endpoint"""
    return {"status": "healthy"}


@router.get("/dashboard/stats")
async def get_dashboard_stats():
    """Get dashboard statistics"""
    return {
        "totalAnalyses": 1247,
        "highRiskSites": 3,
        "activeAlerts": 5,
        "systemUptime": "99.9%"
    }


@router.get("/dashboard/recent-analyses")
async def get_recent_analyses():
    """Get recent analyses for dashboard"""
    from datetime import datetime, timedelta
    
    now = datetime.now()
    
    return [
        {
            "id": 1,
            "site": "Site A - North Slope",
            "risk": "LOW",
            "timestamp": (now - timedelta(minutes=5)).strftime("%Y-%m-%d %H:%M:%S"),
            "confidence": 0.92,
            "failure_probability": 0.005,
            "mean_fos": 1.95
        },
        {
            "id": 2,
            "site": "Site B - East Slope",
            "risk": "MODERATE",
            "timestamp": (now - timedelta(minutes=10)).strftime("%Y-%m-%d %H:%M:%S"),
            "confidence": 0.85,
            "failure_probability": 0.032,
            "mean_fos": 1.38
        },
        {
            "id": 3,
            "site": "Site C - West Slope",
            "risk": "HIGH",
            "timestamp": (now - timedelta(minutes=15)).strftime("%Y-%m-%d %H:%M:%S"),
            "confidence": 0.78,
            "failure_probability": 0.087,
            "mean_fos": 1.08
        },
        {
            "id": 4,
            "site": "Site D - South Slope",
            "risk": "LOW",
            "timestamp": (now - timedelta(minutes=20)).strftime("%Y-%m-%d %H:%M:%S"),
            "confidence": 0.89,
            "failure_probability": 0.008,
            "mean_fos": 1.72
        },
        {
            "id": 5,
            "site": "Site E - Central Pit",
            "risk": "MODERATE",
            "timestamp": (now - timedelta(minutes=25)).strftime("%Y-%m-%d %H:%M:%S"),
            "confidence": 0.81,
            "failure_probability": 0.041,
            "mean_fos": 1.29
        }
    ]


@router.get("/monitoring/live/{site_id}")
async def get_live_monitoring_data(site_id: str):
    """Get live monitoring data for a specific site"""
    from datetime import datetime
    import random
    
    # Simulate different data for different sites
    site_configs = {
        "site-a": {
            "name": "Site A - North Slope",
            "failure_probability": 0.008,
            "mean_fos": 1.82,
            "risk_level": "LOW",
            "stability": "Stable",
            "confidence": 0.73
        },
        "site-b": {
            "name": "Site B - East Slope",
            "failure_probability": 0.035,
            "mean_fos": 1.35,
            "risk_level": "MODERATE",
            "stability": "Marginal",
            "confidence": 0.68
        },
        "site-c": {
            "name": "Site C - West Slope",
            "failure_probability": 0.092,
            "mean_fos": 1.05,
            "risk_level": "HIGH",
            "stability": "Critical",
            "confidence": 0.81
        }
    }
    
    # Get site config or use default
    config = site_configs.get(site_id, site_configs["site-a"])
    
    # Add slight random variation to simulate live updates
    variation = random.uniform(0.95, 1.05)
    
    return {
        "site_id": site_id,
        "site_name": config["name"],
        "failure_probability": config["failure_probability"] * variation,
        "mean_fos": config["mean_fos"] * variation,
        "risk_level": config["risk_level"],
        "stability": config["stability"],
        "confidence": config["confidence"] * variation,
        "last_update": datetime.now().isoformat(),
        "sensors_active": random.randint(12, 15),
        "data_quality": random.choice(["Excellent", "Good", "Fair"])
    }


@router.get("/alerts")
async def get_alerts():
    """Get active alerts"""
    from datetime import datetime, timedelta
    import random
    
    now = datetime.now()
    
    alerts = [
        {
            "id": 1,
            "site": "Site C - West Slope",
            "severity": "HIGH",
            "message": "High risk detected - Immediate intervention required",
            "timestamp": (now - timedelta(minutes=random.randint(5, 15))).strftime("%Y-%m-%d %H:%M:%S"),
            "status": "active",
            "failure_probability": 0.092,
            "mean_fos": 1.05
        },
        {
            "id": 2,
            "site": "Site B - East Slope",
            "severity": "MODERATE",
            "message": "Moderate risk - Increased inspection recommended",
            "timestamp": (now - timedelta(minutes=random.randint(20, 40))).strftime("%Y-%m-%d %H:%M:%S"),
            "status": "active",
            "failure_probability": 0.035,
            "mean_fos": 1.35
        },
        {
            "id": 3,
            "site": "Site A - North Slope",
            "severity": "LOW",
            "message": "Low risk - Routine monitoring",
            "timestamp": (now - timedelta(minutes=random.randint(45, 60))).strftime("%Y-%m-%d %H:%M:%S"),
            "status": "resolved",
            "failure_probability": 0.008,
            "mean_fos": 1.82
        },
        {
            "id": 4,
            "site": "Site D - South Slope",
            "severity": "MODERATE",
            "message": "Moderate risk detected - Monitor closely",
            "timestamp": (now - timedelta(hours=1, minutes=random.randint(10, 30))).strftime("%Y-%m-%d %H:%M:%S"),
            "status": "active",
            "failure_probability": 0.041,
            "mean_fos": 1.29
        },
        {
            "id": 5,
            "site": "Site E - Central Pit",
            "severity": "LOW",
            "message": "Low risk - Continue routine monitoring",
            "timestamp": (now - timedelta(hours=2, minutes=random.randint(5, 20))).strftime("%Y-%m-%d %H:%M:%S"),
            "status": "resolved",
            "failure_probability": 0.012,
            "mean_fos": 1.68
        }
    ]
    
    return alerts


@router.get("/historical/{site_id}")
async def get_historical_data(site_id: str):
    """Get historical analysis data for a specific site"""
    from datetime import datetime, timedelta
    import random
    
    # Generate historical data for the past 30 days
    historical_data = []
    
    # Base values for different sites
    site_base_values = {
        "site-a": {"fos": 1.82, "risk": "LOW", "confidence": 0.73},
        "site-b": {"fos": 1.35, "risk": "MODERATE", "confidence": 0.68},
        "site-c": {"fos": 1.05, "risk": "HIGH", "confidence": 0.81}
    }
    
    base = site_base_values.get(site_id, site_base_values["site-a"])
    
    for i in range(30, 0, -1):
        date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
        
        # Add some variation
        fos_variation = random.uniform(0.9, 1.1)
        fos = base["fos"] * fos_variation
        
        # Determine risk based on FOS
        if fos >= 1.5:
            risk = "LOW"
        elif fos >= 1.2:
            risk = "MODERATE"
        else:
            risk = "HIGH"
        
        confidence = base["confidence"] * random.uniform(0.95, 1.05)
        failure_prob = max(0.001, min(0.999, (2.0 - fos) / 2.0))
        
        historical_data.append({
            "date": date,
            "risk": risk,
            "fos": round(fos, 2),
            "confidence": round(confidence, 2),
            "failure_probability": round(failure_prob, 3)
        })
    
    return historical_data


@router.get("/audit-logs")
async def get_audit_logs():
    """Get audit logs"""
    from datetime import datetime, timedelta
    import random
    import uuid
    
    now = datetime.now()
    
    logs = []
    
    # Generate recent logs
    endpoints = [
        "/api/v1/xai/from-simulation",
        "/api/v1/simulation/simulate",
        "/api/v1/health",
        "/api/v1/dashboard/stats",
        "/api/v1/monitoring/live/site-a"
    ]
    
    methods = {
        "/api/v1/xai/from-simulation": "POST",
        "/api/v1/simulation/simulate": "POST",
        "/api/v1/health": "GET",
        "/api/v1/dashboard/stats": "GET",
        "/api/v1/monitoring/live/site-a": "GET"
    }
    
    for i in range(50):
        endpoint = random.choice(endpoints)
        method = methods[endpoint]
        
        # Most requests succeed
        status = 200 if random.random() > 0.1 else random.choice([400, 500])
        
        # Processing time varies by endpoint
        if method == "POST":
            processing_time = random.randint(30, 100)
        else:
            processing_time = random.randint(2, 15)
        
        logs.append({
            "id": i + 1,
            "request_id": f"sim-{uuid.uuid4()}" if "simulation" in endpoint or "xai" in endpoint else f"req-{uuid.uuid4()}",
            "endpoint": endpoint,
            "method": method,
            "status": status,
            "timestamp": (now - timedelta(minutes=i * 2)).strftime("%Y-%m-%d %H:%M:%S"),
            "processing_time": processing_time,
            "user_agent": "Mozilla/5.0" if random.random() > 0.5 else "Python/requests"
        })
    
    return logs


@router.get("/test-error")
async def test_error(request: Request):
    """Test endpoint to trigger unhandled exception (for testing only)"""
    # Set a request_id for testing
    request.state.request_id = "test-error-001"
    
    # Trigger an unhandled exception
    raise RuntimeError("This is a test error to verify error handling middleware")


@router.post("/xai/analyze")
async def analyze(request: Request):
    """XAI analysis endpoint - Phase 6: Unified Output Structure"""
    start_time = time.time()
    
    # Parse request body
    body = await request.json()
    
    # Extract and store request_id in request state for error handlers
    request_id = body.get("metadata", {}).get("request_id", "unknown")
    request.state.request_id = request_id
    
    # Validate against InputEnvelope schema (ValidationError handled by middleware)
    envelope = InputEnvelope(**body)
    
    # Extract data for processing - convert Pydantic model to dict for business logic
    data = envelope.data.model_dump()
    
    # Phase 2-6: Complete Statistical Interpretation Pipeline
    # Interpret What-If Simulation Engine output
    interpretation = interpret_simulation_output(data)
    
    # Extract interpretation results
    interpreted_risk_level = interpretation["interpreted_risk_level"]
    stability_assessment = interpretation["stability_assessment"]
    uncertainty_assessment = interpretation["uncertainty_assessment"]
    explanation = interpretation["explanation"]
    failure_probability = interpretation["failure_probability"]
    mean_fos = interpretation["mean_fos"]
    std_dev = interpretation["std_dev"]
    dominant_drivers = interpretation["dominant_instability_drivers"]
    forecast_trend = interpretation["forecast_trend"]
    confidence_score = interpretation["confidence_score"]
    recommended_action = interpretation["recommended_action"]
    
    # Calculate processing time
    processing_time_ms = int((time.time() - start_time) * 1000)
    
    # Build Universal Output Envelope
    output = OutputEnvelope(
        meta=OutputMeta(
            request_id=request_id,
            timestamp=datetime.utcnow().isoformat() + "Z",
            source="xai_mvp",
            version="1.0",
            processing_time_ms=processing_time_ms
        ),
        result=AnalysisResult(
            interpreted_risk_level=interpreted_risk_level,
            stability_assessment=stability_assessment,
            uncertainty_assessment=uncertainty_assessment,
            explanation=explanation,
            dominant_instability_drivers=dominant_drivers,
            forecast_trend=forecast_trend,
            confidence_score=confidence_score,
            recommended_action=recommended_action
        ),
        context=OutputContext(
            interpretation_metadata=InterpretationMetadata(
                failure_probability=failure_probability,
                mean_fos=mean_fos,
                std_dev=std_dev,
                risk_category=data.get("risk_category", "unknown")
            )
        ),
        status=OutputStatus(
            success=True,
            error=None
        )
    )
    
    # Return 200 with structured output envelope
    return output.model_dump()


@router.post("/xai/from-simulation")
async def analyze_from_simulation(request: Request, wrapper_input: SimulationWrapperInput):
    """
    XAI analysis endpoint for direct simulation integration
    
    This endpoint wraps raw simulation output into XAI input envelope
    and processes it through the same Phase 6 pipeline as /xai/analyze.
    
    Input:
        {
            "simulation_response": { /* raw simulation output */ },
            "site_id": "optional-site-id",
            "location": { "latitude": 0.5, "longitude": 0.5, "altitude": 0.5 },
            "user_id": "optional-user-id",
            "session_id": "optional-session-id"
        }
    
    Output: Identical to /xai/analyze (Phase 6 unified output structure)
    """
    
    # Step 1: Wrap simulation output into XAI input envelope
    xai_envelope = wrap_simulation_into_xai_envelope(
        simulation_json=wrapper_input.simulation_response,
        site_id=wrapper_input.site_id,
        location=wrapper_input.location,
        user_id=wrapper_input.user_id,
        session_id=wrapper_input.session_id
    )
    
    # Step 2: Set request_id in request state for error handlers
    request_id = xai_envelope["metadata"]["request_id"]
    request.state.request_id = request_id
    
    # Step 3: Create a mock request with wrapped envelope
    # This allows us to reuse the existing analyze() logic
    class MockRequest:
        def __init__(self, body_dict, state):
            self._body = body_dict
            self.state = state
        
        async def json(self):
            return self._body
    
    # Create mock request with wrapped envelope
    mock_request = MockRequest(xai_envelope, request.state)
    
    # Step 4: Call existing analyze() function with wrapped envelope
    # This ensures identical Phase 6 processing and output
    return await analyze(mock_request)
