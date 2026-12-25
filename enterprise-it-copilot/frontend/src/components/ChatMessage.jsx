import { useRef, useState } from 'react'
import Markdown from 'react-markdown'
import gfm from 'remark-gfm'
import highlight from 'rehype-highlight'
import { Copy, Check, RotateCcw } from 'lucide-react'
import Citations from './Citations'
import { references, safeUrl } from '../services/links'

function CopyButton({ getText, label }) {
  const [status, setStatus] = useState('')
  async function copy() {
    try {
      await navigator.clipboard.writeText(getText())
      setStatus('Copied')
    } catch {
      setStatus('Copy failed')
    }
    setTimeout(() => setStatus(''), 2000)
  }
  return (
    <button className="icon" onClick={copy} title={label} aria-label={label}>
      {status === 'Copied' ? <Check /> : <Copy />}
      <small role="status">{status}</small>
    </button>
  )
}
function Code({ children }) {
  const ref = useRef(null)
  const lang = children.props?.className?.match(/language-(\S+)/)?.[1]
  return (
    <div className="code">
      <div className="row">
        {lang || 'Code'}
        <CopyButton label="Copy code" getText={() => ref.current.textContent} />
      </div>
      <pre ref={ref}>{children}</pre>
    </div>
  )
}
const routes = {
  knowledge_base: 'Knowledge Base',
  direct_answer: 'Direct Answer',
  web_search: 'Web Search',
}

export default function ChatMessage({ turn, busy, retry }) {
  const { result, loading, error } = turn
  const details = useRef(null)
  function link({ href, children }) {
    const ref = href?.match(/^#source-(\d+)$/)?.[1]
    if (ref && result.citations.some((c) => String(c.reference) === ref))
      return (
        <button
          className="reference"
          onClick={() => {
            details.current.open = true
            details.current.querySelector('[data-ref="' + ref + '"]').focus()
          }}
        >
          {children}
        </button>
      )
    const url = safeUrl(href)
    return url ? (
      <a target="_blank" rel="noopener noreferrer" href={url.href}>
        {children}
      </a>
    ) : (
      children
    )
  }
  return (
    <article className="workspace">
      <div className="question">{turn.question}</div>
      <div className="assistant">
        <img src="/favicon.svg" alt="IT Copilot" />
        <div>
          {result && (
            <>
              <div className="markdown">
                <Markdown
                  remarkPlugins={[gfm, [references, result.citations]]}
                  rehypePlugins={[highlight]}
                  skipHtml
                  disallowedElements={['img', 'input']}
                  components={{ pre: Code, a: link }}
                >
                  {result.answer}
                </Markdown>
              </div>
              <Citations citations={result.citations} details={details} />
            </>
          )}
          {loading && (
            <div role="status" className="thinking">
              Thinking
              <i />
              <i />
              <i />
            </div>
          )}
          {error && <p role="alert">{error}</p>}
          {!loading && (
            <div className="row metadata">
              {result && (
                <CopyButton
                  label="Copy response"
                  getText={() => result.answer}
                />
              )}
              <button
                className="icon"
                disabled={busy}
                onClick={retry}
                aria-label={error ? 'Retry' : 'Regenerate response'}
                title={error ? 'Retry' : 'Regenerate response'}
              >
                <RotateCcw />
                {error && 'Retry'}
              </button>
              {result && (
                <small>
                  Route · {routes[result.route]}
                  {result.retry_count > 0 &&
                    ' · Retries: ' + result.retry_count}
                </small>
              )}
            </div>
          )}
        </div>
      </div>
    </article>
  )
}
