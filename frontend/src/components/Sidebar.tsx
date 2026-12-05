import React from 'react'
import type { NavItem } from '../types/dashboard'

interface SidebarProps {
  activeTab: NavItem
  onSelectTab: (tab: NavItem) => void
  isOpen: boolean
  onClose: () => void
  applicationCount: number
}

interface NavItemConfig {
  id: NavItem
  label: string
  icon: string
  badge?: string
}

const navItems: NavItemConfig[] = [
  { id: 'Dashboard', label: 'Dashboard', icon: '📊' },
  { id: 'My Applications', label: 'My Applications', icon: '💼' },
  { id: 'AI Resume Matcher', label: 'AI Resume Matcher', icon: '⚡', badge: 'AI' },
  { id: 'Interview Prep', label: 'Interview Prep', icon: '🎯' },
  { id: 'Career Insights', label: 'Career Insights', icon: '📈' },
  { id: 'Settings', label: 'Settings', icon: '⚙️' },
]

export const Sidebar: React.FC<SidebarProps> = ({
  activeTab,
  onSelectTab,
  isOpen,
  onClose,
  applicationCount,
}) => {
  return (
    <>
      {/* Mobile Backdrop */}
      {isOpen && <div className="sidebar-backdrop" onClick={onClose} />}

      <aside className={`sidebar ${isOpen ? 'sidebar-open' : ''}`}>
        {/* Brand / Logo */}
        <div className="sidebar-brand">
          <div className="brand-logo-icon">🚀</div>
          <div className="brand-text">
            <h2>AI Career</h2>
            <span>Intelligence Hub</span>
          </div>
          <button className="mobile-close-btn" onClick={onClose} aria-label="Close Sidebar">
            ✕
          </button>
        </div>

        {/* Navigation Links */}
        <nav className="sidebar-nav">
          <span className="nav-section-title">MAIN MENU</span>
          <ul>
            {navItems.map((item) => {
              const isActive = activeTab === item.id
              return (
                <li key={item.id}>
                  <button
                    className={`nav-btn ${isActive ? 'nav-btn-active' : ''}`}
                    onClick={() => {
                      onSelectTab(item.id)
                      onClose()
                    }}
                  >
                    <span className="nav-icon">{item.icon}</span>
                    <span className="nav-label">{item.label}</span>
                    {item.id === 'My Applications' ? (
                      <span className="nav-badge">{applicationCount}</span>
                    ) : item.badge ? (
                      <span
                        className={`nav-badge ${item.badge === 'AI' ? 'nav-badge-ai' : ''
                          }`}
                      >
                        {item.badge}
                      </span>
                    ) : null}
                  </button>
                </li>
              )
            })}
          </ul>
        </nav>

        {/* Bottom Student Card */}
        <div className="sidebar-footer">
          <div className="pro-tip-card">
            <div className="tip-header">
              <span className="tip-icon">💡</span>
              <strong>CSE Grad '26</strong>
            </div>
            <p>Phase 2: Frontend Dashboard UI Active</p>
          </div>
        </div>
      </aside>
    </>
  )
}
