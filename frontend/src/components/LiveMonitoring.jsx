import { useState, useEffect } from 'react'
import './LiveMonitoring.css'

function LiveMonitoring() {
  const [selectedSite, setSelectedSite] = useState('site-a')
  const [liveData, setLiveData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const sites = [
    { id: 'site-a', name: 'Site A - North Slope' },
    { id: 'site-b', name: 'Site B - East Slope' },
    { id: 'site-c', name: 'Site C - West Slope' }
  ]

  const fetchLiveData = async (siteId) => {
    try {
      setLoading(true)
      setError(null)
      const response = await fetch(`http://localhost:8002/api/v1/monitoring/live/${siteId}`)
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }
      
      const data = await response.json()
      setLiveData(data)
    } catch (err) {
      console.error('Error fetching live data:', err)
      setError('Failed to fetch live monitoring data')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchLiveData(selectedSite)
    
    // Auto-refresh every 5 seconds
    const interval = setInterval(() => {
      fetchLiveData(selectedSite)
    }, 5000)
    
    return () => clearInterval(interval)
  }, [selectedSite])

  const getRiskClass = (riskLevel) => {
    switch (riskLevel) {
      case 'LOW': return 'risk-low'
      case 'MODERATE': return 'risk-moderate'
      case 'HIGH': return 'risk-high'
      default: return ''
    }
  }

  if (loading && !liveData) {
    return (
      <div className="loading">
        <div className="spinner"></div>
        <p className="loading-text">Loading live monitoring data...</p>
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
    <div className="live-monitoring">
      <div className="component-header">
        <h2>📡 Live Monitoring</h2>
        <p>Real-time slope stability monitoring</p>
      </div>

      <div className="site-selector">
        <label className="form-label">Select Site:</label>
        <select 
          value={selectedSite}
          onChange={(e) => setSelectedSite(e.target.value)}
          style={{ color: '#1f2937', fontWeight: '600' }}
        >
          {sites.map(site => (
            <option key={site.id} value={site.id} style={{ color: '#1f2937', fontWeight: '500' }}>
              {site.name}
            </option>
          ))}
        </select>
      </div>

      {liveData && (
        <>
          <div className="live-metrics">
            <div className="metric-card">
              <h4>Failure Probability</h4>
              <p className={`metric-value ${getRiskClass(liveData.risk_level)}`}>
                {(liveData.failure_probability * 100).toFixed(2)}%
              </p>
            </div>

            <div className="metric-card">
              <h4>Mean FOS</h4>
              <p className="metric-value">{liveData.mean_fos.toFixed(2)}</p>
            </div>

            <div className="metric-card">
              <h4>Risk Level</h4>
              <p className={`metric-value ${getRiskClass(liveData.risk_level)}`}>
                {liveData.risk_level}
              </p>
            </div>

            <div className="metric-card">
              <h4>Stability</h4>
              <p className="metric-value">{liveData.stability}</p>
            </div>

            <div className="metric-card">
              <h4>Confidence Score</h4>
              <p className="metric-value">{(liveData.confidence * 100).toFixed(1)}%</p>
            </div>

            <div className="metric-card">
              <h4>Active Sensors</h4>
              <p className="metric-value small">{liveData.sensors_active}</p>
            </div>

            <div className="metric-card">
              <h4>Data Quality</h4>
              <p className="metric-value small">{liveData.data_quality}</p>
            </div>

            <div className="metric-card">
              <h4>Last Update</h4>
              <p className="metric-value small">
                {new Date(liveData.last_update).toLocaleTimeString()}
              </p>
            </div>
          </div>

          <div className="info">
            <span className="info-icon">ℹ️</span>
            <span>Live data updates every 5 seconds. Auto-refresh enabled.</span>
          </div>
        </>
      )}
    </div>
  )
}

export default LiveMonitoring
