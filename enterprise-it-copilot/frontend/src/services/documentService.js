import { request, validate } from './apiClient'

export const pageSize = 10
export async function getDocuments(department, page, signal) {
  const query = new URLSearchParams({
    department,
    limit: pageSize + 1,
    offset: page * pageSize,
  })
  const data = await request('/documents?' + query, { signal })
  validate(
    Array.isArray(data) &&
      data.every(
        (d) =>
          typeof d?.document_id === 'string' &&
          typeof d.file_name === 'string' &&
          d.department === department &&
          ['processing', 'indexed', 'failed'].includes(d.status) &&
          Number.isInteger(d.total_chunks) &&
          typeof d.created_at === 'string' &&
          Number.isFinite(Date.parse(d.created_at)),
      ),
  )
  return data
}

export async function uploadDocument(file, department) {
  const body = new FormData()
  body.append('file', file)
  body.append('department', department)
  const data = await request(
    '/documents/upload',
    { method: 'POST', body },
    180000,
  )
  validate(
    ['success', 'duplicate', 'processing'].includes(data?.status) &&
      typeof data.document_id === 'string',
  )
  return data.status
}

export async function deleteDocument({ document_id, department }) {
  const data = await request(
    '/documents/' +
      encodeURIComponent(document_id) +
      '?' +
      new URLSearchParams({ department }),
    { method: 'DELETE' },
  )
  validate(
    data?.status === 'deleted' &&
      data.document_id === document_id &&
      data.department === department,
  )
}
