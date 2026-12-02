import { Link } from 'react-router-dom'

export default function UnauthorizedPage() {
  return (
    <div className="card">
      <h2>401 - נדרשת התחברות</h2>
      <p>כדי לצפות בדף הזה צריך להתחבר למערכת.</p>
      <Link to="/login" className="button-link">מעבר לדף הכניסה</Link>
    </div>
  )
}
