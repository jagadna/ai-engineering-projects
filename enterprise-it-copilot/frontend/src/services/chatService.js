import { request, validate } from './apiClient'

export async function sendQuestion(question, department, web, signal) {
  const data = await request('/chat', {
    method: 'POST',
    signal,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, department, web_search_allowed: web }),
  })
  validate(
    typeof data?.answer === 'string' && data.answer.trim(),
    'No answer was returned. Please retry.',
  )
  validate(
    ['knowledge_base', 'web_search', 'direct_answer'].includes(data.route) &&
      Number.isInteger(data.retry_count) &&
      Array.isArray(data.citations) &&
      data.citations.every(
        (c) =>
          Number.isInteger(c?.reference) &&
          typeof c.source_type === 'string' &&
          [c.title, c.file_name, c.url].every(
            (v) => v == null || typeof v === 'string',
          ) &&
          (c.page == null || Number.isInteger(c.page)),
      ),
  )
  return data
}
