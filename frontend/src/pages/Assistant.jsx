import { Bot, Check, Copy, Menu, MessageSquarePlus, MoreHorizontal, Plus, Send, Sparkles, Trash2, X } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import api from '../lib/api'
import ChatMarkdown from '../components/ChatMarkdown'

const prompts = [
  'Summarize our current business health',
  'Which tasks need immediate attention?',
  'Show our highest-value leads and next actions',
  'What do our documents say about onboarding?',
]

const welcome = {role:'assistant',content:'## Welcome to FlowPilot AI\nAsk me about your **tasks, leads, customers, support tickets, metrics, or uploaded documents**. I remember the current conversation and only use data from your company workspace.'}

export default function Assistant() {
  const [messages,setMessages] = useState([welcome])
  const [input,setInput] = useState('')
  const [conversation,setConversation] = useState(null)
  const [conversations,setConversations] = useState([])
  const [busy,setBusy] = useState(false)
  const [loadingConversation,setLoadingConversation] = useState(false)
  const [provider,setProvider] = useState({provider:'local',configured:false,model:'FlowPilot Local Copilot'})
  const [historyOpen,setHistoryOpen] = useState(false)
  const [copied,setCopied] = useState(null)
  const bottomRef = useRef(null)
  const textRef = useRef(null)

  const loadConversations = async () => {
    const {data} = await api.get('/ai/conversations/', {params:{ordering:'-updated_at'}})
    setConversations(data.results || data)
  }

  useEffect(() => {
    loadConversations().catch(()=>{})
    api.get('/ai/status/').then((r)=>setProvider(r.data)).catch(()=>{})
  }, [])
  useEffect(() => { bottomRef.current?.scrollIntoView({behavior:'smooth'}) }, [messages,busy])

  const newChat = () => {
    setConversation(null)
    setMessages([welcome])
    setInput('')
    setHistoryOpen(false)
    setTimeout(()=>textRef.current?.focus(),50)
  }

  const openConversation = async (id) => {
    setLoadingConversation(true)
    try {
      const {data} = await api.get(`/ai/conversations/${id}/`)
      setConversation(data.id)
      setMessages(data.messages?.length ? data.messages : [welcome])
      setHistoryOpen(false)
    } finally { setLoadingConversation(false) }
  }

  const removeConversation = async (event,id) => {
    event.stopPropagation()
    if (!confirm('Delete this AI conversation?')) return
    await api.delete(`/ai/conversations/${id}/`)
    if (conversation === id) newChat()
    loadConversations()
  }

  const send = async (text=input) => {
    const value = text.trim()
    if (!value || busy) return
    setMessages((current)=>[...current,{role:'user',content:value,created_at:new Date().toISOString()}])
    setInput('')
    setBusy(true)
    try {
      const {data} = await api.post('/ai/chat/',{message:value,conversation_id:conversation})
      setConversation(data.conversation_id)
      setMessages((current)=>[...current,{...data.message,provider:data.provider}])
      loadConversations()
    } catch (error) {
      setMessages((current)=>[...current,{role:'assistant',content:`> ${error.response?.data?.detail || 'The assistant could not respond. Check the backend and AI configuration.'}`}])
    } finally { setBusy(false) }
  }

  const copy = async (content,index) => {
    await navigator.clipboard.writeText(content)
    setCopied(index)
    setTimeout(()=>setCopied(null),1200)
  }

  return <div className="mx-auto max-w-[1500px] space-y-5">
    <div className="flex flex-col justify-between gap-4 md:flex-row md:items-end"><div><p className="page-kicker">Intelligence / AI Assistant</p><h2 className="page-title">Business copilot</h2><p className="page-subtitle">A conversational assistant grounded in your company records and processed documents.</p></div><div className="flex items-center gap-2"><span className="badge"><span className={`mr-2 h-2 w-2 rounded-full ${provider.configured?'bg-emerald-500':'bg-amber-500'}`}/>{provider.model}</span><button onClick={newChat} className="btn-primary"><Plus size={17}/>New chat</button></div></div>

    <div className="panel relative flex min-h-[680px] overflow-hidden">
      <aside className={`absolute inset-y-0 left-0 z-20 w-72 border-r bg-[color:var(--panel)] p-3 transition-transform lg:static lg:translate-x-0 ${historyOpen?'translate-x-0':'-translate-x-full'}`} style={{borderColor:'var(--border)'}}>
        <div className="mb-3 flex items-center justify-between px-2 py-2"><div><p className="text-sm font-semibold text-[color:var(--text)]">Conversation history</p><p className="text-xs text-[color:var(--muted)]">Private to your account</p></div><button className="icon-button h-8 w-8 lg:hidden" onClick={()=>setHistoryOpen(false)}><X size={15}/></button></div>
        <button onClick={newChat} className="btn-secondary mb-3 w-full justify-start"><MessageSquarePlus size={16}/>Start a new conversation</button>
        <div className="space-y-1 overflow-y-auto lg:max-h-[570px]">{conversations.map((item)=><button key={item.id} onClick={()=>openConversation(item.id)} className={`group w-full rounded-xl p-3 text-left transition ${conversation===item.id?'bg-indigo-500/10 ring-1 ring-indigo-500/20':'hover:bg-[color:var(--panel-soft)]'}`}><div className="flex items-start gap-2"><div className="min-w-0 flex-1"><p className="truncate text-sm font-medium text-[color:var(--text)]">{item.title}</p><p className="mt-1 line-clamp-2 text-xs leading-5 text-[color:var(--muted)]">{item.last_message || 'New conversation'}</p><p className="mt-2 text-[10px] font-medium uppercase tracking-wider text-[color:var(--muted)]">{item.message_count || 0} messages</p></div><span onClick={(e)=>removeConversation(e,item.id)} className="rounded-lg p-1.5 text-[color:var(--muted)] opacity-0 hover:bg-rose-500/10 hover:text-rose-500 group-hover:opacity-100"><Trash2 size={14}/></span></div></button>)}</div>
      </aside>

      <section className="flex min-w-0 flex-1 flex-col bg-[color:var(--panel-soft)]">
        <div className="flex h-16 items-center gap-3 border-b bg-[color:var(--panel)] px-4 sm:px-5" style={{borderColor:'var(--border)'}}><button className="icon-button lg:hidden" onClick={()=>setHistoryOpen(true)}><Menu size={18}/></button><div className="grid h-10 w-10 place-items-center rounded-xl bg-gradient-to-br from-indigo-500 to-violet-500 text-white"><Bot size={21}/></div><div><p className="font-semibold text-[color:var(--text)]">FlowPilot AI</p><p className="text-xs text-[color:var(--muted)]">Company-scoped · Conversation memory · Document RAG</p></div><MoreHorizontal className="ml-auto text-[color:var(--muted)]" size={19}/></div>

        <div className="flex-1 overflow-y-auto px-4 py-6 sm:px-7 lg:px-10">
          <div className="mx-auto max-w-4xl space-y-6">
            {loadingConversation && <div className="text-center text-sm text-[color:var(--muted)]">Loading conversation...</div>}
            {!loadingConversation && messages.map((message,index)=><div key={message.id || index} className={`group flex items-start gap-3 ${message.role==='user'?'flex-row-reverse':''}`}>
              <div className={`grid h-8 w-8 shrink-0 place-items-center rounded-lg text-xs font-semibold ${message.role==='user'?'bg-[color:var(--text)] text-[color:var(--panel)]':'bg-indigo-500 text-white'}`}>{message.role==='user'?'You':<Sparkles size={15}/>}</div>
              <div className={`max-w-[88%] rounded-2xl px-4 py-3.5 text-sm leading-6 shadow-sm sm:max-w-[82%] ${message.role==='user'?'bg-indigo-600 text-white':'border bg-[color:var(--panel)] text-[color:var(--text)]'}`} style={message.role==='assistant'?{borderColor:'var(--border)'}:{}}>
                {message.role==='assistant'?<ChatMarkdown content={message.content}/>:<p className="whitespace-pre-wrap">{message.content}</p>}
                {message.sources?.length>0 && <div className="mt-4 border-t pt-3" style={{borderColor:'var(--border)'}}><p className="mb-2 text-[10px] font-semibold uppercase tracking-wider text-[color:var(--muted)]">Referenced documents</p><div className="flex flex-wrap gap-2">{message.sources.map((source)=><span key={source.document_id} className="badge">{source.title}</span>)}</div></div>}
                {message.role==='assistant' && <button onClick={()=>copy(message.content,index)} className="mt-3 flex items-center gap-1.5 text-[11px] font-medium text-[color:var(--muted)] opacity-0 transition hover:text-indigo-500 group-hover:opacity-100">{copied===index?<Check size={13}/>:<Copy size={13}/>} {copied===index?'Copied':'Copy response'}</button>}
              </div>
            </div>)}
            {busy && <div className="flex items-start gap-3"><div className="grid h-8 w-8 place-items-center rounded-lg bg-indigo-500 text-white"><Sparkles className="animate-pulse" size={15}/></div><div className="flex items-center gap-2 rounded-2xl border bg-[color:var(--panel)] px-4 py-3 text-sm text-[color:var(--muted)]" style={{borderColor:'var(--border)'}}><span className="h-2 w-2 animate-bounce rounded-full bg-indigo-500"/><span className="h-2 w-2 animate-bounce rounded-full bg-indigo-500 [animation-delay:120ms]"/><span className="h-2 w-2 animate-bounce rounded-full bg-indigo-500 [animation-delay:240ms]"/></div></div>}
            <div ref={bottomRef}/>
          </div>
        </div>

        <div className="border-t bg-[color:var(--panel)] p-4 sm:p-5" style={{borderColor:'var(--border)'}}><div className="mx-auto max-w-4xl"><div className="mb-3 flex gap-2 overflow-x-auto pb-1">{prompts.map((prompt)=><button key={prompt} onClick={()=>send(prompt)} className="shrink-0 rounded-full border px-3 py-1.5 text-xs font-semibold text-[color:var(--muted)] transition hover:border-indigo-400 hover:text-indigo-500" style={{borderColor:'var(--border)'}}>{prompt}</button>)}</div><div className="flex items-end gap-2 rounded-2xl border bg-[color:var(--panel-soft)] p-2" style={{borderColor:'var(--border)'}}><textarea ref={textRef} value={input} onChange={(e)=>setInput(e.target.value)} onKeyDown={(e)=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send()}}} rows={1} className="max-h-40 min-h-[46px] flex-1 resize-none bg-transparent px-3 py-3 text-sm text-[color:var(--text)] outline-none placeholder:text-[color:var(--muted)]" placeholder="Message FlowPilot AI..."/><button onClick={()=>send()} disabled={busy||!input.trim()} className="btn-primary h-11 w-11 shrink-0 px-0"><Send size={18}/></button></div><p className="mt-2 text-center text-[10px] text-[color:var(--muted)]">FlowPilot may make mistakes. Verify important business decisions and source records.</p></div></div>
      </section>
    </div>
  </div>
}
