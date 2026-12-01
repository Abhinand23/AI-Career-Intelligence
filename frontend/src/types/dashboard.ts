export type ApplicationStatus =
  | 'Applied'
  | 'Screening'
  | 'Assessment'
  | 'Interview'
  | 'Offer'
  | 'Rejected'

export type WorkType = 'Full-time' | 'Internship' | 'Part-time' | 'Contract'

export interface Application {
  id: number
  company_name: string
  job_role: string
  application_date: string
  location?: string | null
  job_type: string
  status: ApplicationStatus
  job_description?: string | null
  created_at: string
}

export interface ApplicationCreateInput {
  company_name: string
  job_role: string
  application_date: string
  location?: string | null
  job_type?: string
  status?: ApplicationStatus
  job_description?: string | null
}

export interface ApplicationUpdateInput {
  company_name?: string
  job_role?: string
  application_date?: string
  location?: string | null
  job_type?: string
  status?: ApplicationStatus
  job_description?: string | null
}

export interface DashboardStats {
  totalApplications: number
  interviews: number
  assessments: number
  offers: number
}

export interface StatusDistribution {
  status: ApplicationStatus
  count: number
  color: string
}

export type NavItem =
  | 'Dashboard'
  | 'My Applications'
  | 'AI Resume Matcher'
  | 'Interview Prep'
  | 'Career Insights'
  | 'Settings'

export interface ResumeMatchResult {
  match_score: number
  matching_skills: string[]
  missing_skills: string[]
  improvement_suggestions: string[]
  suggestions?: string[]
  analysis_summary: string
  filename: string
  character_count: number
}

export type InterviewType = 'Technical' | 'Behavioral' | 'Mixed'

export interface InterviewQuestion {
  question: string
  category: string
  suggested_answer: string
  explanation: string
}

export interface InterviewGenerateRequest {
  job_title: string
  job_description: string
  interview_type: InterviewType
}

export interface InterviewGenerateResponse {
  job_title: string
  interview_type: string
  questions: InterviewQuestion[]
}


