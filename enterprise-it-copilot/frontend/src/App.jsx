import { useRef, useState } from 'react'
import {
  Building2,
  ChevronDown,
  ChevronRight,
  MessagesSquare,
  Library,
} from 'lucide-react'
import Sidebar from './components/Sidebar'
import Dialog from './components/Dialog'
import ChatPage from './pages/ChatPage'
import DocumentsPage from './pages/DocumentsPage'
import { sendQuestion } from './services/chatService'

function blank() {
  return {
    id: crypto.randomUUID(),
    title: 'New chat',
    turns: [],
    web: false,
    draft: '',
  }
}
export default function App() {
  const [docs, setDocs] = useState(false)
  const [department, setDepartment] = useState('IT')
  const [chatList, setChatList] = useState(() => [blank()])
  const [active, setActive] = useState(chatList[0].id)
  const [modal, setModal] = useState(null)
  const [value, setValue] = useState('')
  const pending = useRef(new Map())
  const chat = chatList.find((c) => c.id === active)

  function update(id, change) {
    setChatList((list) =>
      list.map((c) => (c.id === id ? { ...c, ...change(c) } : c)),
    )
  }
  function select(id) {
    setActive(id)
    setDocs(false)
  }
  function create() {
    const empty = chatList.find((c) => !c.turns.length)
    const next = blank()
    setChatList((list) => [next, ...list.filter((c) => c.id !== empty?.id)])
    select(next.id)
  }
  function remove(id) {
    pending.current.get(id)?.abort()
    const remaining = chatList.filter((c) => c.id !== id)
    if (!remaining.length) remaining.push(blank())
    setChatList(remaining)
    if (active === id) setActive(remaining[0].id)
  }
  async function send(question, previous) {
    const id = chat.id
    if (!question || pending.current.has(id)) return
    const controller = new AbortController()
    pending.current.set(id, controller)
    const turn = previous
      ? { ...previous, loading: true, error: null }
      : {
          id: crypto.randomUUID(),
          question,
          department,
          web: chat.web,
          loading: true,
        }
    function replace(changes) {
      update(id, (c) => ({
        turns: c.turns.map((t) =>
          t.id === turn.id ? { ...t, ...changes } : t,
        ),
      }))
    }
    if (previous) replace(turn)
    else {
      update(id, (c) => ({
        title: c.turns.length ? c.title : question.slice(0, 70),
        draft: '',
        turns: [...c.turns, turn],
      }))
      setChatList((list) => [
        ...list.filter((c) => c.id === id),
        ...list.filter((c) => c.id !== id),
      ])
    }
    try {
      const result = await sendQuestion(
        question,
        turn.department,
        turn.web,
        controller.signal,
      )
      replace({ result, loading: false })
    } catch (error) {
      if (!controller.signal.aborted)
        replace({ error: error.message, loading: false })
    } finally {
      pending.current.delete(id)
    }
  }
  function confirm() {
    if (modal.type === 'Department') setDepartment(value.trim())
    if (modal.type === 'Rename')
      update(modal.id, () => ({ title: value.trim() }))
    if (modal.type === 'Delete') remove(modal.id)
    setModal(null)
  }
  return (
    <>
      <Sidebar
        {...{ docs, chatList, active, create, select }}
        openDocs={() => setDocs(true)}
        edit={(type, c) => {
          setModal({ type, ...c })
          setValue(c.title)
        }}
      />
      <main>
        <header className="row">
          {docs ? (
            <>
              <Library />
              Knowledge Base
            </>
          ) : (
            <>
              <MessagesSquare />
              Chat
              <ChevronRight size={14} />
              <span className="truncate">{chat.title}</span>
            </>
          )}
          <button
            className="end department"
            onClick={() => {
              setModal({ type: 'Department' })
              setValue(department)
            }}
          >
            <Building2 />
            <span className="truncate">{department} department</span>
            <ChevronDown size={14} />
          </button>
        </header>
        {docs ? (
          <DocumentsPage key={department} department={department} />
        ) : (
          <ChatPage
            key={active}
            chat={chat}
            send={send}
            change={(patch) => update(active, () => patch)}
          />
        )}
      </main>
      {modal && (
        <Dialog
          title={
            modal.type === 'Department'
              ? 'Change department'
              : modal.type + ' conversation'
          }
          onClose={() => setModal(null)}
          onConfirm={confirm}
          action={modal.type === 'Delete' ? 'Delete' : 'Save'}
          danger={modal.type === 'Delete'}
          disabled={!value.trim()}
        >
          {modal.type === 'Delete' ? (
            <p>Delete “{modal.title}” from this session?</p>
          ) : (
            <label>
              {modal.type === 'Department'
                ? 'Department for new questions and documents'
                : 'Conversation title'}
              <input
                required
                value={value}
                maxLength={100}
                onChange={(e) => setValue(e.target.value)}
              />
            </label>
          )}
        </Dialog>
      )}
    </>
  )
}
