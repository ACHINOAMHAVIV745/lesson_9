import { Link } from 'react-router-dom'
import { useAuth } from '../context/useAuth.js'
import { ROLE_LABELS, USERS_PAGE_ROLES } from '../utils/permissions.js'

export default function HomePage() {
  const { user } = useAuth()

  return (
    <div className="card">
      <h2>ברוכים הבאים</h2>
      <p>התפקיד שלך: <strong>{ROLE_LABELS[user.role] ?? user.role}</strong></p>
      <ul>
        <li><Link to="/tasks">משימות</Link></li>
        {USERS_PAGE_ROLES.includes(user.role) && <li><Link to="/users">משתמשים</Link></li>}
      </ul>
    </div>
  )
}
