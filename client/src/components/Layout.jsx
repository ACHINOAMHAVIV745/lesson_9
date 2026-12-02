import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/useAuth.js'
import { ROLE_LABELS, USERS_PAGE_ROLES } from '../utils/permissions.js'

export default function Layout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  function handleLogout() {
    logout()
    navigate('/login')
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>ניהול משימות</h1>
        {user && (
          <nav className="nav">
            <NavLink to="/" end>בית</NavLink>
            <NavLink to="/tasks">משימות</NavLink>
            {USERS_PAGE_ROLES.includes(user.role) && <NavLink to="/users">משתמשים</NavLink>}
          </nav>
        )}
        {user && (
          <div className="header-user">
            <span className="role-badge">{ROLE_LABELS[user.role] ?? user.role}</span>
            <button type="button" className="secondary" onClick={handleLogout}>
              יציאה
            </button>
          </div>
        )}
      </header>
      <main className="app-main">
        <Outlet />
      </main>
    </div>
  )
}
