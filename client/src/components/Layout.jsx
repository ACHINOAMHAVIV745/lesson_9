import { Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/useAuth.js'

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
          <button type="button" className="secondary" onClick={handleLogout}>
            יציאה
          </button>
        )}
      </header>
      <main className="app-main">
        <Outlet />
      </main>
    </div>
  )
}
