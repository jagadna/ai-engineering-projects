function Sidebar({ activePage, setActivePage }) {

  return (
    <aside className="sidebar">

      <div className="sidebar-header">
        <h2>IT Copilot</h2>
        <p>Enterprise AI Assistant</p>
      </div>

      <nav className="sidebar-nav">

        <button
          type="button"
          className={activePage === "chat" ? "active" : ""}
          onClick={() => setActivePage("chat")}
        >
          Chat
        </button>

        <button
          type="button"
          className={activePage === "documents" ? "active" : ""}
          onClick={() => setActivePage("documents")}
        >
          Knowledge Base
        </button>

      </nav>

    </aside>
  )
}

export default Sidebar