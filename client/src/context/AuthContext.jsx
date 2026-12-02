import { createContext, useState } from 'react'

// שלד בלבד: הלוגיקה של login / refresh תתווסף כשייבנו המסכים
export const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)

  return (
    <AuthContext.Provider value={{ user, setUser }}>
      {children}
    </AuthContext.Provider>
  )
}
