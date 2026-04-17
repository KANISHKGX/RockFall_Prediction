"""
Configuration settings for XAI MVP
"""
import os
from typing import Optional


class Settings:
    """Application settings"""
    
    # XAI MVP Settings
    XAI_VERSION: str = "1.0"
    XAI_SOURCE: str = "xai_mvp"
    
    # Simulation Engine Settings
    SIMULATION_BASE_URL: str = os.getenv(
        "SIMULATION_BASE_URL",
        "http://localhost:8002"  # Now integrated into main backend
    )
    SIMULATION_ENDPOINT: str = "/api/v1/simulation/simulate"
    SIMULATION_TIMEOUT: int = int(os.getenv("SIMULATION_TIMEOUT", "30"))
    
    @property
    def simulation_url(self) -> str:
        """Get full simulation endpoint URL"""
        return f"{self.SIMULATION_BASE_URL}{self.SIMULATION_ENDPOINT}"


# Global settings instance
settings = Settings()
