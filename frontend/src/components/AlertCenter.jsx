import { useState, useEffect } from 'react'
import './AlertCenter.css'

function AlertCenter() {
  const [alerts, setAlerts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchAlerts()
    
    // Auto-refresh every 30 seconds
    const interval = setInterval(() => {
      fetchAlerts()
    }, 30000)
    
    return () => clearInterval(interval)
  }, [])

  const fetchAlerts = async () => {
    try {
      setLoading(true)
      setError(null)
      
      const response = await fetch('http://localhost:8002/api/v1/alerts')
      
      if (!response.ok) {
        throw new Error('Failed to fetch alerts')
      }
      
      const data = await response.json()
      setAlerts(data)
    } catch (err) {
      console.error('Error fetching alerts:', err)
      setError('Failed to load alerts')
    } finally {
      setLoading(false)
    }
  }

  const getSeverityClass = (severity) => {
    return `alert-${severity.toLowerCase()}`
  }

  if (loading && alerts.length === 0) {
    return (
      <div className="loading">
        <div className="spinner"></div>
        <p className="loading-text">Loading alerts...</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="error">
        <span className="error-icon">⚠️</span>
        <p>{error}</p>
      </div>
    )
  }

  return (
    <div className="alert-center">
      <div className="component-header">
        <h2>🔔 Alert Center</h2>
        <p>Monitor and manage system alerts</p>
      </div>

      <div className="alerts-list">
        {alerts.map(alert => (
          <div key={alert.id} className={`alert-item ${getSeverityClass(alert.severity)}`}>
            <div className="alert-header">
              <span className="alert-severity">{alert.severity}</span>
              <span className="alert-status">{alert.status}</span>
            </div>
            <div className="alert-body">
              <h4>{alert.site}</h4>
              <p>{alert.message}</p>
              <p style={{ fontSize: '0.9rem', color: '#6b7280', marginTop: '8px' }}>
                FOS: {alert.mean_fos.toFixed(2)} | Failure Probability: {(alert.failure_probability * 100).toFixed(2)}%
              </p>
              <span className="alert-timestamp">{alert.timestamp}</span>
            </div>
          </div>
        ))}
      </div>

      <div className="info">
        <span className="info-icon">ℹ️</span>
        <span>Alerts auto-refresh every 30 seconds</span>
      </div>
    </div>
  )
}

export default AlertCenter
