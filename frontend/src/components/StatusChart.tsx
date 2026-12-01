import React from 'react'
import type { StatusDistribution } from '../types/dashboard'

interface StatusChartProps {
  distribution: StatusDistribution[]
  total: number
}

export const StatusChart: React.FC<StatusChartProps> = ({ distribution, total }) => {
  // SVG Donut calculation
  const radius = 64
  const circumference = 2 * Math.PI * radius

  // Pre-calculate segments with cumulative stroke offsets in a pure manner
  const segments = distribution.reduce<
    Array<StatusDistribution & { strokeDasharray: string; strokeDashoffset: number; cumulativeOffset: number }>
  >((acc, item) => {
    const prevOffset = acc.length > 0 ? acc[acc.length - 1].cumulativeOffset : 0
    const fraction = total > 0 ? item.count / total : 0
    const strokeDasharray = `${fraction * circumference} ${circumference}`
    const strokeDashoffset = -prevOffset
    const cumulativeOffset = prevOffset + fraction * circumference

    acc.push({
      ...item,
      strokeDasharray,
      strokeDashoffset,
      cumulativeOffset,
    })
    return acc
  }, [])

  // Calculate active conversion rate (Interviews + Assessments + Offers) / total
  const activeCount = distribution
    .filter((d) => d.status === 'Interview' || d.status === 'Assessment' || d.status === 'Offer')
    .reduce((acc, curr) => acc + curr.count, 0)

  const activeResponseRate = total > 0 ? Math.round((activeCount / total) * 100) : 0

  return (
    <div className="status-chart-card">
      <div className="chart-header">
        <div>
          <h3>Pipeline Health</h3>
          <p>Application stages & conversion rate</p>
        </div>
        <span className="chart-badge">Live Stages</span>
      </div>

      <div className="chart-content">
        {/* SVG Donut Visualizer */}
        <div className="donut-wrapper">
          <svg className="donut-svg" viewBox="0 0 160 160" width="140" height="140">
            {/* Background ring */}
            <circle
              cx="80"
              cy="80"
              r={radius}
              fill="transparent"
              stroke="#1e293b"
              strokeWidth="18"
            />
            {/* Slices */}
            {segments.map((item) => (
              <circle
                key={item.status}
                cx="80"
                cy="80"
                r={radius}
                fill="transparent"
                stroke={item.color}
                strokeWidth="18"
                strokeDasharray={item.strokeDasharray}
                strokeDashoffset={item.strokeDashoffset}
                strokeLinecap="round"
                className="donut-segment"
              />
            ))}
          </svg>
          <div className="donut-center-text">
            <span className="donut-total">{total}</span>
            <span className="donut-label">Apps</span>
          </div>
        </div>

        {/* Breakdown Legend */}
        <div className="chart-legend">
          {distribution.map((item) => {
            const percentage = total > 0 ? Math.round((item.count / total) * 100) : 0
            return (
              <div key={item.status} className="legend-row">
                <div className="legend-info">
                  <span
                    className="legend-dot"
                    style={{ backgroundColor: item.color }}
                  ></span>
                  <span className="legend-name">{item.status}</span>
                </div>
                <div className="legend-stats">
                  <span className="legend-count">{item.count}</span>
                  <span className="legend-pct">({percentage}%)</span>
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* Mini Conversion Funnel progress strip */}
      <div className="funnel-strip">
        <div className="funnel-label">
          <span>Active Pipeline Progression</span>
          <strong>{activeResponseRate}% Active Response Rate</strong>
        </div>
        <div className="funnel-bar">
          <div
            className="funnel-progress"
            style={{ width: `${Math.min(activeResponseRate, 100)}%` }}
            title={`${activeResponseRate}% of applications converted to interview, assessment, or offer`}
          ></div>
        </div>
      </div>
    </div>
  )
}
