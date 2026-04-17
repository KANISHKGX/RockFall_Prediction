"""
Test edge case handling
Run with: py test_edge_cases.py
"""
from app.services.edge_case_service import (
    handle_risk_probability_edge_cases,
    handle_sensor_agreement_edge_case,
    handle_high_risk_low_confidence,
    apply_edge_case_logic
)


def test_risk_probability_zero():
    """Test risk_probability = 0 → severity LOW"""
    print("=" * 60)
    print("TEST: Risk Probability = 0")
    print("=" * 60)
    
    data = {"risk_probability": 0.0}
    is_edge, severity, value = handle_risk_probability_edge_cases(data)
    
    print(f"Is edge case: {is_edge}")
    print(f"Forced severity: {severity}")
    print(f"Risk probability: {value}")
    
    assert is_edge == True, "Should be edge case"
    assert severity == "LOW", "Should force LOW severity"
    assert value == 0.0, "Value should be 0.0"
    
    print("✓ Risk probability = 0 test passed!\n")


def test_risk_probability_one():
    """Test risk_probability = 1 → severity CRITICAL"""
    print("=" * 60)
    print("TEST: Risk Probability = 1")
    print("=" * 60)
    
    data = {"risk_probability": 1.0}
    is_edge, severity, value = handle_risk_probability_edge_cases(data)
    
    print(f"Is edge case: {is_edge}")
    print(f"Forced severity: {severity}")
    print(f"Risk probability: {value}")
    
    assert is_edge == True, "Should be edge case"
    assert severity == "CRITICAL", "Should force CRITICAL severity"
    assert value == 1.0, "Value should be 1.0"
    
    print("✓ Risk probability = 1 test passed!\n")


def test_sensor_agreement_zero():
    """Test sensor_agreement = 0 → very low confidence"""
    print("=" * 60)
    print("TEST: Sensor Agreement = 0")
    print("=" * 60)
    
    data = {"sensor_agreement": 0.0}
    is_edge, forced_confidence = handle_sensor_agreement_edge_case(data)
    
    print(f"Is edge case: {is_edge}")
    print(f"Forced confidence: {forced_confidence}")
    
    assert is_edge == True, "Should be edge case"
    assert forced_confidence == 0.1, "Should force confidence to 0.1"
    
    print("✓ Sensor agreement = 0 test passed!\n")


def test_high_risk_low_confidence():
    """Test high risk + low confidence → escalate with warning"""
    print("=" * 60)
    print("TEST: High Risk + Low Confidence")
    print("=" * 60)
    
    # High risk (0.8), low confidence (0.3)
    is_edge, metadata = handle_high_risk_low_confidence(0.8, 0.3, False)
    
    print(f"Is edge case: {is_edge}")
    print(f"Escalation override: {metadata['escalation_override']}")
    print(f"Warning: {metadata['warning']}")
    
    assert is_edge == True, "Should be edge case"
    assert metadata["escalation_override"] == True, "Should force escalation"
    assert metadata["requires_manual_review"] == True, "Should require manual review"
    
    print("✓ High risk + low confidence test passed!\n")


def test_apply_edge_case_logic_comprehensive():
    """Test comprehensive edge case application"""
    print("=" * 60)
    print("TEST: Comprehensive Edge Case Logic")
    print("=" * 60)
    
    # Test 1: Risk probability = 0
    data1 = {"risk_probability": 0.0, "anomaly_level": 0.8}
    result1 = apply_edge_case_logic(data1, 0.8, "CRITICAL", 0.7, True)
    print(f"Test 1 - risk_probability=0:")
    print(f"  Severity: {result1['severity']} (should be LOW)")
    print(f"  Edge case applied: {result1['edge_case_applied']}")
    assert result1["severity"] == "LOW", "Should override to LOW"
    assert result1["edge_case_applied"] == True, "Should mark edge case"
    
    # Test 2: Risk probability = 1
    data2 = {"risk_probability": 1.0, "anomaly_level": 0.2}
    result2 = apply_edge_case_logic(data2, 0.2, "LOW", 0.3, False)
    print(f"\nTest 2 - risk_probability=1:")
    print(f"  Severity: {result2['severity']} (should be CRITICAL)")
    print(f"  Edge case applied: {result2['edge_case_applied']}")
    assert result2["severity"] == "CRITICAL", "Should override to CRITICAL"
    assert result2["edge_case_applied"] == True, "Should mark edge case"
    
    # Test 3: Sensor agreement = 0
    data3 = {"sensor_agreement": 0.0}
    result3 = apply_edge_case_logic(data3, 0.5, "MEDIUM", 0.6, False)
    print(f"\nTest 3 - sensor_agreement=0:")
    print(f"  Confidence: {result3['confidence_score']} (should be 0.1)")
    print(f"  Edge case applied: {result3['edge_case_applied']}")
    assert result3["confidence_score"] == 0.1, "Should override confidence to 0.1"
    assert result3["edge_case_applied"] == True, "Should mark edge case"
    
    # Test 4: High risk + low confidence
    data4 = {}
    result4 = apply_edge_case_logic(data4, 0.8, "CRITICAL", 0.3, False)
    print(f"\nTest 4 - high risk + low confidence:")
    print(f"  Escalation: {result4['escalation_required']} (should be True)")
    print(f"  Edge case applied: {result4['edge_case_applied']}")
    assert result4["escalation_required"] == True, "Should force escalation"
    assert result4["edge_case_applied"] == True, "Should mark edge case"
    
    # Test 5: No edge cases
    data5 = {}
    result5 = apply_edge_case_logic(data5, 0.5, "MEDIUM", 0.6, False)
    print(f"\nTest 5 - no edge cases:")
    print(f"  Edge case applied: {result5['edge_case_applied']} (should be False)")
    assert result5["edge_case_applied"] == False, "Should not mark edge case"
    
    print("\n✓ Comprehensive edge case logic test passed!\n")


def test_stateless_behavior():
    """Test that edge case logic is stateless"""
    print("=" * 60)
    print("TEST: Stateless Behavior")
    print("=" * 60)
    
    data = {"risk_probability": 0.0}
    
    # Run same input multiple times
    results = []
    for i in range(5):
        result = apply_edge_case_logic(data, 0.8, "CRITICAL", 0.7, True)
        results.append(result["severity"])
    
    print(f"Results from 5 runs: {results}")
    assert len(set(results)) == 1, "All results should be identical"
    assert results[0] == "LOW", "Should consistently return LOW"
    
    print("✓ Stateless behavior verified!\n")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("EDGE CASE HANDLING TESTS")
    print("=" * 60 + "\n")
    
    try:
        test_risk_probability_zero()
        test_risk_probability_one()
        test_sensor_agreement_zero()
        test_high_risk_low_confidence()
        test_apply_edge_case_logic_comprehensive()
        test_stateless_behavior()
        
        print("=" * 60)
        print("ALL EDGE CASE TESTS PASSED! ✓")
        print("=" * 60)
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
