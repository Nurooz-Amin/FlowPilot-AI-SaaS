import { Download, Pencil, Plus, Search, Trash2 } from 'lucide-react'
import { useEffect, useState } from 'react'
import api from '../lib/api'
import Modal from './Modal'

const pretty = (value) => value === null || value === undefined || value === ''
  ? '—'
  : String(value).replaceAll('_', ' ').toLowerCase().replace(/\b\w/g, (c) => c.toUpperCase())

export default function ResourcePage({
  title,
  subtitle,
  endpoint,
  columns,
  fields,
  exportName,
  canCreate = true,
  canEdit = true,
  canDelete = true,
  canExport = true,
}) {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [modal, setModal] = useState(false)
  const [editing, setEditing] = useState(null)
  const [form, setForm] = useState({})
  const [error, setError] = useState('')
  const showActions = canEdit || canDelete

  const load = async () => {
    setLoading(true)
    try {
      const { data } = await api.get(`/${endpoint}/`, { params: { search } })
      setItems(data.results || data)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    const timer = setTimeout(load, 250)
    return () => clearTimeout(timer)
  }, [search, endpoint])

  const openCreate = () => {
    setEditing(null)
    setForm({})
    setError('')
    setModal(true)
  }

  const openEdit = (item) => {
    const values = {}
    fields.forEach((field) => {
      let value = item[field.name] ?? ''
      if (field.type === 'datetime-local' && value) value = String(value).slice(0, 16)
      values[field.name] = value
    })
    setEditing(item)
    setForm(values)
    setError('')
    setModal(true)
  }

  const submit = async (event) => {
    event.preventDefault()
    setError('')
    try {
      const payload = { ...form }
      fields.forEach((field) => {
        if (field.type === 'number' && payload[field.name] !== '') payload[field.name] = Number(payload[field.name])
        if (payload[field.name] === '') delete payload[field.name]
      })
      if (editing) await api.patch(`/${endpoint}/${editing.id}/`, payload)
      else await api.post(`/${endpoint}/`, payload)
      setModal(false)
      setEditing(null)
      setForm({})
      load()
    } catch (requestError) {
      setError(JSON.stringify(requestError.response?.data || 'Could not save record.'))
    }
  }

  const remove = async (id) => {
    if (!confirm('Delete this record?')) return
    await api.delete(`/${endpoint}/${id}/`)
    load()
  }

  const download = async () => {
    const { data } = await api.get('/reports/csv/', {
      params: { resource: exportName || endpoint },
      responseType: 'blob',
    })
    const url = URL.createObjectURL(data)
    const anchor = document.createElement('a')
    anchor.href = url
    anchor.download = `flowpilot-${exportName || endpoint}.csv`
    anchor.click()
    URL.revokeObjectURL(url)
  }

  return <div className="space-y-6">
    <div className="flex flex-col justify-between gap-4 md:flex-row md:items-end">
      <div>
        <p className="page-kicker">Operations workspace</p>
        <h2 className="page-title">{title}</h2>
        <p className="page-subtitle max-w-2xl">{subtitle}</p>
      </div>
      <div className="flex gap-2">
        {canExport && <button className="btn-secondary" onClick={download}><Download size={17} />CSV</button>}
        {canCreate && <button className="btn-primary" onClick={openCreate}><Plus size={17} />New {title.replace(/s$/, '')}</button>}
      </div>
    </div>

    <div className="panel overflow-hidden">
      <div className="flex items-center border-b p-4" style={{borderColor:'var(--border)'}}>
        <Search className="mr-3 text-[color:var(--muted)]" size={18} />
        <input value={search} onChange={(e) => setSearch(e.target.value)} className="w-full bg-transparent text-sm text-[color:var(--text)] outline-none placeholder:text-[color:var(--subtle)]" placeholder={`Search ${title.toLowerCase()}...`} />
      </div>
      <div className="overflow-x-auto">
        <table className="w-full min-w-[760px] text-left">
          <thead><tr className="border-b bg-[color:var(--panel-soft)]" style={{borderColor:'var(--border)'}}>
            {columns.map((column) => <th key={column.key} className="px-5 py-3 text-xs font-semibold uppercase tracking-wider text-[color:var(--muted)]">{column.label}</th>)}
            {showActions && <th className="px-5 py-3" />}
          </tr></thead>
          <tbody>
            {loading
              ? <tr><td colSpan={columns.length + (showActions ? 1 : 0)} className="px-5 py-16 text-center text-[color:var(--muted)]">Loading...</td></tr>
              : items.length === 0
                ? <tr><td colSpan={columns.length + (showActions ? 1 : 0)} className="px-5 py-16 text-center text-[color:var(--muted)]">No records yet.</td></tr>
                : items.map((item) => <tr key={item.id} className="border-b transition hover:bg-[color:var(--panel-soft)]" style={{borderColor:'var(--border)'}}>
                  {columns.map((column) => <td key={column.key} className="px-5 py-4 text-sm text-[color:var(--text)]">
                    {column.badge ? <span className="badge">{pretty(item[column.key])}</span> : column.render ? column.render(item) : pretty(item[column.key])}
                  </td>)}
                  {showActions && <td className="px-5 py-4"><div className="flex justify-end gap-1">
                    {canEdit && <button onClick={() => openEdit(item)} className="rounded-lg p-2 text-[color:var(--muted)] transition hover:bg-indigo-500/10 hover:text-indigo-500"><Pencil size={16} /></button>}
                    {canDelete && <button onClick={() => remove(item.id)} className="rounded-lg p-2 text-[color:var(--subtle)] transition hover:bg-rose-400/10 hover:text-rose-300"><Trash2 size={16} /></button>}
                  </div></td>}
                </tr>)}
          </tbody>
        </table>
      </div>
    </div>

    <Modal open={modal} onClose={() => setModal(false)} title={`${editing ? 'Edit' : 'Create'} ${title.replace(/s$/, '')}`}>
      <form className="space-y-4" onSubmit={submit}>
        {fields.map((field) => <div key={field.name}>
          <label className="label">{field.label}</label>
          {field.type === 'textarea'
            ? <textarea className="input min-h-24" value={form[field.name] || ''} onChange={(e) => setForm({ ...form, [field.name]: e.target.value })} required={field.required} />
            : field.type === 'select'
              ? <select className="input" value={form[field.name] || ''} onChange={(e) => setForm({ ...form, [field.name]: e.target.value })} required={field.required}>
                <option value="">Select...</option>
                {field.options.map((option) => <option key={option.value || option} value={option.value || option}>{option.label || pretty(option)}</option>)}
              </select>
              : <input className="input" type={field.type || 'text'} value={form[field.name] || ''} onChange={(e) => setForm({ ...form, [field.name]: e.target.value })} required={field.required} />}
        </div>)}
        {error && <p className="rounded-xl bg-rose-400/10 p-3 text-sm text-rose-300">{error}</p>}
        <button className="btn-primary w-full">{editing ? 'Save changes' : 'Create record'}</button>
      </form>
    </Modal>
  </div>
}
