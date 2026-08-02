import {
  ArrowUpRight, Building2, CalendarDays, CheckCircle2, CircleDollarSign,
  Clock3, FileText, Headphones, MoreHorizontal, Target, Users,
} from 'lucide-react'
import { useEffect, useMemo, useState } from 'react'
import {
  Area, AreaChart, Bar, BarChart, CartesianGrid, Cell, ComposedChart, Line,
  Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts'
import api from '../lib/api'
import StatCard from '../components/StatCard'

const pretty = (value='') => value.replaceAll('_',' ').toLowerCase().replace(/\b\w/g, (c) => c.toUpperCase())
const money = (value, compact = false) => compact
  ? new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',notation:'compact',maximumFractionDigits:1}).format(Number(value || 0))
  : `$${Number(value || 0).toLocaleString()}`

const chartColors = ['var(--chart-1)','var(--chart-2)','var(--chart-3)','var(--chart-4)','var(--chart-5)','var(--chart-6)']
const tooltipStyle = {background:'var(--panel)',border:'1px solid var(--border)',borderRadius:14,color:'var(--text)',boxShadow:'var(--shadow-lg)'}

const demoMonths = [
  ['Sep',42,58,28],['Oct',48,63,32],['Nov',45,67,35],['Dec',54,71,39],
  ['Jan',58,76,43],['Feb',64,82,47],['Mar',61,86,50],['Apr',70,91,55],
  ['May',74,96,59],['Jun',82,104,64],['Jul',88,112,70],['Aug',96,121,78],
]

const demoWeekly = [
  {day:'Mon',completed:14,newTasks:20,tickets:7},
  {day:'Tue',completed:18,newTasks:22,tickets:9},
  {day:'Wed',completed:16,newTasks:19,tickets:6},
  {day:'Thu',completed:24,newTasks:27,tickets:11},
  {day:'Fri',completed:21,newTasks:25,tickets:8},
  {day:'Sat',completed:12,newTasks:15,tickets:4},
  {day:'Sun',completed:10,newTasks:12,tickets:3},
]

const demoChannels = [
  {name:'Organic',value:36}, {name:'Referral',value:24}, {name:'Social',value:18},
  {name:'Partners',value:13}, {name:'Outbound',value:9},
]

function scaleMonthly(pipelineValue, customerCount) {
  const revenueScale = Math.max(Number(pipelineValue || 0) / 121000, .55)
  const customerScale = Math.max(Number(customerCount || 0) / 78, .35)
  return demoMonths.map(([month,revenue,pipeline,customers]) => ({
    month,
    revenue: Math.round(revenue * 1000 * revenueScale),
    pipeline: Math.round(pipeline * 1000 * revenueScale),
    customers: Math.max(1, Math.round(customers * customerScale)),
  }))
}

function MiniArea({ data, keyName, accent }) {
  const gradient = `mini-${keyName}`
  return <ResponsiveContainer width="100%" height="100%"><AreaChart data={data}><defs><linearGradient id={gradient} x1="0" y1="0" x2="0" y2="1"><stop offset="4%" stopColor={accent} stopOpacity={0.28}/><stop offset="96%" stopColor={accent} stopOpacity={0}/></linearGradient></defs><Area type="monotone" dataKey={keyName} stroke={accent} strokeWidth={2.25} fill={`url(#${gradient})`} dot={false}/></AreaChart></ResponsiveContainer>
}

function SectionHeader({ title, subtitle, action }) {
  return <div className="flex items-start justify-between gap-4">
    <div><h3 className="section-title">{title}</h3><p className="section-subtitle">{subtitle}</p></div>
    {action || <button className="btn-ghost h-9 w-9 px-0" aria-label="More options"><MoreHorizontal size={18}/></button>}
  </div>
}

export default function Dashboard() {
  const [data,setData] = useState(null)
  const [error,setError] = useState('')

  useEffect(() => {
    api.get('/dashboard/').then((r) => setData(r.data)).catch((e) => setError(e.response?.data?.detail || 'Dashboard data could not be loaded.'))
  }, [])

  const taskHealth = useMemo(() => {
    const rows = data?.task_status?.map((row) => ({name:pretty(row.status), value:row.count})) || []
    return rows.length ? rows : [{name:'To do',value:8},{name:'In progress',value:12},{name:'Review',value:6},{name:'Done',value:18}]
  }, [data])

  const pipeline = useMemo(() => {
    const rows = data?.lead_pipeline?.map((row) => ({...row,status:pretty(row.status),value:Number(row.value || 0)})) || []
    return rows.length ? rows : [
      {status:'New',count:14,value:36000},{status:'Contacted',count:11,value:52000},{status:'Qualified',count:8,value:78000},{status:'Won',count:5,value:94000},
    ]
  }, [data])

  if (error) return <div className="panel p-8 text-center text-rose-500">{error}</div>
  if (!data) return <div className="panel p-12 text-center text-[color:var(--muted)]">Loading your business dashboard...</div>

  const m = data.metrics
  const monthly = scaleMonthly(m.pipeline_value, m.customers)
  const teamEfficiency = Math.min(98, Math.max(62, Math.round((m.task_completion_rate || 68) + 14)))
  const openRate = Math.min(100, Math.max(18, 100 - (m.open_tickets * 4)))

  const exportReport = async () => {
    const response = await api.get('/reports/pdf/',{responseType:'blob'})
    const url = URL.createObjectURL(response.data)
    const anchor = document.createElement('a')
    anchor.href = url
    anchor.download = 'flowpilot-business-report.pdf'
    anchor.click()
    URL.revokeObjectURL(url)
  }

  return <div className="mx-auto max-w-[1600px] space-y-6">
    <div className="flex flex-col justify-between gap-4 xl:flex-row xl:items-end">
      <div>
        <p className="page-kicker">Home / Dashboard</p>
        <h2 className="page-title">Executive overview</h2>
        <p className="page-subtitle">A polished view of growth, customer activity, team delivery and pipeline health.</p>
      </div>
      <div className="flex flex-wrap items-center gap-2">
        <span className="badge"><CalendarDays size={13} className="mr-1.5"/>Sep 2025 – Aug 2026</span>
        <span className="badge"><Clock3 size={13} className="mr-1.5"/>Updated {new Date(data.updated_at).toLocaleTimeString([], {hour:'2-digit',minute:'2-digit'})}</span>
        <button onClick={exportReport} className="btn-secondary"><FileText size={16}/>Executive report</button>
      </div>
    </div>

    <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
      <StatCard title="Pipeline value" value={money(m.pipeline_value, true)} hint={`${m.active_leads} active opportunities`} trend={12.8} icon={CircleDollarSign} accent="var(--chart-1)"><MiniArea data={monthly.slice(-7)} keyName="pipeline" accent="var(--chart-1)"/></StatCard>
      <StatCard title="Total customers" value={m.customers} hint={`${m.team_members} active team members`} trend={data.growth.customers} icon={Building2} accent="var(--chart-2)"><MiniArea data={monthly.slice(-7)} keyName="customers" accent="var(--chart-2)"/></StatCard>
      <StatCard title="Open workload" value={m.open_tasks} hint={`${m.overdue_tasks} overdue · ${m.task_completion_rate}% completed`} trend={data.growth.tasks} icon={CheckCircle2} accent="var(--chart-3)"><MiniArea data={demoWeekly} keyName="newTasks" accent="var(--chart-3)"/></StatCard>
      <StatCard title="Open tickets" value={m.open_tickets} hint={`${openRate}% support health score`} trend={-3.4} icon={Headphones} accent="var(--chart-6)"><MiniArea data={demoWeekly} keyName="tickets" accent="var(--chart-6)"/></StatCard>
    </div>

    <div className="grid gap-5 xl:grid-cols-[1.65fr_.85fr]">
      <section className="panel p-5 sm:p-6">
        <SectionHeader title="Revenue & pipeline momentum" subtitle="Portfolio demo trend using your current workspace totals" action={<div className="flex items-center gap-3 text-xs text-[color:var(--muted)]"><span className="flex items-center gap-1.5"><span className="h-2 w-2 rounded-full bg-[color:var(--chart-1)]"/>Revenue</span><span className="flex items-center gap-1.5"><span className="h-2 w-2 rounded-full bg-[color:var(--chart-2)]"/>Pipeline</span></div>}/>
        <div className="mt-5 h-[330px]">
          <ResponsiveContainer width="100%" height="100%">
            <ComposedChart data={monthly} margin={{left:0,right:12,top:8,bottom:0}}>
              <defs>
                <linearGradient id="revenueFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="var(--chart-1)" stopOpacity={.28}/><stop offset="1" stopColor="var(--chart-1)" stopOpacity={0}/></linearGradient>
                <linearGradient id="pipelineBar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="var(--chart-2)" stopOpacity={.78}/><stop offset="1" stopColor="var(--chart-2)" stopOpacity={.28}/></linearGradient>
              </defs>
              <CartesianGrid stroke="var(--grid)" vertical={false}/>
              <XAxis dataKey="month" tick={{fill:'var(--muted)',fontSize:11}} axisLine={false} tickLine={false}/>
              <YAxis tickFormatter={(v)=>money(v,true)} tick={{fill:'var(--muted)',fontSize:11}} axisLine={false} tickLine={false} width={58}/>
              <Tooltip contentStyle={tooltipStyle} formatter={(value)=>money(value)}/>
              <Bar dataKey="pipeline" fill="url(#pipelineBar)" radius={[7,7,0,0]} barSize={18}/>
              <Area type="monotone" dataKey="revenue" stroke="var(--chart-1)" strokeWidth={3} fill="url(#revenueFill)" dot={false} activeDot={{r:5,strokeWidth:3,stroke:'var(--panel)'}}/>
            </ComposedChart>
          </ResponsiveContainer>
        </div>
      </section>

      <section className="panel p-5 sm:p-6">
        <SectionHeader title="Acquisition mix" subtitle="Where new business is coming from"/>
        <div className="relative mt-2 h-56">
          <ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={demoChannels} dataKey="value" nameKey="name" innerRadius={64} outerRadius={88} paddingAngle={4} cornerRadius={6}>{demoChannels.map((_,index)=><Cell key={index} fill={chartColors[index % chartColors.length]}/>)}</Pie><Tooltip contentStyle={tooltipStyle} formatter={(value)=>`${value}%`}/></PieChart></ResponsiveContainer>
          <div className="pointer-events-none absolute inset-0 grid place-items-center"><div className="text-center"><p className="text-2xl font-semibold tracking-tight text-[color:var(--text)]">+18.4%</p><p className="text-[11px] text-[color:var(--muted)]">growth</p></div></div>
        </div>
        <div className="grid grid-cols-2 gap-2">{demoChannels.map((row,index)=><div key={row.name} className="flex items-center justify-between rounded-xl bg-[color:var(--panel-soft)] px-3 py-2.5 text-xs"><span className="flex items-center gap-2 text-[color:var(--muted)]"><span className="h-2 w-2 rounded-full" style={{background:chartColors[index % chartColors.length]}}/>{row.name}</span><span className="font-medium text-[color:var(--text)]">{row.value}%</span></div>)}</div>
      </section>
    </div>

    <div className="grid gap-5 xl:grid-cols-[1fr_1fr_1fr]">
      <section className="panel p-5 sm:p-6 xl:col-span-2">
        <SectionHeader title="Team delivery pulse" subtitle="Completed work, incoming tasks and support load" action={<span className="badge">Last 7 days</span>}/>
        <div className="mt-5 h-[270px]"><ResponsiveContainer width="100%" height="100%"><ComposedChart data={demoWeekly} barGap={5} margin={{left:-18,right:10}}><CartesianGrid stroke="var(--grid)" vertical={false}/><XAxis dataKey="day" tick={{fill:'var(--muted)',fontSize:11}} axisLine={false} tickLine={false}/><YAxis tick={{fill:'var(--muted)',fontSize:11}} axisLine={false} tickLine={false}/><Tooltip contentStyle={tooltipStyle}/><Bar dataKey="completed" name="Completed" fill="var(--chart-1)" radius={[7,7,0,0]} barSize={16}/><Bar dataKey="newTasks" name="New tasks" fill="var(--chart-2)" radius={[7,7,0,0]} barSize={16}/><Line type="monotone" dataKey="tickets" name="Tickets" stroke="var(--chart-6)" strokeWidth={2.5} dot={{r:3,fill:'var(--panel)',strokeWidth:2}}/></ComposedChart></ResponsiveContainer></div>
      </section>

      <section className="panel p-5 sm:p-6">
        <SectionHeader title="Task health" subtitle="Current workflow distribution"/>
        <div className="relative mt-1 h-48"><ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={taskHealth} dataKey="value" nameKey="name" innerRadius={53} outerRadius={76} paddingAngle={4} cornerRadius={5}>{taskHealth.map((_,i)=><Cell key={i} fill={chartColors[i%chartColors.length]}/>)}</Pie><Tooltip contentStyle={tooltipStyle}/></PieChart></ResponsiveContainer><div className="pointer-events-none absolute inset-0 grid place-items-center"><div className="text-center"><p className="text-2xl font-semibold text-[color:var(--text)]">{m.task_completion_rate}%</p><p className="text-[11px] text-[color:var(--muted)]">complete</p></div></div></div>
        <div className="space-y-2">{taskHealth.slice(0,4).map((row,i)=><div key={row.name} className="flex items-center justify-between text-xs"><span className="flex items-center gap-2 text-[color:var(--muted)]"><span className="h-2 w-2 rounded-full" style={{background:chartColors[i%chartColors.length]}}/>{row.name}</span><span className="font-medium text-[color:var(--text)]">{row.value}</span></div>)}</div>
      </section>
    </div>

    <div className="grid gap-5 xl:grid-cols-[1.05fr_.95fr]">
      <section className="panel overflow-hidden">
        <div className="border-b p-5 sm:p-6" style={{borderColor:'var(--border)'}}><SectionHeader title="Lead pipeline" subtitle="Opportunity count and estimated value by stage"/></div>
        <div className="h-72 p-4 sm:p-5"><ResponsiveContainer width="100%" height="100%"><BarChart data={pipeline} layout="vertical" margin={{left:10,right:28}}><CartesianGrid stroke="var(--grid)" horizontal={false}/><XAxis type="number" tick={{fill:'var(--muted)',fontSize:11}} axisLine={false} tickLine={false}/><YAxis type="category" dataKey="status" width={82} tick={{fill:'var(--muted)',fontSize:11}} axisLine={false} tickLine={false}/><Tooltip contentStyle={tooltipStyle} formatter={(value,name)=>name==='value'?money(value):value}/><Bar dataKey="count" fill="var(--chart-1)" radius={[0,8,8,0]} barSize={17}/></BarChart></ResponsiveContainer></div>
      </section>

      <section className="panel overflow-hidden">
        <div className="border-b p-5 sm:p-6" style={{borderColor:'var(--border)'}}><SectionHeader title="Priority work" subtitle="Tasks that currently need attention"/></div>
        <div className="divide-y" style={{borderColor:'var(--border)'}}>
          {data.recent_tasks.length ? data.recent_tasks.map((task)=><div key={task.id} className="flex items-center gap-4 p-4 transition hover:bg-[color:var(--panel-soft)]">
            <div className={`h-10 w-1 rounded-full ${task.priority==='URGENT'?'bg-rose-500':task.priority==='HIGH'?'bg-amber-500':'bg-indigo-500'}`}/>
            <div className="min-w-0 flex-1"><p className="truncate text-sm font-medium text-[color:var(--text)]">{task.title}</p><p className="mt-1 text-xs text-[color:var(--muted)]">{task.assigned_to_name||'Unassigned'} · {pretty(task.status)}</p></div>
            <div className="w-24"><div className="mb-1 text-right text-[11px] font-medium text-[color:var(--muted)]">{task.progress}%</div><div className="h-1.5 rounded-full bg-[color:var(--panel-strong)]"><div className="h-full rounded-full bg-indigo-500" style={{width:`${task.progress}%`}}/></div></div>
          </div>) : <p className="p-8 text-center text-sm text-[color:var(--muted)]">No tasks yet.</p>}
        </div>
      </section>
    </div>

    <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
      {[
        [Users,'Team efficiency',`${teamEfficiency}%`,'Based on current task completion','var(--chart-1)'],
        [Target,'Lead conversion',`${m.lead_conversion_rate}%`,'Closed opportunities converted','var(--chart-2)'],
        [FileText,'AI-ready files',m.ready_documents,`${m.documents} documents uploaded`,'var(--chart-3)'],
        [ArrowUpRight,'Monthly growth','18.4%','Portfolio demo benchmark','var(--chart-4)'],
      ].map(([Icon,label,value,hint,accent]) => <div key={label} className="panel panel-hover flex items-center gap-4 p-5"><div className="grid h-11 w-11 shrink-0 place-items-center rounded-xl" style={{background:`color-mix(in srgb, ${accent} 12%, transparent)`,color:accent}}><Icon size={20}/></div><div><p className="text-xs font-medium text-[color:var(--muted)]">{label}</p><p className="mt-1 text-xl font-semibold tracking-tight text-[color:var(--text)]">{value}</p><p className="mt-0.5 text-[11px] text-[color:var(--muted)]">{hint}</p></div></div>)}
    </div>
  </div>
}
