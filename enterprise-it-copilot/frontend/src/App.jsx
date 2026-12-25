import { useState } from 'react'
import Sidebar from './components/Sidebar'
import ChatPage from './pages/ChatPage'
import DocumentsPage from './pages/DocumentsPage'


function App() {

  const [activePage, setActivePage] = useState("chat")

  return (
    <div className="app-layout">

      <Sidebar
        activePage={activePage}
        setActivePage={setActivePage}
      />

      <main className="main-content">

        {activePage === "chat" ?

          <ChatPage />
         :

          <DocumentsPage />
        }

      </main>

    </div>
  )
}

export default App