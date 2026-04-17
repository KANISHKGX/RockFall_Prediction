"""
Confidence Service - Calculates confidence scores based on uncertainty
Phase 5: Confidence Modeling using exponential decay
"""
from typing import Dict, Any
import math


def calculate_confidence_from_uncertainty(std_dev: float, k: float = 5.0) -> float:
    """
    Calculate confidence score from standard deviation using exponential decay
    
    Phase 5: Confidence Modeling
    Formula: confidence = exp(-k * std_dev)
    
    Where:
        - k = 5.0 (decay constant)
        - std_dev = standard deviation from FOS statistics
        
    Behavior:
        - std_dev very small (e.g., 0.01) → high confidence (close to 1.0)
        - std_dev high (e.g., 0.5) → low confidence (close to 0.0)
        
    Args:
        std_dev: Standard deviation from simulation (>= 0.0)
        k: Decay constant (default: 5.0)
        
    Returns:
        float: Confidence score between 0.0 and 1.0
        
    Preconditions:
        - std_dev is >= 0.0
        - k is > 0.0
        
    Postconditions:
        - Returns float between 0.0 and 1.0
        - Result is deterministic for same inputs
        - Higher std_dev → lower confidence
        - Lower std_dev → higher confidence
    """
    # Ensure std_dev is non-negative
    std_dev = max(0.0, float(std_dev))
    
    # Calculate confidence using exponential decay
    # confidence = e^(-k * std_dev)
    confidence = math.exp(-k * std_dev)
    
    # Ensure result is in valid range [0, 1]
    confidence = max(0.0, min(1.0, confidence))
    
    return confidence


def calculate_confidence_metrics(std_dev: float) -> Dict[str, Any]:
    """
    Calculate confidence metrics from standard deviation
    
    Phase 5: Uses exponential decay model for confidence calculation
    
    Args:
        std_dev: Standard deviation from FOS statistics
        
    Returns:
        dict: Dictionary containing confidence_score
        
    Preconditions:
        - std_dev is >= 0.0
        
    Postconditions:
        - Returns dictionary with confidence_score key
        - confidence_score is between 0.0 and 1.0
        - Result is deterministic for same inputs
    """
    confidence_score = calculate_confidence_from_uncertainty(std_dev)
    
    return {
        "confidence_score": round(confidence_score, 6)
    }


# Legacy functions kept for backward compatibility (not used in Phase 5)

def calculate_confidence_score(data: Dict[str, Any], alert_score: float) -> float:
    """
    Calculate confidence score based on data quality and alert score
    
    Formula: confidence = (data_quality * 0.6) + (alert_score * 0.4)
    
    Args:
        data: Input data dictionary containing data_quality
        alert_score: Calculated alert score (0.0 - 1.0)
        
    Returns:
        float: Confidence score between 0.0 and 1.0
        
    Preconditions:
        - data may contain 'data_quality' key (defaults to 0.5 if missing)
        - alert_score is between 0.0 and 1.0
        
    Postconditions:
        - Returns float between 0.0 and 1.0
        - Result is deterministic for same inputs
    """
    data_quality = float(data.get('data_quality', 0.5))
    
    # Clamp values to [0, 1] range
    data_quality = max(0.0, min(1.0, data_quality))
    alert_score = max(0.0, min(1.0, alert_score))
    
    # Weighted calculation
    confidence = (data_quality * 0.6) + (alert_score * 0.4)
    
    # Ensure result is in valid range
    return max(0.0, min(1.0, confidence))


def calculate_trend_persistence(alert_score: float, confidence_score: float) -> float:
    """
    Calculate trend persistence metric
    
    Formula: trend_persistence = (alert_score * 0.5) + (confidence_score * 0.5)
    
    Args:
        alert_score: Calculated alert score (0.0 - 1.0)
        confidence_score: Calculated confidence score (0.0 - 1.0)
        
    Returns:
        float: Trend persistence between 0.0 and 1.0
        
    Preconditions:
        - alert_score is between 0.0 and 1.0
        - confidence_score is between 0.0 and 1.0
        
    Postconditions:
        - Returns float between 0.0 and 1.0
        - Result is deterministic for same inputs
    """
    return (alert_score * 0.5) + (confidence_score * 0.5)


def determine_persistence(alert_score: float, confidence_score: float) -> str:
    """
    Determine persistence status for the alert
    
    STANDARDIZED LOGIC:
        - trend_persistence < 0.3: "transient"
        - 0.3 ≤ trend_persistence < 0.7: "stable"
        - trend_persistence ≥ 0.7: "persistent"
        
    Args:
        alert_score: Calculated alert score (0.0 - 1.0)
        confidence_score: Calculated confidence score (0.0 - 1.0)
        
    Returns:
        str: Persistence status (transient, stable, persistent)
        
    Preconditions:
        - alert_score is between 0.0 and 1.0
        - confidence_score is between 0.0 and 1.0
        
    Postconditions:
        - Returns one of: "transient", "stable", "persistent"
        - Result is deterministic for same inputs
    """
    trend_persistence = calculate_trend_persistence(alert_score, confidence_score)
    
    if trend_persistence < 0.3:
        return "transient"
    elif trend_persistence < 0.7:
        return "stable"
    else:
        return "persistent"


def calculate_confidence_metrics_legacy(data: Dict[str, Any], alert_score: float) -> Dict[str, Any]:
    """
    Calculate all confidence-related metrics (LEGACY VERSION)
    
    NOTE: This is the old version kept for backward compatibility.
    Phase 5 uses the new calculate_confidence_metrics(std_dev) function.
    
    Args:
        data: Input data dictionary
        alert_score: Calculated alert score (0.0 - 1.0)
        
    Returns:
        dict: Dictionary containing confidence_score and persistence_status
        
    Preconditions:
        - alert_score is between 0.0 and 1.0
        
    Postconditions:
        - Returns dictionary with required keys
        - All values are deterministic for same inputs
    """
    confidence_score = calculate_confidence_score(data, alert_score)
    persistence_status = determine_persistence(alert_score, confidence_score)
    
    return {
        "confidence_score": confidence_score,
        "persistence_status": persistence_status
    }
