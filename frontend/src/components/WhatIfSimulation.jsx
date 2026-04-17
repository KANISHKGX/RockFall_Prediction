import { useState } from 'react'
import './WhatIfSimulation.css'
import RockfallAnimation from './RockfallAnimation'

function WhatIfSimulation() {
  const [formData, setFormData] = useState({
    current_rainfall: 30,
    rainfall_increase_percent: 30,
    current_displacement: 4,
    blast_intensity_change: 10,
    pore_pressure: 18,
    slope_angle: 50,
    rainfall_duration_hours: 12
  })
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [showAnimation, setShowAnimation] = useState(false)
  const [isAnimationPlaying, setIsAnimationPlaying] = useState(false)

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: parseFloat(e.target.value)
    })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    setShowAnimation(true)
    setIsAnimationPlaying(false)

    try {
      // Step 1: Call simulation (now integrated into main backend)
      const simResponse = await fetch('http://localhost:8002/api/v1/simulation/simulate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
      })

      if (!simResponse.ok) throw new Error('Simulation failed')
      const simData = await simResponse.json()

      // Step 2: Call XAI analysis
      const xaiResponse = await fetch('http://localhost:8002/api/v1/xai/from-simulation', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ simulation_response: simData })
      })

      if (!xaiResponse.ok) throw new Error('XAI analysis failed')
      const xaiData = await xaiResponse.json()

      setResult(xaiData)
      
      // Start animation after results are ready
      setTimeout(() => {
        setIsAnimationPlaying(true)
      }, 500)
    } catch (err) {
      setError(err.message)
      setShowAnimation(false)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="what-if-simulation">
      <div className="component-header">
        <h2>⚡ What-If Simulation</h2>
        <p>Simulate different scenarios and analyze their impact</p>
      </div>

      <form onSubmit={handleSubmit} className="simulation-form">
        <div className="form-grid">
          <div className="form-group">
            <label className="form-label">Current Rainfall (mm)</label>
            <input
              type="number"
              name="current_rainfall"
              className="form-input"
              value={formData.current_rainfall}
              onChange={handleChange}
              step="0.1"
              style={{ color: '#1f2937', fontWeight: '600' }}
            />
          </div>

          <div className="form-group">
            <label className="form-label">Rainfall Increase (%)</label>
            <input
              type="number"
              name="rainfall_increase_percent"
              className="form-input"
              value={formData.rainfall_increase_percent}
              onChange={handleChange}
              step="0.1"
              style={{ color: '#1f2937', fontWeight: '600' }}
            />
          </div>

          <div className="form-group">
            <label className="form-label">Current Displacement (mm)</label>
            <input
              type="number"
              name="current_displacement"
              className="form-input"
              value={formData.current_displacement}
              onChange={handleChange}
              step="0.1"
              style={{ color: '#1f2937', fontWeight: '600' }}
            />
          </div>

          <div className="form-group">
            <label className="form-label">Blast Intensity Change</label>
            <input
              type="number"
              name="blast_intensity_change"
              className="form-input"
              value={formData.blast_intensity_change}
              onChange={handleChange}
              step="0.1"
              style={{ color: '#1f2937', fontWeight: '600' }}
            />
          </div>

          <div className="form-group">
            <label className="form-label">Pore Pressure (kPa)</label>
            <input
              type="number"
              name="pore_pressure"
              className="form-input"
              value={formData.pore_pressure}
              onChange={handleChange}
              step="0.1"
              style={{ color: '#1f2937', fontWeight: '600' }}
            />
          </div>

          <div className="form-group">
            <label className="form-label">Slope Angle (degrees)</label>
            <input
              type="number"
              name="slope_angle"
              className="form-input"
              value={formData.slope_angle}
              onChange={handleChange}
              step="0.1"
              style={{ color: '#1f2937', fontWeight: '600' }}
            />
          </div>

          <div className="form-group">
            <label className="form-label">Rainfall Duration (hours)</label>
            <input
              type="number"
              name="rainfall_duration_hours"
              className="form-input"
              value={formData.rainfall_duration_hours}
              onChange={handleChange}
              step="0.1"
              style={{ color: '#1f2937', fontWeight: '600' }}
            />
          </div>
        </div>

        <button type="submit" className="btn btn-primary" disabled={loading}>
          {loading ? 'Running Simulation...' : '🚀 Run Simulation'}
        </button>
      </form>

      {error && (
        <div className="error">
          <span className="error-icon">❌</span>
          <span>{error}</span>
        </div>
      )}

      {result && (
        <div className="simulation-results">
          <h3>Simulation Results</h3>
          <div className="results-grid">
            <div className="result-card">
              <h4>Risk Level</h4>
              <p className={`risk-${result.result.interpreted_risk_level.toLowerCase()}`}>
                {result.result.interpreted_risk_level}
              </p>
            </div>

            <div className="result-card">
              <h4>Stability Assessment</h4>
              <p>{result.result.stability_assessment}</p>
            </div>

            <div className="result-card">
              <h4>Confidence Score</h4>
              <p>{(result.result.confidence_score * 100).toFixed(1)}%</p>
            </div>

            <div className="result-card">
              <h4>Recommended Action</h4>
              <p>{result.result.recommended_action}</p>
            </div>
          </div>

          <div className="explanation-box">
            <h4>Explanation</h4>
            <p>{result.result.explanation}</p>
          </div>
        </div>
      )}

      {showAnimation && (
        <RockfallAnimation 
          parameters={formData}
          isPlaying={isAnimationPlaying}
          onReset={() => {
            setIsAnimationPlaying(false)
            setShowAnimation(false)
          }}
        />
      )}
    </div>
  )
}

export default WhatIfSimulation
