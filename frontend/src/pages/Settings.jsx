import { CreditCard, ExternalLink, ShieldCheck } from 'lucide-react'
import { useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import api from '../lib/api'

export default function Settings() {
  const { user } = useAuth()
  const [plans,setPlans] = useState([])
  const [subs,setSubs] = useState([])
  const [error,setError] = useState('')

  useEffect(() => {
    api.get('/plans/').then((response) => setPlans(response.data)).catch(() => {})
    api.get('/subscriptions/').then((response) => setSubs(response.data.results || response.data)).catch(() => {})
  }, [])

  const checkout = async (id) => {
    setError('')
    try {
      const { data } = await api.post('/billing/checkout/',{plan_id:id})
      window.location.href = data.checkout_url
    } catch (requestError) {
      setError(requestError.response?.data?.detail || 'Could not start checkout.')
    }
  }

  return <div className="space-y-7">
    <div>
      <p className="page-kicker">Workspace controls</p>
      <h2 className="page-title">Settings & billing</h2>
      <p className="page-subtitle">Manage workspace identity, security and subscription capacity.</p>
    </div>

    <div className="grid gap-5 lg:grid-cols-2">
      <div className="panel p-6">
        <div className="flex items-center gap-3"><div className="grid h-10 w-10 place-items-center rounded-xl bg-emerald-500/10 text-emerald-500"><ShieldCheck size={20}/></div><div><h3 className="section-title">Account security</h3><p className="text-sm text-[color:var(--muted)]">JWT access and rotating refresh tokens</p></div></div>
        <dl className="mt-6 space-y-4 text-sm">
          <div className="flex justify-between gap-4"><dt className="text-[color:var(--muted)]">Email</dt><dd className="text-right text-[color:var(--text)]">{user.email}</dd></div>
          <div className="flex justify-between gap-4"><dt className="text-[color:var(--muted)]">Role</dt><dd className="badge">{user.role}</dd></div>
          <div className="flex justify-between gap-4"><dt className="text-[color:var(--muted)]">Company</dt><dd className="text-right text-[color:var(--text)]">{user.company_name}</dd></div>
        </dl>
      </div>

      <div className="panel p-6">
        <div className="flex items-center gap-3"><div className="grid h-10 w-10 place-items-center rounded-xl bg-indigo-500/10 text-indigo-500"><CreditCard size={20}/></div><div><h3 className="section-title">Current subscription</h3><p className="text-sm text-[color:var(--muted)]">Stripe-backed recurring billing</p></div></div>
        {subs[0] ? <div className="mt-6"><p className="text-2xl font-semibold tracking-tight text-[color:var(--text)]">{subs[0].plan_details.name}</p><p className="mt-1 text-sm text-[color:var(--muted)]">Status: {subs[0].status}</p></div> : <p className="mt-6 text-sm text-[color:var(--muted)]">No subscription record yet.</p>}
      </div>
    </div>

    {error && <div className="rounded-xl border border-amber-400/20 bg-amber-400/10 p-4 text-sm text-amber-600 dark:text-amber-300">{error}</div>}

    <div>
      <h3 className="text-xl font-semibold tracking-tight text-[color:var(--text)]">Plans that grow with you</h3>
      <div className="mt-4 grid gap-4 lg:grid-cols-3">
        {plans.map((plan,index) => <div key={plan.id} className={`panel panel-hover p-6 ${index===1?'ring-1 ring-indigo-400/35':''}`}>
          <div className="flex items-center justify-between"><h4 className="text-lg font-semibold text-[color:var(--text)]">{plan.name}</h4>{index===1&&<span className="badge text-indigo-500">Recommended</span>}</div>
          <div className="mt-5"><span className="text-4xl font-semibold tracking-[-.035em] text-[color:var(--text)]">${Number(plan.monthly_price)}</span><span className="text-[color:var(--muted)]"> / month</span></div>
          <ul className="mt-6 space-y-3 text-sm text-[color:var(--muted)]">{plan.features.map((feature)=><li key={feature} className="flex gap-2"><span className="text-emerald-500">✓</span>{feature}</li>)}</ul>
          <button onClick={()=>checkout(plan.id)} className={index===1?'btn-primary mt-7 w-full':'btn-secondary mt-7 w-full'}>Choose {plan.name}<ExternalLink size={15}/></button>
        </div>)}
      </div>
    </div>
  </div>
}
