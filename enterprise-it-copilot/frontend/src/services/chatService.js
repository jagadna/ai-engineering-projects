const API_BASE_URL = "http://127.0.0.1:8000"

export async function sendQuestion(question) {

  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: "POST",

    headers: {
      "Content-Type": "application/json"
    },

    body: JSON.stringify({
      question: question,
      department: "IT",
      web_search_allowed: false
    })
  })

  if (!response.ok) {
    throw new Error(`Chat request failed: ${response.status}`)
  }

  const data = await response.json()

  return data
}