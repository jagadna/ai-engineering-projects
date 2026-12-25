import { useState, useRef } from 'react'
import { CloudUpload, X } from 'lucide-react'
import Dialog from './Dialog'
import { uploadDocument } from '../services/documentService'

const messages = {
  success: 'Document indexed.',
  duplicate: 'This document is already indexed.',
  processing: 'This document is already processing.',
}

export default function DocumentUpload({ department, onClose, done }) {
  const input = useRef(null)
  const [file, setFile] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [drag, setDrag] = useState(false)
  function select(files) {
    if (busy) return
    const item = files[0]
    setFile(null)
    setError('')
    if (!files.length) return
    if (files.length !== 1) return setError('Select one file at a time.')
    if (!/^.+\.(pdf|docx|md|txt)$/i.test(item.name))
      return setError('Unsupported file type. Choose PDF, DOCX, TXT or MD.')
    if (!item.size) return setError('This file is empty.')
    if (item.size > 10 * 1024 * 1024) return setError('File exceeds 10 MiB.')
    setFile(item)
  }
  async function upload() {
    setBusy(true)
    setError('')
    try {
      const status = await uploadDocument(file, department)
      done(messages[status], status !== 'success')
    } catch (e) {
      setError(e.message)
      setBusy(false)
    }
  }
  return (
    <Dialog
      title="Upload document"
      {...{ onClose, error, busy }}
      onConfirm={upload}
      action={busy ? 'Uploading…' : 'Upload'}
      disabled={!file}
    >
      <p>Department · {department}</p>
      <input
        hidden
        type="file"
        ref={input}
        accept=".pdf,.docx,.txt,.md"
        onChange={(e) => {
          select(e.target.files)
          e.target.value = ''
        }}
      />
      {file ? (
        <div className="row file">
          <div className="truncate" title={file.name}>
            {file.name}
            <br />
            <small>
              {file.name.split('.').at(-1).toUpperCase()} ·{' '}
              {file.size.toLocaleString()} bytes
            </small>
          </div>
          <button
            className="icon end"
            disabled={busy}
            type="button"
            aria-label="Remove file"
            onClick={() => select([])}
          >
            <X />
          </button>
        </div>
      ) : (
        <button
          type="button"
          className={'drop ' + (drag ? 'selected' : '')}
          onClick={() => input.current.click()}
          onDragOver={(e) => {
            e.preventDefault()
            setDrag(true)
          }}
          onDragLeave={() => setDrag(false)}
          onDrop={(e) => {
            e.preventDefault()
            setDrag(false)
            select(e.dataTransfer.files)
          }}
        >
          <CloudUpload size={32} />
          Drop a file here or click to browse
          <small>PDF, DOCX, TXT or MD · Up to 10 MiB</small>
        </button>
      )}
    </Dialog>
  )
}
