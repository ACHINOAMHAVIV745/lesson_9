import { Outlet } from 'react-router-dom'

export default function Layout() {
  return (
    <div className="app">
      <header className="app-header">
        <h1>ניהול משימות</h1>
      </header>
      <main className="app-main">
        <Outlet />
      </main>
    </div>
  )
}
