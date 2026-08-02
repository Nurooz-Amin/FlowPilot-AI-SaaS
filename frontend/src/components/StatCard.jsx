export default function StatCard({ title, value, icon: Icon, hint, trend, children, accent = 'var(--chart-1)' }) {
  const positive = Number(trend) >= 0
  return <div className="panel panel-hover overflow-hidden">
    <div className="h-1" style={{background:`linear-gradient(90deg, ${accent}, transparent)`}}/>
    <div className="flex items-start justify-between p-5 pb-3">
      <div>
        <p className="metric-label">{title}</p>
        <p className="metric-value mt-2">{value}</p>
        {hint && <p className="mt-1.5 text-xs text-[color:var(--muted)]">{hint}</p>}
      </div>
      <div className="grid h-10 w-10 place-items-center rounded-xl" style={{background:`color-mix(in srgb, ${accent} 12%, transparent)`, color:accent}}><Icon size={19}/></div>
    </div>
    {trend !== undefined && trend !== null && <div className="px-5 pb-3 text-xs font-medium"><span className={positive ? 'text-emerald-500' : 'text-rose-500'}>{positive ? '↗' : '↘'} {Math.abs(Number(trend)).toFixed(1)}%</span><span className="ml-2 text-[color:var(--muted)]">vs last period</span></div>}
    {children && <div className="h-24 border-t px-2 pt-2" style={{borderColor:'var(--border)'}}>{children}</div>}
  </div>
}
