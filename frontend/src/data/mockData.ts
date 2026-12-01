import type { Application, DashboardStats, StatusDistribution } from '../types/dashboard'

export const initialStats: DashboardStats = {
  totalApplications: 6,
  interviews: 2,
  assessments: 1,
  offers: 1,
}

export const statusDistributionData: StatusDistribution[] = [
  { status: 'Applied', count: 1, color: '#64748b' },
  { status: 'Screening', count: 1, color: '#f59e0b' },
  { status: 'Assessment', count: 1, color: '#38bdf8' },
  { status: 'Interview', count: 2, color: '#a855f7' },
  { status: 'Offer', count: 1, color: '#10b981' },
  { status: 'Rejected', count: 0, color: '#f43f5e' },
]

export const sampleApplications: Application[] = [
  {
    id: 1,
    company_name: 'Google',
    job_role: 'Software Development Engineer (New Grad)',
    application_date: '2026-11-18',
    status: 'Interview',
    location: 'Bangalore, India (Hybrid)',
    job_type: 'Full-time',
    created_at: '2026-11-18T10:00:00Z',
    job_description:
      'Design, test, deploy, and maintain software solutions across large distributed systems. Technical interview rounds focus on Data Structures, Algorithms, and System Design concepts.',
  },
  {
    id: 2,
    company_name: 'Microsoft',
    job_role: 'Associate Software Engineer',
    application_date: '2026-11-15',
    status: 'Assessment',
    location: 'Hyderabad, India',
    job_type: 'Full-time',
    created_at: '2026-11-15T10:00:00Z',
    job_description:
      'Working on Azure cloud platform services and developer productivity tooling. Online assessment test with coding tasks completed.',
  },
  {
    id: 3,
    company_name: 'Stripe',
    job_role: 'Full Stack Engineering Intern',
    application_date: '2026-11-10',
    status: 'Offer',
    location: 'Remote',
    job_type: 'Internship',
    created_at: '2026-11-10T10:00:00Z',
    job_description:
      'Building delightful payment and checkout experiences using React, TypeScript, and backend APIs. Offer letter received with competitive compensation.',
  },
  {
    id: 4,
    company_name: 'Razorpay',
    job_role: 'Frontend Engineer I',
    application_date: '2026-11-08',
    status: 'Interview',
    location: 'Bangalore, India',
    job_type: 'Full-time',
    created_at: '2026-11-08T10:00:00Z',
    job_description:
      'Responsible for crafting intuitive financial dashboard interfaces and banking workflow integrations using modern React architecture.',
  },
  {
    id: 5,
    company_name: 'Amazon',
    job_role: 'Cloud Support Associate',
    application_date: '2026-11-04',
    status: 'Screening',
    location: 'Chennai, India',
    job_type: 'Full-time',
    created_at: '2026-11-04T10:00:00Z',
    job_description:
      'Troubleshooting complex cloud infrastructure deployments on AWS, focusing on networking, EC2, S3, and database services.',
  },
  {
    id: 6,
    company_name: 'Swiggy',
    job_role: 'Backend SDE Intern',
    application_date: '2026-10-29',
    status: 'Applied',
    location: 'Bangalore, India',
    job_type: 'Internship',
    created_at: '2026-10-29T10:00:00Z',
    job_description:
      'Developing low-latency microservices for high-volume delivery logistics, order dispatch algorithms, and real-time tracking.',
  },
]
