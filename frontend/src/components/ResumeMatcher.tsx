import React, { useState, useRef, useId } from 'react'
import type { ResumeMatchResult } from '../types/dashboard'
import { resumeApi } from '../services/api'

const MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024 // 5 MB

const SAMPLE_JOB_DESCRIPTION = `Job Title: Full-Stack Software Engineer
Company: TechNova Solutions
Location: Remote / Bangalore
Experience: 1-3 years

Responsibilities:
- Build, optimize, and maintain responsive web applications using React, TypeScript, and modern CSS.
- Design and integrate RESTful APIs using Python (FastAPI or Django) and PostgreSQL / SQLite.
- Write unit tests and maintain CI/CD pipelines with GitHub Actions.
- Collaborate with designers and product managers to deliver polished user experiences.

Requirements:
- Strong proficiency in Python, FastAPI, and asynchronous programming.
- Hands-on experience with React, TypeScript, and component-driven architecture.
- Solid understanding of relational databases and SQL (SQLAlchemy, PostgreSQL, or SQLite).
- Experience with Docker, Git version control, and cloud deployments (AWS, GCP, or Azure) is preferred.
- Good problem-solving skills and communication.`

export const ResumeMatcher: React.FC = () => {
  const [file, setFile] = useState<File | null>(null)
  const [jobDescription, setJobDescription] = useState<string>('')
  const [isLoading, setIsLoading] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [fileError, setFileError] = useState<string | null>(null)
  const [result, setResult] = useState<ResumeMatchResult | null>(null)
  const [isDragOver, setIsDragOver] = useState<boolean>(false)

  const fileInputId = useId()
  const jobDescId = useId()
  const fileInputRef = useRef<HTMLInputElement>(null)

  // Validate and set file
  const handleFileSelect = (selectedFile: File | null) => {
    setFileError(null)
    setError(null)

    if (!selectedFile) {
      setFile(null)
      return
    }

    // Check extension / MIME
    const isPdf =
      selectedFile.name.toLowerCase().endsWith('.pdf') ||
      selectedFile.type === 'application/pdf'

    if (!isPdf) {
      setFileError('Only PDF files (.pdf) are supported. Please select a valid PDF resume.')
      setFile(null)
      return
    }

    // Check size limit (5 MB)
    if (selectedFile.size > MAX_FILE_SIZE_BYTES) {
      const sizeMb = (selectedFile.size / (1024 * 1024)).toFixed(2)
      setFileError(`File size (${sizeMb} MB) exceeds the 5 MB limit. Please upload a smaller PDF.`)
      setFile(null)
      return
    }

    setFile(selectedFile)
  }

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(true)
  }

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      handleFileSelect(e.dataTransfer.files[0])
    }
  }

  const handleClearFile = () => {
    setFile(null)
    setFileError(null)
    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
  }

  const handleLoadSampleJob = () => {
    setJobDescription(SAMPLE_JOB_DESCRIPTION)
    setError(null)
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)

    // Form validation
    if (!file) {
      setFileError('Please select a PDF resume file to evaluate.')
      return
    }

    const trimmedJobDesc = jobDescription.trim()
    if (!trimmedJobDesc) {
      setError('Job description cannot be empty. Please paste the job requirements.')
      return
    }

    if (trimmedJobDesc.length < 10) {
      setError('Job description is too short. Please provide a detailed job description.')
      return
    }

    setIsLoading(true)

    try {
      const responseData = await resumeApi.matchResume(file, trimmedJobDesc)
      setResult(responseData)
    } catch (err) {
      const message =
        err instanceof Error
          ? err.message
          : 'An unexpected error occurred while analyzing the resume.'
      setError(message)
    } finally {
      setIsLoading(false)
    }
  }

  const handleResetAnalysis = () => {
    setResult(null)
    setError(null)
  }

  // Format file size for display
  const formatFileSize = (bytes: number): string => {
    if (bytes < 1024) return `${bytes} B`
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
  }

  // Determine score color theme
  const getScoreTheme = (score: number) => {
    if (score >= 80) {
      return {
        color: '#10b981',
        label: 'Exceptional Match',
        badgeClass: 'score-badge-high',
        bg: 'rgba(16, 185, 129, 0.12)',
        border: 'rgba(16, 185, 129, 0.35)',
      }
    }
    if (score >= 60) {
      return {
        color: '#38bdf8',
        label: 'Strong Match',
        badgeClass: 'score-badge-mid-high',
        bg: 'rgba(56, 189, 248, 0.12)',
        border: 'rgba(56, 189, 248, 0.35)',
      }
    }
    if (score >= 40) {
      return {
        color: '#f59e0b',
        label: 'Moderate Match',
        badgeClass: 'score-badge-mid',
        bg: 'rgba(245, 158, 11, 0.12)',
        border: 'rgba(245, 158, 11, 0.35)',
      }
    }
    return {
      color: '#f43f5e',
      label: 'Low Match',
      badgeClass: 'score-badge-low',
      bg: 'rgba(244, 63, 94, 0.12)',
      border: 'rgba(244, 63, 94, 0.35)',
    }
  }

  return (
    <div className="resume-matcher-container">
      {/* Page Header */}
      <div className="resume-matcher-header">
        <div className="header-title-row">
          <div className="matcher-icon-wrapper">⚡</div>
          <div>
            <div className="title-with-badge">
              <h2>AI Resume Matcher</h2>
              <span className="ai-model-pill">Powered by Gemini AI</span>
            </div>
            <p className="matcher-subtitle">
              Upload your resume in PDF format and paste a target job description. Gemini evaluates
              factual evidence, calculates your relevance score, and highlights skill gaps.
            </p>
          </div>
        </div>
      </div>

      {/* Global Error Banner */}
      {error && (
        <div className="matcher-alert matcher-alert-error" role="alert">
          <span className="alert-icon">⚠️</span>
          <div className="alert-content">
            <strong>Analysis Failed</strong>
            <p>{error}</p>
          </div>
          <button
            type="button"
            className="alert-close-btn"
            onClick={() => setError(null)}
            aria-label="Dismiss error"
          >
            ✕
          </button>
        </div>
      )}

      {/* Analysis Form (shown when not viewing results or editing) */}
      {!result ? (
        <form onSubmit={handleSubmit} className="matcher-form-grid">
          {/* Left Column: PDF Resume Upload */}
          <div className="matcher-card">
            <div className="card-header-styled">
              <span className="step-badge">1</span>
              <div>
                <h3>Upload Candidate Resume</h3>
                <span className="card-hint">PDF format only • Max 5 MB</span>
              </div>
            </div>

            <div
              className={`file-dropzone ${isDragOver ? 'dropzone-active' : ''} ${
                file ? 'dropzone-has-file' : ''
              }`}
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
            >
              <input
                id={fileInputId}
                type="file"
                ref={fileInputRef}
                accept=".pdf,application/pdf"
                className="hidden-file-input"
                onChange={(e) => {
                  if (e.target.files && e.target.files.length > 0) {
                    handleFileSelect(e.target.files[0])
                  }
                }}
              />

              {!file ? (
                <label htmlFor={fileInputId} className="dropzone-label">
                  <div className="upload-icon-circle">📄</div>
                  <strong className="upload-primary-text">
                    Click to select resume PDF
                  </strong>
                  <span className="upload-secondary-text">or drag and drop here</span>
                  <span className="file-constraints-text">
                    Supported: Standard text-based PDF documents (max 5 MB)
                  </span>
                </label>
              ) : (
                <div className="selected-file-preview">
                  <div className="file-preview-icon">📑</div>
                  <div className="file-preview-details">
                    <span className="file-preview-name" title={file.name}>
                      {file.name}
                    </span>
                    <span className="file-preview-meta">
                      Size: {formatFileSize(file.size)} • PDF Ready for AI Extraction
                    </span>
                  </div>
                  <div className="file-preview-actions">
                    <label
                      htmlFor={fileInputId}
                      className="btn-change-file"
                      title="Choose a different PDF"
                    >
                      Change
                    </label>
                    <button
                      type="button"
                      className="btn-remove-file"
                      onClick={handleClearFile}
                      title="Remove file"
                    >
                      ✕
                    </button>
                  </div>
                </div>
              )}
            </div>

            {fileError && (
              <div className="inline-field-error">
                <span>⚠️</span> {fileError}
              </div>
            )}

            <div className="upload-security-note">
              <span className="lock-icon">🔒</span>
              <span>
                Files are processed securely in memory and never shared with third parties.
              </span>
            </div>
          </div>

          {/* Right Column: Job Description Textarea */}
          <div className="matcher-card">
            <div className="card-header-styled">
              <span className="step-badge">2</span>
              <div>
                <h3>Target Job Description</h3>
                <span className="card-hint">Paste full role requirements or posting</span>
              </div>
              <button
                type="button"
                className="btn-sample-job"
                onClick={handleLoadSampleJob}
                title="Populate with a sample Full-Stack Engineer job description"
              >
                Load Sample Job
              </button>
            </div>

            <div className="textarea-wrapper">
              <label htmlFor={jobDescId} className="sr-only">
                Job Description
              </label>
              <textarea
                id={jobDescId}
                className="job-description-textarea"
                rows={10}
                placeholder="Paste the target job description requirements, qualifications, and role responsibilities here..."
                value={jobDescription}
                onChange={(e) => {
                  setJobDescription(e.target.value)
                  if (error) setError(null)
                }}
              />
              <div className="textarea-footer">
                <span className="char-count">
                  {jobDescription.length.toLocaleString()} characters
                </span>
                {jobDescription.length > 0 && (
                  <button
                    type="button"
                    className="btn-clear-text"
                    onClick={() => setJobDescription('')}
                  >
                    Clear text
                  </button>
                )}
              </div>
            </div>

            <div className="submit-section">
              <button
                type="submit"
                className="btn-match-submit"
                disabled={isLoading || !file || !jobDescription.trim()}
              >
                {isLoading ? (
                  <>
                    <span className="spinner-icon" />
                    <span>Analyzing with Gemini AI...</span>
                  </>
                ) : (
                  <>
                    <span className="btn-lightning">⚡</span>
                    <span>Analyze & Match Resume</span>
                  </>
                )}
              </button>

              {isLoading && (
                <p className="loading-helper-text">
                  Extracting PDF text and generating evidence-grounded skill evaluation with Gemini...
                </p>
              )}
            </div>
          </div>
        </form>
      ) : (
        /* Results View */
        <div className="matcher-results-view">
          {/* Top Score Banner */}
          {(() => {
            const theme = getScoreTheme(result.match_score)
            const suggestionsList =
              result.improvement_suggestions || result.suggestions || []

            return (
              <>
                <div
                  className="results-score-banner"
                  style={{
                    backgroundColor: theme.bg,
                    borderColor: theme.border,
                  }}
                >
                  <div className="score-circle-col">
                    <div
                      className="score-circle"
                      style={{
                        borderColor: theme.color,
                        boxShadow: `0 0 24px ${theme.border}`,
                      }}
                    >
                      <span className="score-number" style={{ color: theme.color }}>
                        {result.match_score}%
                      </span>
                      <span className="score-label">MATCH SCORE</span>
                    </div>
                  </div>

                  <div className="score-details-col">
                    <div className="score-rating-row">
                      <span
                        className="score-badge"
                        style={{
                          backgroundColor: theme.color,
                          color: '#ffffff',
                        }}
                      >
                        {theme.label}
                      </span>
                      <span className="evaluated-file-tag">
                        📄 {result.filename} ({result.character_count.toLocaleString()} chars)
                      </span>
                    </div>

                    <h3 className="analysis-summary-heading">Executive Summary</h3>
                    <p className="analysis-summary-text">{result.analysis_summary}</p>

                    <div className="score-progress-bar-track">
                      <div
                        className="score-progress-bar-fill"
                        style={{
                          width: `${Math.max(5, Math.min(100, result.match_score))}%`,
                          backgroundColor: theme.color,
                        }}
                      />
                    </div>
                  </div>
                </div>

                {/* Skills Comparison: 2 Columns */}
                <div className="skills-comparison-grid">
                  {/* Matching Skills */}
                  <div className="skills-card matching-skills-card">
                    <div className="skills-card-header">
                      <div className="skills-header-left">
                        <span className="skills-icon-badge badge-match">✓</span>
                        <div>
                          <h4>Matching Skills ({result.matching_skills.length})</h4>
                          <span className="skills-card-sub">
                            Directly demonstrated in your resume
                          </span>
                        </div>
                      </div>
                    </div>

                    {result.matching_skills.length > 0 ? (
                      <div className="skills-pills-wrap">
                        {result.matching_skills.map((skill, index) => (
                          <span key={index} className="skill-pill pill-match">
                            ✓ {skill}
                          </span>
                        ))}
                      </div>
                    ) : (
                      <p className="empty-skills-notice">
                        No direct matching skills were detected in the resume text.
                      </p>
                    )}
                  </div>

                  {/* Missing Skills */}
                  <div className="skills-card missing-skills-card">
                    <div className="skills-card-header">
                      <div className="skills-header-left">
                        <span className="skills-icon-badge badge-missing">⚠</span>
                        <div>
                          <h4>Skill Gaps ({result.missing_skills.length})</h4>
                          <span className="skills-card-sub">
                            Requested by job description but missing
                          </span>
                        </div>
                      </div>
                    </div>

                    {result.missing_skills.length > 0 ? (
                      <div className="skills-pills-wrap">
                        {result.missing_skills.map((skill, index) => (
                          <span key={index} className="skill-pill pill-missing">
                            + {skill}
                          </span>
                        ))}
                      </div>
                    ) : (
                      <p className="empty-skills-notice success-notice">
                        🎉 No missing core skills detected! Excellent alignment.
                      </p>
                    )}
                  </div>
                </div>

                {/* Improvement Suggestions */}
                <div className="matcher-card suggestions-card">
                  <div className="card-header-styled">
                    <span className="step-badge icon-bulb">💡</span>
                    <div>
                      <h3>Actionable Recommendations</h3>
                      <span className="card-hint">
                        Tailored suggestions from Gemini to boost candidate interview callbacks
                      </span>
                    </div>
                  </div>

                  {suggestionsList.length > 0 ? (
                    <div className="suggestions-list">
                      {suggestionsList.map((suggestion, index) => (
                        <div key={index} className="suggestion-item">
                          <span className="suggestion-number">{index + 1}</span>
                          <p className="suggestion-text">{suggestion}</p>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="empty-skills-notice">
                      No specific suggestions generated for this evaluation.
                    </p>
                  )}
                </div>

                {/* Action Bar */}
                <div className="results-actions-bar">
                  <button
                    type="button"
                    className="btn-secondary-action"
                    onClick={handleResetAnalysis}
                  >
                    ← Edit Job Description / Adjust
                  </button>
                  <button
                    type="button"
                    className="btn-primary-action"
                    onClick={() => {
                      handleClearFile()
                      setJobDescription('')
                      setResult(null)
                    }}
                  >
                    Analyze New Resume 🚀
                  </button>
                </div>
              </>
            )
          })()}
        </div>
      )}
    </div>
  )
}
