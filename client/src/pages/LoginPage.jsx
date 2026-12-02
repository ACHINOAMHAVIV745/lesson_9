import { useState } from 'react'
import { Navigate, useLocation } from 'react-router-dom'
import { useAuth } from '../context/useAuth.js'

function errorMessage(err) {
  if (err.response?.status === 401) return 'האימייל או הסיסמה שגויים'
  if (err.response?.status === 403) return 'המשתמש לא פעיל'
  if (err.response) return 'הפרטים שהוזנו אינם תקינים'
  return 'לא ניתן להתחבר לשרת. נסו שוב מאוחר יותר'
}

export default function LoginPage() {
  const { user, login, idleLoggedOut } = useAuth()
  const location = useLocation()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  // אחרי כניסה מוצלחת (או אם כבר מחוברים) חוזרים לדף שביקשו, ובברירת מחדל לדף הבית
  if (user) return <Navigate to={location.state?.from?.pathname ?? '/'} replace />

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await login(email, password)
    } catch (err) {
      setError(errorMessage(err))
      setLoading(false)
    }
  }

  return (
    <form className="card form" onSubmit={handleSubmit}>
      <h2>כניסה</h2>

      {idleLoggedOut && (
        <p className="notice" role="status">נותקת עקב חוסר פעילות</p>
      )}

      <label>
        אימייל
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          autoComplete="email"
          required
        />
      </label>

      <label>
        סיסמה
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          autoComplete="current-password"
          required
        />
      </label>

      {error && <p className="error" role="alert">{error}</p>}

      <button type="submit" disabled={loading}>
        {loading ? 'נכנס...' : 'כניסה'}
      </button>
    </form>
  )
}
