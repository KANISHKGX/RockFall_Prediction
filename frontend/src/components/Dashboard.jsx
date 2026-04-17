import { useState, useEffect } from 'react'
import './Dashboard.css'

function Dashboard() {
  const [stats, setStats] = useState(null)
  const [recentAnalyses, setRecentAnalyses] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchDashboardData()
    
    // Auto-refresh every 30 seconds
    const interval = setInterval(() => {
      fetchDashboardData()
    }, 30000)
    
    return () => clearInterval(interval)
  }, [])

  const fetchDashboardData = async () => {
    try {
      setLoading(true)
      setError(null)
      
      // Fetch stats and recent analyses in parallel
      const [statsResponse, analysesResponse] = await Promise.all([
        fetch('http://localhost:8002/api/v1/dashboard/stats'),
        fetch('http://localhost:8002/api/v1/dashboard/recent-analyses')
      ])
      
      if (!statsResponse.ok || !analysesResponse.ok) {
        throw new Error('Failed to fetch dashboard data')
      }
      
      const statsData = await statsResponse.json()
      const analysesData = await analysesResponse.json()
      
      setStats(statsData)
      setRecentAnalyses(analysesData)
    } catch (err) {
      console.error('Error fetching dashboard data:', err)
      setError('Failed to load dashboard data')
    } finally {
      setLoading(false)
    }
  }

  const getRiskColor = (risk) => {
    switch (risk) {
      case 'LOW': return '#10b981'
      case 'MODERATE': return '#f59e0b'
      case 'HIGH': return '#ef4444'
      default: return '#6b7280'
    }
  }

  if (loading && !stats) {
    return (
      <div className="loading">
        <div className="spinner"></div>
        <p className="loading-text">Loading dashboard...</p>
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
    <div className="dashboard">
      <div className="component-header">
        <h2>📊 Dashboard</h2>
        <p>Overview of mine slope stability monitoring system</p>
      </div>

      {stats && (
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-icon">📈</div>
            <div className="stat-content">
              <h3>{stats.totalAnalyses}</h3>
              <p>Total Analyses</p>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon">⚠️</div>
            <div className="stat-content">
              <h3>{stats.highRiskSites}</h3>
              <p>High Risk Sites</p>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon">🔔</div>
            <div className="stat-content">
              <h3>{stats.activeAlerts}</h3>
              <p>Active Alerts</p>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon">💚</div>
            <div className="stat-content">
              <h3>{stats.systemUptime}</h3>
              <p>System Uptime</p>
            </div>
          </div>
        </div>
      )}

      <div className="recent-analyses">
        <h3>Recent Analyses</h3>
        <div className="analyses-table">
          <table>
            <thead>
              <tr>
                <th>Site</th>
                <th>Risk Level</th>
                <th>Failure Probability</th>
                <th>Mean FOS</th>
                <th>Confidence</th>
                <th>Timestamp</th>
              </tr>
            </thead>
            <tbody>
              {recentAnalyses.map(analysis => (
                <tr key={analysis.id}>
                  <td>{analysis.site}</td>
                  <td>
                    <span 
                      className="risk-badge" 
                      style={{ backgroundColor: getRiskColor(analysis.risk) }}
                    >
                      {analysis.risk}
                    </span>
                  </td>
                  <td>{(analysis.failure_probability * 100).toFixed(2)}%</td>
                  <td>{analysis.mean_fos.toFixed(2)}</td>
                  <td>{(analysis.confidence * 100).toFixed(1)}%</td>
                  <td>{analysis.timestamp}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="info">
        <span className="info-icon">ℹ️</span>
        <span>Dashboard auto-refreshes every 30 seconds</span>
      </div>
    </div>
  )
}

export default Dashboard
