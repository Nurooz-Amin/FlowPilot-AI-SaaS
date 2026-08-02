import { createContext, useContext, useEffect, useState } from 'react'
import api from '../lib/api'

const AuthContext = createContext(null)
export const useAuth = () => useContext(AuthContext)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const loadUser = async () => {
    if (!localStorage.getItem('flowpilot_access')) { setLoading(false); return }
    try { setUser((await api.get('/auth/me/')).data) }
    catch { localStorage.removeItem('flowpilot_access'); localStorage.removeItem('flowpilot_refresh') }
    finally { setLoading(false) }
  }
  useEffect(() => { loadUser() }, [])
  const login = async (email, password) => {
    const { data } = await api.post('/auth/token/', { email, password })
    localStorage.setItem('flowpilot_access', data.access); localStorage.setItem('flowpilot_refresh', data.refresh)
    const me = (await api.get('/auth/me/')).data; setUser(me); return me
  }
  const register = async (payload) => {
    const { data } = await api.post('/auth/register/', payload)
    localStorage.setItem('flowpilot_access', data.access); localStorage.setItem('flowpilot_refresh', data.refresh)
    setUser(data.user)
  }
  const logout = () => { localStorage.removeItem('flowpilot_access'); localStorage.removeItem('flowpilot_refresh'); setUser(null) }
  return <AuthContext.Provider value={{ user, loading, login, register, logout, refreshUser: loadUser }}>{children}</AuthContext.Provider>
}
