import axios from 'axios'
import { clearTokens, getAccessToken, getRefreshToken, saveTokens } from './tokens.js'

// כתובת השרת נלקחת מ-client/.env (VITE_API_URL), לא מהקוד
const baseURL = import.meta.env.VITE_API_URL

const api = axios.create({ baseURL })

// ה-AuthProvider רושם כאן מה לעשות כשהרענון הצליח / נכשל (בלי תלות מעגלית ב-React)
let handlers = { onRefreshed: () => {}, onAuthFailure: () => {} }

export function setAuthHandlers(newHandlers) {
  handlers = { ...handlers, ...newHandlers }
}

// מוסיף Authorization: Bearer <access_token> לכל בקשה כשיש טוקן שמור
api.interceptors.request.use((config) => {
  const token = getAccessToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// בקשות ה-login וה-refresh עצמן אף פעם לא מפעילות רענון
function isAuthUrl(url = '') {
  return url.includes('/auth/login') || url.includes('/auth/refresh')
}

// הרענון נשלח עם axios רגיל (ולא עם api), כדי שלא יעבור דרך ה-interceptors
async function requestNewAccessToken() {
  const refreshToken = getRefreshToken()
  if (!refreshToken) throw new Error('no refresh token')
  const { data } = await axios.post(`${baseURL}/auth/refresh`, {
    refresh_token: refreshToken,
  })
  return data.access_token
}

// רענון אחד בלבד גם כשכמה בקשות מקבלות 401 בו-זמנית: כולן מחכות לאותו Promise
let refreshPromise = null

function refreshAccessToken() {
  if (!refreshPromise) {
    refreshPromise = requestNewAccessToken()
      .then((accessToken) => {
        saveTokens(accessToken, getRefreshToken())
        handlers.onRefreshed(accessToken)
        return accessToken
      })
      .catch((err) => {
        clearTokens()
        handlers.onAuthFailure()
        throw err
      })
      .finally(() => {
        refreshPromise = null
      })
  }
  return refreshPromise
}

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config
    const unauthorized = error.response?.status === 401

    if (!unauthorized || !original || original._retried || isAuthUrl(original.url)) {
      return Promise.reject(error)
    }
    original._retried = true

    // הבקשה נשלחה עם טוקן ישן, אבל בינתיים כבר רועננו -> רק שולחים שוב
    const current = getAccessToken()
    const sentWith = original.headers?.Authorization
    if (current && sentWith && sentWith !== `Bearer ${current}`) {
      return api(original)
    }

    try {
      await refreshAccessToken()
    } catch {
      return Promise.reject(error) // הרענון נכשל; כבר בוצע logout
    }
    return api(original) // ה-request interceptor ישים את הטוקן החדש
  },
)

export default api
