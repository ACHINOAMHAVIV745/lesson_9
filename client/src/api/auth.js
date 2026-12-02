import api from './client.js'

export async function loginRequest(email, password) {
  const { data } = await api.post('/auth/login', { email, password })
  return data // { access_token, refresh_token, token_type }
}
