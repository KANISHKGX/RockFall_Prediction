import { useState, useEffect } from 'react'
import './SystemHealth.css'

function SystemHealth() {
  const [health, setHealth] = useState({
    backend: 'checking',
    simulation: 'checking',
    database: 'not-configured'
  })

  useEffect(() => {
    checkHealth()
  }, [])

  const checkHealth = async () => {
    // Check backend
    try {
      const response = await fetch('http://localhost:8002/api/v1/health')
      setHealth(prev => ({ ...prev, backend: response.ok ? 'healthy' : 'unhealthy' }))
    } catch {
      setHealth(prev => ({ ...prev, backend: 'unhealthy' }))
    }

    // Check simulation (now integrated into backend)
    try {
      const response = await fetch('http://localhost:8002/api/v1/simulation/simulate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          current_rainfall: 30,
          rainfall_increase_percent: 30,
          current_displacement: 4,
          blast_intensity_change: 10,
          pore_pressure: 18,
          slope_angle: 50,
          rainfall_duration_hours: 12
        })
      })
      setHealth(prev => ({ ...prev, simulation: response.ok ? 'healthy' : 'unhealthy' }))
    } catch {
      setHealth(prev => ({ ...prev, simulation: 'unhealthy' }))
    }
  }

  const getStatusIcon = (status) => {
    switch (status) {
      case 'healthy': return '✅'
      case 'unhealthy': return '❌'
      case 'checking': return '⏳'
      case 'not-configured': return '⚙️'
      default: return '❓'
    }
  }

  const getStatusText = (status) => {
    switch (status) {
      case 'healthy': return 'Healthy'
      case 'unhealthy': return 'Unhealthy'
      case 'checking': return 'Checking...'
      case 'not-configured': return 'Not Configured'
      default: return 'Unknown'
    }
  }

  return (
    <div className="system-health">
      <div className="component-header">
        <h2>💚 System Health</h2>
        <p>Monitor system components status</p>
      </div>

      <div className="health-grid">
        <div className="health-card">
          <div className="health-icon">{getStatusIcon(health.backend)}</div>
          <h3>XAI Backend</h3>
          <p className={`health-status status-${health.backend}`}>
            {getStatusText(health.backend)}
          </p>
          <span className="health-url">http://localhost:8002</span>
        </div>

        <div className="health-card">
          <div className="health-icon">{getStatusIcon(health.simulation)}</div>
          <h3>Simulation Engine</h3>
          <p className={`health-status status-${health.simulation}`}>
            {getStatusText(health.simulation)}
          </p>
          <span className="health-url">Integrated (port 8002)</span>
        </div>

        <div className="health-card">
          <div className="health-icon">{getStatusIcon(health.database)}</div>
          <h3>PostgreSQL Database</h3>
          <p className={`health-status status-${health.database}`}>
            {getStatusText(health.database)}
          </p>
          <span className="health-url">Coming Soon</span>
        </div>
      </div>

      <button className="btn btn-primary" onClick={checkHealth}>
        🔄 Refresh Status
      </button>
    </div>
  )
}

export default SystemHealth
