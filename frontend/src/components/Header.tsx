import React from 'react'

interface HeaderProps {
  pageTitle: string
  searchQuery: string
  onSearchChange: (query: string) => void
  onToggleSidebar: () => void
  onAddApplicationClick: () => void
}

export const Header: React.FC<HeaderProps> = ({
  pageTitle,
  searchQuery,
  onSearchChange,
  onToggleSidebar,
  onAddApplicationClick,
}) => {
  return (
    <header className="top-header">
      {/* Left: Mobile menu toggle & Title */}
      <div className="header-left">
        <button
          className="menu-toggle-btn"
          onClick={onToggleSidebar}
          aria-label="Open Navigation"
        >
          <span className="hamburger-line"></span>
          <span className="hamburger-line"></span>
          <span className="hamburger-line"></span>
        </button>
        <div className="header-title-group">
          <h1>{pageTitle}</h1>
          <p className="header-subtitle">Track, optimize, and land your dream tech role</p>
        </div>
      </div>

      {/* Middle: Search Bar */}
      <div className="header-search">
        <span className="search-icon">🔍</span>
        <input
          type="text"
          placeholder="Search by company, role, or status..."
          value={searchQuery}
          onChange={(e) => onSearchChange(e.target.value)}
          className="search-input"
        />
        {searchQuery && (
          <button
            className="clear-search-btn"
            onClick={() => onSearchChange('')}
            aria-label="Clear Search"
          >
            ✕
          </button>
        )}
      </div>

      {/* Right: Actions, Notifications & Profile Avatar */}
      <div className="header-right">
        {/* Add Application Button */}
        <button
          className="btn-primary add-app-btn"
          onClick={onAddApplicationClick}
          title="Add a new job application"
        >
          <span className="btn-icon">＋</span>
          <span className="btn-text">Add Application</span>
        </button>

        {/* Notifications Icon with active pulse badge */}
        <button className="icon-btn notification-btn" aria-label="Notifications">
          <span className="bell-icon">🔔</span>
          <span className="notification-ping"></span>
        </button>

        {/* User Profile Avatar */}
        <div className="user-profile-badge">
          <div className="avatar">
            <span>FZ</span>
            <span className="avatar-online-dot"></span>
          </div>
          <div className="user-info">
            <span className="user-name">My Profile</span>
            <span className="user-role">CSE Student</span>
          </div>
        </div>
      </div>
    </header>
  )
}
