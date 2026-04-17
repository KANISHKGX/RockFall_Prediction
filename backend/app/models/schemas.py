from datetime import datetime
from typing import Optional, Literal, List, Tuple
from pydantic import BaseModel, Field, field_validator


# ============================================================================
# INPUT ENVELOPE SCHEMAS
# ============================================================================

class Location(BaseModel):
    """Location information with normalized coordinates"""
    latitude: float = Field(..., ge=0.0, le=1.0, description="Normalized latitude (0-1)")
    longitude: float = Field(..., ge=0.0, le=1.0, description="Normalized longitude (0-1)")
    altitude: float = Field(..., ge=0.0, le=1.0, description="Normalized altitude (0-1)")


class Context(BaseModel):
    """Contextual information for the request"""
    user_id: str = Field(..., min_length=1, description="User identifier")
    session_id: str = Field(..., min_length=1, description="Session identifier")
    device_type: str = Field(..., min_length=1, description="Device type")
    location: Location = Field(..., description="Location information")


class MetaData(BaseModel):
    """Metadata for the request"""
    timestamp: str = Field(..., min_length=1, description="ISO 8601 timestamp")
    request_id: str = Field(..., min_length=1, description="Unique request identifier")
    version: str = Field(..., min_length=1, description="API version")
    context: Context = Field(..., description="Request context")
    
    @field_validator('timestamp')
    @classmethod
    def validate_timestamp(cls, v: str) -> str:
        """Validate ISO 8601 timestamp format"""
        try:
            datetime.fromisoformat(v.replace('Z', '+00:00'))
        except ValueError:
            raise ValueError('timestamp must be in ISO 8601 format')
        return v
    
    @field_validator('request_id', 'version')
    @classmethod
    def validate_non_empty_string(cls, v: str) -> str:
        """Validate non-empty strings"""
        if not v or not v.strip():
            raise ValueError('Field must be a non-empty string')
        return v


class ForecastItem(BaseModel):
    """Forecast item for risk prediction"""
    hour_ahead: int = Field(..., ge=1, description="Hours ahead for prediction (>=1)")
    predicted_risk: float = Field(..., ge=0.0, description="Predicted risk value (>=0)")


class FOSStatistics(BaseModel):
    """Factor of Safety statistics"""
    mean_fos: float = Field(..., description="Mean Factor of Safety")
    std_dev: float = Field(..., ge=0.0, description="Standard deviation (>=0)")
    p10_fos: float = Field(..., description="10th percentile FOS")
    p5_fos: float = Field(..., description="5th percentile FOS")


class SimulationData(BaseModel):
    """What-If Simulation Engine output data"""
    failure_probability: float = Field(..., ge=0.0, le=1.0, description="Failure probability (0-1)")
    risk_category: str = Field(..., min_length=1, description="Risk category classification")
    fos_statistics: FOSStatistics = Field(..., description="Factor of Safety statistics")
    fos_range: List[float] = Field(..., min_length=2, max_length=2, description="FOS range [min, max]")
    most_sensitive_factors: List[Tuple[str, float]] = Field(..., min_length=1, description="Sensitive factors with weights")
    forecast: List[ForecastItem] = Field(..., min_length=1, description="Risk forecast (at least 1 item)")
    
    @field_validator('most_sensitive_factors')
    @classmethod
    def validate_sensitive_factors(cls, v: List[Tuple[str, float]]) -> List[Tuple[str, float]]:
        """Validate sensitive factors list"""
        if not v or len(v) < 1:
            raise ValueError('most_sensitive_factors must contain at least 1 item')
        for item in v:
            if not isinstance(item, (list, tuple)) or len(item) != 2:
                raise ValueError('Each sensitive factor must be a tuple/list of [string, float]')
            if not isinstance(item[0], str) or not item[0].strip():
                raise ValueError('Factor name must be a non-empty string')
            if not isinstance(item[1], (int, float)):
                raise ValueError('Factor weight must be a number')
        return v


class InputEnvelope(BaseModel):
    """Universal Input Envelope schema"""
    metadata: MetaData = Field(..., description="Request metadata")
    data: SimulationData = Field(..., description="What-If Simulation Engine output data")


# ============================================================================
# OUTPUT ENVELOPE SCHEMAS
# ============================================================================

class OutputMeta(BaseModel):
    """Output metadata"""
    request_id: str = Field(..., description="Request identifier from input")
    timestamp: str = Field(..., description="ISO 8601 timestamp of response")
    source: str = Field(..., description="Source system identifier")
    version: str = Field(..., description="API version")
    processing_time_ms: int = Field(..., ge=0, description="Processing time in milliseconds")


class InterpretationMetadata(BaseModel):
    """Statistical interpretation metadata"""
    failure_probability: float = Field(..., ge=0.0, le=1.0, description="Failure probability from simulation")
    mean_fos: float = Field(..., description="Mean Factor of Safety")
    std_dev: float = Field(..., ge=0.0, description="Standard deviation")
    risk_category: str = Field(..., description="Risk category from simulation")


class OutputContext(BaseModel):
    """Output context information"""
    interpretation_metadata: InterpretationMetadata = Field(..., description="Statistical interpretation metadata")


class DominantDriver(BaseModel):
    """Dominant instability driver"""
    factor: str = Field(..., description="Factor name")
    importance: float = Field(..., description="Absolute importance value")
    normalized_contribution: float = Field(..., ge=0.0, le=1.0, description="Normalized contribution (0-1)")


class ForecastTrend(BaseModel):
    """Forecast trend analysis"""
    trend_direction: Literal["Increasing Risk", "Decreasing Risk", "Stable Trend"] = Field(..., description="Trend direction")
    slope: float = Field(..., description="Linear regression slope")


class AnalysisResult(BaseModel):
    """Analysis result data - Phase 6: Unified Output Structure"""
    interpreted_risk_level: Literal["LOW", "MODERATE", "HIGH"] = Field(..., description="Interpreted risk level")
    stability_assessment: Literal["Stable", "Marginal", "Critical"] = Field(..., description="Stability assessment")
    uncertainty_assessment: Literal["Low Variability", "Moderate Variability", "High Variability"] = Field(..., description="Uncertainty assessment")
    explanation: str = Field(..., min_length=1, description="Human-readable explanation")
    dominant_instability_drivers: List[DominantDriver] = Field(..., description="Top 3 dominant instability drivers")
    forecast_trend: ForecastTrend = Field(..., description="Forecast trend analysis")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0-1)")
    recommended_action: Literal["Routine monitoring", "Increased inspection", "Immediate intervention"] = Field(..., description="Recommended action")


class OutputStatus(BaseModel):
    """Output status information"""
    success: bool = Field(..., description="Whether request was successful")
    error: Optional[str] = Field(None, description="Error message if failed")


class OutputEnvelope(BaseModel):
    """Universal Output Envelope schema"""
    meta: OutputMeta = Field(..., description="Response metadata")
    result: Optional[AnalysisResult] = Field(None, description="Analysis result (null on error)")
    context: Optional[OutputContext] = Field(None, description="Context information (null on error)")
    status: OutputStatus = Field(..., description="Status information")
