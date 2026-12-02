import { useEffect, useState } from 'react'
import api from '../api/client.js'
import { useAuth } from '../context/useAuth.js'
import { canModifyTask, canWrite } from '../utils/permissions.js'

const STATUS_LABELS = { todo: 'לביצוע', in_progress: 'בתהליך', done: 'הושלמה' }
const PRIORITY_LABELS = { low: 'נמוכה', medium: 'בינונית', high: 'גבוהה' }

function errorText(err) {
  const detail = err.response?.data?.detail
  if (typeof detail === 'string') return detail
  return 'אירעה שגיאה. נסו שוב'
}

export default function TasksPage() {
  const { user } = useAuth()
  const [tasks, setTasks] = useState(null)
  const [error, setError] = useState('')
  const [editingId, setEditingId] = useState(null)
  const [draftTitle, setDraftTitle] = useState('')

  useEffect(() => {
    api
      .get('/tasks')
      .then((res) => setTasks(res.data))
      .catch((err) => setError(errorText(err)))
  }, [])

  function startEdit(task) {
    setEditingId(task.id)
    setDraftTitle(task.title)
    setError('')
  }

  async function saveEdit(task) {
    try {
      const { data } = await api.put(`/tasks/${task.id}`, { title: draftTitle })
      setTasks((list) => list.map((t) => (t.id === task.id ? data : t)))
      setEditingId(null)
    } catch (err) {
      setError(errorText(err))
    }
  }

  async function remove(task) {
    if (!window.confirm('למחוק את המשימה?')) return
    try {
      await api.delete(`/tasks/${task.id}`)
      setTasks((list) => list.filter((t) => t.id !== task.id))
    } catch (err) {
      setError(errorText(err))
    }
  }

  const showActions = canWrite(user)

  return (
    <div className="card">
      <h2>משימות</h2>
      {!showActions && <p className="hint">יש לך הרשאת קריאה בלבד.</p>}
      {error && <p className="error" role="alert">{error}</p>}
      {tasks === null && !error && <p>טוען...</p>}
      {tasks !== null && tasks.length === 0 && <p>אין משימות להצגה.</p>}

      {tasks !== null && tasks.length > 0 && (
        <table>
          <thead>
            <tr>
              <th>כותרת</th>
              <th>סטטוס</th>
              <th>עדיפות</th>
              <th>תאריך יעד</th>
              <th>אחראי (מזהה)</th>
              {showActions && <th>פעולות</th>}
            </tr>
          </thead>
          <tbody>
            {tasks.map((task) => (
              <tr key={task.id}>
                <td>
                  {editingId === task.id ? (
                    <input
                      aria-label="כותרת חדשה"
                      value={draftTitle}
                      onChange={(e) => setDraftTitle(e.target.value)}
                    />
                  ) : (
                    task.title
                  )}
                </td>
                <td>{STATUS_LABELS[task.status] ?? task.status}</td>
                <td>{PRIORITY_LABELS[task.priority] ?? task.priority}</td>
                <td>{task.due_date ?? '-'}</td>
                <td>{task.user_id ?? '-'}</td>
                {showActions && (
                  <td className="actions">
                    {canModifyTask(user, task) &&
                      (editingId === task.id ? (
                        <>
                          <button type="button" onClick={() => saveEdit(task)}>שמירה</button>
                          <button type="button" className="secondary" onClick={() => setEditingId(null)}>
                            ביטול
                          </button>
                        </>
                      ) : (
                        <>
                          <button type="button" className="secondary" onClick={() => startEdit(task)}>
                            עריכה
                          </button>
                          <button type="button" className="danger" onClick={() => remove(task)}>
                            מחיקה
                          </button>
                        </>
                      ))}
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}
