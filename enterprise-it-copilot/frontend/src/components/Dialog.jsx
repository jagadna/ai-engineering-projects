import { useEffect, useRef } from 'react'
import { LoaderCircle, X } from 'lucide-react'

export default function Dialog({
  title,
  children,
  onClose,
  onConfirm,
  action,
  disabled,
  busy,
  danger,
  error,
}) {
  const ref = useRef(null)
  useEffect(() => {
    const dialog = ref.current
    dialog.showModal()
    dialog.querySelector('input:not([type=file])')?.select()
    return () => dialog.close()
  }, [])
  return (
    <dialog
      ref={ref}
      aria-labelledby="dialog-title"
      onCancel={(e) => {
        e.preventDefault()
        if (!busy) onClose()
      }}
    >
      <form
        onSubmit={(e) => {
          e.preventDefault()
          if (!busy && !disabled) onConfirm()
        }}
      >
        <div className="row">
          <h2 id="dialog-title">{title}</h2>
          <button
            type="button"
            disabled={busy}
            className="icon end"
            aria-label="Close"
            onClick={onClose}
          >
            <X />
          </button>
        </div>
        {children}
        {error && <p role="alert">{error}</p>}
        <div className="row actions">
          <button type="button" disabled={busy} onClick={onClose}>
            Cancel
          </button>
          <button
            disabled={disabled || busy}
            className={danger ? 'danger' : 'primary'}
          >
            {busy && <LoaderCircle className="spin" />}
            {action}
          </button>
        </div>
      </form>
    </dialog>
  )
}
