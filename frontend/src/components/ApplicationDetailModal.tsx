import React, { useState } from 'react'
import type {
  Application,
  ApplicationStatus,
  ApplicationUpdateInput,
  WorkType,
} from '../types/dashboard'

interface ApplicationDetailModalProps {
  application: Application | null
  onClose: () => void
  onUpdate: (id: number, data: ApplicationUpdateInput) => Promise<void>
  onDelete: (id: number) => Promise<void>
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

export const ApplicationDetailModal: React.FC<ApplicationDetailModalProps> = ({
  application,
  onClose,
  onUpdate,
  onDelete,
}) => {
  const [isEditing, setIsEditing] = useState<boolean>(false)
  const [isSaving, setIsSaving] = useState<boolean>(false)
  const [isDeleting, setIsDeleting] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)

  // Edit form state
  const [prevApp, setPrevApp] = useState<Application | null>(null)
  const [companyName, setCompanyName] = useState<string>('')
  const [jobRole, setJobRole] = useState<string>('')
  const [status, setStatus] = useState<ApplicationStatus>('Applied')
  const [location, setLocation] = useState<string>('')
  const [jobType, setJobType] = useState<WorkType>('Full-time')
  const [jobDescription, setJobDescription] = useState<string>('')

  // Sync state when application changes without triggering useEffect cascading renders
  if (application && application !== prevApp) {
    setPrevApp(application)
    setCompanyName(application.company_name)
    setJobRole(application.job_role)
    setStatus(application.status)
    setLocation(application.location || '')
    setJobType((application.job_type as WorkType) || 'Full-time')
    setJobDescription(application.job_description || '')
    setIsEditing(false)
    setError(null)
  }

  if (!application) return null

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!companyName.trim() || !jobRole.trim()) {
      setError('Company name and job role cannot be empty.')
      return
    }

    setIsSaving(true)
    setError(null)
    try {
      await onUpdate(application.id, {
        company_name: companyName.trim(),
        job_role: jobRole.trim(),
        status,
        location: location.trim() || null,
        job_type: jobType,
        job_description: jobDescription.trim() || null,
      })
      setIsEditing(false)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update application.')
    } finally {
      setIsSaving(false)
    }
  }

  const handleDelete = async () => {
    const confirmed = window.confirm(
      `Are you sure you want to delete the application for ${application.company_name}? This cannot be undone.`
    )
    if (!confirmed) return

    setIsDeleting(true)
    setError(null)
    try {
      await onDelete(application.id)
      onClose()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete application.')
      setIsDeleting(false)
    }
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div
        className="modal-card modal-detail-card"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="modal-header">
          <div className="detail-header-left">
            <div className="company-logo-badge large-badge">
              {application.company_name.charAt(0).toUpperCase()}
            </div>
            <div>
              <h3>{application.job_role}</h3>
              <p className="detail-company-name">{application.company_name}</p>
            </div>
          </div>
          <button
            type="button"
            className="modal-close-btn"
            onClick={onClose}
            aria-label="Close details"
          >
            ✕
          </button>
        </div>

        {error && (
          <div className="alert alert-warning" style={{ marginBottom: '1rem' }}>
            <strong>Error:</strong> {error}
          </div>
        )}

        {!isEditing ? (
          /* View Mode */
          <>
            <div className="detail-grid">
              <div className="detail-item">
                <span className="detail-label">Current Status</span>
                <span
                  className={`status-pill ${getStatusBadgeClass(
                    application.status
                  )}`}
                >
                  <span className="status-dot"></span>
                  {application.status}
                </span>
              </div>

              <div className="detail-item">
                <span className="detail-label">Application Date</span>
                <span className="detail-value">
                  {new Date(application.application_date).toLocaleDateString(
                    'en-US',
                    {
                      month: 'long',
                      day: 'numeric',
                      year: 'numeric',
                    }
                  )}
                </span>
              </div>

              <div className="detail-item">
                <span className="detail-label">Location</span>
                <span className="detail-value">
                  {application.location || 'Not specified'}
                </span>
              </div>

              <div className="detail-item">
                <span className="detail-label">Job Type</span>
                <span className="detail-value work-type-tag">
                  {application.job_type}
                </span>
              </div>
            </div>

            <div className="detail-description-section">
              <h4>Job Description & Notes</h4>
              {application.job_description ? (
                <div className="description-content">
                  {application.job_description}
                </div>
              ) : (
                <p className="description-empty">
                  No additional notes or description were added for this application.
                </p>
              )}
            </div>

            <div className="modal-footer" style={{ justifyContent: 'space-between' }}>
              <button
                type="button"
                className="btn-danger"
                onClick={handleDelete}
                disabled={isDeleting}
              >
                {isDeleting ? 'Deleting...' : 'Delete Application'}
              </button>
              <div style={{ display: 'flex', gap: '0.75rem' }}>
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setIsEditing(true)}
                >
                  ✏️ Edit Application
                </button>
                <button type="button" className="btn-cancel" onClick={onClose}>
                  Close
                </button>
              </div>
            </div>
          </>
        ) : (
          /* Edit Mode */
          <form onSubmit={handleSave} className="modal-form">
            <div className="form-grid">
              <div className="form-group">
                <label htmlFor="editCompany">Company Name *</label>
                <input
                  id="editCompany"
                  type="text"
                  value={companyName}
                  onChange={(e) => setCompanyName(e.target.value)}
                  className="form-input"
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="editRole">Job Role *</label>
                <input
                  id="editRole"
                  type="text"
                  value={jobRole}
                  onChange={(e) => setJobRole(e.target.value)}
                  className="form-input"
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="editStatus">Status</label>
                <select
                  id="editStatus"
                  value={status}
                  onChange={(e) => setStatus(e.target.value as ApplicationStatus)}
                  className="form-select"
                >
                  <option value="Applied">Applied</option>
                  <option value="Screening">Screening</option>
                  <option value="Assessment">Assessment</option>
                  <option value="Interview">Interview</option>
                  <option value="Offer">Offer</option>
                  <option value="Rejected">Rejected</option>
                </select>
              </div>

              <div className="form-group">
                <label htmlFor="editLocation">Location</label>
                <input
                  id="editLocation"
                  type="text"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  className="form-input"
                />
              </div>

              <div className="form-group">
                <label htmlFor="editJobType">Job Type</label>
                <select
                  id="editJobType"
                  value={jobType}
                  onChange={(e) => setJobType(e.target.value as WorkType)}
                  className="form-select"
                >
                  <option value="Full-time">Full-time</option>
                  <option value="Internship">Internship</option>
                  <option value="Part-time">Part-time</option>
                  <option value="Contract">Contract</option>
                </select>
              </div>
            </div>

            <div className="form-group full-width">
              <label htmlFor="editDescription">Job Description & Notes</label>
              <textarea
                id="editDescription"
                rows={3}
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                className="form-textarea"
              />
            </div>

            <div className="modal-actions">
              <button
                type="button"
                className="btn-cancel"
                onClick={() => setIsEditing(false)}
                disabled={isSaving}
              >
                Cancel
              </button>
              <button
                type="submit"
                className="btn-primary"
                disabled={isSaving}
              >
                {isSaving ? 'Saving Changes...' : 'Save Changes'}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  )
}
