import { useState, useEffect } from 'react'
import './HistoricalAnalysis.css'

function HistoricalAnalysis() {
  const [siteId, setSiteId] = useState('site-a')
  const [historicalData, setHistoricalData] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchHistoricalData(siteId)
  }, [siteId])

  const fetchHistoricalData = async (site) => {
    try {
      setLoading(true)
      setError(null)
      
      const response = await fetch(`http://localhost:8002/api/v1/historical/${site}`)
      
      if (!response.ok) {
        throw new Error('Failed to fetch historical data')
      }
      
      const data = await response.json()
      setHistoricalData(data)
    } catch (err) {
      console.error('Error fetching historical data:', err)
      setError('Failed to load historical data')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
        <p className="loading-text">Loading historical data...</p>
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
    <div className="historical-analysis">
      <div className="component-header">
        <h2>📈 Historical Analysis</h2>
        <p>View historical trends and patterns (Last 30 days)</p>
      </div>

      <div className="form-group">
        <label className="form-label">Select Site:</label>
        <select 
          className="form-select"
          value={siteId}
          onChange={(e) => setSiteId(e.target.value)}
          style={{ color: '#1f2937', fontWeight: '600' }}
        >
          <option value="site-a" style={{ color: '#1f2937', fontWeight: '500' }}>Site A - North Slope</option>
          <option value="site-b" style={{ color: '#1f2937', fontWeight: '500' }}>Site B - East Slope</option>
          <option value="site-c" style={{ color: '#1f2937', fontWeight: '500' }}>Site C - West Slope</option>
        </select>
      </div>

      <div className="historical-table">
        <table>
          <thead>
            <tr>
              <th>Date</th>
              <th>Risk Level</th>
              <th>Mean FOS</th>
              <th>Failure Probability</th>
              <th>Confidence</th>
            </tr>
          </thead>
          <tbody>
            {historicalData.map((record, index) => (
              <tr key={index}>
                <td>{record.date}</td>
                <td>
                  <span className={`risk-badge risk-${record.risk.toLowerCase()}`}>
                    {record.risk}
                  </span>
                </td>
                <td>{record.fos.toFixed(2)}</td>
                <td>{(record.failure_probability * 100).toFixed(2)}%</td>
                <td>{(record.confidence * 100).toFixed(1)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="info">
        <span className="info-icon">ℹ️</span>
        <span>Showing last 30 days of historical data. Full database integration coming soon.</span>
      </div>
    </div>
  )
}

export default HistoricalAnalysis
