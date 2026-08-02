import { Navigate, Route, Routes } from 'react-router-dom'
import { useAuth } from './context/AuthContext'
import Layout from './components/Layout'
import Loading from './components/Loading'
import Activity from './pages/Activity'
import Assistant from './pages/Assistant'
import AuthPage from './pages/AuthPage'
import Customers from './pages/Customers'
import Dashboard from './pages/Dashboard'
import Documents from './pages/Documents'
import Leads from './pages/Leads'
import Settings from './pages/Settings'
import Tasks from './pages/Tasks'
import Team from './pages/Team'
import Tickets from './pages/Tickets'

function Protected(){const{user,loading}=useAuth();if(loading)return<Loading full/>;return user?<Layout/>:<Navigate to="/login" replace/>}
export default function App(){return<Routes><Route path="/login" element={<AuthPage/>}/><Route path="/register" element={<AuthPage mode="register"/>}/><Route element={<Protected/>}><Route path="/dashboard" element={<Dashboard/>}/><Route path="/customers" element={<Customers/>}/><Route path="/leads" element={<Leads/>}/><Route path="/tasks" element={<Tasks/>}/><Route path="/tickets" element={<Tickets/>}/><Route path="/documents" element={<Documents/>}/><Route path="/team" element={<Team/>}/><Route path="/activity" element={<Activity/>}/><Route path="/assistant" element={<Assistant/>}/><Route path="/settings" element={<Settings/>}/></Route><Route path="*" element={<Navigate to="/dashboard" replace/>}/></Routes>}
