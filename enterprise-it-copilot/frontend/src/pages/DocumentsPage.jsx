import { useState, useEffect } from 'react'
import {
  Upload,
  Search,
  RefreshCw,
  Trash2,
  FileText,
  FileCode,
  FileType,
  File,
  ChevronLeft,
  ChevronRight,
  FolderOpen,
  X,
} from 'lucide-react'
import {
  getDocuments,
  deleteDocument,
  pageSize,
} from '../services/documentService'
import Dialog from '../components/Dialog'
import DocumentUpload from '../components/DocumentUpload'

const icons = { pdf: FileType, docx: FileText, md: FileCode, txt: File }
function date(value) {
  // SQLite CURRENT_TIMESTAMP is UTC, even when FastAPI omits the offset.
  const utc = /Z$|[+-]\d\d:\d\d$/i.test(value) ? value : value + 'Z'
  return new Date(utc).toLocaleDateString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}

export default function DocumentsPage({ department }) {
  const [page, setPage] = useState(0)
  const [revision, setRevision] = useState(0)
  const [rows, setRows] = useState([])
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [upload, setUpload] = useState(false)
  const [target, setTarget] = useState(null)
  const [busy, setBusy] = useState(false)
  const [failure, setFailure] = useState('')
  const [notice, setNotice] = useState(null)
  useEffect(() => {
    const controller = new AbortController()
    getDocuments(department, page, controller.signal)
      .then((data) => {
        if (controller.signal.aborted) return
        if (!data.length && page > 0) {
          setPage(page - 1)
          return
        }
        setRows(data)
        setLoading(false)
      })
      .catch((e) => {
        if (!controller.signal.aborted) {
          setError(e.message)
          setLoading(false)
        }
      })
    return () => controller.abort()
  }, [department, page, revision])
  function refresh() {
    setLoading(true)
    setError('')
    setRevision((n) => n + 1)
  }
  function go(next) {
    setLoading(true)
    setError('')
    setPage(next)
    setSearch('')
    setNotice(null)
  }
  function done(message, warning = false) {
    setUpload(false)
    setTarget(null)
    go(target ? (rows.length === 1 ? Math.max(0, page - 1) : page) : 0)
    setNotice({ message, warning })
    refresh()
  }
  async function remove() {
    setBusy(true)
    setFailure('')
    try {
      await deleteDocument(target)
      done('Document deleted.')
    } catch (e) {
      if ([404, 409].includes(e.status)) done(e.message, true)
      else setFailure(e.message)
    } finally {
      setBusy(false)
    }
  }
  const visible = rows
    .slice(0, pageSize)
    .filter((d) =>
      d.file_name.toLowerCase().includes(search.trim().toLowerCase()),
    )
  return (
    <section className="documents">
      <div className="row">
        <div>
          <h1>Knowledge Base</h1>
          <p>Upload and manage documents used by your AI assistant.</p>
        </div>
        <button className="primary end" onClick={() => setUpload(true)}>
          <Upload />
          Upload document
        </button>
      </div>
      {notice && (
        <div
          className={
            'notice row ' + (notice.warning ? 'processing' : 'indexed')
          }
          role="status"
        >
          {notice.message}
          <button
            className="end icon"
            aria-label="Dismiss"
            onClick={() => setNotice(null)}
          >
            <X />
          </button>
        </div>
      )}
      <div className="toolbar row">
        <label className="row">
          <Search />
          <input
            type="search"
            aria-label="Search this page"
            placeholder="Search this page…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </label>
        <button
          className="end"
          onClick={() => {
            setNotice(null)
            refresh()
          }}
          disabled={loading}
        >
          <RefreshCw className={loading ? 'spin' : ''} />
          Refresh
        </button>
      </div>
      <div className="list">
        {loading ? (
          <div role="status" aria-label="Loading documents">
            {Array.from({ length: 6 }, (_, i) => (
              <div key={i} className="skeleton" />
            ))}
          </div>
        ) : error ? (
          <div className="empty">
            <p role="alert">{error}</p>
            <button onClick={refresh}>Retry</button>
          </div>
        ) : !visible.length ? (
          <div className="empty">
            <FolderOpen size={36} />
            {rows.length
              ? 'No matches on this page.'
              : 'No documents in this department yet.'}
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>File name</th>
                <th>Department</th>
                <th>Status</th>
                <th>Chunks</th>
                <th>Created</th>
                <th aria-label="Actions" />
              </tr>
            </thead>
            <tbody>
              {visible.map((d) => {
                const ext = d.file_name.split('.').at(-1).toLowerCase()
                const Icon = Object.hasOwn(icons, ext) ? icons[ext] : File
                return (
                  <tr key={d.document_id}>
                    <td>
                      <div className="row">
                        <Icon className={ext} />
                        <span className="truncate" title={d.file_name}>
                          {d.file_name}
                        </span>
                      </div>
                    </td>
                    <td className="truncate" title={d.department}>
                      {d.department}
                    </td>
                    <td>
                      <span className={'badge ' + d.status}>{d.status}</span>
                    </td>
                    <td>{d.total_chunks}</td>
                    <td>{date(d.created_at)}</td>
                    <td>
                      <button
                        className="icon delete"
                        aria-label={'Delete ' + d.file_name}
                        disabled={d.status === 'processing'}
                        title={
                          d.status === 'processing'
                            ? 'Processing documents cannot be deleted'
                            : 'Delete document'
                        }
                        onClick={() => {
                          setTarget(d)
                          setFailure('')
                        }}
                      >
                        <Trash2 />
                      </button>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        )}
        <div className="row pagination">
          <button disabled={!page || loading} onClick={() => go(page - 1)}>
            <ChevronLeft />
            Previous
          </button>
          Page {page + 1}
          <button
            disabled={loading || !!error || rows.length <= pageSize}
            onClick={() => go(page + 1)}
          >
            Next
            <ChevronRight />
          </button>
        </div>
      </div>
      {upload && (
        <DocumentUpload
          department={department}
          done={done}
          onClose={() => setUpload(false)}
        />
      )}
      {target && (
        <Dialog
          title="Delete document?"
          action={busy ? 'Deleting…' : 'Delete'}
          busy={busy}
          error={failure}
          danger
          onClose={() => setTarget(null)}
          onConfirm={remove}
        >
          <strong>{target.file_name}</strong>
          <p>
            This removes the indexed document and all its searchable chunks from{' '}
            {department}. This cannot be undone.
          </p>
        </Dialog>
      )}
    </section>
  )
}
