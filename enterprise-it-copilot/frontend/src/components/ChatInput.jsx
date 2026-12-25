import { useLayoutEffect, useRef } from 'react'
import { ArrowUp, Globe2 } from 'lucide-react'

export default function ChatInput({ chat, change, send, busy }) {
  const input = useRef(null)
  const { draft, web } = chat
  useLayoutEffect(() => {
    input.current.style.height = 'auto'
    input.current.style.height = input.current.scrollHeight + 'px'
  }, [draft])
  function submit(e) {
    e.preventDefault()
    if (busy || !draft.trim()) return
    send(draft.trim())
    input.current.focus()
  }
  return (
    <form className="composer" onSubmit={submit}>
      <textarea
        ref={input}
        rows={2}
        aria-label="IT question"
        placeholder="Ask IT Copilot anything…"
        maxLength={2000}
        value={draft}
        onChange={(e) => change({ draft: e.target.value })}
        onKeyDown={(e) => {
          if (
            e.key === 'Enter' &&
            !e.shiftKey &&
            !e.nativeEvent.isComposing &&
            e.keyCode !== 229
          )
            submit(e)
        }}
      />
      <div className="row">
        <button
          type="button"
          className="web"
          aria-pressed={web}
          title="Allow the assistant to search public web sources when appropriate."
          onClick={() => change({ web: !web })}
        >
          <Globe2 size={16} />
          Web search
          <i />
        </button>
        {draft.length > 1800 && (
          <small className="end">{draft.length} / 2000</small>
        )}
        <button
          className="send primary"
          title="Send question"
          aria-label="Send question"
          disabled={busy || !draft.trim()}
        >
          <ArrowUp size={21} />
        </button>
      </div>
    </form>
  )
}
