import axios from 'axios'

const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api' })

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('flowpilot_access')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

let refreshing = false
let queue = []
api.interceptors.response.use((r) => r, async (error) => {
  const original = error.config
  if (error.response?.status !== 401 || original?._retry) return Promise.reject(error)
  original._retry = true
  const refresh = localStorage.getItem('flowpilot_refresh')
  if (!refresh) return Promise.reject(error)
  if (refreshing) return new Promise((resolve, reject) => queue.push({ resolve, reject })).then((token) => {
    original.headers.Authorization = `Bearer ${token}`
    return api(original)
  })
  refreshing = true
  try {
    const { data } = await axios.post(`${api.defaults.baseURL}/auth/token/refresh/`, { refresh })
    localStorage.setItem('flowpilot_access', data.access)
    if (data.refresh) localStorage.setItem('flowpilot_refresh', data.refresh)
    queue.forEach(({ resolve }) => resolve(data.access)); queue = []
    original.headers.Authorization = `Bearer ${data.access}`
    return api(original)
  } catch (refreshError) {
    queue.forEach(({ reject }) => reject(refreshError)); queue = []
    localStorage.removeItem('flowpilot_access'); localStorage.removeItem('flowpilot_refresh')
    window.location.href = '/login'
    return Promise.reject(refreshError)
  } finally { refreshing = false }
})

export default api
