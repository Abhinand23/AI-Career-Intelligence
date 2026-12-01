import React, { useEffect, useState } from 'react'
import { applicationApi } from '../services/api'

interface WelcomeBannerProps {
  interviewCount?: number
  assessmentCount?: number
}

export const WelcomeBanner: React.FC<WelcomeBannerProps> = ({
  interviewCount = 0,
  assessmentCount = 0,
}) => {
  const [backendOnline, setBackendOnline] = useState<boolean | null>(null)

  useEffect(() => {
    // Ping backend /api/health using the centralized API service
    applicationApi
      .checkHealth()
      .then((data) => {
        if (data.status === 'running') setBackendOnline(true)
      })
      .catch(() => {
        setBackendOnline(false)
      })
  }, [])

  return (
    <div className="welcome-banner">
      <div className="banner-content">
        <div className="banner-badge">Live Full-Stack Mode • Phase 5</div>
        <h2>Welcome back, Faazil! 👋</h2>
        <p>
          You currently have{' '}
          <strong>{interviewCount} interview{interviewCount === 1 ? '' : 's'}</strong>{' '}
          and{' '}
          <strong>{assessmentCount} assessment{assessmentCount === 1 ? '' : 's'}</strong>{' '}
          in your active pipeline.
        </p>
      </div>

      <div className="banner-actions">
        {/* Live Backend Connection Indicator */}
        <div className="backend-indicator">
          <span
            className={`indicator-dot ${
              backendOnline === true
                ? 'dot-online'
                : backendOnline === false
                ? 'dot-offline'
                : 'dot-checking'
            }`}
          ></span>
          <span className="indicator-text">
            {backendOnline === true
              ? 'FastAPI & SQLite Connected'
              : backendOnline === false
              ? 'Backend API Offline (Port 8000)'
              : 'Checking API...'}
          </span>
        </div>
      </div>
    </div>
  )
}
