import { useState, useEffect } from 'react'
import './App.css'
import Dashboard from './components/Dashboard'
import LiveMonitoring from './components/LiveMonitoring'
import WhatIfSimulation from './components/WhatIfSimulation'
import Explainability from './components/Explainability'
import AlertCenter from './components/AlertCenter'
import HistoricalAnalysis from './components/HistoricalAnalysis'
import SystemHealth from './components/SystemHealth'
import AuditLogs from './components/AuditLogs'

function App() {
  const [activeTab, setActiveTab] = useState('dashboard')
  const [backendStatus, setBackendStatus] = useState('Checking...')

  useEffect(() => {
    // Check backend health on mount
    checkBackendHealth()
    // Check every 30 seconds
    const interval = setInterval(checkBackendHealth, 30000)
    return () => clearInterval(interval)
  }, [])

  const checkBackendHealth = async () => {
    try {
      const response = await fetch('http://localhost:8002/api/v1/health')
      if (response.ok) {
        setBackendStatus('✅ Online')
      } else {
        setBackendStatus('⚠️ Degraded')
      }
    } catch (error) {
      setBackendStatus('❌ Offline')
    }
  }

  const renderContent = () => {
    switch (activeTab) {
      case 'dashboard':
        return <Dashboard />
      case 'live-monitoring':
        return <LiveMonitoring />
      case 'what-if':
        return <WhatIfSimulation />
      case 'explainability':
        return <Explainability />
      case 'alerts':
        return <AlertCenter />
      case 'historical':
        return <HistoricalAnalysis />
      case 'health':
        return <SystemHealth />
      case 'audit':
        return <AuditLogs />
      default:
        return <Dashboard />
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>🏔️ XAI MVP - Mine Slope Stability Analysis</h1>
        <p>Explainable AI for Predictive Mine Safety</p>
      </header>

      <div className="app-container">
        <nav className="app-nav">
          <h3 className="nav-title">NAVIGATION</h3>
          
          <button 
            className={activeTab === 'dashboard' ? 'nav-btn active' : 'nav-btn'}
            onClick={() => setActiveTab('dashboard')}
          >
            <span className="nav-icon">📊</span>
            <span className="nav-text">Dashboard</span>
          </button>

          <button 
            className={activeTab === 'live-monitoring' ? 'nav-btn active' : 'nav-btn'}
            onClick={() => setActiveTab('live-monitoring')}
          >
            <span className="nav-icon">📡</span>
            <span className="nav-text">Live Monitoring</span>
          </button>

          <button 
            className={activeTab === 'what-if' ? 'nav-btn active' : 'nav-btn'}
            onClick={() => setActiveTab('what-if')}
          >
            <span className="nav-icon">⚡</span>
            <span className="nav-text">What-If Simulation</span>
          </button>

          <button 
            className={activeTab === 'explainability' ? 'nav-btn active' : 'nav-btn'}
            onClick={() => setActiveTab('explainability')}
          >
            <span className="nav-icon">🧠</span>
            <span className="nav-text">Explainability</span>
          </button>

          <button 
            className={activeTab === 'alerts' ? 'nav-btn active' : 'nav-btn'}
            onClick={() => setActiveTab('alerts')}
          >
            <span className="nav-icon">🔔</span>
            <span className="nav-text">Alert Center</span>
          </button>

          <button 
            className={activeTab === 'historical' ? 'nav-btn active' : 'nav-btn'}
            onClick={() => setActiveTab('historical')}
          >
            <span className="nav-icon">📈</span>
            <span className="nav-text">Historical Analysis</span>
          </button>

          <button 
            className={activeTab === 'health' ? 'nav-btn active' : 'nav-btn'}
            onClick={() => setActiveTab('health')}
          >
            <span className="nav-icon">💚</span>
            <span className="nav-text">System Health</span>
          </button>

          <button 
            className={activeTab === 'audit' ? 'nav-btn active' : 'nav-btn'}
            onClick={() => setActiveTab('audit')}
          >
            <span className="nav-icon">📋</span>
            <span className="nav-text">Audit Logs</span>
          </button>
        </nav>

        <main className="app-main">
          {renderContent()}
        </main>
      </div>

      <footer className="app-footer">
        <p>XAI MVP v1.0 | Backend: <span id="backend-status">{backendStatus}</span></p>
      </footer>
    </div>
  )
}

export default App
