"""
Test error handling middleware
Run with: py test_error_handling.py
"""
import requests
import json

BASE_URL = "http://localhost:8002/api/v1"


def test_validation_error():
    """Test 400 validation error"""
    print("=" * 60)
    print("TEST: Validation Error (400)")
    print("=" * 60)
    
    # Missing required field
    payload = {
        "metadata": {
            "timestamp": "2026-02-19T10:30:00Z",
            "request_id": "test-validation-001",
            "version": "1.0",
            "context": {
                "user_id": "user-001",
                "session_id": "session-abc",
                "device_type": "mobile"
                # Missing location field
            }
        },
        "data": {}
    }
    
    response = requests.post(f"{BASE_URL}/xai/analyze", json=payload)
    print(f"Status Code: {response.status_code}")
    
    data = response.json()
    print(f"Success: {data['status']['success']}")
    print(f"Error: {data['status']['error']}")
    print(f"Request ID: {data['meta']['request_id']}")
    
    assert response.status_code == 400, "Should return 400"
    assert data['status']['success'] == False, "Success should be False"
    assert data['result'] is None, "Result should be None"
    assert data['context'] is None, "Context should be None"
    assert "request_id" in data['meta'], "Should have request_id"
    
    print("✓ Validation error test passed!\n")


def test_unhandled_exception():
    """Test 500 unhandled exception"""
    print("=" * 60)
    print("TEST: Unhandled Exception (500)")
    print("=" * 60)
    
    response = requests.get(f"{BASE_URL}/test-error")
    print(f"Status Code: {response.status_code}")
    
    data = response.json()
    print(f"Success: {data['status']['success']}")
    print(f"Error: {data['status']['error']}")
    print(f"Request ID: {data['meta']['request_id']}")
    
    assert response.status_code == 500, "Should return 500"
    assert data['status']['success'] == False, "Success should be False"
    assert data['result'] is None, "Result should be None"
    assert data['context'] is None, "Context should be None"
    assert "Internal server error" in data['status']['error'], "Should have generic error message"
    
    print("✓ Unhandled exception test passed!\n")


def test_successful_request():
    """Test 200 successful request"""
    print("=" * 60)
    print("TEST: Successful Request (200)")
    print("=" * 60)
    
    payload = {
        "metadata": {
            "timestamp": "2026-02-19T10:30:00Z",
            "request_id": "test-success-001",
            "version": "1.0",
            "context": {
                "user_id": "user-001",
                "session_id": "session-abc",
                "device_type": "mobile",
                "location": {
                    "latitude": 0.5,
                    "longitude": 0.75,
                    "altitude": 0.3
                }
            }
        },
        "data": {
            "anomaly_level": 0.8,
            "risk_factor": 0.7,
            "urgency": 0.9,
            "data_quality": 0.85
        }
    }
    
    response = requests.post(f"{BASE_URL}/xai/analyze", json=payload)
    print(f"Status Code: {response.status_code}")
    
    data = response.json()
    print(f"Success: {data['status']['success']}")
    print(f"Severity: {data['result']['severity']}")
    print(f"Request ID: {data['meta']['request_id']}")
    
    assert response.status_code == 200, "Should return 200"
    assert data['status']['success'] == True, "Success should be True"
    assert data['result'] is not None, "Result should not be None"
    assert data['context'] is not None, "Context should not be None"
    assert data['status']['error'] is None, "Error should be None"
    
    print("✓ Successful request test passed!\n")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("ERROR HANDLING MIDDLEWARE TESTS")
    print("=" * 60 + "\n")
    
    try:
        test_validation_error()
        test_unhandled_exception()
        test_successful_request()
        
        print("=" * 60)
        print("ALL ERROR HANDLING TESTS PASSED! ✓")
        print("=" * 60)
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
