import { FileText, Globe2, ExternalLink } from 'lucide-react'
import { safeUrl } from '../services/links'

export default function Citations({ citations, details }) {
  if (!citations.length) return null
  return (
    <details ref={details} open>
      <summary>Sources ({citations.length})</summary>
      {citations.map((source) => {
        const web = source.source_type === 'web'
        const url = web && safeUrl(source.url)
        return (
          <div
            key={source.reference}
            className="source row"
            tabIndex={-1}
            data-ref={source.reference}
          >
            [{source.reference}] {web ? <Globe2 /> : <FileText />}
            {url ? (
              <a href={url.href} target="_blank" rel="noopener noreferrer">
                {source.title || url.hostname} <small>{url.hostname}</small>{' '}
                <ExternalLink size={14} />
              </a>
            ) : (
              <span>
                {source.file_name || source.title || 'Untitled source'}
                {source.page != null && ' · Page ' + source.page}
              </span>
            )}
          </div>
        )
      })}
    </details>
  )
}
