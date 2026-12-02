import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../context/useAuth.js'

// משמש כ-layout route: <Route element={<ProtectedRoute roles={[...]} />}>
// בלי מחובר -> /login. מחובר בלי תפקיד מתאים -> /403.
export default function ProtectedRoute({ roles }) {
  const { user } = useAuth()
  const location = useLocation()

  if (!user) {
    return <Navigate to="/login" replace state={{ from: location }} />
  }
  if (roles && !roles.includes(user.role)) {
    return <Navigate to="/403" replace />
  }
  return <Outlet />
}
