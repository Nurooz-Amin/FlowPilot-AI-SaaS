import { NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom'
import {
  Activity, Bell, Bot, BriefcaseBusiness, Building2, CheckSquare, ChevronDown,
  FileText, Headphones, LayoutDashboard, LogOut, Menu, Moon, Search, Settings,
  Sun, Target, Users, X,
} from 'lucide-react'
import { useMemo, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { useTheme } from '../context/ThemeContext'
import Logo from './Logo'

const groups = [
  { label: 'Overview', links: [['/dashboard','Dashboard',LayoutDashboard]] },
  { label: 'Business', links: [['/customers','Customers',Building2],['/leads','Leads',Target],['/tasks','Tasks',CheckSquare],['/tickets','Support',Headphones],['/documents','Documents',FileText]] },
  { label: 'Intelligence', links: [['/assistant','AI Assistant',Bot],['/activity','Activity',Activity]] },
  { label: 'Workspace', links: [['/team','Team',Users],['/settings','Settings',Settings]] },
]

export default function Layout() {
  const { user, logout } = useAuth()
  const { isDark, toggleTheme } = useTheme()
  const [open,setOpen] = useState(false)
  const [search,setSearch] = useState('')
  const [searchOpen,setSearchOpen] = useState(false)
  const [profileOpen,setProfileOpen] = useState(false)
  const [noticeOpen,setNoticeOpen] = useState(false)
  const location = useLocation()
  const navigate = useNavigate()

  const flatLinks = useMemo(() => groups.flatMap((group) => group.links), [])
  const current = flatLinks.find(([href]) => location.pathname.startsWith(href))?.[1] || 'FlowPilot'
  const allowed = ([href]) => href !== '/team' || ['OWNER','ADMIN'].includes(user?.role)
  const matches = search.trim()
    ? flatLinks.filter(allowed).filter(([,label]) => label.toLowerCase().includes(search.toLowerCase()))
    : []

  const chooseSearch = (href) => {
    navigate(href)
    setSearch('')
    setSearchOpen(false)
  }

  return <div className="app-canvas">
    {open && <button aria-label="Close navigation overlay" className="fixed inset-0 z-30 bg-slate-950/50 lg:hidden" onClick={() => setOpen(false)} />}
    <button className="fixed left-4 top-4 z-50 rounded-xl border p-2.5 shadow-lg lg:hidden" style={{background:'var(--sidebar)',color:'var(--sidebar-text)',borderColor:'var(--border)'}} onClick={() => setOpen(!open)}>{open ? <X size={19}/> : <Menu size={19}/>}</button>

    <aside className={`sidebar-surface fixed inset-y-0 left-0 z-40 flex w-[258px] flex-col shadow-2xl transition-transform lg:translate-x-0 ${open?'translate-x-0':'-translate-x-full'}`}>
      <div className="flex h-[76px] items-center border-b px-6" style={{borderColor:'var(--border)'}}><Logo lightOnDark={isDark}/></div>

      <div className="px-4 pt-5">
        <div className="sidebar-card rounded-2xl border p-3.5">
          <div className="flex items-center gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-xl bg-indigo-500/10 text-indigo-500"><BriefcaseBusiness size={18}/></div>
            <div className="min-w-0">
              <p className="truncate text-sm font-medium text-[color:var(--sidebar-text)]">{user?.company_name}</p>
              <p className="sidebar-muted mt-0.5 text-[10px] font-medium uppercase tracking-[.16em]">{user?.role}</p>
            </div>
          </div>
        </div>
      </div>

      <nav className="mt-5 flex-1 overflow-y-auto px-4 pb-24">
        {groups.map((group) => {
          const links = group.links.filter(allowed)
          if (!links.length) return null
          return <div key={group.label} className="mb-5">
            <p className="sidebar-muted mb-2 px-3 text-[10px] font-medium uppercase tracking-[.18em]">{group.label}</p>
            <div className="space-y-1">
              {links.map(([href,label,Icon]) => <NavLink
                key={href}
                to={href}
                onClick={() => setOpen(false)}
                className={({isActive}) => `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${isActive ? 'sidebar-link-active' : 'sidebar-link'}`}
              ><Icon size={18}/><span>{label}</span></NavLink>)}
            </div>
          </div>
        })}
      </nav>

      <button onClick={logout} className="sidebar-link absolute bottom-5 left-4 right-4 flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition hover:bg-rose-400/15 hover:text-rose-100"><LogOut size={18}/>Sign out</button>
    </aside>

    <main className="app-main lg:pl-[258px]">
      <header className="sticky top-0 z-20 flex h-[76px] items-center gap-4 border-b px-5 backdrop-blur-xl lg:px-8" style={{background:'color-mix(in srgb, var(--panel) 92%, transparent)', borderColor:'var(--border)'}}>
        <div className="ml-12 hidden min-w-[170px] lg:ml-0 lg:block">
          <p className="text-[10px] font-medium uppercase tracking-[.17em] text-[color:var(--muted)]">Workspace</p>
          <h1 className="mt-0.5 text-lg font-semibold tracking-[-.015em] text-[color:var(--text)]">{current}</h1>
        </div>

        <div className="relative mx-auto w-full max-w-2xl">
          <Search className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-[color:var(--muted)]" size={17}/>
          <input
            value={search}
            onFocus={() => setSearchOpen(true)}
            onBlur={() => setTimeout(() => setSearchOpen(false), 120)}
            onChange={(e) => {setSearch(e.target.value);setSearchOpen(true)}}
            onKeyDown={(e) => {if(e.key === 'Enter' && matches[0]) chooseSearch(matches[0][0])}}
            className="input h-11 pl-11 pr-4"
            placeholder="Search pages and tools..."
          />
          {searchOpen && search.trim() && <div className="absolute left-0 right-0 top-12 z-50 overflow-hidden rounded-2xl border bg-[color:var(--panel)] p-2 shadow-2xl" style={{borderColor:'var(--border)'}}>
            {matches.length ? matches.map(([href,label,Icon]) => <button key={href} onMouseDown={(e) => e.preventDefault()} onClick={() => chooseSearch(href)} className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm font-medium text-[color:var(--text)] hover:bg-[color:var(--panel-soft)]"><Icon size={17} className="text-indigo-500"/>{label}</button>) : <p className="px-3 py-4 text-center text-sm text-[color:var(--muted)]">No matching page</p>}
          </div>}
        </div>

        <div className="relative flex items-center gap-2">
          <button className="icon-button" onClick={toggleTheme} title={isDark ? 'Switch to light mode' : 'Switch to dark mode'} aria-label={isDark ? 'Switch to light mode' : 'Switch to dark mode'}>{isDark ? <Sun size={18}/> : <Moon size={18}/>}</button>
          <button className="icon-button hidden sm:grid" onClick={() => setNoticeOpen(!noticeOpen)} aria-label="Notifications"><Bell size={18}/><span className="absolute right-2 top-2 h-2 w-2 rounded-full bg-emerald-500 ring-2 ring-[color:var(--panel)]"/></button>
          {noticeOpen && <div className="absolute right-12 top-12 w-72 rounded-2xl border bg-[color:var(--panel)] p-4 shadow-2xl" style={{borderColor:'var(--border)'}}><p className="font-semibold text-[color:var(--text)]">Notifications</p><p className="mt-2 text-sm leading-6 text-[color:var(--muted)]">Your workspace is online. Task and support alerts will appear here.</p></div>}

          <button onClick={() => setProfileOpen(!profileOpen)} className="ml-1 flex items-center gap-2 rounded-xl p-1.5 transition hover:bg-[color:var(--panel-soft)]">
            <div className="grid h-9 w-9 place-items-center rounded-full bg-gradient-to-br from-indigo-500 to-violet-500 text-sm font-medium text-white">{user?.first_name?.[0] || 'F'}</div>
            <div className="hidden max-w-[135px] text-left xl:block"><p className="truncate text-sm font-medium text-[color:var(--text)]">{user?.first_name} {user?.last_name}</p><p className="truncate text-[11px] text-[color:var(--muted)]">{user?.email}</p></div><ChevronDown className="hidden text-[color:var(--muted)] xl:block" size={15}/>
          </button>
          {profileOpen && <div className="absolute right-0 top-12 w-56 rounded-2xl border bg-[color:var(--panel)] p-2 shadow-2xl" style={{borderColor:'var(--border)'}}><button onClick={() => {navigate('/settings');setProfileOpen(false)}} className="btn-ghost w-full justify-start"><Settings size={16}/>Workspace settings</button><button onClick={logout} className="btn-ghost w-full justify-start text-rose-500"><LogOut size={16}/>Sign out</button></div>}
        </div>
      </header>
      <div className="app-content p-5 sm:p-7 lg:p-8"><Outlet/></div>
    </main>
  </div>
}
