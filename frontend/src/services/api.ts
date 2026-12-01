/**
 * Centralized API service for communicating with the FastAPI backend.
 * Uses the environment variable VITE_API_BASE_URL with a sensible default of http://localhost:8000.
 */

import type {
  Application,
  ApplicationCreateInput,
  ApplicationUpdateInput,
  ResumeMatchResult,
  InterviewGenerateRequest,
  InterviewGenerateResponse,
} from '../types/dashboard'

// Read base URL from Vite environment or default to local FastAPI dev server
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

class ApiError extends Error {
  status: number
  constructor(message: string, status: number) {
    super(message)
    this.status = status
    this.name = 'ApiError'
  }
}

/**
 * Generic fetch wrapper handling JSON/FormData headers and readable error messages.
 */
async function request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`
  const isFormData = options.body instanceof FormData
  const headers = {
    ...(isFormData ? {} : { 'Content-Type': 'application/json' }),
    ...(options.headers || {}),
  }

  let response: Response
  try {
    response = await fetch(url, { ...options, headers })
  } catch {
    throw new Error(
      `Cannot connect to backend server at ${API_BASE_URL}. Please ensure the FastAPI server is running.`
    )
  }

  if (!response.ok) {
    let errorDetail = `Request failed with status ${response.status}`
    try {
      const errorJson = await response.json()
      if (errorJson.detail) {
        if (typeof errorJson.detail === 'string') {
          errorDetail = errorJson.detail
        } else if (Array.isArray(errorJson.detail)) {
          errorDetail = errorJson.detail
            .map((e: { msg?: string }) => e.msg || JSON.stringify(e))
            .join(', ')
        }
      }
    } catch {
      // Non-JSON error body
    }
    throw new ApiError(errorDetail, response.status)
  }

  return response.json()
}

export const applicationApi = {
  /**
   * Fetch all applications from SQLite.
   * GET /api/applications
   */
  async getApplications(): Promise<Application[]> {
    return request<Application[]>('/api/applications')
  },

  /**
   * Fetch a single application by ID.
   * GET /api/applications/{id}
   */
  async getApplicationById(id: number): Promise<Application> {
    return request<Application>(`/api/applications/${id}`)
  },

  /**
   * Create a new application in SQLite.
   * POST /api/applications
   */
  async createApplication(data: ApplicationCreateInput): Promise<Application> {
    return request<Application>('/api/applications', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  },

  /**
   * Update an existing application in SQLite.
   * PUT /api/applications/{id}
   */
  async updateApplication(
    id: number,
    data: ApplicationUpdateInput
  ): Promise<Application> {
    return request<Application>(`/api/applications/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    })
  },

  /**
   * Delete an application from SQLite.
   * DELETE /api/applications/{id}
   */
  async deleteApplication(id: number): Promise<{ message: string }> {
    return request<{ message: string }>(`/api/applications/${id}`, {
      method: 'DELETE',
    })
  },

  /**
   * Health check endpoint.
   * GET /api/health
   */
  async checkHealth(): Promise<{ status: string; message: string }> {
    return request<{ status: string; message: string }>('/api/health')
  },
}

export const resumeApi = {
  /**
   * Compare an uploaded PDF resume against a job description using Gemini AI.
   * POST /api/resume/match
   * Accepts multipart/form-data with `file` and `job_description`.
   */
  async matchResume(file: File, jobDescription: string): Promise<ResumeMatchResult> {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('job_description', jobDescription)

    return request<ResumeMatchResult>('/api/resume/match', {
      method: 'POST',
      body: formData,
    })
  },
}

export const interviewApi = {
  /**
   * Generate 5 tailored interview questions with suggested answers and explanations.
   * POST /api/interview/generate
   */
  async generateQuestions(
    data: InterviewGenerateRequest
  ): Promise<InterviewGenerateResponse> {
    return request<InterviewGenerateResponse>('/api/interview/generate', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  },
}


