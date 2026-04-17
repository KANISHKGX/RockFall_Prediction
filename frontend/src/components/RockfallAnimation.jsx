import { useEffect, useRef, useState } from 'react'
import './RockfallAnimation.css'

function RockfallAnimation({ parameters, isPlaying, onReset }) {
  const canvasRef = useRef(null)
  const animationRef = useRef(null)
  const [rockPosition, setRockPosition] = useState({ x: 100, y: 100 })
  const [rockVelocity, setRockVelocity] = useState({ vx: 0, vy: 0 })
  const [rockSpeed, setRockSpeed] = useState(0)
  const [rockAcceleration, setRockAcceleration] = useState(0)
  const [rockRotation, setRockRotation] = useState(0)
  const [status, setStatus] = useState('Stopped')
  const [particles, setParticles] = useState([])
  const [bounceCount, setBounceCount] = useState(0)
  const [distanceTraveled, setDistanceTraveled] = useState(0)

  // Physics constants
  const GRAVITY = 9.81
  const PIXELS_PER_METER = 8
  const TIME_SCALE = 0.016 // 60 FPS
  const ROCK_RADIUS = 12
  const BOUNCE_DAMPING = 0.7
  const ROTATION_SPEED = 0.15

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return

    const ctx = canvas.getContext('2d')
    const width = canvas.width
    const height = canvas.height

    // Calculate slope parameters
    const slopeAngle = parameters.slope_angle || 35
    const slopeRadians = (slopeAngle * Math.PI) / 180
    const rainfall = parameters.current_rainfall || 30
    const porePressure = parameters.pore_pressure || 18
    const blastIntensity = parameters.blast_intensity_change || 0

    // Terrain generation
    const generateTerrain = () => {
      const terrainPoints = []
      const startX = 100
      const startY = 100
      const slopeLength = 700
      
      // Generate rough terrain with noise
      for (let i = 0; i <= 100; i++) {
        const progress = i / 100
        const baseX = startX + slopeLength * progress * Math.cos(slopeRadians)
        const baseY = startY + slopeLength * progress * Math.sin(slopeRadians)
        
        // Add roughness based on blast intensity
        const roughness = (blastIntensity / 20) * 15
        const noise = (Math.sin(i * 0.5) + Math.cos(i * 0.3)) * roughness
        
        terrainPoints.push({
          x: baseX,
          y: baseY + noise
        })
      }
      
      return terrainPoints
    }

    const terrainPoints = generateTerrain()

    // Get terrain height at x position
    const getTerrainY = (x) => {
      for (let i = 0; i < terrainPoints.length - 1; i++) {
        if (x >= terrainPoints[i].x && x <= terrainPoints[i + 1].x) {
          const t = (x - terrainPoints[i].x) / (terrainPoints[i + 1].x - terrainPoints[i].x)
          return terrainPoints[i].y + t * (terrainPoints[i + 1].y - terrainPoints[i].y)
        }
      }
      return terrainPoints[terrainPoints.length - 1].y
    }

    // Get terrain angle at x position
    const getTerrainAngle = (x) => {
      for (let i = 0; i < terrainPoints.length - 1; i++) {
        if (x >= terrainPoints[i].x && x <= terrainPoints[i + 1].x) {
          const dx = terrainPoints[i + 1].x - terrainPoints[i].x
          const dy = terrainPoints[i + 1].y - terrainPoints[i].y
          return Math.atan2(dy, dx)
        }
      }
      return slopeRadians
    }

    // Draw realistic terrain with shading
    const drawTerrain = () => {
      // Sky gradient
      const skyGradient = ctx.createLinearGradient(0, 0, 0, height)
      skyGradient.addColorStop(0, '#1a2332')
      skyGradient.addColorStop(1, '#2d3748')
      ctx.fillStyle = skyGradient
      ctx.fillRect(0, 0, width, height)

      // Draw rain if rainfall > 0
      if (rainfall > 20) {
        ctx.strokeStyle = `rgba(173, 216, 230, ${Math.min(rainfall / 100, 0.5)})`
        ctx.lineWidth = 1
        for (let i = 0; i < rainfall / 2; i++) {
          const x = Math.random() * width
          const y = Math.random() * height
          ctx.beginPath()
          ctx.moveTo(x, y)
          ctx.lineTo(x - 2, y + 10)
          ctx.stroke()
        }
      }

      // Draw slope with gradient and texture
      ctx.beginPath()
      ctx.moveTo(terrainPoints[0].x, terrainPoints[0].y)
      
      for (let i = 1; i < terrainPoints.length; i++) {
        ctx.lineTo(terrainPoints[i].x, terrainPoints[i].y)
      }
      
      ctx.lineTo(terrainPoints[terrainPoints.length - 1].x, height)
      ctx.lineTo(terrainPoints[0].x, height)
      ctx.closePath()
      
      // Slope gradient based on moisture
      const slopeGradient = ctx.createLinearGradient(0, 100, 0, height)
      const wetness = (rainfall + porePressure) / 150
      slopeGradient.addColorStop(0, `rgb(${90 - wetness * 20}, ${80 - wetness * 15}, ${70 - wetness * 10})`)
      slopeGradient.addColorStop(1, `rgb(${60 - wetness * 20}, ${55 - wetness * 15}, ${50 - wetness * 10})`)
      ctx.fillStyle = slopeGradient
      ctx.fill()

      // Add texture to slope
      ctx.strokeStyle = 'rgba(100, 100, 100, 0.3)'
      ctx.lineWidth = 1
      for (let i = 0; i < terrainPoints.length - 1; i++) {
        if (i % 3 === 0) {
          ctx.beginPath()
          ctx.moveTo(terrainPoints[i].x, terrainPoints[i].y)
          ctx.lineTo(terrainPoints[i].x + 5, terrainPoints[i].y + 5)
          ctx.stroke()
        }
      }

      // Draw slope outline
      ctx.beginPath()
      ctx.moveTo(terrainPoints[0].x, terrainPoints[0].y)
      for (let i = 1; i < terrainPoints.length; i++) {
        ctx.lineTo(terrainPoints[i].x, terrainPoints[i].y)
      }
      ctx.strokeStyle = '#4a5568'
      ctx.lineWidth = 3
      ctx.stroke()

      // Draw rock source with glow
      ctx.shadowBlur = 15
      ctx.shadowColor = '#48bb78'
      ctx.beginPath()
      ctx.arc(100, 100, 10, 0, 2 * Math.PI)
      ctx.fillStyle = '#48bb78'
      ctx.fill()
      ctx.shadowBlur = 0
      
      ctx.strokeStyle = '#38a169'
      ctx.lineWidth = 3
      ctx.stroke()

      // Label rock source
      ctx.fillStyle = '#e2e8f0'
      ctx.font = 'bold 14px Arial'
      ctx.fillText('🏔️ Rock Source', 115, 105)

      // Draw pit/impact zone at the end
      const pitX = terrainPoints[terrainPoints.length - 1].x - 150
      const pitY = getTerrainY(pitX)
      
      ctx.fillStyle = 'rgba(239, 68, 68, 0.2)'
      ctx.fillRect(pitX, pitY - 50, 150, 100)
      
      ctx.strokeStyle = '#f56565'
      ctx.setLineDash([10, 5])
      ctx.lineWidth = 3
      ctx.strokeRect(pitX, pitY - 50, 150, 100)
      ctx.setLineDash([])

      // Label pit
      ctx.fillStyle = '#fc8181'
      ctx.font = 'bold 14px Arial'
      ctx.fillText('⚠️ Impact Pit', pitX + 20, pitY - 60)

      return { terrainPoints, pitX, pitY }
    }

    // Draw realistic rock with 3D effect and rotation
    const drawRock = (x, y, rotation) => {
      ctx.save()
      ctx.translate(x, y)
      ctx.rotate(rotation)

      // Rock shadow
      ctx.shadowBlur = 10
      ctx.shadowColor = 'rgba(0, 0, 0, 0.5)'
      ctx.shadowOffsetX = 5
      ctx.shadowOffsetY = 5

      // Rock body with gradient
      const rockGradient = ctx.createRadialGradient(-3, -3, 2, 0, 0, ROCK_RADIUS)
      rockGradient.addColorStop(0, '#f6ad55')
      rockGradient.addColorStop(0.5, '#ed8936')
      rockGradient.addColorStop(1, '#c05621')
      
      ctx.beginPath()
      ctx.arc(0, 0, ROCK_RADIUS, 0, 2 * Math.PI)
      ctx.fillStyle = rockGradient
      ctx.fill()

      // Rock texture (cracks)
      ctx.shadowBlur = 0
      ctx.strokeStyle = '#9c4221'
      ctx.lineWidth = 2
      ctx.beginPath()
      ctx.moveTo(-5, -3)
      ctx.lineTo(3, 5)
      ctx.moveTo(5, -5)
      ctx.lineTo(-3, 3)
      ctx.stroke()

      // Rock outline
      ctx.strokeStyle = '#7c2d12'
      ctx.lineWidth = 2
      ctx.beginPath()
      ctx.arc(0, 0, ROCK_RADIUS, 0, 2 * Math.PI)
      ctx.stroke()

      ctx.restore()
    }

    // Draw dust particles
    const drawParticles = (particleList) => {
      particleList.forEach((particle, index) => {
        ctx.beginPath()
        ctx.arc(particle.x, particle.y, particle.size, 0, 2 * Math.PI)
        ctx.fillStyle = `rgba(139, 92, 46, ${particle.alpha})`
        ctx.fill()

        // Update particle
        particle.x += particle.vx
        particle.y += particle.vy
        particle.vy += 0.1 // gravity on particles
        particle.alpha -= 0.02
        particle.size *= 0.98

        // Remove dead particles
        if (particle.alpha <= 0 || particle.size < 0.5) {
          particleList.splice(index, 1)
        }
      })
    }

    // Create dust particles on bounce
    const createDustParticles = (x, y, count = 10) => {
      const newParticles = []
      for (let i = 0; i < count; i++) {
        newParticles.push({
          x: x + (Math.random() - 0.5) * 10,
          y: y + (Math.random() - 0.5) * 10,
          vx: (Math.random() - 0.5) * 3,
          vy: (Math.random() - 0.5) * 3 - 2,
          size: Math.random() * 4 + 2,
          alpha: 0.8
        })
      }
      setParticles(prev => [...prev, ...newParticles])
    }

    // Animation loop
    const animate = () => {
      const { terrainPoints, pitX, pitY } = drawTerrain()

      if (isPlaying && status !== 'Completed') {
        // Calculate friction based on parameters
        const baseFriction = 0.35
        const rainfallEffect = (rainfall / 100) * 0.25
        const pressureEffect = (porePressure / 50) * 0.15
        const friction = Math.max(0.05, baseFriction - rainfallEffect - pressureEffect)

        // Get current terrain properties
        const terrainY = getTerrainY(rockPosition.x)
        const terrainAngle = getTerrainAngle(rockPosition.x)

        // Check if rock is on slope
        const onSlope = Math.abs(rockPosition.y - terrainY) < ROCK_RADIUS + 5

        if (onSlope) {
          // Rock is on slope - apply slope physics
          const ax = GRAVITY * (Math.sin(terrainAngle) - friction * Math.cos(terrainAngle))
          const ay = 0

          // Update velocity
          const newVx = rockVelocity.vx + ax * TIME_SCALE
          const newVy = 0

          // Update position
          const newX = rockPosition.x + newVx * PIXELS_PER_METER * TIME_SCALE
          const newY = getTerrainY(newX)

          // Update rotation based on speed
          const newRotation = rockRotation + newVx * ROTATION_SPEED

          // Calculate speed
          const speed = Math.abs(newVx)
          setRockSpeed(speed)
          setRockAcceleration(Math.abs(ax))
          setRockRotation(newRotation)

          // Update distance
          const distance = Math.sqrt(Math.pow(newX - rockPosition.x, 2) + Math.pow(newY - rockPosition.y, 2))
          setDistanceTraveled(prev => prev + distance / PIXELS_PER_METER)

          // Check for bounce (terrain irregularity)
          if (Math.random() < 0.05 && speed > 2) {
            createDustParticles(newX, newY, 5)
            setBounceCount(prev => prev + 1)
          }

          // Check if reached pit
          if (newX >= pitX) {
            setStatus('Completed')
            createDustParticles(newX, newY, 30)
            setRockVelocity({ vx: 0, vy: 0 })
          } else {
            setRockPosition({ x: newX, y: newY })
            setRockVelocity({ vx: newVx, vy: newVy })
            setStatus('Running')
          }
        } else {
          // Rock is in air - apply gravity
          const newVx = rockVelocity.vx
          const newVy = rockVelocity.vy + GRAVITY * TIME_SCALE

          const newX = rockPosition.x + newVx * PIXELS_PER_METER * TIME_SCALE
          const newY = rockPosition.y + newVy * PIXELS_PER_METER * TIME_SCALE

          // Check if landed on slope
          const landingY = getTerrainY(newX)
          if (newY >= landingY) {
            // Bounce
            const bounceVy = -newVy * BOUNCE_DAMPING
            const bounceVx = newVx * 0.9
            
            setRockVelocity({ vx: bounceVx, vy: bounceVy })
            setRockPosition({ x: newX, y: landingY })
            createDustParticles(newX, landingY, 15)
            setBounceCount(prev => prev + 1)
          } else {
            setRockPosition({ x: newX, y: newY })
            setRockVelocity({ vx: newVx, vy: newVy })
          }

          const speed = Math.sqrt(newVx * newVx + newVy * newVy)
          setRockSpeed(speed)
          setRockRotation(prev => prev + speed * ROTATION_SPEED)
        }
      }

      // Draw particles
      drawParticles(particles)

      // Draw rock
      drawRock(rockPosition.x, rockPosition.y, rockRotation)

      // Draw info overlay
      ctx.fillStyle = 'rgba(0, 0, 0, 0.7)'
      ctx.fillRect(10, 10, 250, 90)
      ctx.strokeStyle = '#667eea'
      ctx.lineWidth = 2
      ctx.strokeRect(10, 10, 250, 90)

      ctx.fillStyle = '#e2e8f0'
      ctx.font = 'bold 14px Arial'
      ctx.fillText(`⚡ Speed: ${rockSpeed.toFixed(2)} m/s`, 20, 30)
      ctx.fillText(`📏 Distance: ${distanceTraveled.toFixed(1)} m`, 20, 50)
      ctx.fillText(`🎯 Bounces: ${bounceCount}`, 20, 70)
      ctx.fillText(`🌧️ Rainfall: ${rainfall}mm`, 20, 90)

      animationRef.current = requestAnimationFrame(animate)
    }

    animate()

    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current)
      }
    }
  }, [parameters, isPlaying, rockPosition, rockVelocity, rockSpeed, status, rockRotation, particles, bounceCount, distanceTraveled])

  const handleReset = () => {
    setRockPosition({ x: 100, y: 100 })
    setRockVelocity({ vx: 0, vy: 0 })
    setRockSpeed(0)
    setRockAcceleration(0)
    setRockRotation(0)
    setStatus('Stopped')
    setParticles([])
    setBounceCount(0)
    setDistanceTraveled(0)
    if (onReset) onReset()
  }

  return (
    <div className="rockfall-animation">
      <div className="animation-header">
        <h3>2D Terrain Simulation</h3>
        <div className="animation-controls">
          <button 
            className="btn-control btn-play" 
            onClick={() => setStatus('Running')}
            disabled={status === 'Running'}
          >
            ▶ Play
          </button>
          <button 
            className="btn-control btn-reset" 
            onClick={handleReset}
          >
            🔄 Reset
          </button>
        </div>
      </div>

      <canvas 
        ref={canvasRef} 
        width={1000} 
        height={500}
        className="simulation-canvas"
      />

      <div className="simulation-stats">
        <div className="stat-item">
          <span className="stat-label">⚡ Speed</span>
          <span className="stat-value">{rockSpeed.toFixed(2)} m/s</span>
        </div>
        <div className="stat-item">
          <span className="stat-label">📏 Distance</span>
          <span className="stat-value">{distanceTraveled.toFixed(1)} m</span>
        </div>
        <div className="stat-item">
          <span className="stat-label">🎯 Bounces</span>
          <span className="stat-value">{bounceCount}</span>
        </div>
        <div className="stat-item">
          <span className="stat-label">🔄 Rotation</span>
          <span className="stat-value">{(rockRotation * 57.3).toFixed(0)}°</span>
        </div>
        <div className="stat-item">
          <span className="stat-label">📍 Position</span>
          <span className="stat-value">({rockPosition.x.toFixed(0)}, {rockPosition.y.toFixed(0)})</span>
        </div>
        <div className="stat-item">
          <span className="stat-label">⚙️ Status</span>
          <span className={`stat-value status-${status.toLowerCase()}`}>
            {status === 'Running' ? '🟢' : status === 'Completed' ? '🔴' : '⚪'} {status}
          </span>
        </div>
      </div>
    </div>
  )
}

export default RockfallAnimation
