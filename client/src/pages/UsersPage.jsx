import { useEffect, useState } from 'react'
import api from '../api/client.js'
import { useAuth } from '../context/useAuth.js'
import { canManageUsers, ROLE_LABELS, ROLES } from '../utils/permissions.js'

function errorText(err) {
  const detail = err.response?.data?.detail
  if (typeof detail === 'string') return detail
  return 'אירעה שגיאה. נסו שוב'
}

export default function UsersPage() {
  const { user: me } = useAuth()
  const [users, setUsers] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api
      .get('/users')
      .then((res) => setUsers(res.data))
      .catch((err) => setError(errorText(err)))
  }, [])

  const manage = canManageUsers(me)

  async function changeRole(target, role) {
    try {
      const { data } = await api.put(`/users/${target.id}/role`, { role })
      setUsers((list) => list.map((u) => (u.id === target.id ? data : u)))
      setError('')
    } catch (err) {
      setError(errorText(err))
    }
  }

  async function remove(target) {
    if (!window.confirm(`למחוק את ${target.name}?`)) return
    try {
      await api.delete(`/users/${target.id}`)
      setUsers((list) => list.filter((u) => u.id !== target.id))
      setError('')
    } catch (err) {
      setError(errorText(err))
    }
  }

  return (
    <div className="card">
      <h2>משתמשים</h2>
      {!manage && <p className="hint">יש לך הרשאת קריאה בלבד.</p>}
      {error && <p className="error" role="alert">{error}</p>}
      {users === null && !error && <p>טוען...</p>}

      {users !== null && (
        <table>
          <thead>
            <tr>
              <th>שם</th>
              <th>אימייל</th>
              <th>תפקיד</th>
              <th>פעיל</th>
              {manage && <th>פעולות</th>}
            </tr>
          </thead>
          <tbody>
            {users.map((u) => {
              const isMe = u.id === me.id
              return (
                <tr key={u.id}>
                  <td>{u.name}</td>
                  <td>{u.email}</td>
                  <td>
                    {manage && !isMe ? (
                      <select
                        aria-label={`תפקיד של ${u.name}`}
                        value={u.role}
                        onChange={(e) => changeRole(u, e.target.value)}
                      >
                        {Object.values(ROLES).map((r) => (
                          <option key={r} value={r}>{ROLE_LABELS[r]}</option>
                        ))}
                      </select>
                    ) : (
                      ROLE_LABELS[u.role] ?? u.role
                    )}
                  </td>
                  <td>{u.is_active ? 'כן' : 'לא'}</td>
                  {manage && (
                    <td className="actions">
                      {/* מנהל לא מוחק ולא משנה תפקיד לעצמו (השרת חוסם שינוי עצמי) */}
                      {!isMe && (
                        <button type="button" className="danger" onClick={() => remove(u)}>
                          מחיקה
                        </button>
                      )}
                    </td>
                  )}
                </tr>
              )
            })}
          </tbody>
        </table>
      )}
    </div>
  )
}
