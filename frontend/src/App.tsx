import { useState, useMemo, useEffect, useCallback } from 'react'
import './App.css'
import type {
  Application,
  ApplicationCreateInput,
  ApplicationUpdateInput,
  DashboardStats,
  NavItem,
  StatusDistribution,
} from './types/dashboard'
import { applicationApi } from './services/api'
import { Sidebar } from './components/Sidebar'
import { Header } from './components/Header'
import { StatCard } from './components/StatCard'
import { StatusChart } from './components/StatusChart'
import { RecentApplications } from './components/RecentApplications'
import { WelcomeBanner } from './components/WelcomeBanner'
import { AddApplicationModal } from './components/AddApplicationModal'
import { ApplicationDetailModal } from './components/ApplicationDetailModal'
import { ResumeMatcher } from './components/ResumeMatcher'
import { InterviewPrep } from './components/InterviewPrep'


function App() {
  // Navigation & search state
  const [activeTab, setActiveTab] = useState<NavItem>('Dashboard')
  const [searchQuery, setSearchQuery] = useState<string>('')
  const [sidebarOpen, setSidebarOpen] = useState<boolean>(false)

  // Real backend applications state (no mock data in main flow)
  const [applications, setApplications] = useState<Application[]>([])
  const [isLoading, setIsLoading] = useState<boolean>(true)
  const [error, setError] = useState<string | null>(null)

  // Modal visibility states
  const [isAddModalOpen, setIsAddModalOpen] = useState<boolean>(false)
  const [selectedAppForDetail, setSelectedAppForDetail] = useState<Application | null>(null)

  // Centralized function to refresh applications from FastAPI / PostgreSQL after user actions
  const fetchApplications = useCallback(async () => {
    setIsLoading(true)
    setError(null)
    try {
      const data = await applicationApi.getApplications()
      setApplications(data)
    } catch (err) {
      const msg =
        err instanceof Error
          ? err.message
          : 'Failed to load applications from backend.'
      setError(msg)
    } finally {
      setIsLoading(false)
    }
  }, [])

  // Initial data load on mount with cleanup guard
  useEffect(() => {
    let ignore = false

    applicationApi
      .getApplications()
      .then((data) => {
        if (!ignore) {
          setApplications(data)
        }
      })
      .catch((err) => {
        if (!ignore) {
          const msg =
            err instanceof Error
              ? err.message
              : 'Failed to load applications from backend.'
          setError(msg)
        }
      })
      .finally(() => {
        if (!ignore) {
          setIsLoading(false)
        }
      })

    return () => {
      ignore = true
    }
  }, [])

  // Handler for adding a new application via POST /api/applications
  const handleAddApplication = async (input: ApplicationCreateInput) => {
    await applicationApi.createApplication(input)
    // Refresh application list from the backend
    await fetchApplications()
  }

  // Handler for updating an existing application via PUT /api/applications/{id}
  const handleUpdateApplication = async (
    id: number,
    input: ApplicationUpdateInput
  ) => {
    const updated = await applicationApi.updateApplication(id, input)
    // Refresh application list from the backend
    await fetchApplications()
    // Keep detail modal updated with the fresh server response
    if (selectedAppForDetail && selectedAppForDetail.id === id) {
      setSelectedAppForDetail(updated)
    }
  }

  // Handler for deleting an application via DELETE /api/applications/{id}
  const handleDeleteApplication = async (id: number) => {
    await applicationApi.deleteApplication(id)
    // Refresh application list from the backend
    await fetchApplications()
    // Close detail modal if currently viewing the deleted application
    if (selectedAppForDetail && selectedAppForDetail.id === id) {
      setSelectedAppForDetail(null)
    }
  }

  // Dynamically calculate overview stats based on live database applications
  const stats: DashboardStats = useMemo(() => {
    return {
      totalApplications: applications.length,
      interviews: applications.filter((app) => app.status === 'Interview').length,
      assessments: applications.filter((app) => app.status === 'Assessment').length,
      offers: applications.filter((app) => app.status === 'Offer').length,
    }
  }, [applications])

  // Dynamically calculate pipeline distribution for StatusChart
  const statusDistribution: StatusDistribution[] = useMemo(() => {
    const allStatuses: { status: Application['status']; color: string }[] = [
      { status: 'Applied', color: '#64748b' },
      { status: 'Screening', color: '#f59e0b' },
      { status: 'Assessment', color: '#38bdf8' },
      { status: 'Interview', color: '#a855f7' },
      { status: 'Offer', color: '#10b981' },
      { status: 'Rejected', color: '#f43f5e' },
    ]

    return allStatuses
      .map(({ status, color }) => ({
        status,
        color,
        count: applications.filter((app) => app.status === status).length,
      }))
      .filter((item) => item.count > 0 || item.status !== 'Screening')
  }, [applications])

  return (
    <div className="dashboard-layout">
      {/* Sidebar Navigation */}
      <Sidebar
        activeTab={activeTab}
        onSelectTab={(tab) => setActiveTab(tab)}
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        applicationCount={applications.length}
      />

      {/* Main Content Area */}
      <div className="dashboard-main">
        {/* Top Header */}
        <Header
          pageTitle={activeTab}
          searchQuery={searchQuery}
          onSearchChange={setSearchQuery}
          onToggleSidebar={() => setSidebarOpen(!sidebarOpen)}
          onAddApplicationClick={() => setIsAddModalOpen(true)}
        />

        {/* Dashboard Body */}
        <main className="dashboard-content">
          {activeTab === 'Dashboard' && (
            <>
              {/* Welcome Section with Live Pipeline Counts */}
              <WelcomeBanner
                interviewCount={stats.interviews}
                assessmentCount={stats.assessments}
              />

              {/* 4 Stat Overview Cards - Dynamically updated from PostgreSQL */}
              <section className="stats-grid" aria-label="Dashboard Overview Metrics">
                <StatCard
                  title="Total Applications"
                  value={stats.totalApplications}
                  icon="📋"
                  subtitle="Saved in PostgreSQL"
                  trend={`${stats.totalApplications} tracked`}
                  colorTheme="blue"
                />
                <StatCard
                  title="Interviews"
                  value={stats.interviews}
                  icon="🎯"
                  subtitle="Active interview rounds"
                  trend={
                    stats.interviews > 0
                      ? `${stats.interviews} scheduled`
                      : 'None scheduled'
                  }
                  colorTheme="purple"
                />
                <StatCard
                  title="Assessments"
                  value={stats.assessments}
                  icon="📝"
                  subtitle="OA & technical rounds"
                  trend={
                    stats.assessments > 0
                      ? `${stats.assessments} active`
                      : 'All cleared'
                  }
                  colorTheme="amber"
                />
                <StatCard
                  title="Offers"
                  value={stats.offers}
                  icon="🎉"
                  subtitle="Accepted or pending"
                  trend={
                    stats.offers > 0
                      ? `${stats.offers} received`
                      : 'In progress'
                  }
                  colorTheme="emerald"
                />
              </section>

              {/* Visual Status Chart & Live Applications Grid */}
              <section className="dashboard-grid">
                {/* Visual Chart / Pipeline Breakdown */}
                <div className="grid-chart-col">
                  <StatusChart
                    distribution={statusDistribution}
                    total={stats.totalApplications}
                  />
                </div>

                {/* Recent Applications Table */}
                <div className="grid-table-col">
                  <RecentApplications
                    applications={applications}
                    isLoading={isLoading}
                    error={error}
                    searchQuery={searchQuery}
                    onOpenAddModal={() => setIsAddModalOpen(true)}
                    onViewApplication={(app) => setSelectedAppForDetail(app)}
                    onDeleteApplication={handleDeleteApplication}
                    onRetry={fetchApplications}
                  />
                </div>
              </section>
            </>
          )}
          {/* My Applications Tab */}
          {activeTab === 'My Applications' && (
            <section className="grid-table-col">
              <RecentApplications
                applications={applications}
                isLoading={isLoading}
                error={error}
                searchQuery={searchQuery}
                onOpenAddModal={() => setIsAddModalOpen(true)}
                onViewApplication={(app) => setSelectedAppForDetail(app)}
                onDeleteApplication={handleDeleteApplication}
                onRetry={fetchApplications}
              />
            </section>
          )}
          {/* AI Resume Matcher Tab */}
          {activeTab === 'AI Resume Matcher' && <ResumeMatcher />}

          {/* AI Interview Preparation Tab */}
          {activeTab === 'Interview Prep' && <InterviewPrep />}

          {/* Placeholder views for other tabs */}
          {activeTab !== 'Dashboard' &&
            activeTab !== 'My Applications' &&
            activeTab !== 'AI Resume Matcher' &&
            activeTab !== 'Interview Prep' && (
              <div className="placeholder-view">
                <div className="placeholder-card">
                  <div className="placeholder-icon">🚀</div>
                  <h2>{activeTab}</h2>
                  <p>
                    This module is queued for upcoming project phases! You are currently exploring{' '}
                    <strong>Phase 7: AI Interview Preparation (Live)</strong>.
                  </p>
                  <button
                    type="button"
                    className="btn-primary"
                    onClick={() => setActiveTab('Dashboard')}
                  >
                    Return to Dashboard
                  </button>
                </div>
              </div>
            )}
        </main>
      </div>

      {/* Add Application Modal (POST /api/applications) */}
      <AddApplicationModal
        isOpen={isAddModalOpen}
        onClose={() => setIsAddModalOpen(false)}
        onSubmit={handleAddApplication}
      />

      {/* Application Detail View Modal (PUT & DELETE /api/applications/{id}) */}
      <ApplicationDetailModal
        application={selectedAppForDetail}
        onClose={() => setSelectedAppForDetail(null)}
        onUpdate={handleUpdateApplication}
        onDelete={handleDeleteApplication}
      />
    </div>
  )
}

export default App
