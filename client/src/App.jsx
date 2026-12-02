import { Route, Routes } from 'react-router-dom'
import Layout from './components/Layout.jsx'
import ProtectedRoute from './components/ProtectedRoute.jsx'
import ForbiddenPage from './pages/ForbiddenPage.jsx'
import HomePage from './pages/HomePage.jsx'
import LoginPage from './pages/LoginPage.jsx'
import NotFoundPage from './pages/NotFoundPage.jsx'
import TasksPage from './pages/TasksPage.jsx'
import UnauthorizedPage from './pages/UnauthorizedPage.jsx'
import UsersPage from './pages/UsersPage.jsx'
import { USERS_PAGE_ROLES } from './utils/permissions.js'

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/401" element={<UnauthorizedPage />} />
        <Route path="/403" element={<ForbiddenPage />} />

        {/* כל התפקידים המחוברים */}
        <Route element={<ProtectedRoute />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/tasks" element={<TasksPage />} />
        </Route>

        {/* מנהל ומזכיר בלבד */}
        <Route element={<ProtectedRoute roles={USERS_PAGE_ROLES} />}>
          <Route path="/users" element={<UsersPage />} />
        </Route>

        {/* כל נתיב אחר */}
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  )
}
