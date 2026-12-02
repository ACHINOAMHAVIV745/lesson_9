import { Link } from 'react-router-dom'

export default function ForbiddenPage() {
  return (
    <div className="card">
      <h2>403 - אין הרשאה</h2>
      <p>אין לך הרשאה לצפות בדף הזה.</p>
      <Link to="/">חזרה לדף הבית</Link>
    </div>
  )
}
