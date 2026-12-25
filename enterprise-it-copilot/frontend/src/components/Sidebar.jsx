import { useEffect, useState } from 'react'
import {
  PanelLeft,
  Plus,
  MessageSquare,
  Library,
  Sun,
  Moon,
  Pencil,
  Trash2,
  MessagesSquare,
} from 'lucide-react'
import { request } from '../services/apiClient'

function Health() {
  const [status, setStatus] = useState('Checking backend')
  useEffect(() => {
    const controller = new AbortController()
    async function check() {
      try {
        const data = await request(
          '/health',
          { signal: controller.signal },
          7000,
        )
        setStatus(
          data?.status === 'healthy'
            ? 'Backend connected'
            : 'Backend unavailable',
        )
      } catch {
        if (!controller.signal.aborted) setStatus('Backend unavailable')
      }
    }
    check()
    const timer = setInterval(check, 30000)
    return () => {
      clearInterval(timer)
      controller.abort()
    }
  }, [])
  return (
    <div className="health row" role="status" title={status}>
      <i
        className={
          status === 'Backend connected'
            ? 'online'
            : status.startsWith('Checking')
              ? 'waiting'
              : ''
        }
      />
      <span>{status}</span>
    </div>
  )
}

export default function Sidebar({
  docs,
  active,
  create,
  select,
  openDocs,
  chatList,
  edit,
}) {
  const [collapsed, setCollapsed] = useState(() => {
    try {
      return localStorage.getItem('copilot.collapsed') === 'true'
    } catch {
      return false
    }
  })
  const [theme, setTheme] = useState(document.documentElement.dataset.theme)
  useEffect(() => {
    document.documentElement.dataset.theme = theme
    try {
      localStorage.setItem('copilot.theme', theme)
      localStorage.setItem('copilot.collapsed', collapsed)
    } catch {
      /* Preferences can stay in memory. */
    }
  }, [theme, collapsed])
  const recent = chatList.filter((c) => c.turns.length)
  const label = collapsed ? 'Expand sidebar' : 'Collapse sidebar'
  return (
    <aside className={collapsed ? 'collapsed' : ''}>
      <div className="brand row">
        <img src="/favicon.svg" alt="" />
        <span>IT Copilot</span>
        <button
          className="end icon"
          title={label}
          aria-label={label}
          onClick={() => setCollapsed(!collapsed)}
        >
          <PanelLeft />
        </button>
      </div>
      <button
        className="primary new"
        title="New chat"
        aria-label="New chat"
        onClick={create}
      >
        <Plus />
        <span>New chat</span>
      </button>
      <nav>
        <button
          aria-current={!docs ? 'page' : undefined}
          title="Chat"
          aria-label="Chat"
          onClick={() => select(active)}
        >
          <MessagesSquare />
          <span>Chat</span>
        </button>
        <button
          aria-current={docs ? 'page' : undefined}
          title="Knowledge Base"
          aria-label="Knowledge Base"
          onClick={openDocs}
        >
          <Library />
          <span>Knowledge Base</span>
        </button>
      </nav>
      {!collapsed && (
        <section className="recent">
          <h2>Recent chats</h2>
          {!recent.length && <p>Your conversations will appear here.</p>}
          {recent.map((c) => (
            <div
              key={c.id}
              className={
                'row thread ' + (!docs && active === c.id ? 'selected' : '')
              }
            >
              <button title={c.title} onClick={() => select(c.id)}>
                <MessageSquare size={15} />
                <span className="truncate">{c.title}</span>
              </button>
              {[
                ['Rename', Pencil],
                ['Delete', Trash2],
              ].map(([type, Icon]) => (
                <button
                  key={type}
                  className="icon"
                  title={type}
                  aria-label={type + ' ' + c.title}
                  onClick={() => edit(type, c)}
                >
                  <Icon size={14} />
                </button>
              ))}
            </div>
          ))}
        </section>
      )}
      <div className="preferences">
        <div className="themes row">
          {[
            ['light', Sun],
            ['dark', Moon],
          ].map(([name, Icon]) => (
            <button
              key={name}
              title={name + ' theme'}
              aria-label={name + ' theme'}
              aria-pressed={name === theme}
              onClick={() => setTheme(name)}
            >
              <Icon size={16} />
              <span>{name}</span>
            </button>
          ))}
        </div>
        <Health />
      </div>
    </aside>
  )
}
