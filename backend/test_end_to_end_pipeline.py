"""
End-to-End Pipeline Test
Tests the complete flow: Raw Mine Input → Simulation → XAI MVP → Phase 6 Output
"""
import requests
import json
import sys


# Configuration
SIMULATION_URL = "http://localhost:8002/api/v1/simulation/simulate"
XAI_URL = "http://localhost:8002/api/v1/xai/from-simulation"

# Test Input - Raw Mine Data
MINE_INPUT = {
    "current_rainfall": 30,
    "rainfall_increase_percent": 30,
    "current_displacement": 4,
    "blast_intensity_change": 10,
    "pore_pressure": 18,
    "slope_angle": 50,
    "rainfall_duration_hours": 12
}


def print_section(title):
    """Print a formatted section header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def print_json(data, indent=2):
    """Pretty print JSON data"""
    print(json.dumps(data, indent=indent))


def test_simulation_endpoint():
    """Step 1: Call simulation endpoint with mine input"""
    print_section("STEP 1: Calling Simulation Engine")
    print(f"URL: {SIMULATION_URL}")
    print(f"Input:")
    print_json(MINE_INPUT)
    
    try:
        response = requests.post(SIMULATION_URL, json=MINE_INPUT, timeout=30)
        response.raise_for_status()
        simulation_output = response.json()
        
        print_section("Simulation Output Received")
        print_json(simulation_output)
        
        return simulation_output
    
    except requests.exceptions.ConnectionError:
        print(f"\n❌ ERROR: Cannot connect to simulation service at {SIMULATION_URL}")
        print("   Make sure the simulation server is running on port 8001")
        sys.exit(1)
    
    except requests.exceptions.Timeout:
        print(f"\n❌ ERROR: Simulation request timed out")
        sys.exit(1)
    
    except requests.exceptions.HTTPError as e:
        print(f"\n❌ ERROR: Simulation endpoint returned error: {e}")
        print(f"   Response: {response.text}")
        sys.exit(1)
    
    except Exception as e:
        print(f"\n❌ ERROR: Unexpected error during simulation: {e}")
        sys.exit(1)


def test_xai_endpoint(simulation_output):
    """Step 2: Send simulation output to XAI MVP"""
    print_section("STEP 2: Calling XAI MVP with Simulation Output")
    print(f"URL: {XAI_URL}")
    
    # Wrap simulation output in expected format
    xai_input = {
        "simulation_response": simulation_output
    }
    
    print(f"Input (wrapped):")
    print_json(xai_input)
    
    try:
        response = requests.post(XAI_URL, json=xai_input, timeout=30)
        response.raise_for_status()
        xai_output = response.json()
        
        print_section("XAI Phase 6 Output Received")
        print_json(xai_output)
        
        return xai_output
    
    except requests.exceptions.ConnectionError:
        print(f"\n❌ ERROR: Cannot connect to XAI service at {XAI_URL}")
        print("   Make sure the XAI MVP server is running on port 8002")
        sys.exit(1)
    
    except requests.exceptions.Timeout:
        print(f"\n❌ ERROR: XAI request timed out")
        sys.exit(1)
    
    except requests.exceptions.HTTPError as e:
        print(f"\n❌ ERROR: XAI endpoint returned error: {e}")
        print(f"   Response: {response.text}")
        sys.exit(1)
    
    except Exception as e:
        print(f"\n❌ ERROR: Unexpected error during XAI processing: {e}")
        sys.exit(1)


def validate_phase6_output(xai_output):
    """Step 3: Validate Phase 6 output structure"""
    print_section("STEP 3: Validating Phase 6 Output Structure")
    
    required_fields = [
        "interpreted_risk_level",
        "stability_assessment",
        "uncertainty_assessment",
        "dominant_instability_drivers",
        "forecast_trend",
        "confidence_score",
        "recommended_action"
    ]
    
    # Check if output has result field
    if "result" not in xai_output:
        print("❌ ERROR: Missing 'result' field in XAI output")
        return False
    
    result = xai_output["result"]
    
    # Validate all required fields
    missing_fields = []
    for field in required_fields:
        if field not in result:
            missing_fields.append(field)
    
    if missing_fields:
        print(f"❌ ERROR: Missing required fields: {missing_fields}")
        return False
    
    print("✅ All Phase 6 fields present")
    
    # Print key interpretation results
    print("\n📊 Key Interpretation Results:")
    print(f"   Risk Level: {result['interpreted_risk_level']}")
    print(f"   Stability: {result['stability_assessment']}")
    print(f"   Uncertainty: {result['uncertainty_assessment']}")
    print(f"   Confidence Score: {result['confidence_score']:.4f}")
    print(f"   Recommended Action: {result['recommended_action']}")
    
    print(f"\n🔍 Dominant Instability Drivers:")
    for driver in result['dominant_instability_drivers']:
        print(f"   - {driver['factor']}: {driver['importance']:.3f} (contribution: {driver['normalized_contribution']:.2%})")
    
    print(f"\n📈 Forecast Trend:")
    print(f"   Direction: {result['forecast_trend']['trend_direction']}")
    print(f"   Slope: {result['forecast_trend']['slope']:.6f}")
    
    return True


def main():
    """Run the complete end-to-end pipeline test"""
    print_section("END-TO-END PIPELINE TEST")
    print("Testing: Raw Mine Input → Simulation → XAI MVP → Phase 6 Output")
    
    # Step 1: Call simulation
    simulation_output = test_simulation_endpoint()
    
    # Step 2: Call XAI with simulation output
    xai_output = test_xai_endpoint(simulation_output)
    
    # Step 3: Validate Phase 6 output
    is_valid = validate_phase6_output(xai_output)
    
    # Final summary
    print_section("TEST SUMMARY")
    if is_valid:
        print("✅ END-TO-END PIPELINE TEST PASSED")
        print("\nThe complete flow is working:")
        print("  1. ✅ Simulation engine processed mine input")
        print("  2. ✅ XAI MVP wrapped simulation output in envelope")
        print("  3. ✅ Phase 6 interpretation engine produced complete analysis")
        print("  4. ✅ All required fields present in output")
    else:
        print("❌ END-TO-END PIPELINE TEST FAILED")
        print("   Review the errors above")
        sys.exit(1)


if __name__ == "__main__":
    main()
