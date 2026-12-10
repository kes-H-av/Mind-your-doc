import { useEffect, useMemo, useRef, useState } from "react"
import {
  BookOpen,
  Bot,
  ChevronDown,
  CircleCheck,
  FileText,
  Menu,
  MessageSquarePlus,
  Moon,
  Plus,
  Send,
  Server,
  Sparkles,
  Sun,
  Trash2,
  Upload,
  X,
} from "lucide-react"
import {
  askQuestion,
  deleteDocument,
  getDocuments,
  getHealth,
  uploadDocument,
} from "./api"

const suggestions = [
  "Summarize the main points in my documents",
  "What are the key objectives mentioned?",
  "List the important names, dates, or requirements",
  "What information is missing or unclear?",
]

function formatScore(score) {
  if (typeof score !== "number") return null
  return `${Math.round(score * 100)}% match`
}

function SourceCard({ source }) {
  const [open, setOpen] = useState(false)

  return (
    <div className="source-card">
      <button className="source-header" onClick={() => setOpen((value) => !value)}>
        <div className="source-file-icon">
          <FileText size={15} />
        </div>

        <div className="source-meta">
          <strong>{source.document}</strong>
          <span>
            Page {source.page}
            {typeof source.chunk === "number" ? ` · Chunk ${source.chunk}` : ""}
            {typeof source.score === "number" ? ` · ${formatScore(source.score)}` : ""}
          </span>
        </div>

        <ChevronDown
          size={16}
          className={open ? "source-chevron open" : "source-chevron"}
        />
      </button>

      {open && <div className="source-text">{source.text}</div>}
    </div>
  )
}

function AssistantMessage({ message }) {
  return (
    <div className="message-row assistant-row">
      <div className="assistant-avatar">
        <Sparkles size={17} />
      </div>

      <div className="message-content">
        <div className="message-author">Mind Your Doc</div>
        <div className="assistant-answer">{message.text}</div>

        {message.sources?.length > 0 && (
          <div className="sources-section">
            <div className="sources-label">
              <BookOpen size={14} />
              Sources
            </div>

            <div className="source-list">
              {message.sources.map((source, index) => (
                <SourceCard
                  key={`${source.document}-${source.page}-${source.chunk}-${index}`}
                  source={source}
                />
              ))}
            </div>
          </div>
        )}

        {message.model && (
          <div className="model-label">Generated with {message.model}</div>
        )}
      </div>
    </div>
  )
}

function UserMessage({ message }) {
  return (
    <div className="message-row user-row">
      <div className="user-bubble">{message.text}</div>
    </div>
  )
}

function Sidebar({
  open,
  onClose,
  documents,
  loadingDocuments,
  onUpload,
  onDelete,
  deletingDocument,
  health,
  onNewChat,
}) {
  const fileInputRef = useRef(null)

  return (
    <>
      {open && <div className="sidebar-backdrop" onClick={onClose} />}

      <aside className={open ? "sidebar open" : "sidebar"}>
        <div className="brand">
          <div className="brand-mark">
            <BookOpen size={20} />
          </div>

          <div>
            <div className="brand-name">Mind Your Doc</div>
            <div className="brand-subtitle">Document intelligence</div>
          </div>

          <button className="mobile-close" onClick={onClose}>
            <X size={19} />
          </button>
        </div>

        <button className="new-chat-button" onClick={onNewChat}>
          <MessageSquarePlus size={17} />
          New conversation
        </button>

        <div className="sidebar-section">
          <div className="section-title-row">
            <span className="section-title">DOCUMENTS</span>
            <span className="document-count">{documents.length}</span>
          </div>

          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,application/pdf"
            className="hidden-input"
            onChange={(event) => {
              const file = event.target.files?.[0]
              if (file) onUpload(file)
              event.target.value = ""
            }}
          />

          <button
            className="upload-button"
            onClick={() => fileInputRef.current?.click()}
          >
            <Plus size={17} />
            Add PDF
          </button>

          <div className="document-list">
            {loadingDocuments ? (
              <>
                <div className="document-skeleton" />
                <div className="document-skeleton short" />
              </>
            ) : documents.length === 0 ? (
              <div className="sidebar-empty">
                No documents yet.
                <span>Upload a PDF to get started.</span>
              </div>
            ) : (
              documents.map((item) => (
                <div className="document-item" key={item.document}>
                  <div className="document-icon">
                    <FileText size={16} />
                  </div>

                  <div className="document-info">
                    <div className="document-name" title={item.document}>
                      {item.document}
                    </div>
                    <div className="document-stats">
                      {item.pages_with_text} pages · {item.chunks} chunks
                    </div>
                  </div>

                  <button
                    className="delete-button"
                    title="Delete document"
                    disabled={deletingDocument === item.document}
                    onClick={() => onDelete(item.document)}
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="sidebar-footer">
          <div className="status-row">
            <div className="status-left">
              <Server size={15} />
              Backend
            </div>

            <div className={health?.status === "ok" ? "status-pill online" : "status-pill"}>
              <span className="status-dot" />
              {health?.status === "ok" ? "Online" : "Offline"}
            </div>
          </div>

          <div className="status-detail">
            {health?.indexed_chunks ?? 0} indexed chunks
          </div>
        </div>
      </aside>
    </>
  )
}

export default function App() {
  const [documents, setDocuments] = useState([])
  const [messages, setMessages] = useState([])
  const [question, setQuestion] = useState("")
  const [topK, setTopK] = useState(4)
  const [health, setHealth] = useState(null)
  const [loadingDocuments, setLoadingDocuments] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [answering, setAnswering] = useState(false)
  const [deletingDocument, setDeletingDocument] = useState("")
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [notice, setNotice] = useState("")
  const [theme, setTheme] = useState(() => {
    if (typeof document !== "undefined") {
      const current = document.documentElement.dataset.theme
      if (current === "dark" || current === "light") return current
    }
    try {
      const saved = localStorage.getItem("mind-your-doc-theme")
      if (saved === "dark" || saved === "light") return saved
      if (window.matchMedia?.("(prefers-color-scheme: dark)").matches) {
        return "dark"
      }
    } catch {
      // Ignore storage access errors
    }
    return "light"
  })
  const messagesEndRef = useRef(null)

  const hasDocuments = documents.length > 0

  const indexedChunks = useMemo(
    () => documents.reduce((sum, item) => sum + (item.chunks || 0), 0),
    [documents],
  )

  async function refreshDocuments() {
    try {
      const response = await getDocuments()
      setDocuments(response.documents || [])
    } catch (error) {
      setNotice(error.message)
    } finally {
      setLoadingDocuments(false)
    }
  }

  async function refreshHealth() {
    try {
      const response = await getHealth()
      setHealth(response)
    } catch {
      setHealth(null)
    }
  }

  useEffect(() => {
    document.documentElement.dataset.theme = theme
    try {
      localStorage.setItem("mind-your-doc-theme", theme)
    } catch {
      // Ignore storage access errors
    }
  }, [theme])

  useEffect(() => {
    refreshDocuments()
    refreshHealth()
  }, [])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }, [messages, answering])

  useEffect(() => {
    if (!notice) return
    const timer = setTimeout(() => setNotice(""), 3500)
    return () => clearTimeout(timer)
  }, [notice])

  async function handleUpload(file) {
    if (!file.name.toLowerCase().endsWith(".pdf")) {
      setNotice("Please upload a PDF file.")
      return
    }

    setUploading(true)

    try {
      const response = await uploadDocument(file)
      setNotice(`${response.document || file.name} indexed successfully.`)
      await Promise.all([refreshDocuments(), refreshHealth()])
    } catch (error) {
      setNotice(error.message)
    } finally {
      setUploading(false)
    }
  }

  async function handleDelete(documentName) {
    const confirmed = window.confirm(
      `Remove "${documentName}" from Mind Your Doc?`,
    )

    if (!confirmed) return

    setDeletingDocument(documentName)

    try {
      await deleteDocument(documentName)
      setNotice(`${documentName} removed.`)
      await Promise.all([refreshDocuments(), refreshHealth()])
    } catch (error) {
      setNotice(error.message)
    } finally {
      setDeletingDocument("")
    }
  }

  async function handleSubmit(event) {
    event?.preventDefault()

    const cleanQuestion = question.trim()

    if (!cleanQuestion || answering) return

    if (!hasDocuments) {
      setNotice("Upload and index a PDF before asking a question.")
      return
    }

    setMessages((current) => [
      ...current,
      {
        role: "user",
        text: cleanQuestion,
      },
    ])

    setQuestion("")
    setAnswering(true)

    try {
      const response = await askQuestion(cleanQuestion, topK)

      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          text: response.answer,
          sources: response.sources || [],
          model: response.model,
        },
      ])
    } catch (error) {
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          text: `I couldn't complete that request. ${error.message}`,
          sources: [],
        },
      ])
    } finally {
      setAnswering(false)
    }
  }

  function handleNewChat() {
    setMessages([])
    setQuestion("")
    setSidebarOpen(false)
  }

  return (
    <div className="app-shell">
      <Sidebar
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        documents={documents}
        loadingDocuments={loadingDocuments}
        onUpload={handleUpload}
        onDelete={handleDelete}
        deletingDocument={deletingDocument}
        health={health}
        onNewChat={handleNewChat}
      />

      <main className="main-panel">
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="menu-button"
              onClick={() => setSidebarOpen(true)}
            >
              <Menu size={20} />
            </button>

            <div>
              <div className="topbar-title">Document Q&A</div>
              <div className="topbar-subtitle">
                {hasDocuments
                  ? `${documents.length} document${documents.length === 1 ? "" : "s"} · ${indexedChunks} chunks indexed`
                  : "Upload a document to begin"}
              </div>
            </div>
          </div>

          <div className="topbar-right">
            {health?.api_key_configured && (
              <div className="provider-badge">
                <CircleCheck size={14} />
                Groq connected
              </div>
            )}

            <button
              type="button"
              className="theme-toggle"
              onClick={() =>
                setTheme((current) => (current === "dark" ? "light" : "dark"))
              }
              aria-label={
                theme === "dark"
                  ? "Switch to light mode"
                  : "Switch to dark mode"
              }
              title={
                theme === "dark"
                  ? "Switch to light mode"
                  : "Switch to dark mode"
              }
            >
              {theme === "dark" ? <Sun size={14} /> : <Moon size={14} />}
              <span className="theme-toggle-label">
                {theme === "dark" ? "Light" : "Dark"}
              </span>
            </button>

            <select
              className="top-k-select"
              value={topK}
              onChange={(event) => setTopK(Number(event.target.value))}
            >
              <option value={4}>Top 4</option>
              <option value={6}>Top 6</option>
              <option value={8}>Top 8</option>
            </select>
          </div>
        </header>

        <section className="chat-scroll">
          {messages.length === 0 ? (
            <div className="empty-state">
              <div className="empty-icon">
                <Bot size={28} />
              </div>

              <h1>Ask your documents anything.</h1>
              <p>
                Mind Your Doc retrieves the most relevant passages from your PDFs
                and generates answers grounded in those sources.
              </p>

              <div className="suggestion-grid">
                {suggestions.map((suggestion) => (
                  <button
                    key={suggestion}
                    className="suggestion-card"
                    onClick={() => setQuestion(suggestion)}
                  >
                    <Sparkles size={15} />
                    <span>{suggestion}</span>
                  </button>
                ))}
              </div>

              {!hasDocuments && (
                <label className="empty-upload">
                  <Upload size={17} />
                  Upload your first PDF
                  <input
                    type="file"
                    accept=".pdf,application/pdf"
                    onChange={(event) => {
                      const file = event.target.files?.[0]
                      if (file) handleUpload(file)
                      event.target.value = ""
                    }}
                  />
                </label>
              )}
            </div>
          ) : (
            <div className="messages">
              {messages.map((message, index) =>
                message.role === "user" ? (
                  <UserMessage key={index} message={message} />
                ) : (
                  <AssistantMessage key={index} message={message} />
                ),
              )}

              {answering && (
                <div className="message-row assistant-row">
                  <div className="assistant-avatar">
                    <Sparkles size={17} />
                  </div>

                  <div className="thinking">
                    <span />
                    <span />
                    <span />
                  </div>
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>
          )}
        </section>

        <div className="composer-wrap">
          <form className="composer" onSubmit={handleSubmit}>
            <textarea
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault()
                  handleSubmit()
                }
              }}
              rows={1}
              placeholder={
                hasDocuments
                  ? "Ask a question about your documents..."
                  : "Upload a PDF before asking a question..."
              }
              disabled={answering}
            />

            <button
              className="send-button"
              type="submit"
              disabled={!question.trim() || answering || !hasDocuments}
            >
              <Send size={18} />
            </button>
          </form>

          <div className="composer-caption">
            Answers are generated from retrieved document context. Verify critical information against the cited source.
          </div>
        </div>
      </main>

      {uploading && (
        <div className="upload-overlay">
          <div className="upload-modal">
            <div className="upload-spinner" />
            <strong>Indexing document</strong>
            <span>Extracting text and generating embeddings…</span>
          </div>
        </div>
      )}

      {notice && <div className="toast">{notice}</div>}
    </div>
  )
}
