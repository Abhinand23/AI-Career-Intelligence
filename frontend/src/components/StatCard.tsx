import React from 'react'

interface StatCardProps {
  title: string
  value: number
  icon: string
  subtitle: string
  trend: string
  colorTheme: 'blue' | 'purple' | 'amber' | 'emerald'
}

export const StatCard: React.FC<StatCardProps> = ({
  title,
  value,
  icon,
  subtitle,
  trend,
  colorTheme,
}) => {
  return (
    <div className={`stat-card stat-theme-${colorTheme}`}>
      <div className="stat-card-top">
        <div className="stat-icon-wrapper">
          <span className="stat-icon">{icon}</span>
        </div>
        <span className="stat-trend-tag">{trend}</span>
      </div>

      <div className="stat-card-bottom">
        <div className="stat-number">{value}</div>
        <h3 className="stat-title">{title}</h3>
        <p className="stat-subtitle">{subtitle}</p>
      </div>
    </div>
  )
}
