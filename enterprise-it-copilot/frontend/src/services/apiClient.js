const base = (
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
).replace(/\/+$/, '')
const messages = {
  400: 'The request was rejected. Check your input.',
  404: 'The requested resource could not be found.',
  409: 'This document is still processing. Refresh and try again later.',
  413: 'Choose a file no larger than 10 MiB.',
  415: 'Choose a PDF, DOCX, TXT or Markdown file.',
  422: 'Check the supplied values and try again.',
  500: 'The server could not complete this request. Try again later.',
}

export function validate(
  valid,
  message = 'The server returned an invalid response. Please retry.',
) {
  if (!valid) throw new Error(message)
}

export async function request(path, options = {}, timeout = 90000) {
  const timer = AbortSignal.timeout(timeout)
  const signal = options.signal
    ? AbortSignal.any([timer, options.signal])
    : timer
  let response
  try {
    response = await fetch(base + path, { ...options, signal })
    if (response.ok) return await response.json()
  } catch (error) {
    if (options.signal?.aborted) throw error
    if (timer.aborted)
      throw new Error('Request timed out. Check the connection and try again.')
    if (error instanceof SyntaxError)
      throw new Error('The server returned unreadable data. Please retry.')
    throw new Error(
      'Cannot reach the backend. Check the connection and try again.',
    )
  }
  const status = response.status
  const message =
    status === 404 && options.method === 'DELETE'
      ? 'Document no longer exists. Refresh the list.'
      : messages[status]
  throw Object.assign(
    new Error(
      (message || 'Request failed. Try again.') + ' (HTTP ' + status + ')',
    ),
    { status },
  )
}
