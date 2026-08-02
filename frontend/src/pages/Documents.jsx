import { AlertCircle, CheckCircle2, Download, Eye, File, FileText, FileUp, Loader2, RefreshCw, Search, Trash2, UploadCloud, X } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import api from '../lib/api'
import Modal from '../components/Modal'

const statusStyle = {
  READY:'bg-emerald-500/10 text-emerald-600 dark:text-emerald-300',
  PROCESSING:'bg-indigo-500/10 text-indigo-600 dark:text-indigo-300',
  PENDING:'bg-amber-500/10 text-amber-600 dark:text-amber-300',
  FAILED:'bg-rose-500/10 text-rose-600 dark:text-rose-300',
}
const formatSize = (bytes=0) => bytes < 1024 ? `${bytes} B` : bytes < 1024*1024 ? `${(bytes/1024).toFixed(1)} KB` : `${(bytes/1024/1024).toFixed(1)} MB`

export default function Documents() {
  const [items,setItems] = useState([])
  const [file,setFile] = useState(null)
  const [title,setTitle] = useState('')
  const [category,setCategory] = useState('')
  const [busy,setBusy] = useState(false)
  const [loading,setLoading] = useState(true)
  const [error,setError] = useState('')
  const [search,setSearch] = useState('')
  const [dragging,setDragging] = useState(false)
  const [preview,setPreview] = useState(null)
  const [previewLoading,setPreviewLoading] = useState(false)
  const fileRef = useRef(null)

  const load = async () => {
    try {
      const {data}=await api.get('/documents/',{params:{search,ordering:'-created_at'}})
      setItems(data.results||data)
      setError('')
    } catch(e) { setError(e.response?.data?.detail || 'Documents could not be loaded. Make sure backend migrations and Celery are running.') }
    finally { setLoading(false) }
  }

  useEffect(()=>{const timer=setTimeout(load,200);return()=>clearTimeout(timer)},[search])
  useEffect(()=>{
    const active=items.some((doc)=>['PENDING','PROCESSING'].includes(doc.status))
    if(!active)return
    const timer=setInterval(load,3500)
    return()=>clearInterval(timer)
  },[items])

  const selectFile=(selected)=>{
    if(!selected)return
    setFile(selected)
    if(!title)setTitle(selected.name.replace(/\.[^.]+$/,''))
    setError('')
  }

  const upload=async(e)=>{
    e.preventDefault()
    if(!file){setError('Choose a file first.');return}
    setBusy(true);setError('')
    const fd=new FormData()
    fd.append('title',title||file.name)
    fd.append('category',category)
    fd.append('file',file)
    try{
      await api.post('/documents/',fd)
      setFile(null);setTitle('');setCategory('')
      if(fileRef.current)fileRef.current.value=''
      await load()
    }catch(e){
      const data=e.response?.data
      setError(typeof data==='string'?data:JSON.stringify(data||'Upload failed.'))
    }finally{setBusy(false)}
  }

  const showPreview=async(doc)=>{
    setPreview({title:doc.title,text:'',status:doc.status,processing_error:doc.processing_error})
    setPreviewLoading(true)
    try{const{data}=await api.get(`/documents/${doc.id}/preview/`);setPreview(data)}
    catch(e){setPreview((current)=>({...current,processing_error:e.response?.data?.detail||'Preview could not be loaded.'}))}
    finally{setPreviewLoading(false)}
  }

  const download=async(doc)=>{
    try{
      const {data}=await api.get(`/documents/${doc.id}/download/`,{responseType:'blob'})
      const url=URL.createObjectURL(data);const a=document.createElement('a');a.href=url;a.download=doc.file_name||doc.title;a.click();URL.revokeObjectURL(url)
    }catch(e){setError(e.response?.data?.detail||'Download failed.')}
  }

  const reprocess=async(doc)=>{await api.post(`/documents/${doc.id}/reprocess/`);load()}
  const remove=async(doc)=>{if(!confirm(`Delete “${doc.title}”?`))return;await api.delete(`/documents/${doc.id}/`);load()}

  return <div className="space-y-6">
    <div className="flex flex-col justify-between gap-4 md:flex-row md:items-end"><div><p className="page-kicker">Knowledge / Documents</p><h2 className="page-title">Document workspace</h2><p className="page-subtitle">Upload, process, preview and use company files as grounded knowledge for FlowPilot AI.</p></div><div className="badge"><CheckCircle2 size={14} className="mr-1.5 text-emerald-500"/>{items.filter((item)=>item.status==='READY').length} AI-ready files</div></div>

    {error&&<div className="flex items-start gap-3 rounded-2xl border border-rose-500/20 bg-rose-500/10 p-4 text-sm text-rose-600 dark:text-rose-300"><AlertCircle className="mt-0.5 shrink-0" size={18}/><span className="break-all">{error}</span><button className="ml-auto" onClick={()=>setError('')}><X size={16}/></button></div>}

    <form onSubmit={upload} className="panel grid gap-5 p-5 lg:grid-cols-[1fr_1fr] lg:p-6">
      <label onDragOver={(e)=>{e.preventDefault();setDragging(true)}} onDragLeave={()=>setDragging(false)} onDrop={(e)=>{e.preventDefault();setDragging(false);selectFile(e.dataTransfer.files[0])}} className={`grid min-h-48 cursor-pointer place-items-center rounded-2xl border-2 border-dashed p-6 text-center transition ${dragging?'border-indigo-500 bg-indigo-500/10':'border-[color:var(--border)] bg-[color:var(--panel-soft)] hover:border-indigo-400'}`}>
        <input ref={fileRef} type="file" className="hidden" accept=".pdf,.txt,.md,.csv,.json" onChange={(e)=>selectFile(e.target.files[0])}/>
        <div><div className="mx-auto grid h-14 w-14 place-items-center rounded-2xl bg-indigo-500/10 text-indigo-500"><UploadCloud size={27}/></div><p className="mt-4 font-semibold text-[color:var(--text)]">{file?file.name:'Drop a document here'}</p><p className="mt-1 text-sm text-[color:var(--muted)]">or click to browse · PDF, TXT, MD, CSV, JSON · max 10 MB</p>{file&&<p className="mt-2 text-xs font-medium text-indigo-500">{formatSize(file.size)}</p>}</div>
      </label>
      <div className="flex flex-col justify-center space-y-4"><div><label className="label">Document title</label><input className="input" value={title} onChange={(e)=>setTitle(e.target.value)} placeholder="e.g. Employee onboarding handbook" required/></div><div><label className="label">Category</label><input className="input" value={category} onChange={(e)=>setCategory(e.target.value)} placeholder="e.g. HR, Sales, Policy"/></div><button disabled={busy||!file} className="btn-primary w-full sm:w-auto">{busy?<Loader2 className="animate-spin" size={17}/>:<FileUp size={17}/>} {busy?'Uploading and processing...':'Upload document'}</button><p className="text-xs leading-5 text-[color:var(--muted)]">After upload, Celery extracts the text. The status automatically changes from Pending → Processing → Ready.</p></div>
    </form>

    <div className="panel overflow-hidden">
      <div className="flex flex-col gap-3 border-b p-4 sm:flex-row sm:items-center sm:justify-between" style={{borderColor:'var(--border)'}}><div><h3 className="font-semibold text-[color:var(--text)]">Company knowledge library</h3><p className="text-xs text-[color:var(--muted)]">{items.length} document{items.length===1?'':'s'} visible to this company</p></div><div className="relative w-full sm:w-72"><Search className="absolute left-3 top-1/2 -translate-y-1/2 text-[color:var(--muted)]" size={16}/><input className="input h-10 pl-9" value={search} onChange={(e)=>setSearch(e.target.value)} placeholder="Search documents..."/></div></div>
      {loading?<div className="p-14 text-center text-sm text-[color:var(--muted)]">Loading documents...</div>:items.length===0?<div className="grid place-items-center p-14 text-center"><div className="grid h-14 w-14 place-items-center rounded-2xl bg-indigo-500/10 text-indigo-500"><FileText size={25}/></div><h3 className="mt-4 font-semibold text-[color:var(--text)]">No documents yet</h3><p className="mt-1 max-w-md text-sm text-[color:var(--muted)]">Upload your first company document. Once processed, the AI assistant can retrieve relevant passages from it.</p></div>:<div className="overflow-x-auto"><table className="w-full min-w-[920px] text-left"><thead className="table-head"><tr><th className="px-5 py-3 text-xs font-medium uppercase tracking-wider">Document</th><th className="px-5 py-3 text-xs font-medium uppercase tracking-wider">Category</th><th className="px-5 py-3 text-xs font-medium uppercase tracking-wider">Status</th><th className="px-5 py-3 text-xs font-medium uppercase tracking-wider">Uploaded</th><th className="px-5 py-3 text-xs font-medium uppercase tracking-wider">Size</th><th className="px-5 py-3"/></tr></thead><tbody className="divide-y" style={{borderColor:'var(--border)'}}>{items.map((doc)=><tr key={doc.id} className="hover:bg-[color:var(--panel-soft)]"><td className="px-5 py-4"><div className="flex items-center gap-3"><div className="grid h-10 w-10 place-items-center rounded-xl bg-indigo-500/10 text-indigo-500"><File size={18}/></div><div className="min-w-0"><p className="max-w-xs truncate text-sm font-medium text-[color:var(--text)]">{doc.title}</p><p className="mt-0.5 max-w-xs truncate text-xs text-[color:var(--muted)]">{doc.file_name}</p></div></div></td><td className="px-5 py-4 text-sm text-[color:var(--muted)]">{doc.category||'—'}</td><td className="px-5 py-4"><span className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium ${statusStyle[doc.status]||''}`}>{['PENDING','PROCESSING'].includes(doc.status)&&<Loader2 className="animate-spin" size={12}/>} {doc.status}</span>{doc.status==='FAILED'&&<p className="mt-1 max-w-xs truncate text-[10px] text-rose-500">{doc.processing_error}</p>}</td><td className="px-5 py-4 text-sm text-[color:var(--muted)]"><p>{new Date(doc.created_at).toLocaleDateString()}</p><p className="text-xs">{doc.uploaded_by_name||'Team member'}</p></td><td className="px-5 py-4 text-sm text-[color:var(--muted)]">{formatSize(doc.file_size)}</td><td className="px-5 py-4"><div className="flex justify-end gap-1"><button title="Preview extracted text" disabled={doc.status!=='READY'} onClick={()=>showPreview(doc)} className="icon-button h-9 w-9 disabled:cursor-not-allowed disabled:opacity-30"><Eye size={15}/></button><button title="Download" onClick={()=>download(doc)} className="icon-button h-9 w-9"><Download size={15}/></button><button title="Reprocess" onClick={()=>reprocess(doc)} className="icon-button h-9 w-9"><RefreshCw size={15}/></button><button title="Delete" onClick={()=>remove(doc)} className="icon-button h-9 w-9 hover:text-rose-500"><Trash2 size={15}/></button></div></td></tr>)}</tbody></table></div>}
    </div>

    <Modal open={!!preview} onClose={()=>setPreview(null)} title={preview?.title||'Document preview'}>{previewLoading?<div className="grid min-h-56 place-items-center"><Loader2 className="animate-spin text-indigo-500"/></div>:preview?.status==='READY'?<pre className="max-h-[60vh] whitespace-pre-wrap rounded-xl bg-[color:var(--panel-soft)] p-4 text-sm leading-6 text-[color:var(--text)]">{preview.text||'No extractable text was found in this file.'}</pre>:<div className="rounded-xl bg-rose-500/10 p-4 text-sm text-rose-500">{preview?.processing_error||`Document status: ${preview?.status}`}</div>}</Modal>
  </div>
}
