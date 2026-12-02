import axios from 'axios'
import { getAccessToken } from './tokens.js'

// כתובת השרת נלקחת מ-client/.env (VITE_API_URL), לא מהקוד
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
})

// מוסיף Authorization: Bearer <access_token> לכל בקשה כשיש טוקן שמור
api.interceptors.request.use((config) => {
  const token = getAccessToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export default api
