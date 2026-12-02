import { useState } from 'react'
import { jwtDecode } from 'jwt-decode'
import { loginRequest } from '../api/auth.js'
import { clearTokens, getAccessToken, saveTokens } from '../api/tokens.js'
import { AuthContext } from './authContext.js'

// מפענח את ה-access token ל-{ id, role }. טוקן פגום -> null.
function userFromToken(token) {
  try {
    const payload = jwtDecode(token)
    return { id: Number(payload.sub), role: payload.role }
  } catch {
    return null
  }
}

// שחזור המשתמש מהטוקן השמור כשהאפליקציה נטענת מחדש
function loadSavedUser() {
  const token = getAccessToken()
  if (!token) return null
  const user = userFromToken(token)
  if (!user) clearTokens()
  return user
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(loadSavedUser)

  // זורקת את שגיאת axios כדי שהמסך יחליט איזו הודעה להציג
  async function login(email, password) {
    const data = await loginRequest(email, password)
    const decoded = userFromToken(data.access_token)
    if (!decoded) throw new Error('invalid token from server')
    saveTokens(data.access_token, data.refresh_token)
    setUser(decoded)
  }

  function logout() {
    clearTokens()
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}
