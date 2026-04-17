import { useState } from 'react'
import './Explainability.css'

function Explainability() {
  const [sampleData] = useState({
    dominant_drivers: [
      { factor: 'slope_angle', importance: 0.166, contribution: 55.2 },
      { factor: 'rainfall', importance: 0.067, contribution: 22.4 },
      { factor: 'pore_pressure', importance: 0.067, contribution: 22.4 }
    ],
    forecast_trend: {
      direction: 'Increasing Risk',
      slope: 0.0546
    },
    explanation: 'Failure probability of 0.0080 indicates LOW risk level. Mean FOS of 1.82 suggests Stable stability. Standard deviation of 0.066 indicates Moderate Variability. Risk category: Low. Continue routine monitoring.'
  })

  return (
    <div className="explainability">
      <div className="component-header">
        <h2>🧠 Explainability</h2>
        <p>Understanding AI decisions and risk factors</p>
      </div>

      <div className="card">
        <h3 className="card-header">Dominant Instability Drivers</h3>
        <div className="drivers-list">
          {sampleData.dominant_drivers.map((driver, index) => (
            <div key={index} className="driver-item">
              <div className="driver-info">
                <span className="driver-name">{driver.factor}</span>
                <span className="driver-contribution">{driver.contribution.toFixed(1)}%</span>
              </div>
              <div className="driver-bar">
                <div 
                  className="driver-bar-fill" 
                  style={{ width: `${driver.contribution}%` }}
                ></div>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="card">
        <h3 className="card-header">Forecast Trend Analysis</h3>
        <div className="trend-info">
          <div className="trend-item">
            <span className="trend-label">Trend Direction:</span>
            <span className="trend-value">{sampleData.forecast_trend.direction}</span>
          </div>
          <div className="trend-item">
            <span className="trend-label">Slope:</span>
            <span className="trend-value">{sampleData.forecast_trend.slope.toFixed(4)}</span>
          </div>
        </div>
      </div>

      <div className="card">
        <h3 className="card-header">AI Explanation</h3>
        <p className="explanation-text">{sampleData.explanation}</p>
      </div>

      <div className="info">
        <span className="info-icon">ℹ️</span>
        <span>Explainability features help understand how the AI model makes decisions and which factors contribute most to risk assessments.</span>
      </div>
    </div>
  )
}

export default Explainability
