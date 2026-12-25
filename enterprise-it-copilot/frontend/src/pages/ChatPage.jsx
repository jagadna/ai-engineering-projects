import { useState } from 'react'
import ChatInput from '../components/ChatInput'
import { sendQuestion } from '../services/chatService'

function ChatPage() {

  const [answer, setAnswer] = useState("")
  const [loading, setLoading] = useState(false)

  async function handleQuestion(question) {

    if (loading) return

    setLoading(true)
    setAnswer("")

    try {

      const data = await sendQuestion(question)

      setAnswer(data.answer)

    } catch (error) {

      console.error("Error:", error)

      setAnswer("Something went wrong. Please try again.")

    } finally {

      setLoading(false)
    }
  }

  return (
    <div className="chat-page">

      <h1>Enterprise IT Copilot</h1>

      <p>How can I help you today?</p>

      <ChatInput
        onSend={handleQuestion}
        loading={loading}
      />

      {loading && <p role="status">Thinking...</p>}

      {answer && (
        <div className="chat-answer">
          <h3>Answer</h3>
          <p>{answer}</p>
        </div>
      )}

    </div>
  )
}

export default ChatPage