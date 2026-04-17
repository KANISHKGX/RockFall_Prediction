"""
Integration Adapter - Wraps simulation output into XAI input envelope
"""
from datetime import datetime
from typing import Dict, Any, Optional
import uuid


def wrap_simulation_into_xai_envelope(
    simulation_json: Dict[str, Any],
    site_id: Optional[str] = None,
    location: Optional[Dict[str, float]] = None,
    user_id: Optional[str] = None,
    session_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Wrap simulation output into XAI Phase 6 input envelope
    
    This function adds the required metadata envelope around raw simulation output
    without modifying the simulation data itself.
    
    Args:
        simulation_json: Raw simulation output from /simulate endpoint
        site_id: Optional site identifier (default: "unknown")
        location: Optional location dict with lat/lon/alt (default: normalized 0.5)
        user_id: Optional user identifier (default: "simulation_engine")
        session_id: Optional session identifier (default: generated from timestamp)
        
    Returns:
        dict: Complete XAI input envelope with metadata and data sections
        
    Example:
        >>> sim_output = {"failure_probability": 0.08, ...}
        >>> xai_input = wrap_simulation_into_xai_envelope(sim_output)
        >>> # Ready to send to POST /api/v1/xai/analyze
    """
    
    # Generate unique request ID
    request_id = f"sim-{uuid.uuid4()}"
    
    # Generate ISO 8601 timestamp
    timestamp = datetime.utcnow().isoformat() + "Z"
    
    # Default location (normalized coordinates)
    default_location = {
        "latitude": 0.5,
        "longitude": 0.5,
        "altitude": 0.5
    }
    
    # Construct metadata envelope
    metadata = {
        "timestamp": timestamp,
        "request_id": request_id,
        "version": "1.0",
        "context": {
            "user_id": user_id or "simulation_engine",
            "session_id": session_id or f"session-{int(datetime.utcnow().timestamp())}",
            "device_type": "whatif_simulation_engine",
            "location": location or default_location
        }
    }
    
    # Wrap simulation output in envelope
    xai_envelope = {
        "metadata": metadata,
        "data": simulation_json  # Direct insertion - no transformation
    }
    
    return xai_envelope
