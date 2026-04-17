import { useState, useEffect } from 'react'
import './AuditLogs.css'

function AuditLogs() {
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [filter, setFilter] = useState('all')

  useEffect(() => {
    fetchAuditLogs()
    
    // Auto-refresh every 10 seconds
    const interval = setInterval(() => {
      fetchAuditLogs()
    }, 10000)
    
    return () => clearInterval(interval)
  }, [])

  const fetchAuditLogs = async () => {
    try {
      setLoading(true)
      setError(null)
      
      const response = await fetch('http://localhost:8002/api/v1/audit-logs')
      
      if (!response.ok) {
        throw new Error('Failed to fetch audit logs')
      }
      
      const data = await response.json()
      setLogs(data)
    } catch (err) {
      console.error('Error fetching audit logs:', err)
      setError('Failed to load audit logs')
    } finally {
      setLoading(false)
    }
  }

  const getStatusClass = (status) => {
    if (status >= 200 && status < 300) return 'status-success'
    if (status >= 400 && status < 500) return 'status-error'
    if (status >= 500) return 'status-critical'
    return 'status-info'
  }

  const filteredLogs = logs.filter(log => {
    if (filter === 'all') return true
    if (filter === 'success') return log.status >= 200 && log.status < 300
    if (filter === 'error') return log.status >= 400
    return true
  })

  if (loading && logs.length === 0) {
    return (
      <div className="loading">
        <div className="spinner"></div>
        <p className="loading-text">Loading audit logs...</p>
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
    <div className="audit-logs">
      <div className="component-header">
        <h2>📋 Audit Logs</h2>
        <p>View system audit trail and request logs (Last 50 requests)</p>
      </div>

      <div className="form-group" style={{ marginBottom: '20px' }}>
        <label className="form-label">Filter by Status:</label>
        <select 
          className="form-select"
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          style={{ color: '#1f2937', fontWeight: '600' }}
        >
          <option value="all" style={{ color: '#1f2937', fontWeight: '500' }}>All Requests</option>
          <option value="success" style={{ color: '#1f2937', fontWeight: '500' }}>Success Only</option>
          <option value="error" style={{ color: '#1f2937', fontWeight: '500' }}>Errors Only</option>
        </select>
      </div>

      <div className="logs-table">
        <table>
          <thead>
            <tr>
              <th>Request ID</th>
              <th>Endpoint</th>
              <th>Method</th>
              <th>Status</th>
              <th>Processing Time</th>
              <th>Timestamp</th>
            </tr>
          </thead>
          <tbody>
            {filteredLogs.map(log => (
              <tr key={log.id}>
                <td className="request-id">{log.request_id.substring(0, 36)}</td>
                <td>{log.endpoint}</td>
                <td><span className="method-badge">{log.method}</span></td>
                <td>
                  <span className={`status-badge ${getStatusClass(log.status)}`}>
                    {log.status}
                  </span>
                </td>
                <td>{log.processing_time}ms</td>
                <td>{log.timestamp}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="info">
        <span className="info-icon">ℹ️</span>
        <span>Logs auto-refresh every 10 seconds. Full database integration coming soon.</span>
      </div>
    </div>
  )
}

export default AuditLogs
