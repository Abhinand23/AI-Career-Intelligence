import React, { useState, useId } from 'react'
import type {
  InterviewGenerateResponse,
  InterviewType,
} from '../types/dashboard'
import { interviewApi } from '../services/api'

const SAMPLE_ROLES: {
  label: string
  title: string
  description: string
}[] = [
  {
    label: 'Full Stack Engineer',
    title: 'Full Stack Engineer',
    description: `We are looking for a Full Stack Engineer to build high-performance web applications.
Responsibilities:
- Build responsive web interfaces using React, TypeScript, and modern CSS.
- Design and maintain REST APIs using Python, FastAPI, and PostgreSQL / SQLite.
- Optimize database queries, caching layers, and asynchronous event workers.
- Collaborate with product and design teams to deliver end-to-end features.
Requirements:
- 2+ years of experience with React, TypeScript, and modern component design.
- Solid understanding of Python, asynchronous programming, and RESTful API architecture.
- Experience with SQL databases (SQLAlchemy, PostgreSQL, or SQLite) and Git.
- Familiarity with Docker containerization and CI/CD pipelines is a plus.`,
  },
  {
    label: 'Backend Developer',
    title: 'Backend Python Developer',
    description: `Seeking an experienced Backend Developer to architect resilient cloud services.
Responsibilities:
- Develop high-throughput microservices using Python, FastAPI, and Redis.
- Design relational database schemas, migrations, and performance indexing.
- Implement authentication, rate limiting, and third-party API integrations.
Requirements:
- Strong mastery of Python 3, asyncio, and API framework design.
- Hands-on database modeling with PostgreSQL and SQLAlchemy.
- Experience with distributed queues (Celery, RabbitMQ) and Docker.`,
  },
  {
    label: 'Frontend Developer',
    title: 'Frontend React Engineer',
    description: `Join our team as a Frontend React Engineer crafting intuitive dashboard interfaces.
Responsibilities:
- Architect scalable component libraries with React, TypeScript, and Vite.
- Optimize web vitals, rendering performance, and bundle size.
- Connect client state with RESTful APIs and handle offline capabilities.
Requirements:
- Strong proficiency in JavaScript/TypeScript, React hooks, and CSS.
- Experience with responsive design, accessibility (WCAG), and browser debugging.
- Passion for clean UI, user experience, and automated component testing.`,
  },
]

export const InterviewPrep: React.FC = () => {
  const [jobTitle, setJobTitle] = useState<string>('')
  const [jobDescription, setJobDescription] = useState<string>('')
  const [interviewType, setInterviewType] = useState<InterviewType>('Mixed')
  const [isLoading, setIsLoading] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<InterviewGenerateResponse | null>(null)

  // Track which accordion sections are open: keyed by `${questionIndex}-answer` or `${questionIndex}-tips`
  const [expandedSections, setExpandedSections] = useState<Record<string, boolean>>({
    '0-answer': true,
    '0-tips': true,
  })

  const titleInputId = useId()
  const descInputId = useId()

  const toggleSection = (key: string) => {
    setExpandedSections((prev) => ({
      ...prev,
      [key]: !prev[key],
    }))
  }

  const handleSelectSample = (sample: typeof SAMPLE_ROLES[0]) => {
    setJobTitle(sample.title)
    setJobDescription(sample.description)
    setError(null)
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)

    const cleanTitle = jobTitle.trim()
    const cleanDesc = jobDescription.trim()

    if (!cleanTitle || cleanTitle.length < 2) {
      setError('Please provide a valid job title (at least 2 characters).')
      return
    }

    if (!cleanDesc || cleanDesc.length < 10) {
      setError('Please provide a detailed job description (at least 10 characters).')
      return
    }

    setIsLoading(true)

    try {
      const data = await interviewApi.generateQuestions({
        job_title: cleanTitle,
        job_description: cleanDesc,
        interview_type: interviewType,
      })
      setResult(data)
      // Open all answer sections by default for easy reading
      const initialOpenState: Record<string, boolean> = {}
      data.questions.forEach((_, idx) => {
        initialOpenState[`${idx}-answer`] = true
        initialOpenState[`${idx}-tips`] = true
      })
      setExpandedSections(initialOpenState)
    } catch (err) {
      const message =
        err instanceof Error
          ? err.message
          : 'An unexpected error occurred while generating interview questions.'
      setError(message)
    } finally {
      setIsLoading(false)
    }
  }

  const handleReset = () => {
    setResult(null)
    setError(null)
  }

  const getCategoryBadgeClass = (category: string) => {
    const catLower = category.toLowerCase()
    if (catLower.includes('tech')) return 'badge-cat-tech'
    if (catLower.includes('behav')) return 'badge-cat-behavioral'
    return 'badge-cat-situational'
  }

  return (
    <div className="interview-prep-container">
      {/* Header Banner */}
      <div className="interview-header-banner">
        <div className="header-title-row">
          <div className="interview-icon-wrapper">🎯</div>
          <div>
            <div className="title-with-badge">
              <h2>AI Interview Preparation</h2>
              <span className="ai-model-pill">Powered by Gemini AI</span>
            </div>
            <p className="interview-subtitle">
              Practice for upcoming interviews with tailored, role-specific questions. Gemini analyzes
              the job title and description to produce 5 high-impact questions with model answers
              (including the STAR method) and recruiter evaluation criteria.
            </p>
          </div>
        </div>
      </div>

      {/* Error Alert */}
      {error && (
        <div className="matcher-alert matcher-alert-error" role="alert">
          <span className="alert-icon">⚠️</span>
          <div className="alert-content">
            <strong>Generation Failed</strong>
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

      {/* Input Form Section (shown when no result is displayed) */}
      {!result ? (
        <form onSubmit={handleSubmit} className="interview-form-card">
          {/* Quick Fill Samples */}
          <div className="sample-roles-bar">
            <span className="sample-roles-label">💡 Quick Load Sample:</span>
            <div className="sample-buttons-wrap">
              {SAMPLE_ROLES.map((sample) => (
                <button
                  key={sample.label}
                  type="button"
                  className="btn-sample-chip"
                  onClick={() => handleSelectSample(sample)}
                >
                  + {sample.label}
                </button>
              ))}
            </div>
          </div>

          <div className="form-inputs-layout">
            {/* Job Title */}
            <div className="form-group">
              <label htmlFor={titleInputId}>
                Target Job Title <span className="required-star">*</span>
              </label>
              <input
                id={titleInputId}
                type="text"
                className="form-input"
                placeholder="e.g. Senior Full Stack Engineer, Backend Python Developer..."
                value={jobTitle}
                onChange={(e) => {
                  setJobTitle(e.target.value)
                  if (error) setError(null)
                }}
                maxLength={150}
                required
              />
            </div>

            {/* Interview Type Selector Cards */}
            <div className="form-group">
              <label>
                Interview Focus Area <span className="required-star">*</span>
              </label>
              <div className="interview-type-grid" role="radiogroup" aria-label="Interview Focus Area">
                {/* Mixed */}
                <div
                  className={`type-card ${
                    interviewType === 'Mixed' ? 'type-card-active' : ''
                  }`}
                  onClick={() => setInterviewType('Mixed')}
                  tabIndex={0}
                  role="radio"
                  aria-checked={interviewType === 'Mixed'}
                  onKeyDown={(e) => {
                    if (e.key === ' ' || e.key === 'Enter') setInterviewType('Mixed')
                  }}
                >
                  <div className="type-card-header">
                    <span className="type-icon">⚡</span>
                    <span className="type-title">Mixed</span>
                    <span className="type-recommended-tag">Recommended</span>
                  </div>
                  <p className="type-desc">
                    Balanced combination of 3 core technical questions and 2 behavioral questions.
                  </p>
                </div>

                {/* Technical */}
                <div
                  className={`type-card ${
                    interviewType === 'Technical' ? 'type-card-active' : ''
                  }`}
                  onClick={() => setInterviewType('Technical')}
                  tabIndex={0}
                  role="radio"
                  aria-checked={interviewType === 'Technical'}
                  onKeyDown={(e) => {
                    if (e.key === ' ' || e.key === 'Enter') setInterviewType('Technical')
                  }}
                >
                  <div className="type-card-header">
                    <span className="type-icon">💻</span>
                    <span className="type-title">Technical</span>
                  </div>
                  <p className="type-desc">
                    Focuses on system design, architecture, framework depth, and problem solving.
                  </p>
                </div>

                {/* Behavioral */}
                <div
                  className={`type-card ${
                    interviewType === 'Behavioral' ? 'type-card-active' : ''
                  }`}
                  onClick={() => setInterviewType('Behavioral')}
                  tabIndex={0}
                  role="radio"
                  aria-checked={interviewType === 'Behavioral'}
                  onKeyDown={(e) => {
                    if (e.key === ' ' || e.key === 'Enter') setInterviewType('Behavioral')
                  }}
                >
                  <div className="type-card-header">
                    <span className="type-icon">🤝</span>
                    <span className="type-title">HR / Behavioral</span>
                  </div>
                  <p className="type-desc">
                    Assesses leadership, team conflict resolution, and communication using the STAR method.
                  </p>
                </div>
              </div>
            </div>

            {/* Job Description Textarea */}
            <div className="form-group">
              <label htmlFor={descInputId}>
                Target Job Description & Requirements <span className="required-star">*</span>
              </label>
              <textarea
                id={descInputId}
                className="form-textarea interview-textarea"
                rows={8}
                placeholder="Paste the target job description or paste bullet points of the key responsibilities..."
                value={jobDescription}
                onChange={(e) => {
                  setJobDescription(e.target.value)
                  if (error) setError(null)
                }}
                required
              />
              <div className="textarea-footer">
                <span className="char-count">
                  {jobDescription.length.toLocaleString()} characters (minimum 10)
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
          </div>

          {/* Submit Action */}
          <div className="submit-section">
            <button
              type="submit"
              className="btn-interview-submit"
              disabled={isLoading || jobTitle.trim().length < 2 || jobDescription.trim().length < 10}
            >
              {isLoading ? (
                <>
                  <span className="spinner-icon" />
                  <span>Gemini AI is crafting your interview questions...</span>
                </>
              ) : (
                <>
                  <span className="btn-lightning">🎯</span>
                  <span>Generate 5 Tailored Interview Questions</span>
                </>
              )}
            </button>

            {isLoading && (
              <p className="loading-helper-text">
                Analyzing role requirements and tailoring model answers with the STAR method...
              </p>
            )}
          </div>
        </form>
      ) : (
        /* Results View */
        <div className="interview-results-view">
          {/* Results Summary Bar */}
          <div className="results-meta-header">
            <div className="meta-info-left">
              <span className="meta-badge-role">💼 {result.job_title}</span>
              <span className="meta-badge-type">🎯 {result.interview_type} Focus</span>
              <span className="meta-badge-count">5 High-Yield Questions</span>
            </div>
            <button
              type="button"
              className="btn-secondary-action"
              onClick={handleReset}
            >
              ← Prepare for Another Role
            </button>
          </div>

          {/* Question Cards (Exactly 5) */}
          <div className="questions-stack">
            {result.questions.map((q, index) => {
              const answerKey = `${index}-answer`
              const tipsKey = `${index}-tips`
              const isAnswerOpen = !!expandedSections[answerKey]
              const isTipsOpen = !!expandedSections[tipsKey]

              return (
                <div key={index} className="question-card">
                  {/* Card Header */}
                  <div className="question-card-header">
                    <div className="q-badge-row">
                      <span className="q-number-pill">Question {index + 1} of 5</span>
                      <span className={`q-category-pill ${getCategoryBadgeClass(q.category)}`}>
                        {q.category}
                      </span>
                    </div>
                    <h3 className="q-title-text">{q.question}</h3>
                  </div>

                  {/* Section 1: Suggested Answer */}
                  <div className="q-expandable-section">
                    <button
                      type="button"
                      className="q-expand-toggle-btn"
                      onClick={() => toggleSection(answerKey)}
                      aria-expanded={isAnswerOpen}
                    >
                      <span className="toggle-left">
                        <span className="toggle-icon">💬</span>
                        <strong>Suggested Model Answer</strong>
                      </span>
                      <span className="toggle-chevron">{isAnswerOpen ? '▲ Hide' : '▼ View Answer'}</span>
                    </button>
                    {isAnswerOpen && (
                      <div className="q-expand-content answer-content-box">
                        <p>{q.suggested_answer}</p>
                      </div>
                    )}
                  </div>

                  {/* Section 2: What Interviewers Look For */}
                  <div className="q-expandable-section">
                    <button
                      type="button"
                      className="q-expand-toggle-btn"
                      onClick={() => toggleSection(tipsKey)}
                      aria-expanded={isTipsOpen}
                    >
                      <span className="toggle-left">
                        <span className="toggle-icon">💡</span>
                        <strong>What Interviewers Look For & Tips</strong>
                      </span>
                      <span className="toggle-chevron">{isTipsOpen ? '▲ Hide' : '▼ View Tips'}</span>
                    </button>
                    {isTipsOpen && (
                      <div className="q-expand-content tips-content-box">
                        <p>{q.explanation}</p>
                      </div>
                    )}
                  </div>
                </div>
              )
            })}
          </div>

          {/* Bottom Actions */}
          <div className="results-actions-bar">
            <button
              type="button"
              className="btn-secondary-action"
              onClick={handleReset}
            >
              ← Edit Role Requirements
            </button>
            <button
              type="button"
              className="btn-primary-action"
              onClick={() => {
                setJobTitle('')
                setJobDescription('')
                setResult(null)
              }}
            >
              Prepare for New Role 🎯
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
