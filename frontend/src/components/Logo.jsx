import { Waypoints } from 'lucide-react'

export default function Logo({ lightOnDark = false }) {
  return <div className="flex items-center gap-3">
    <div className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-gradient-to-br from-indigo-400 to-violet-500 text-white shadow-lg shadow-indigo-950/20"><Waypoints size={21}/></div>
    <div>
      <div className={`text-lg font-semibold tracking-[-.02em] ${lightOnDark ? 'text-white' : 'text-[color:var(--text)]'}`}>FlowPilot <span className="text-indigo-400">AI</span></div>
      <div className={`text-[9px] font-medium uppercase tracking-[.24em] ${lightOnDark ? 'text-indigo-200/60' : 'text-[color:var(--muted)]'}`}>Business OS</div>
    </div>
  </div>
}
