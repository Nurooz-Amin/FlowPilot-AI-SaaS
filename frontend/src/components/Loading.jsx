export default function Loading({ full=false }) {
  return <div className={`${full ? 'min-h-screen' : 'min-h-48'} grid place-items-center`}><div className="h-10 w-10 animate-spin rounded-full border-2 border-slate-700 border-t-teal-300"/></div>
}
