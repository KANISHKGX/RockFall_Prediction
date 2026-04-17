"""
Statistical Interpretation Service - Interprets What-If Simulation Engine output
Phase 3: Sensitivity & Driver Analysis
Phase 4: Forecast Trend Analysis
Phase 5: Confidence Modeling
"""
from typing import Dict, Any, List, Tuple
import numpy as np
from app.services.confidence_service import calculate_confidence_metrics as calc_confidence


def interpret_risk_level(failure_probability: float) -> str:
    """
    Interpret risk level from failure probability
    
    Classification:
        - failure_probability < 0.01: "LOW"
        - 0.01 <= failure_probability <= 0.05: "MODERATE"
        - failure_probability > 0.05: "HIGH"
        
    Args:
        failure_probability: Failure probability from simulation (0.0 - 1.0)
        
    Returns:
        str: Risk level (LOW, MODERATE, HIGH)
        
    Preconditions:
        - failure_probability is between 0.0 and 1.0
        
    Postconditions:
        - Returns one of: "LOW", "MODERATE", "HIGH"
        - Result is deterministic for same inputs
    """
    if failure_probability < 0.01:
        return "LOW"
    elif failure_probability <= 0.05:
        return "MODERATE"
    else:
        return "HIGH"


def assess_stability(mean_fos: float) -> str:
    """
    Assess stability from mean Factor of Safety
    
    Classification:
        - mean_fos > 1.5: "Stable"
        - 1.2 <= mean_fos <= 1.5: "Marginal"
        - mean_fos < 1.2: "Critical"
        
    Args:
        mean_fos: Mean Factor of Safety from simulation
        
    Returns:
        str: Stability assessment (Stable, Marginal, Critical)
        
    Preconditions:
        - mean_fos is a float value
        
    Postconditions:
        - Returns one of: "Stable", "Marginal", "Critical"
        - Result is deterministic for same inputs
    """
    if mean_fos > 1.5:
        return "Stable"
    elif mean_fos >= 1.2:
        return "Marginal"
    else:
        return "Critical"


def assess_uncertainty(std_dev: float) -> str:
    """
    Assess uncertainty from standard deviation
    
    Classification:
        - std_dev < 0.05: "Low Variability"
        - 0.05 <= std_dev <= 0.1: "Moderate Variability"
        - std_dev > 0.1: "High Variability"
        
    Args:
        std_dev: Standard deviation from FOS statistics
        
    Returns:
        str: Uncertainty assessment (Low Variability, Moderate Variability, High Variability)
        
    Preconditions:
        - std_dev is >= 0.0
        
    Postconditions:
        - Returns one of: "Low Variability", "Moderate Variability", "High Variability"
        - Result is deterministic for same inputs
    """
    if std_dev < 0.05:
        return "Low Variability"
    elif std_dev <= 0.1:
        return "Moderate Variability"
    else:
        return "High Variability"


def generate_interpretation_explanation(
    failure_probability: float,
    risk_level: str,
    mean_fos: float,
    stability_assessment: str,
    std_dev: float,
    uncertainty_assessment: str,
    risk_category: str
) -> str:
    """
    Generate human-readable explanation for statistical interpretation
    
    Args:
        failure_probability: Failure probability value
        risk_level: Interpreted risk level
        mean_fos: Mean Factor of Safety
        stability_assessment: Stability assessment
        std_dev: Standard deviation
        uncertainty_assessment: Uncertainty assessment
        risk_category: Risk category from simulation
        
    Returns:
        str: Human-readable explanation
        
    Preconditions:
        - All parameters are valid values
        
    Postconditions:
        - Returns non-empty string explanation
        - Explanation is deterministic for same inputs
    """
    explanation_parts = [
        f"Failure probability of {failure_probability:.4f} indicates {risk_level} risk level.",
        f"Mean FOS of {mean_fos:.2f} suggests {stability_assessment} stability.",
        f"Standard deviation of {std_dev:.3f} indicates {uncertainty_assessment}.",
        f"Risk category: {risk_category}."
    ]
    
    # Add risk-specific guidance
    if risk_level == "HIGH":
        explanation_parts.append("Immediate attention required.")
    elif risk_level == "MODERATE":
        explanation_parts.append("Monitor closely and prepare mitigation measures.")
    else:  # LOW
        explanation_parts.append("Continue routine monitoring.")
    
    return " ".join(explanation_parts)


def determine_recommended_action(risk_level: str, stability_assessment: str) -> str:
    """
    Determine recommended action based on risk level and stability assessment
    
    Phase 6: Unified Output Structure
    
    Rules:
        - LOW + Stable → "Routine monitoring"
        - LOW + Marginal → "Routine monitoring"
        - LOW + Critical → "Increased inspection"
        - MODERATE + Stable → "Increased inspection"
        - MODERATE + Marginal → "Increased inspection"
        - MODERATE + Critical → "Immediate intervention"
        - HIGH + Stable → "Immediate intervention"
        - HIGH + Marginal → "Immediate intervention"
        - HIGH + Critical → "Immediate intervention"
        
    Args:
        risk_level: Interpreted risk level (LOW, MODERATE, HIGH)
        stability_assessment: Stability assessment (Stable, Marginal, Critical)
        
    Returns:
        str: Recommended action
        
    Preconditions:
        - risk_level is one of: LOW, MODERATE, HIGH
        - stability_assessment is one of: Stable, Marginal, Critical
        
    Postconditions:
        - Returns one of: "Routine monitoring", "Increased inspection", "Immediate intervention"
        - Result is deterministic for same inputs
    """
    # HIGH risk always requires immediate intervention
    if risk_level == "HIGH":
        return "Immediate intervention"
    
    # MODERATE risk
    if risk_level == "MODERATE":
        if stability_assessment == "Critical":
            return "Immediate intervention"
        else:  # Stable or Marginal
            return "Increased inspection"
    
    # LOW risk
    if risk_level == "LOW":
        if stability_assessment == "Critical":
            return "Increased inspection"
        else:  # Stable or Marginal
            return "Routine monitoring"
    
    # Default fallback
    return "Routine monitoring"


def analyze_sensitivity_drivers(most_sensitive_factors: List[Tuple[str, float]]) -> List[Dict[str, Any]]:
    """
    Analyze sensitivity factors to identify dominant instability drivers
    
    Phase 3: Sensitivity & Driver Analysis
    1. Normalize sensitivity values
    2. Sort descending by importance
    3. Extract top 3 dominant factors
    4. Compute percentage contribution for each
    
    Args:
        most_sensitive_factors: List of tuples [(factor_name, weight), ...]
        
    Returns:
        list: Top 3 dominant drivers with normalized contributions
        
    Preconditions:
        - most_sensitive_factors contains at least 1 item
        - Each item is a tuple of (str, float)
        
    Postconditions:
        - Returns list of up to 3 dictionaries
        - Each dict contains: factor, importance, normalized_contribution
        - Results are sorted by importance (descending)
        - normalized_contribution values sum to 1.0 for top 3
        - Result is deterministic for same inputs
    """
    if not most_sensitive_factors:
        return []
    
    # Extract weights and calculate total
    factors_with_weights = [(factor, abs(float(weight))) for factor, weight in most_sensitive_factors]
    total_weight = sum(weight for _, weight in factors_with_weights)
    
    # Handle edge case: all weights are zero
    if total_weight == 0:
        return []
    
    # Normalize and sort by importance (descending)
    normalized_factors = [
        {
            "factor": factor,
            "importance": weight,
            "normalized_contribution": weight / total_weight
        }
        for factor, weight in factors_with_weights
    ]
    
    # Sort by importance descending (deterministic)
    normalized_factors.sort(key=lambda x: (-x["importance"], x["factor"]))
    
    # Extract top 3
    top_3 = normalized_factors[:3]
    
    # Recalculate normalized_contribution for top 3 only (sum to 1.0)
    top_3_total = sum(item["importance"] for item in top_3)
    
    if top_3_total > 0:
        for item in top_3:
            item["normalized_contribution"] = item["importance"] / top_3_total
    
    # Round for consistency
    for item in top_3:
        item["importance"] = round(item["importance"], 6)
        item["normalized_contribution"] = round(item["normalized_contribution"], 6)
    
    return top_3


def analyze_forecast_trend(forecast: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze forecast trend using linear regression
    
    Phase 4: Forecast Trend Analysis
    1. Fit linear regression on forecast: predicted_risk vs hour_ahead
    2. Compute slope (a)
    3. Interpret trend direction based on slope
    
    Args:
        forecast: List of forecast items with hour_ahead and predicted_risk
        
    Returns:
        dict: Forecast trend analysis with trend_direction and slope
        
    Preconditions:
        - forecast contains at least 1 item
        - Each item has hour_ahead and predicted_risk fields
        
    Postconditions:
        - Returns dictionary with trend_direction and slope
        - trend_direction is one of: "Increasing Risk", "Decreasing Risk", "Stable Trend"
        - Result is deterministic for same inputs
    """
    if not forecast or len(forecast) == 0:
        return {
            "trend_direction": "Stable Trend",
            "slope": 0.0
        }
    
    # Extract x (hour_ahead) and y (predicted_risk) values
    x_values = np.array([float(item.get('hour_ahead', 0)) for item in forecast])
    y_values = np.array([float(item.get('predicted_risk', 0)) for item in forecast])
    
    # Handle edge case: single data point
    if len(x_values) == 1:
        return {
            "trend_direction": "Stable Trend",
            "slope": 0.0
        }
    
    # Manual linear regression: y = a*x + b
    # Using least squares method:
    # a = (n*Σxy - Σx*Σy) / (n*Σx² - (Σx)²)
    # b = (Σy - a*Σx) / n
    
    n = len(x_values)
    sum_x = np.sum(x_values)
    sum_y = np.sum(y_values)
    sum_xy = np.sum(x_values * y_values)
    sum_x_squared = np.sum(x_values ** 2)
    
    # Calculate slope (a)
    denominator = (n * sum_x_squared) - (sum_x ** 2)
    
    if abs(denominator) < 1e-10:  # Avoid division by zero
        slope = 0.0
    else:
        slope = ((n * sum_xy) - (sum_x * sum_y)) / denominator
    
    # Round slope for consistency
    slope = round(float(slope), 6)
    
    # Interpret trend direction
    # Threshold for "small" slope: |a| < 0.001
    if abs(slope) < 0.001:
        trend_direction = "Stable Trend"
    elif slope > 0:
        trend_direction = "Increasing Risk"
    else:  # slope < 0
        trend_direction = "Decreasing Risk"
    
    return {
        "trend_direction": trend_direction,
        "slope": slope
    }


def interpret_simulation_output(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Interpret What-If Simulation Engine output
    Phase 3: Added Sensitivity & Driver Analysis
    Phase 4: Added Forecast Trend Analysis
    Phase 5: Added Confidence Modeling
    Phase 6: Unified Output Structure with Recommended Action
    
    Args:
        data: Simulation output data dictionary
        
    Returns:
        dict: Interpretation results including interpreted_risk_level, stability_assessment, 
              uncertainty_assessment, dominant_instability_drivers, forecast_trend, 
              confidence_score, and recommended_action
        
    Preconditions:
        - data contains required simulation output fields
        
    Postconditions:
        - Returns dictionary with all interpretation results
        - All values are deterministic for same inputs
    """
    # Extract simulation output fields
    failure_probability = data.get('failure_probability', 0.0)
    fos_statistics = data.get('fos_statistics', {})
    mean_fos = fos_statistics.get('mean_fos', 0.0)
    std_dev = fos_statistics.get('std_dev', 0.0)
    risk_category = data.get('risk_category', 'unknown')
    most_sensitive_factors = data.get('most_sensitive_factors', [])
    forecast = data.get('forecast', [])
    
    # Perform statistical interpretation
    risk_level = interpret_risk_level(failure_probability)
    stability_assessment = assess_stability(mean_fos)
    uncertainty_assessment = assess_uncertainty(std_dev)
    
    # Generate explanation
    explanation = generate_interpretation_explanation(
        failure_probability=failure_probability,
        risk_level=risk_level,
        mean_fos=mean_fos,
        stability_assessment=stability_assessment,
        std_dev=std_dev,
        uncertainty_assessment=uncertainty_assessment,
        risk_category=risk_category
    )
    
    # Phase 3: Analyze sensitivity drivers
    dominant_drivers = analyze_sensitivity_drivers(most_sensitive_factors)
    
    # Phase 4: Analyze forecast trend
    forecast_trend = analyze_forecast_trend(forecast)
    
    # Phase 5: Calculate confidence score
    confidence_metrics = calc_confidence(std_dev)
    confidence_score = confidence_metrics["confidence_score"]
    
    # Phase 6: Determine recommended action
    recommended_action = determine_recommended_action(risk_level, stability_assessment)
    
    return {
        "interpreted_risk_level": risk_level,
        "stability_assessment": stability_assessment,
        "uncertainty_assessment": uncertainty_assessment,
        "explanation": explanation,
        "failure_probability": failure_probability,
        "mean_fos": mean_fos,
        "std_dev": std_dev,
        "dominant_instability_drivers": dominant_drivers,
        "forecast_trend": forecast_trend,
        "confidence_score": confidence_score,
        "recommended_action": recommended_action
    }
