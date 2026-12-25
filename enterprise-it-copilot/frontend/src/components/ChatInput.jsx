import { useState } from 'react'

function ChatInput({ onSend }) {

  const [question, setQuestion] = useState("")

  function handleSubmit(event) {

    event.preventDefault()

    if (!question.trim()) {
      return
    }

    onSend(question.trim())

    setQuestion("")
  }

  return (
    <form className="chat-input" onSubmit={handleSubmit}>

      <input
        type="text"
        placeholder="Ask an IT-related question..."
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
      />

      <button type="submit">
        Send
      </button>

    </form>
  )
}

export default ChatInput