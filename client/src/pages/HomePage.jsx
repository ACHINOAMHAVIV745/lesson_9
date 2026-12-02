import { Link } from 'react-router-dom'
import { useAuth } from '../context/useAuth.js'

const ROLE_LABELS = {
  admin: 'מנהל',
  secretary: 'מזכיר',
  user: 'משתמש',
}

export default function HomePage() {
  const { user } = useAuth()

  if (!user) {
    return (
      <p>
        לא מחוברים. <Link to="/login">לכניסה</Link>
      </p>
    )
  }

  return (
    <div className="card">
      <h2>ברוכים הבאים</h2>
      <p>התפקיד שלך: <strong>{ROLE_LABELS[user.role] ?? user.role}</strong></p>
    </div>
  )
}
