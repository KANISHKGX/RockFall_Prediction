"""
Full Pipeline Test: Raw Mine Input → Simulation → XAI MVP
"""
import requests
import json
import sys


# Configuration
SIMULATION_URL = "http://localhost:8002/api/v1/simulation/simulate"
XAI_URL = "http://localhost:8002/api/v1/xai/from-simulation"

# Raw Mine Input
RAW_INPUT = {
    "current_rainfall": 30,
    "rainfall_increase_percent": 30,
    "current_displacement": 4,
    "blast_intensity_change": 10,
    "pore_pressure": 18,
    "slope_angle": 50,
    "rainfall_duration_hours": 12
}


def main():
    print("=" * 80)
    print("FULL PIPELINE TEST")
    print("=" * 80)
    
    # STEP 1: Call Simulation Service
    print("\n[1] Calling Simulation Service...")
    print(f"URL: {SIMULATION_URL}")
    
    try:
        sim_response = requests.post(SIMULATION_URL, json=RAW_INPUT, timeout=30)
        sim_response.raise_for_status()
        simulation_output = sim_response.json()
        
        print("\n--- SIMULATION OUTPUT ---")
        print(json.dumps(simulation_output, indent=2))
        
    except requests.exceptions.ConnectionError:
        print(f"❌ ERROR: Cannot connect to simulation service at {SIMULATION_URL}")
        print("   Ensure simulation server is running on port 8001")
        sys.exit(1)
    except Exception as e:
        print(f"❌ ERROR: Simulation request failed: {e}")
        sys.exit(1)
    
    # STEP 2: Call XAI MVP with Simulation Output
    print("\n[2] Calling XAI MVP...")
    print(f"URL: {XAI_URL}")
    
    xai_input = {
        "simulation_response": simulation_output
    }
    
    try:
        xai_response = requests.post(XAI_URL, json=xai_input, timeout=30)
        xai_response.raise_for_status()
        xai_output = xai_response.json()
        
        print("\n--- XAI FINAL OUTPUT ---")
        print(json.dumps(xai_output, indent=2))
        
    except requests.exceptions.ConnectionError:
        print(f"❌ ERROR: Cannot connect to XAI service at {XAI_URL}")
        print("   Ensure XAI MVP server is running on port 8002")
        sys.exit(1)
    except Exception as e:
        print(f"❌ ERROR: XAI request failed: {e}")
        sys.exit(1)
    
    print("\n" + "=" * 80)
    print("✅ PIPELINE TEST COMPLETED SUCCESSFULLY")
    print("=" * 80)


if __name__ == "__main__":
    main()
