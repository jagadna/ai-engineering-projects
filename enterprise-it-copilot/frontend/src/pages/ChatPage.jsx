import { Suspense, lazy, useLayoutEffect, useRef } from 'react'
import {
  ShieldCheck,
  Network,
  Laptop,
  Blocks,
  ArrowUpRight,
} from 'lucide-react'
import ChatInput from '../components/ChatInput'
const ChatMessage = lazy(() => import('../components/ChatMessage'))

const prompts = [
  [ShieldCheck, 'Password policy', 'What is our company’s password policy?'],
  [Network, 'VPN access', 'How do I request VPN access?'],
  [
    Laptop,
    'Laptop replacement',
    'When am I eligible for a laptop replacement?',
  ],
  [Blocks, 'Software install', 'How do I request software installation?'],
]

export default function ChatPage({ chat, change, send }) {
  const history = useRef(null)
  const previous = useRef(null)
  const last = chat.turns.at(-1)
  const busy = chat.turns.some((t) => t.loading)
  useLayoutEffect(() => {
    const area = history.current
    if (!area?.lastElementChild?.matches('article')) return
    const target = last.loading
      ? area.lastElementChild
      : area.lastElementChild.querySelector('.assistant')
    const top = Math.min(
      area.scrollHeight,
      target.getBoundingClientRect().top -
        area.getBoundingClientRect().top +
        area.scrollTop -
        20,
    )
    const smooth =
      previous.current &&
      !matchMedia('(prefers-reduced-motion: reduce)').matches
    area.scrollTo({ top, behavior: smooth ? 'smooth' : 'instant' })
    previous.current = last.id
  }, [last])
  return (
    <section className={'chat ' + (last ? 'started' : 'welcome')}>
      {last ? (
        <div className="history" ref={history}>
          <Suspense fallback={<p role="status">Loading chat…</p>}>
            {chat.turns.map((turn) => (
              <ChatMessage
                key={turn.id}
                turn={turn}
                busy={busy}
                retry={() => send(turn.question, turn)}
              />
            ))}
          </Suspense>
        </div>
      ) : (
        <div className="intro">
          <img src="/network.svg" alt="" />
          <h1>How can I help you today?</h1>
          <p>
            Ask about IT policies, internal documentation, and technical
            support.
          </p>
        </div>
      )}
      <div className="workspace">
        <ChatInput {...{ chat, change, send, busy }} />
        {!last && (
          <div className="suggestions">
            {prompts.map(([Icon, title, question]) => (
              <button
                key={title}
                onClick={(e) => {
                  change({ draft: question })
                  e.currentTarget
                    .closest('section')
                    .querySelector('textarea')
                    .focus()
                }}
              >
                <span className="row">
                  <Icon size={19} />
                  <ArrowUpRight className="end" size={16} />
                </span>
                <strong>{title}</strong>
                {question}
              </button>
            ))}
          </div>
        )}
      </div>
      <footer>
        IT Copilot can make mistakes. Verify important information.
      </footer>
    </section>
  )
}
