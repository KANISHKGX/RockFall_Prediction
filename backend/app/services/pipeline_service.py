"""
Pipeline Service - Optional direct chaining from simulation to XAI analysis
"""
from typing import Dict, Any
import httpx
from app.config import settings
from app.services.integration_adapter import wrap_simulation_into_xai_envelope


async def run_full_pipeline(
    simulation_payload: Dict[str, Any],
    site_id: str = None,
    location: Dict[str, float] = None,
    user_id: str = None,
    session_id: str = None
) -> Dict[str, Any]:
    """
    Run full pipeline: Simulation → Adapter → XAI Analysis
    
    This function chains the complete workflow:
    1. Call simulation endpoint with payload
    2. Receive simulation output
    3. Wrap in XAI input envelope (adapter)
    4. Process through Phase 6 analysis
    5. Return final XAI output
    
    Args:
        simulation_payload: Input for simulation engine (SimulationInput format)
        site_id: Optional site identifier
        location: Optional location dict
        user_id: Optional user identifier
        session_id: Optional session identifier
        
    Returns:
        dict: Phase 6 XAI output (complete OutputEnvelope)
        
    Raises:
        httpx.HTTPError: If simulation endpoint fails
        ValueError: If simulation returns invalid data
        
    Example:
        >>> payload = {
        ...     "current_rainfall": 50.0,
        ...     "rainfall_increase_percent": 20.0,
        ...     "current_displacement": 5.0,
        ...     "blast_intensity_change": 0.0,
        ...     "pore_pressure": 10.0,
        ...     "slope_angle": 35.0,
        ...     "rainfall_duration_hours": 24.0
        ... }
        >>> result = await run_full_pipeline(payload)
        >>> print(result['result']['recommended_action'])
    """
    
    # Step 1: Call simulation endpoint
    async with httpx.AsyncClient(timeout=settings.SIMULATION_TIMEOUT) as client:
        try:
            response = await client.post(
                settings.simulation_url,
                json=simulation_payload
            )
            response.raise_for_status()
            simulation_output = response.json()
        except httpx.HTTPError as e:
            raise httpx.HTTPError(
                f"Simulation endpoint failed: {str(e)}"
            ) from e
    
    # Step 2: Validate simulation output has required fields
    required_fields = [
        "failure_probability",
        "risk_category",
        "fos_statistics",
        "fos_range",
        "most_sensitive_factors",
        "forecast"
    ]
    
    missing_fields = [
        field for field in required_fields
        if field not in simulation_output
    ]
    
    if missing_fields:
        raise ValueError(
            f"Simulation output missing required fields: {missing_fields}"
        )
    
    # Step 3: Wrap simulation output in XAI input envelope
    xai_input = wrap_simulation_into_xai_envelope(
        simulation_json=simulation_output,
        site_id=site_id,
        location=location,
        user_id=user_id,
        session_id=session_id
    )
    
    # Step 4: Import here to avoid circular dependency
    from app.services.explanation_service import interpret_simulation_output
    from app.models.schemas import (
        InputEnvelope,
        OutputEnvelope,
        OutputMeta,
        OutputStatus,
        AnalysisResult,
        OutputContext,
        InterpretationMetadata
    )
    from datetime import datetime
    import time
    
    # Step 5: Process through Phase 6 analysis
    start_time = time.time()
    
    # Validate and extract data
    envelope = InputEnvelope(**xai_input)
    data = envelope.data.model_dump()
    
    # Run interpretation
    interpretation = interpret_simulation_output(data)
    
    # Extract results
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
    
    # Step 6: Build output envelope
    output = OutputEnvelope(
        meta=OutputMeta(
            request_id=xai_input["metadata"]["request_id"],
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
    
    return output.model_dump()
