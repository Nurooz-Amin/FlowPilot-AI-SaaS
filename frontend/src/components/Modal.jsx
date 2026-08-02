import { X } from 'lucide-react'
export default function Modal({ open, onClose, title, children }) {
  if (!open) return null
  return <div className="fixed inset-0 z-50 grid place-items-center bg-slate-950/65 p-4 backdrop-blur-sm" onMouseDown={onClose}>
    <div className="panel max-h-[90vh] w-full max-w-2xl overflow-auto p-6" onMouseDown={(event)=>event.stopPropagation()}>
      <div className="mb-5 flex items-center justify-between"><h2 className="text-xl font-semibold text-[color:var(--text)]">{title}</h2><button onClick={onClose} className="icon-button h-9 w-9"><X size={17}/></button></div>
      {children}
    </div>
  </div>
}
