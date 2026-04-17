"""
Independent test script for business logic services
Run with: py test_services.py
"""
from app.services.explanation_service import calculate_alert_score, generate_explanation
from app.services.confidence_service import calculate_confidence_metrics
from app.services.severity_service import classify_with_metadata


def test_alert_score_calculation():
    """Test alert score calculation"""
    print("=" * 60)
    print("TEST: Alert Score Calculation")
    print("=" * 60)
    
    # Test case 1: High alert
    data1 = {"anomaly_level": 0.8, "risk_factor": 0.7, "urgency": 0.9}
    score1 = calculate_alert_score(data1)
    print(f"Test 1 - High alert: {score1:.4f}")
    assert 0.0 <= score1 <= 1.0, "Score out of range"
    expected1 = (0.4 * 0.8) + (0.3 * 0.7) + (0.3 * 0.9)
    assert abs(score1 - expected1) < 0.001, f"Expected {expected1}, got {score1}"
    print(f"  ✓ Expected: {expected1:.4f}, Got: {score1:.4f}")
    
    # Test case 2: Low alert
    data2 = {"anomaly_level": 0.2, "risk_factor": 0.1, "urgency": 0.15}
    score2 = calculate_alert_score(data2)
    print(f"Test 2 - Low alert: {score2:.4f}")
    assert 0.0 <= score2 <= 1.0, "Score out of range"
    expected2 = (0.4 * 0.2) + (0.3 * 0.1) + (0.3 * 0.15)
    assert abs(score2 - expected2) < 0.001, f"Expected {expected2}, got {score2}"
    print(f"  ✓ Expected: {expected2:.4f}, Got: {score2:.4f}")
    
    # Test case 3: Missing fields (defaults to 0)
    data3 = {}
    score3 = calculate_alert_score(data3)
    print(f"Test 3 - Missing fields: {score3:.4f}")
    assert score3 == 0.0, "Should default to 0.0"
    print(f"  ✓ Defaults to 0.0")
    
    print("✓ All alert score tests passed!\n")


def test_severity_classification():
    """Test severity classification"""
    print("=" * 60)
    print("TEST: Severity Classification")
    print("=" * 60)
    
    test_cases = [
        (0.95, "CRITICAL"),
        (0.8, "CRITICAL"),
        (0.75, "HIGH"),
        (0.6, "HIGH"),
        (0.55, "MEDIUM"),
        (0.4, "MEDIUM"),
        (0.35, "LOW"),
        (0.0, "LOW")
    ]
    
    for score, expected_severity in test_cases:
        result = classify_with_metadata(score)
        severity = result["severity"]
        print(f"Score {score:.2f} -> {severity}")
        assert severity == expected_severity, f"Expected {expected_severity}, got {severity}"
        assert "metadata" in result, "Missing metadata"
        assert "priority" in result["metadata"], "Missing priority"
    
    print("✓ All severity classification tests passed!\n")


def test_confidence_metrics():
    """Test confidence metrics calculation"""
    print("=" * 60)
    print("TEST: Confidence Metrics")
    print("=" * 60)
    
    # Test case 1: High confidence, high alert -> escalate, permanent
    data1 = {"data_quality": 0.85}
    alert_score1 = 0.8
    metrics1 = calculate_confidence_metrics(data1, alert_score1)
    print(f"Test 1 - High alert (0.8), high quality (0.85):")
    print(f"  Confidence: {metrics1['confidence_score']:.4f}")
    print(f"  Escalation: {metrics1['escalation_required']}")
    print(f"  Persistence: {metrics1['persistence_status']}")
    assert metrics1["escalation_required"] == True, "Should escalate"
    assert metrics1["persistence_status"] == "permanent", "Should be permanent"
    
    # Test case 2: Low confidence, low alert -> no escalate, transient
    data2 = {"data_quality": 0.3}
    alert_score2 = 0.2
    metrics2 = calculate_confidence_metrics(data2, alert_score2)
    print(f"\nTest 2 - Low alert (0.2), low quality (0.3):")
    print(f"  Confidence: {metrics2['confidence_score']:.4f}")
    print(f"  Escalation: {metrics2['escalation_required']}")
    print(f"  Persistence: {metrics2['persistence_status']}")
    assert metrics2["escalation_required"] == False, "Should not escalate"
    assert metrics2["persistence_status"] == "transient", "Should be transient"
    
    # Test case 3: Critical alert (>= 0.9) -> always escalate
    data3 = {"data_quality": 0.4}
    alert_score3 = 0.92
    metrics3 = calculate_confidence_metrics(data3, alert_score3)
    print(f"\nTest 3 - Critical alert (0.92), medium quality (0.4):")
    print(f"  Confidence: {metrics3['confidence_score']:.4f}")
    print(f"  Escalation: {metrics3['escalation_required']}")
    print(f"  Persistence: {metrics3['persistence_status']}")
    assert metrics3["escalation_required"] == True, "Critical should always escalate"
    
    print("\n✓ All confidence metrics tests passed!\n")


def test_explanation_generation():
    """Test explanation generation"""
    print("=" * 60)
    print("TEST: Explanation Generation")
    print("=" * 60)
    
    data = {"anomaly_level": 0.8, "risk_factor": 0.7, "urgency": 0.9}
    alert_score = 0.8
    severity = "CRITICAL"
    
    explanation = generate_explanation(alert_score, severity, data)
    print(f"Generated explanation:\n{explanation}\n")
    
    assert len(explanation) > 0, "Explanation should not be empty"
    assert "0.80" in explanation, "Should include alert score"
    assert "CRITICAL" in explanation, "Should include severity"
    assert "Immediate action required" in explanation, "Should include critical guidance"
    
    print("✓ Explanation generation test passed!\n")


def test_determinism():
    """Test that all functions are deterministic"""
    print("=" * 60)
    print("TEST: Determinism")
    print("=" * 60)
    
    data = {"anomaly_level": 0.65, "risk_factor": 0.55, "urgency": 0.7, "data_quality": 0.75}
    
    # Run calculations multiple times
    scores = [calculate_alert_score(data) for _ in range(5)]
    print(f"Alert scores (5 runs): {scores}")
    assert len(set(scores)) == 1, "Alert score should be deterministic"
    
    alert_score = scores[0]
    severities = [classify_with_metadata(alert_score)["severity"] for _ in range(5)]
    print(f"Severities (5 runs): {severities}")
    assert len(set(severities)) == 1, "Severity should be deterministic"
    
    metrics = [calculate_confidence_metrics(data, alert_score) for _ in range(5)]
    confidence_scores = [m["confidence_score"] for m in metrics]
    print(f"Confidence scores (5 runs): {confidence_scores}")
    assert len(set(confidence_scores)) == 1, "Confidence should be deterministic"
    
    print("✓ All functions are deterministic!\n")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("BUSINESS LOGIC SERVICE TESTS")
    print("=" * 60 + "\n")
    
    try:
        test_alert_score_calculation()
        test_severity_classification()
        test_confidence_metrics()
        test_explanation_generation()
        test_determinism()
        
        print("=" * 60)
        print("ALL TESTS PASSED! ✓")
        print("=" * 60)
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
