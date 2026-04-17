# XAI MVP Base Structure

A minimal FastAPI application providing the foundational structure for the XAI MVP project. This base includes versioned API routing, CORS middleware, structured logging, Universal Input/Output Envelopes, business logic services, error handling middleware, and edge case enforcement.

## Project Structure

```
xai_mvp/
├── app/
│   ├── __init__.py
│   ├── main.py                      # FastAPI application entry point
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py                # API v1 routes
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py               # Pydantic models (Input/Output Envelopes)
│   ├── services/
│   │   ├── __init__.py
│   │   ├── explanation_service.py   # Alert score calculation & explanations
│   │   ├── confidence_service.py    # Confidence & escalation logic
│   │   ├── severity_service.py      # Severity classification
│   │   └── edge_case_service.py     # Edge case handling
│   └── middleware/
│       ├── __init__.py
│       └── error_handlers.py        # Global error handling
├── requirements.txt                 # Python dependencies
└── README.md                       # This file
```

## Installation

1. Ensure Python 3.8+ is installed on your system

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

Start the application with the following command:

```bash
uvicorn app.main:app --reload --port 8002
```

The application will start on `http://localhost:8002` with hot reload enabled.

## API Endpoints

### Health Check

Test the health endpoint:

```bash
curl http://localhost:8002/api/v1/health
```

Expected response:
```json
{"status": "healthy"}
```

### XAI Analysis Endpoint

**Endpoint**: `POST /api/v1/xai/analyze`

**Description**: Analyzes input data and returns severity classification, confidence scores, and escalation decisions with edge case handling.

## Universal Input Envelope

All requests must follow the Universal Input Envelope format:

```json
{
  "metadata": {
    "timestamp": "2026-02-19T10:30:00Z",
    "request_id": "unique-request-id",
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
```

**Required Fields**:
- All numeric fields must be between 0.0 and 1.0
- `timestamp` must be ISO 8601 format
- `request_id` must be a non-empty string
- All location coordinates required (latitude, longitude, altitude)

## Universal Output Envelope

All responses follow the Universal Output Envelope format:

```json
{
  "meta": {
    "request_id": "unique-request-id",
    "timestamp": "2026-02-19T10:30:00Z",
    "source": "xai_mvp",
    "version": "1.0",
    "processing_time_ms": 5
  },
  "result": {
    "alert_score": 0.8,
    "severity": "CRITICAL",
    "confidence_score": 0.83,
    "explanation": "Alert score of 0.80 indicates CRITICAL severity...",
    "escalation_required": true,
    "persistence_status": "permanent"
  },
  "context": {
    "severity_metadata": {
      "priority": 1,
      "response_time": "immediate",
      "notification_level": "urgent"
    },
    "input_factors": {
      "anomaly_level": 0.8,
      "risk_factor": 0.7,
      "urgency": 0.9,
      "data_quality": 0.85
    }
  },
  "status": {
    "success": true,
    "error": null
  }
}
```

## Severity Levels

- **LOW**: alert_score < 0.4 (Priority 4, within 24 hours)
- **MEDIUM**: 0.4 ≤ alert_score < 0.6 (Priority 3, within 4 hours)
- **HIGH**: 0.6 ≤ alert_score < 0.8 (Priority 2, within 1 hour)
- **CRITICAL**: alert_score ≥ 0.8 (Priority 1, immediate)

## Edge Cases

The system handles explicit edge cases with special logic:

### Edge Case 1: Risk Probability = 0

When `risk_probability = 0.0`, severity is forced to **LOW** regardless of other factors.

**Example**:
```json
{
  "data": {
    "anomaly_level": 0.9,
    "risk_factor": 0.8,
    "urgency": 0.95,
    "risk_probability": 0.0
  }
}
```

**Result**: Severity = LOW (overridden), explanation includes edge case note.

### Edge Case 2: Risk Probability = 1

When `risk_probability = 1.0`, severity is forced to **CRITICAL** regardless of other factors.

**Example**:
```json
{
  "data": {
    "anomaly_level": 0.1,
    "risk_factor": 0.05,
    "urgency": 0.1,
    "risk_probability": 1.0
  }
}
```

**Result**: Severity = CRITICAL (overridden), explanation includes edge case note.

### Edge Case 3: Sensor Agreement = 0

When `sensor_agreement = 0.0`, confidence is forced to **0.1** (very low confidence).

**Example**:
```json
{
  "data": {
    "anomaly_level": 0.6,
    "risk_factor": 0.5,
    "urgency": 0.55,
    "sensor_agreement": 0.0
  }
}
```

**Result**: Confidence = 0.1 (overridden), explanation includes edge case note.

### Edge Case 4: High Risk + Low Confidence

When alert_score ≥ 0.7 AND confidence_score < 0.5, escalation is **forced to true** with a warning.

**Example**:
```json
{
  "data": {
    "anomaly_level": 0.85,
    "risk_factor": 0.75,
    "urgency": 0.9,
    "data_quality": 0.2
  }
}
```

**Result**: Escalation = true (forced), includes warning about low confidence, requires manual review.

## Business Logic

### Alert Score Calculation

Formula: `alert_score = (0.4 × anomaly_level) + (0.3 × risk_factor) + (0.3 × urgency)`

### Confidence Score Calculation

Formula: `confidence_score = (0.6 × data_quality) + (0.4 × alert_score)`

### Escalation Logic

- Escalate if `alert_score ≥ 0.7` AND `confidence_score ≥ 0.6`
- Escalate if `alert_score ≥ 0.9` (regardless of confidence)
- Escalate if high risk + low confidence edge case detected

### Persistence Status

- **permanent**: `alert_score ≥ 0.8` AND `confidence_score ≥ 0.7`
- **temporary**: `alert_score ≥ 0.5` AND `confidence_score ≥ 0.5`
- **transient**: otherwise

## Error Handling

All errors return structured responses with the Universal Output Envelope format:

### Validation Error (400)

```json
{
  "meta": {
    "request_id": "req-id",
    "timestamp": "2026-02-19T10:30:00Z",
    "source": "xai_mvp",
    "version": "1.0",
    "processing_time_ms": 0
  },
  "result": null,
  "context": null,
  "status": {
    "success": false,
    "error": "Validation failed: metadata -> context -> location: Field required"
  }
}
```

### Internal Server Error (500)

```json
{
  "status": {
    "success": false,
    "error": "Internal server error occurred. Please contact support."
  }
}
```

## Concurrency & Stateless Behavior

- All endpoints are **async** for concurrent request handling
- All business logic is **stateless** and **deterministic**
- Same inputs always produce same outputs
- No shared state between requests
- Thread-safe and suitable for horizontal scaling

## Testing

Run unit tests:

```bash
# Test business logic services
py test_services.py

# Test edge case handling
py test_edge_cases.py

# Test error handling
py test_error_handling.py
```

## Features

- **FastAPI Framework**: Modern, fast web framework for building APIs
- **Versioned Routing**: API endpoints under `/api/v1` prefix
- **Universal Envelopes**: Strict input/output validation with Pydantic
- **Business Logic**: Alert scoring, severity classification, confidence metrics
- **Edge Case Handling**: Explicit handling of boundary conditions
- **Error Handling**: Centralized middleware with structured error responses
- **CORS Enabled**: Cross-Origin Resource Sharing configured for all origins
- **Structured Logging**: Timestamped logs with level and message formatting
- **Async Support**: Concurrent request handling
- **Stateless Design**: Deterministic, thread-safe business logic

## API Documentation

Once running, FastAPI provides automatic interactive API documentation:

- Swagger UI: `http://localhost:8002/docs`
- ReDoc: `http://localhost:8002/redoc`

## Development

The application uses:
- **FastAPI** for the web framework
- **Uvicorn** as the ASGI server
- **Pydantic** for data validation
- **Python logging** for structured logging

All configuration is in `app/main.py` with routes defined in `app/api/routes.py`.
