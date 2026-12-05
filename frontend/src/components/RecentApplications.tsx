import React, { useState } from 'react'
import type { Application, ApplicationStatus } from '../types/dashboard'

interface RecentApplicationsProps {
  applications: Application[]
  isLoading: boolean
  error: string | null
  searchQuery: string
  onOpenAddModal: () => void
  onViewApplication: (app: Application) => void
  onDeleteApplication: (id: number) => Promise<void>
  onRetry: () => void
}

const getStatusBadgeClass = (status: ApplicationStatus): string => {
  switch (status) {
    case 'Offer':
      return 'badge-offer'
    case 'Interview':
      return 'badge-interview'
    case 'Assessment':
      return 'badge-assessment'
    case 'Screening':
      return 'badge-screening'
    case 'Applied':
      return 'badge-applied'
    case 'Rejected':
      return 'badge-rejected'
    default:
      return 'badge-applied'
  }
}

const getCompanyInitial = (name: string): string => {
  return (name || '?').charAt(0).toUpperCase()
}

export const RecentApplications: React.FC<RecentApplicationsProps> = ({
  applications,
  isLoading,
  error,
  searchQuery,
  onOpenAddModal,
  onViewApplication,
  onDeleteApplication,
  onRetry,
}) => {
  const [selectedFilter, setSelectedFilter] = useState<string>('All')

  // Filter applications based on selected filter and search query
  const filteredApps = applications.filter((app) => {
    const matchesFilter =
      selectedFilter === 'All' || app.status === selectedFilter
    const q = searchQuery.toLowerCase().trim()
    const matchesSearch =
      !q ||
      app.company_name.toLowerCase().includes(q) ||
      app.job_role.toLowerCase().includes(q) ||
      app.status.toLowerCase().includes(q) ||
      (app.location && app.location.toLowerCase().includes(q))

    return matchesFilter && matchesSearch
  })

  const filterOptions = [
    'All',
    'Applied',
    'Assessment',
    'Interview',
    'Offer',
    'Rejected',
  ]

  const handleDeleteClick = async (app: Application) => {
    const confirmed = window.confirm(
      `Delete application for ${app.company_name} (${app.job_role})?`
    )
    if (confirmed) {
      await onDeleteApplication(app.id)
    }
  }

  return (
    <div className="recent-apps-card">
      {/* Table Header and Filters */}
      <div className="recent-apps-header">
        <div>
          <h3>Recent Applications</h3>
          <p className="section-desc">
            Directly synced with your PostgreSQL database
          </p>
        </div>

        <div className="filter-pills">
          {filterOptions.map((opt) => (
            <button
              key={opt}
              type="button"
              className={`filter-pill-btn ${selectedFilter === opt ? 'active' : ''}`}
              onClick={() => setSelectedFilter(opt)}
            >
              {opt}
            </button>
          ))}
        </div>
      </div>

      {/* Backend Error State Banner */}
      {error && (
        <div className="alert alert-warning" style={{ margin: '0.5rem 0' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span>⚠️ {error}</span>
            <button
              type="button"
              className="refresh-btn"
              onClick={onRetry}
              style={{ marginLeft: '1rem' }}
            >
              Retry Connection
            </button>
          </div>
        </div>
      )}

      {/* Applications Table */}
      <div className="table-responsive">
        <table className="apps-table">
          <thead>
            <tr>
              <th>Company</th>
              <th>Job Role</th>
              <th>Applied Date</th>
              <th>Location & Type</th>
              <th>Status</th>
              <th className="text-right">Actions</th>
            </tr>
          </thead>
          <tbody>
            {isLoading ? (
              /* Loading State */
              <tr>
                <td colSpan={6} className="empty-state-cell">
                  <div className="empty-state">
                    <span className="spinner-dot"></span>
                    <p>Loading applications from backend database...</p>
                  </div>
                </td>
              </tr>
            ) : filteredApps.length > 0 ? (
              /* Populated State */
              filteredApps.map((app) => (
                <tr key={app.id} className="app-table-row">
                  {/* Company */}
                  <td>
                    <div className="company-cell">
                      <div className="company-logo-badge">
                        {getCompanyInitial(app.company_name)}
                      </div>
                      <span className="company-name">{app.company_name}</span>
                    </div>
                  </td>

                  {/* Job Role */}
                  <td>
                    <span className="role-title">{app.job_role}</span>
                  </td>

                  {/* Applied Date */}
                  <td>
                    <span className="applied-date">
                      {new Date(app.application_date).toLocaleDateString('en-US', {
                        month: 'short',
                        day: 'numeric',
                        year: 'numeric',
                      })}
                    </span>
                  </td>

                  {/* Location & Type */}
                  <td>
                    <div className="type-cell">
                      <span className="work-type-tag">{app.job_type}</span>
                      <span className="location-text">
                        {app.location || 'Not specified'}
                      </span>
                    </div>
                  </td>

                  {/* Status */}
                  <td>
                    <span className={`status-pill ${getStatusBadgeClass(app.status)}`}>
                      <span className="status-dot"></span>
                      {app.status}
                    </span>
                  </td>

                  {/* Actions */}
                  <td className="text-right">
                    <div style={{ display: 'inline-flex', gap: '0.4rem', justifyContent: 'flex-end' }}>
                      <button
                        type="button"
                        className="view-btn"
                        onClick={() => onViewApplication(app)}
                        title="View / Edit details"
                      >
                        View
                      </button>
                      <button
                        type="button"
                        className="view-btn btn-delete-row"
                        onClick={() => handleDeleteClick(app)}
                        title="Delete application"
                      >
                        🗑️
                      </button>
                    </div>
                  </td>
                </tr>
              ))
            ) : (
              /* Empty State */
              <tr>
                <td colSpan={6} className="empty-state-cell">
                  <div className="empty-state">
                    <span className="empty-icon">📁</span>
                    <p>
                      {searchQuery || selectedFilter !== 'All'
                        ? 'No applications match your current search or filter.'
                        : 'No applications saved in the database yet. Click below to add your first!'}
                    </p>
                    <button
                      type="button"
                      className="btn-secondary"
                      onClick={onOpenAddModal}
                    >
                      + Add Application
                    </button>
                  </div>
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {/* Table Footer Summary */}
      <div className="table-footer">
        <span>
          Showing <strong>{filteredApps.length}</strong> of{' '}
          <strong>{applications.length}</strong> total applications in PostgreSQL
        </span>
        {selectedFilter !== 'All' && (
          <button
            type="button"
            className="btn-link"
            onClick={() => setSelectedFilter('All')}
          >
            Clear filter (show all)
          </button>
        )}
      </div>
    </div>
  )
}
