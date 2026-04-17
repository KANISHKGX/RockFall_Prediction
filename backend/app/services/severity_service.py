"""
Severity Service - Classifies severity levels based on alert scores
"""
from typing import Dict, Any


def classify_severity(alert_score: float) -> str:
    """
    Classify severity level based on alert score
    
    Classification thresholds:
        - CRITICAL: alert_score >= 0.8
        - HIGH: alert_score >= 0.6
        - MEDIUM: alert_score >= 0.4
        - LOW: alert_score < 0.4
        
    Args:
        alert_score: Calculated alert score (0.0 - 1.0)
        
    Returns:
        str: Severity classification (LOW, MEDIUM, HIGH, CRITICAL)
        
    Preconditions:
        - alert_score is between 0.0 and 1.0
        
    Postconditions:
        - Returns one of: "LOW", "MEDIUM", "HIGH", "CRITICAL"
        - Result is deterministic for same inputs
    """
    # Clamp to valid range
    alert_score = max(0.0, min(1.0, alert_score))
    
    if alert_score >= 0.8:
        return "CRITICAL"
    elif alert_score >= 0.6:
        return "HIGH"
    elif alert_score >= 0.4:
        return "MEDIUM"
    else:
        return "LOW"


def get_severity_metadata(severity: str) -> Dict[str, Any]:
    """
    Get metadata for a given severity level
    
    Args:
        severity: Severity classification (LOW, MEDIUM, HIGH, CRITICAL)
        
    Returns:
        dict: Metadata including priority, response_time, notification_level
        
    Preconditions:
        - severity is one of: LOW, MEDIUM, HIGH, CRITICAL
        
    Postconditions:
        - Returns dictionary with priority, response_time, notification_level
        - Result is deterministic for same inputs
    """
    severity_map = {
        "CRITICAL": {
            "priority": 1,
            "response_time": "immediate",
            "notification_level": "urgent"
        },
        "HIGH": {
            "priority": 2,
            "response_time": "within_1_hour",
            "notification_level": "high"
        },
        "MEDIUM": {
            "priority": 3,
            "response_time": "within_4_hours",
            "notification_level": "normal"
        },
        "LOW": {
            "priority": 4,
            "response_time": "within_24_hours",
            "notification_level": "low"
        }
    }
    
    return severity_map.get(severity, severity_map["LOW"])


def determine_escalation_from_severity(severity: str) -> bool:
    """
    Determine escalation requirement strictly based on severity level
    
    STRICT RULE:
        - HIGH or CRITICAL → escalation_required = True
        - LOW or MEDIUM → escalation_required = False
    
    This rule overrides all other logic including edge cases.
    
    Args:
        severity: Severity classification (LOW, MEDIUM, HIGH, CRITICAL)
        
    Returns:
        bool: True if escalation required, False otherwise
        
    Preconditions:
        - severity is one of: LOW, MEDIUM, HIGH, CRITICAL
        
    Postconditions:
        - Returns boolean based strictly on severity
        - Result is deterministic for same inputs
    """
    return severity in ["HIGH", "CRITICAL"]


def classify_with_metadata(alert_score: float) -> Dict[str, Any]:
    """
    Classify severity and return with metadata
    
    Args:
        alert_score: Calculated alert score (0.0 - 1.0)
        
    Returns:
        dict: Dictionary containing severity and metadata
        
    Preconditions:
        - alert_score is between 0.0 and 1.0
        
    Postconditions:
        - Returns dictionary with severity and metadata keys
        - All values are deterministic for same inputs
    """
    severity = classify_severity(alert_score)
    metadata = get_severity_metadata(severity)
    
    return {
        "severity": severity,
        "metadata": metadata
    }
