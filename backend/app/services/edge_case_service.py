"""
Edge Case Service - Handles explicit edge cases and boundary conditions
"""
from typing import Dict, Any, Tuple


def handle_risk_probability_edge_cases(data: Dict[str, Any]) -> Tuple[bool, str, float]:
    """
    Handle explicit edge cases for risk_probability
    
    Edge Cases:
        - risk_probability = 0 → Force severity to LOW
        - risk_probability = 1 → Force severity to CRITICAL
        
    Args:
        data: Input data dictionary
        
    Returns:
        Tuple[bool, str, float]: (is_edge_case, forced_severity, risk_probability)
        
    Preconditions:
        - data is a dictionary
        
    Postconditions:
        - Returns tuple with edge case flag and forced severity if applicable
        - Result is deterministic for same inputs
    """
    risk_probability = data.get('risk_probability', None)
    
    # Check for explicit edge cases
    if risk_probability is not None:
        if risk_probability == 0.0:
            return (True, "LOW", 0.0)
        elif risk_probability == 1.0:
            return (True, "CRITICAL", 1.0)
    
    return (False, None, risk_probability)


def handle_sensor_agreement_edge_case(data: Dict[str, Any]) -> Tuple[bool, float]:
    """
    Handle sensor_agreement edge case
    
    Edge Case:
        - sensor_agreement = 0 → Very low confidence (force confidence to 0.1)
        
    Args:
        data: Input data dictionary
        
    Returns:
        Tuple[bool, float]: (is_edge_case, forced_confidence)
        
    Preconditions:
        - data is a dictionary
        
    Postconditions:
        - Returns tuple with edge case flag and forced confidence if applicable
        - Result is deterministic for same inputs
    """
    sensor_agreement = data.get('sensor_agreement', None)
    
    if sensor_agreement is not None and sensor_agreement == 0.0:
        return (True, 0.1)  # Very low confidence
    
    return (False, None)


def apply_edge_case_logic(
    data: Dict[str, Any],
    alert_score: float,
    severity: str,
    confidence_score: float
) -> Dict[str, Any]:
    """
    Apply all edge case logic and return adjusted values
    
    NOTE: escalation_required is NOT included here - it is determined by severity in routes.py
    
    Args:
        data: Input data dictionary
        alert_score: Calculated alert score
        severity: Calculated severity
        confidence_score: Calculated confidence score
        
    Returns:
        dict: Adjusted values with edge case metadata
        
    Preconditions:
        - All numeric values are between 0.0 and 1.0
        
    Postconditions:
        - Returns dictionary with adjusted values
        - Includes edge_case_applied flag
        - Result is deterministic for same inputs
    """
    result = {
        "alert_score": alert_score,
        "severity": severity,
        "confidence_score": confidence_score,
        "edge_case_applied": False,
        "edge_case_metadata": {}
    }
    
    # Edge Case 1: Risk probability boundaries
    is_risk_edge, forced_severity, risk_prob = handle_risk_probability_edge_cases(data)
    if is_risk_edge:
        result["severity"] = forced_severity
        result["edge_case_applied"] = True
        result["edge_case_metadata"]["risk_probability_override"] = {
            "value": risk_prob,
            "forced_severity": forced_severity,
            "reason": f"risk_probability={risk_prob} triggers explicit severity override"
        }
    
    # Edge Case 2: Sensor agreement = 0
    is_sensor_edge, forced_confidence = handle_sensor_agreement_edge_case(data)
    if is_sensor_edge:
        result["confidence_score"] = forced_confidence
        result["edge_case_applied"] = True
        result["edge_case_metadata"]["sensor_agreement_override"] = {
            "value": 0.0,
            "forced_confidence": forced_confidence,
            "reason": "sensor_agreement=0 indicates very low confidence"
        }
    
    # Edge Case 3: High risk + low confidence (warning only, no override)
    is_high_risk = alert_score >= 0.7
    is_low_confidence = result["confidence_score"] < 0.5
    
    if is_high_risk and is_low_confidence:
        result["edge_case_applied"] = True
        result["edge_case_metadata"]["high_risk_low_confidence"] = {
            "warning": "High risk detected but confidence is low - verify data quality",
            "requires_manual_review": True
        }
    
    return result
