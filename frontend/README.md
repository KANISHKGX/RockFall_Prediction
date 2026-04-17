# XAI MVP Frontend

React-based frontend for the XAI MVP (Explainable AI for Mine Slope Stability Analysis).

## Features

### 1. 📊 Dashboard
- Overview of system statistics
- Recent analyses summary
- Quick access to key metrics

### 2. 📡 Live Monitoring
- Real-time slope stability monitoring
- Live sensor data visualization
- Multi-site monitoring support

### 3. ⚡ What-If Simulation
- Interactive scenario simulation
- Adjust parameters and see impact
- Full integration with simulation engine and XAI analysis

### 4. 🧠 Explainability
- Understand AI decision-making
- View dominant instability drivers
- Forecast trend analysis
- Human-readable explanations

### 5. 🔔 Alert Center
- Active alerts monitoring
- Alert severity classification
- Alert history and status tracking

### 6. 📈 Historical Analysis
- View historical risk assessments
- Trend analysis over time
- Site-specific historical data

### 7. 💚 System Health
- Monitor backend services
- Check simulation engine status
- Database connectivity status

### 8. 📋 Audit Logs
- View system audit trail
- Request/response logging
- Performance metrics

## Getting Started

### Prerequisites
- Node.js 18+ installed
- Backend running on port 8002
- Simulation engine running on port 8001

### Installation

```bash
# Install dependencies
npm install
```

### Development

```bash
# Start development server
npm run dev
```

The frontend will be available at `http://localhost:3000`

### Build for Production

```bash
# Build for production
npm run build

# Preview production build
npm run preview
```

## Backend Integration

The frontend integrates with:
- **XAI Backend**: `http://localhost:8002/api/v1`
- **Simulation Engine**: `http://localhost:8001`

### API Endpoints Used

1. `GET /api/v1/health` - Backend health check
2. `POST /api/v1/xai/analyze` - Direct XAI analysis
3. `POST /api/v1/xai/from-simulation` - Simulation + XAI analysis
4. `POST /simulate` - What-If simulation (port 8001)

## Technology Stack

- **React 19.2.0** - UI framework
- **Vite 7.3.1** - Build tool and dev server
- **React Compiler** - Automatic optimization
- **CSS3** - Styling (no external CSS frameworks)

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── Dashboard.jsx
│   │   ├── LiveMonitoring.jsx
│   │   ├── WhatIfSimulation.jsx
│   │   ├── Explainability.jsx
│   │   ├── AlertCenter.jsx
│   │   ├── HistoricalAnalysis.jsx
│   │   ├── SystemHealth.jsx
│   │   └── AuditLogs.jsx
│   ├── App.jsx
│   ├── App.css
│   ├── main.jsx
│   └── index.css
├── public/
├── package.json
└── vite.config.js
```

## Features Status

| Feature | Status | Notes |
|---------|--------|-------|
| Dashboard | ✅ Complete | Fully functional |
| Live Monitoring | ✅ Complete | Ready for sensor integration |
| What-If Simulation | ✅ Complete | Full backend integration |
| Explainability | ✅ Complete | Shows AI decision factors |
| Alert Center | ✅ Complete | Mock data (DB pending) |
| Historical Analysis | ⚠️ Partial | Awaiting PostgreSQL integration |
| System Health | ✅ Complete | Real-time health checks |
| Audit Logs | ⚠️ Partial | Awaiting PostgreSQL integration |

## Future Enhancements

- Real-time WebSocket updates for live monitoring
- Interactive charts and graphs (Chart.js/Recharts)
- Export functionality (PDF/CSV)
- User authentication and authorization
- Dark mode support
- Mobile responsive improvements
- Advanced filtering and search
- Notification system

## Development Notes

- All components use functional components with hooks
- State management is local (no Redux/Context needed yet)
- CSS is modular per component
- Backend calls use native fetch API
- Error handling implemented for all API calls

## Troubleshooting

### Backend Connection Issues
- Ensure backend is running on port 8002
- Check CORS configuration in backend
- Verify network connectivity

### Simulation Engine Issues
- Ensure simulation engine is running on port 8001
- Check simulation input parameters
- Verify simulation endpoint availability

### Build Issues
- Clear node_modules and reinstall: `rm -rf node_modules && npm install`
- Clear Vite cache: `rm -rf node_modules/.vite`
- Update dependencies: `npm update`

## License

Part of XAI MVP project - Internal use only
