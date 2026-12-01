import { useEffect, useRef, useState } from 'react'

const api = async (path, options = {}) => {
  const token = localStorage.getItem('pharmsight_token')
  const headers = { ...(options.headers || {}) }
  if (token) headers.Authorization = `Bearer ${token}`
  const response = await fetch(path, { ...options, headers })
  const body = await response.json().catch(() => ({}))
  if (!response.ok) {
    if (response.status === 401 && token && path !== '/api/auth/login') {
      localStorage.removeItem('pharmsight_token')
      window.dispatchEvent(new Event('pharmsight:unauthorized'))
    }
    throw new Error(body.error?.message || body.detail?.message || body.detail || body.message || 'Request failed')
  }
  return body
}

function Login({ onLogin }) {
  const [username, setUsername] = useState('tenant-a-user')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  return (
    <main className="login-shell">
      <section className="login-card">
        <div className="brand-mark">P</div>
        <p className="eyebrow">PHARMSIGHT</p>
        <h1>Pharma intelligence,<br /><span>grounded in evidence.</span></h1>
        <p className="login-copy">Sign in to query tenant-approved documents and sales evidence.</p>
        <form onSubmit={async (event) => {
          event.preventDefault(); setError(''); setLoading(true)
          try {
            const body = await api('/api/auth/login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ username, password }) })
            localStorage.setItem('pharmsight_token', body.access_token)
            onLogin()
          } catch (err) { setError(err.message) } finally { setLoading(false) }
        }}>
          <label>Username<input value={username} onChange={(e) => setUsername(e.target.value)} autoComplete="username" /></label>
          <label>Password<input type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" /></label>
          {error && <div className="error-box">{error}</div>}
          <button className="primary" disabled={loading}>{loading ? 'Signing in…' : 'Sign in'}</button>
        </form>
        <p className="demo-hint">Demo: tenant-a-user / user1 · tenant-a-admin / admin1</p>
      </section>
    </main>
  )
}

function Evidence({ result }) {
  if (!result?.citations?.length && !result?.analytics) return null
  return (
    <div className="evidence">
      {result.analytics && (
        <details open>
          <summary>Structured evidence</summary>
          <p><strong>{result.analytics.operation}</strong></p>
          <p className="metric">{result.analytics.metric_definition}</p>
          <code>{result.analytics.formula}</code>
          {result.analytics.rows.length > 0 && (
            <div className="table-wrap"><table><thead><tr>{Object.keys(result.analytics.rows[0]).map((key) => <th key={key}>{key}</th>)}</tr></thead><tbody>{result.analytics.rows.slice(0, 8).map((row, index) => <tr key={index}>{Object.keys(row).map((key) => <td key={key}>{String(row[key])}</td>)}</tr>)}</tbody></table></div>
          )}
        </details>
      )}
      {result.citations?.length > 0 && (
        <details>
          <summary>Document sources ({result.citations.length})</summary>
          {result.citations.map((citation) => (
            <article className="citation" key={citation.chunk_id}>
              <b>{citation.document_title}</b>
              <span>Chunk {citation.ordinal} · score {citation.score.toFixed(3)}</span>
              <p>{citation.excerpt}</p>
            </article>
          ))}
        </details>
      )}
    </div>
  )
}

export default function App() {
  const [authenticated, setAuthenticated] = useState(Boolean(localStorage.getItem('pharmsight_token')))
  const [me, setMe] = useState(null)
  const [documents, setDocuments] = useState([])
  const [conversations, setConversations] = useState([])
  const [messages, setMessages] = useState([])
  const [conversationId, setConversationId] = useState(null)
  const [question, setQuestion] = useState('')
  const [loading, setLoading] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')
  const bottomRef = useRef(null)

  async function load() {
    try {
      const [profile, docs, chats] = await Promise.all([
        api('/api/me'), api('/api/documents'), api('/api/conversations'),
      ])
      setMe(profile); setDocuments(docs); setConversations(chats)
    } catch (err) { setError(err.message)
    }
  }

  useEffect(() => { if (authenticated) load() }, [authenticated])
  useEffect(() => {
    const onUnauthorized = () => { setAuthenticated(false); setMe(null); setMessages([]); setConversationId(null); setError('') }
    window.addEventListener('pharmsight:unauthorized', onUnauthorized)
    return () => window.removeEventListener('pharmsight:unauthorized', onUnauthorized)
  }, [])
  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages, loading])

  async function ask(event) {
    event.preventDefault()
    if (!question.trim() || loading) return
    setError(''); setLoading(true)
    const text = question.trim()
    setMessages((items) => [...items, { role: 'user', content: text }])
    setQuestion('')
    try {
      const result = await api('/api/questions', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question: text, conversation_id: conversationId }) })
      setConversationId(result.conversation_id)
      setMessages((items) => [...items, { role: 'assistant', content: result.answer, result }])
      const chats = await api('/api/conversations'); setConversations(chats)
    } catch (err) { setError(err.message) } finally { setLoading(false) }
  }

  async function upload(event) {
    event.preventDefault()
    const input = event.currentTarget.elements.file
    if (!input.files.length) return
    setUploading(true); setError('')
    const form = new FormData()
    form.append('file', input.files[0])
    form.append('title', event.currentTarget.elements.title.value)
    form.append('category', event.currentTarget.elements.category.value)
    try {
      await api('/api/documents', { method: 'POST', body: form })
      event.currentTarget.reset()
      setDocuments(await api('/api/documents'))
    } catch (err) { setError(err.message) } finally { setUploading(false) }
  }

  async function openConversation(id) {
    setError('')
    try {
      const detail = await api(`/api/conversations/${id}`)
      setConversationId(id)
      setMessages(detail.messages.map((message) => ({ role: message.role, content: message.content, result: message.role === 'assistant' ? { ...message.evidence, answer: message.content } : null })))
    } catch (err) { setError(err.message) }
  }

  function logout() {
    localStorage.removeItem('pharmsight_token')
    setAuthenticated(false); setMe(null); setMessages([])
  }

  if (!authenticated) return <Login onLogin={() => setAuthenticated(true)} />

  const isAdmin = me?.role === 'Admin'
  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div className="brand"><div className="brand-mark small">P</div><span>PHARMSIGHT</span></div>
        <button className="new-chat" onClick={() => { setConversationId(null); setMessages([]); setError('') }}>＋ New analysis</button>
        <nav>
          <p className="nav-label">Recent conversations</p>
          {conversations.map((chat) => <button className={`chat-link ${conversationId === chat.id ? 'active' : ''}`} key={chat.id} onClick={() => openConversation(chat.id)}>{chat.title || 'Untitled analysis'}</button>)}
        </nav>
        <div className="profile"><div className="avatar">{me?.username?.slice(0, 2).toUpperCase()}</div><div><b>{me?.username}</b><span>{me?.tenant_slug} · {me?.role}</span></div><button onClick={logout} title="Sign out">↗</button></div>
      </aside>

      <section className="workspace">
        <header><div><p className="eyebrow">INTELLIGENCE WORKSPACE</p><h2>{conversationId ? 'Evidence analysis' : 'Ask Pharmsight'}</h2></div><div className="status"><i /> {documents.filter((d) => d.status === 'completed').length} documents ready</div></header>
        <div className="content-grid">
          <section className="chat-panel">
            <div className="messages">
              {messages.length === 0 && (
                <div className="empty-state"><div className="empty-icon">⌁</div><h3>What would you like to investigate?</h3><p>Ask about market trends, sales performance, or combine both evidence sources.</p><div className="prompts"><button onClick={() => setQuestion('What are the key market trends in Oncology?')}>Key Oncology trends</button><button onClick={() => setQuestion('Which geography is underperforming against its sales target for Cardivastin?')}>Underperforming geographies</button><button onClick={() => setQuestion('Analyze Cardivastin underperformance in North using sales and market research evidence.')}>Combined analysis</button></div></div>
              )}
              {messages.map((message, index) => (
                <article className={`message ${message.role}`} key={index}><div className="message-role">{message.role === 'user' ? 'You' : 'Pharmsight'}</div><div className="message-bubble">{message.content}</div>{message.result && <Evidence result={message.result} />}</article>
              ))}
              {loading && <article className="message assistant"><div className="message-role">Pharmsight</div><div className="typing"><i /><i /><i /></div></article>}
              <div ref={bottomRef} />
            </div>
            {error && <div className="error-box chat-error">{error}</div>}
            <form className="composer" onSubmit={ask}><textarea value={question} onChange={(e) => setQuestion(e.target.value)} onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); ask(e) } }} placeholder="Ask about sales, market evidence, or both…" rows="2" /><button className="send" disabled={loading || !question.trim()} aria-label="Send">→</button></form>
          </section>

          <aside className="knowledge-panel">
            <div className="panel-heading"><div><p className="eyebrow">KNOWLEDGE</p><h3>Authorized sources</h3></div><span>{documents.length}</span></div>
            <div className="document-list">{documents.map((doc) => <article className="document" key={doc.id}><div className="doc-icon">▤</div><div><b>{doc.title}</b><span>{doc.category}</span></div><i className={`doc-status ${doc.status}`} title={doc.status} /></article>)}</div>
            {isAdmin && <form className="upload" onSubmit={upload}><p className="eyebrow">ADMIN UPLOAD</p><input name="title" placeholder="Document title" /><select name="category"><option>Market research</option><option>Competitor intelligence</option><option>Product performance</option><option>Industry updates</option><option>Commercial strategy</option></select><input name="file" type="file" accept=".pdf,.txt,.md,text/plain,text/markdown,application/pdf" /><button className="primary" disabled={uploading}>{uploading ? 'Uploading…' : 'Upload document'}</button></form>}
          </aside>
        </div>
      </section>
    </main>
  )
}
