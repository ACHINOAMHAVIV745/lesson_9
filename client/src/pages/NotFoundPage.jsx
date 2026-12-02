import { Link } from 'react-router-dom'

export default function NotFoundPage() {
  return (
    <div className="card">
      <h2>404 - הדף לא נמצא</h2>
      <p>הכתובת שהוזנה אינה קיימת, או שהדף הועבר.</p>
      <Link to="/" className="button-link">חזרה לדף הבית</Link>
    </div>
  )
}
