import React, { useState } from 'react'
import type {
  ApplicationCreateInput,
  ApplicationStatus,
  WorkType,
} from '../types/dashboard'

interface AddApplicationModalProps {
  isOpen: boolean
  onClose: () => void
  onSubmit: (data: ApplicationCreateInput) => Promise<void>
}

export const AddApplicationModal: React.FC<AddApplicationModalProps> = ({
  isOpen,
  onClose,
  onSubmit,
}) => {
  // Helper to format today's date as YYYY-MM-DD for the date input
  const getTodayDate = (): string => {
    return new Date().toISOString().split('T')[0]
  }

  // Form field state
  const [companyName, setCompanyName] = useState<string>('')
  const [jobRole, setJobRole] = useState<string>('')
  const [applicationDate, setApplicationDate] = useState<string>(getTodayDate())
  const [location, setLocation] = useState<string>('')
  const [jobType, setJobType] = useState<WorkType>('Full-time')
  const [status, setStatus] = useState<ApplicationStatus>('Applied')
  const [jobDescription, setJobDescription] = useState<string>('')

  // Submitting and error states
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false)
  const [submitError, setSubmitError] = useState<string | null>(null)

  // Validation error state
  const [errors, setErrors] = useState<{
    companyName?: string
    jobRole?: string
    applicationDate?: string
  }>({})

  if (!isOpen) return null

  // Reset form fields
  const handleReset = () => {
    setCompanyName('')
    setJobRole('')
    setApplicationDate(getTodayDate())
    setLocation('')
    setJobType('Full-time')
    setStatus('Applied')
    setJobDescription('')
    setErrors({})
    setSubmitError(null)
  }

  const handleClose = () => {
    handleReset()
    onClose()
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setSubmitError(null)

    // Validate required fields
    const newErrors: {
      companyName?: string
      jobRole?: string
      applicationDate?: string
    } = {}

    if (!companyName.trim()) {
      newErrors.companyName = 'Company name is required'
    }
    if (!jobRole.trim()) {
      newErrors.jobRole = 'Job role is required'
    }
    if (!applicationDate) {
      newErrors.applicationDate = 'Application date is required'
    }

    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors)
      return
    }

    setIsSubmitting(true)
    try {
      await onSubmit({
        company_name: companyName.trim(),
        job_role: jobRole.trim(),
        application_date: applicationDate,
        location: location.trim() || null,
        job_type: jobType,
        status,
        job_description: jobDescription.trim() || null,
      })
      handleClose()
    } catch (err) {
      setSubmitError(
        err instanceof Error ? err.message : 'Failed to save application to backend.'
      )
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="modal-backdrop" onClick={handleClose}>
      <div
        className="modal-card modal-form-card"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Modal Header */}
        <div className="modal-header">
          <div className="modal-title-group">
            <span className="modal-icon">💼</span>
            <div>
              <h3>Add New Job Application</h3>
              <p className="modal-subtitle">
                Persisted directly to your SQLite database
              </p>
            </div>
          </div>
          <button
            type="button"
            className="modal-close-btn"
            onClick={handleClose}
            aria-label="Close modal"
          >
            ✕
          </button>
        </div>

        {submitError && (
          <div className="alert alert-warning" style={{ marginBottom: '1rem' }}>
            <strong>Error:</strong> {submitError}
          </div>
        )}

        {/* Form Body */}
        <form onSubmit={handleSubmit} className="modal-form">
          <div className="form-grid">
            {/* Company Name */}
            <div className="form-group">
              <label htmlFor="companyName">
                Company Name <span className="required-star">*</span>
              </label>
              <input
                id="companyName"
                type="text"
                placeholder="e.g. Google, Atlassian, Razorpay"
                value={companyName}
                onChange={(e) => {
                  setCompanyName(e.target.value)
                  if (errors.companyName)
                    setErrors((prev) => ({ ...prev, companyName: undefined }))
                }}
                className={`form-input ${errors.companyName ? 'input-error' : ''}`}
                autoFocus
                disabled={isSubmitting}
              />
              {errors.companyName && (
                <span className="error-text">{errors.companyName}</span>
              )}
            </div>

            {/* Job Role */}
            <div className="form-group">
              <label htmlFor="jobRole">
                Job Role <span className="required-star">*</span>
              </label>
              <input
                id="jobRole"
                type="text"
                placeholder="e.g. Software Engineer, Full Stack Intern"
                value={jobRole}
                onChange={(e) => {
                  setJobRole(e.target.value)
                  if (errors.jobRole)
                    setErrors((prev) => ({ ...prev, jobRole: undefined }))
                }}
                className={`form-input ${errors.jobRole ? 'input-error' : ''}`}
                disabled={isSubmitting}
              />
              {errors.jobRole && (
                <span className="error-text">{errors.jobRole}</span>
              )}
            </div>

            {/* Application Date */}
            <div className="form-group">
              <label htmlFor="applicationDate">
                Application Date <span className="required-star">*</span>
              </label>
              <input
                id="applicationDate"
                type="date"
                value={applicationDate}
                onChange={(e) => {
                  setApplicationDate(e.target.value)
                  if (errors.applicationDate)
                    setErrors((prev) => ({ ...prev, applicationDate: undefined }))
                }}
                className={`form-input ${
                  errors.applicationDate ? 'input-error' : ''
                }`}
                disabled={isSubmitting}
              />
              {errors.applicationDate && (
                <span className="error-text">{errors.applicationDate}</span>
              )}
            </div>

            {/* Location */}
            <div className="form-group">
              <label htmlFor="location">Location</label>
              <input
                id="location"
                type="text"
                placeholder="e.g. Bangalore, Hyderabad, Remote"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
                className="form-input"
                disabled={isSubmitting}
              />
            </div>

            {/* Job Type */}
            <div className="form-group">
              <label htmlFor="jobType">Job Type</label>
              <select
                id="jobType"
                value={jobType}
                onChange={(e) => setJobType(e.target.value as WorkType)}
                className="form-select"
                disabled={isSubmitting}
              >
                <option value="Full-time">Full-time</option>
                <option value="Internship">Internship</option>
                <option value="Part-time">Part-time</option>
                <option value="Contract">Contract</option>
              </select>
            </div>

            {/* Application Status */}
            <div className="form-group">
              <label htmlFor="status">Application Status</label>
              <select
                id="status"
                value={status}
                onChange={(e) => setStatus(e.target.value as ApplicationStatus)}
                className="form-select"
                disabled={isSubmitting}
              >
                <option value="Applied">Applied</option>
                <option value="Screening">Screening</option>
                <option value="Assessment">Assessment</option>
                <option value="Interview">Interview</option>
                <option value="Offer">Offer</option>
                <option value="Rejected">Rejected</option>
              </select>
            </div>
          </div>

          {/* Job Description (multiline optional) */}
          <div className="form-group full-width">
            <label htmlFor="jobDescription">
              Job Description <span className="optional-tag">(Optional)</span>
            </label>
            <textarea
              id="jobDescription"
              rows={3}
              placeholder="Paste job details, key skills, interview requirements, or notes..."
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              className="form-textarea"
              disabled={isSubmitting}
            />
          </div>

          {/* Form Actions */}
          <div className="modal-actions">
            <button
              type="button"
              className="btn-cancel"
              onClick={handleClose}
              disabled={isSubmitting}
            >
              Cancel
            </button>
            <button
              type="submit"
              className="btn-primary"
              disabled={isSubmitting}
            >
              <span>{isSubmitting ? 'Saving to Database...' : 'Save to SQLite'}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
