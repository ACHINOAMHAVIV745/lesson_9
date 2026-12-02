import axios from 'axios'

// כתובת השרת נלקחת מ-client/.env (VITE_API_URL), לא מהקוד
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
})

export default api
