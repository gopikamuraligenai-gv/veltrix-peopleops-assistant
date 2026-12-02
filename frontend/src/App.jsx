
import { useEffect, useState } from 'react'
import './App.css'

const API_URL = 'http://localhost:8000'
const EMPLOYEE_ID = 'E2004'

const pages = [
  { id: 'chat', label: 'AI Assistant', icon: '✦' },
  { id: 'dashboard', label: 'Leave Dashboard', icon: '▦' },
  { id: 'requests', label: 'Leave Requests', icon: '◷' },
  { id: 'policies', label: 'HR Policies', icon: '▤' }
]

async function apiRequest(path, options = {}) {
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      'X-Employee-Id': EMPLOYEE_ID,
      ...options.headers
    }
  })

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    throw new Error(data.detail || `Request failed: ${response.status}`)
  }

  return data
}

function App() {
  const [page, setPage] = useState('chat')
  const [profile, setProfile] = useState(null)

  const [balances, setBalances] = useState([])
  const [requests, setRequests] = useState([])

  const [message, setMessage] = useState('')
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [pageLoading, setPageLoading] = useState(false)
  const [error, setError] = useState('')

  const prompts = [
    'How many annual leave days do I have?',
    'Show my leave requests',
    'What is the work from home policy?',
    'How do I apply for leave?'
  ]

  useEffect(() => {
    apiRequest('/employee/profile')
      .then(setProfile)
      .catch((err) => console.error('Profile:', err))
  }, [])

  useEffect(() => {
    if (page === 'dashboard') loadBalances()
    if (page === 'requests') loadRequests()
  }, [page])

  async function loadBalances() {
    setPageLoading(true)
    setError('')

    try {
      const data = await apiRequest('/leave/balance')
      setBalances(data.leave_balances || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setPageLoading(false)
    }
  }

  async function loadRequests() {
    setPageLoading(true)
    setError('')

    try {
      const data = await apiRequest('/leave/requests')
      setRequests(data.leave_requests || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setPageLoading(false)
    }
  }

  async function sendMessage(text = message) {
    const question = text.trim()
    if (!question || loading) return

    setMessages((previous) => [
      ...previous,
      { role: 'user', content: question }
    ])

    setMessage('')
    setLoading(true)

    try {
      const data = await apiRequest('/chat', {
        method: 'POST',
        body: JSON.stringify({ question })
      })

      setMessages((previous) => [
        ...previous,
        {
          role: 'assistant',
          content: data.answer,
          citations: data.citations || []
        }
      ])
    } catch (err) {
      setMessages((previous) => [
        ...previous,
        {
          role: 'assistant',
          content: `Unable to get an AI response: ${err.message}. Please check the backend and OpenAI API configuration.`,
          citations: []
        }
      ])
    } finally {
      setLoading(false)
    }
  }

  function openPage(id) {
    setPage(id)
    setError('')
  }

  function startNewChat() {
    setMessages([])
    setMessage('')
    setPage('chat')
  }

  function renderChat() {
    return (
      <section className="chat-area">
        {messages.length === 0 ? (
          <div className="welcome-screen">
            <div className="ai-symbol">✦</div>

            <span className="welcome-tag">
              YOUR PEOPLEOPS ASSISTANT
            </span>

            <h1>
              Hello! How can I <span>help you today?</span>
            </h1>

            <p className="welcome-description">
              Your intelligent HR companion. Ask questions about leave,
              company policies, benefits and workplace information.
            </p>

            <div className="prompt-heading">
              <span>QUICK ACTIONS</span>
              <span>Choose a question to get started</span>
            </div>

            <div className="prompt-grid">
              {prompts.map((prompt, index) => (
                <button
                  className="prompt-card"
                  key={index}
                  onClick={() => sendMessage(prompt)}
                  disabled={loading}
                >
                  <span className="prompt-icon">
                    {['◷', '▤', '⌂', '✦'][index]}
                  </span>
                  <span>{prompt}</span>
                  <span className="prompt-arrow">↗</span>
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="messages">
            {messages.map((item, index) => (
              <div className={`message-row ${item.role}`} key={index}>
                <div className="message-avatar">
                  {item.role === 'user' ? '👤' : '✦'}
                </div>

                <div className="message-content">
                  <strong>
                    {item.role === 'user' ? 'You' : 'Veltrix AI Assistant'}
                  </strong>

                  <p>{item.content}</p>

                  {item.citations?.length > 0 && (
                    <div className="citations">
                      <strong>Sources</strong>
                      {item.citations.map((citation, i) => (
                        <div key={i}>
                          [{citation.citation_id}] {citation.title}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}

            {loading && (
              <div className="message-row assistant">
                <div className="message-avatar">✦</div>
                <div className="message-content">
                  <strong>Veltrix AI Assistant</strong>
                  <p>Thinking... Please wait.</p>
                </div>
              </div>
            )}
          </div>
        )}

        <div className="chat-composer">
          <textarea
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault()
                sendMessage()
              }
            }}
            placeholder="Ask anything about HR, leave policies or benefits..."
            rows={2}
            disabled={loading}
          />

          <div className="composer-footer">
            <span>✦ AI-powered PeopleOps support</span>
            <button
              className="send-button"
              onClick={() => sendMessage()}
              disabled={!message.trim() || loading}
            >
              {loading ? 'Sending...' : 'Send ↗'}
            </button>
          </div>
        </div>

        <p className="disclaimer">
          AI responses may need verification. Please refer to official HR policies.
        </p>
      </section>
    )
  }

  function renderDashboard() {
    return (
      <section className="page-content">
        <div className="page-heading">
          <div>
            <span className="welcome-tag">EMPLOYEE OVERVIEW</span>
            <h1>Leave Dashboard</h1>
            <p>View your available leave balances.</p>
          </div>
          <button className="refresh-button" onClick={loadBalances}>
            ↻ Refresh
          </button>
        </div>

        {profile && (
          <div className="employee-card">
            <div className="avatar">👤</div>
            <div>
              <strong>{profile.full_name}</strong>
              <p>{profile.employee_id} · {profile.region} · {profile.role}</p>
            </div>
          </div>
        )}

        {error && <div className="error-box">{error}</div>}

        {pageLoading ? (
          <p>Loading leave balances...</p>
        ) : (
          <div className="balance-grid">
            {balances.map((item, index) => (
              <div className="balance-card" key={index}>
                <div className="balance-icon">◷</div>
                <span>{item.leave_type.replaceAll('_', ' ')}</span>
                <h2>{item.balance_days}</h2>
                <p>Available days</p>
              </div>
            ))}

            {balances.length === 0 && !error && (
              <p>No leave balance records found.</p>
            )}
          </div>
        )}

        <div className="information-card">
          <h3>Leave Information</h3>
          <p>
            Your leave balances are retrieved directly from the employee
            database. Contact HR if you believe any balance is incorrect.
          </p>
        </div>
      </section>
    )
  }

  function renderRequests() {
    return (
      <section className="page-content">
        <div className="page-heading">
          <div>
            <span className="welcome-tag">EMPLOYEE RECORDS</span>
            <h1>Leave Requests</h1>
            <p>View your leave application history and status.</p>
          </div>
          <button className="refresh-button" onClick={loadRequests}>
            ↻ Refresh
          </button>
        </div>

        {error && <div className="error-box">{error}</div>}

        {pageLoading ? (
          <p>Loading leave requests...</p>
        ) : (
          <div className="table-card">
            <div className="table-scroll">
              <table className="requests-table">
                <thead>
                  <tr>
                    <th>Request ID</th>
                    <th>Leave Type</th>
                    <th>Start Date</th>
                    <th>End Date</th>
                    <th>Days</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {requests.map((item) => (
                    <tr key={item.request_id}>
                      <td>{item.request_id}</td>
                      <td>{item.leave_type}</td>
                      <td>{item.start_date}</td>
                      <td>{item.end_date}</td>
                      <td>{item.working_days}</td>
                      <td>
                        <span className="status-pill">
                          {item.status}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {requests.length === 0 && (
              <p className="empty-state">No leave requests found.</p>
            )}
          </div>
        )}
      </section>
    )
  }

  function renderPolicies() {
    return (
      <section className="page-content">
        <div className="page-heading">
          <div>
            <span className="welcome-tag">KNOWLEDGE CENTRE</span>
            <h1>HR Policies</h1>
            <p>Ask questions about company HR policies and guidelines.</p>
          </div>
        </div>

        <div className="policy-intro">
          <div className="ai-symbol">▤</div>
          <h2>Explore HR Knowledge</h2>
          <p>
            Ask the assistant about leave policies, benefits, working hours,
            employee guidelines and other HR documents.
          </p>
        </div>

        <div className="policy-grid">
          {[
            'What is the annual leave policy?',
            'Explain the work from home policy.',
            'What are the working hours?',
            'What is the sick leave policy?',
            'Explain the code of conduct.',
            'What are the public holiday rules?'
          ].map((question, index) => (
            <button
              className="policy-card"
              key={index}
              onClick={() => {
                setPage('chat')
                sendMessage(question)
              }}
            >
              <span>▤</span>
              {question}
              <span className="prompt-arrow">↗</span>
            </button>
          ))}
        </div>

        <div className="information-card">
          <h3>Document-based answers</h3>
          <p>
            Policy answers are generated through the RAG pipeline using
            accessible HR documents. Available citations are displayed with
            the assistant's response.
          </p>
        </div>
      </section>
    )
  }

  const currentPage = pages.find((item) => item.id === page)

  return (
    <div className="app-container">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-logo">V</div>
          <div>
            <h2>VELTRIX</h2>
            <span>PEOPLEOPS AI</span>
          </div>
        </div>

        <button className="new-chat" onClick={startNewChat}>
          + New conversation
        </button>

        <div className="sidebar-section">
          <p className="sidebar-label">WORKSPACE</p>

          {pages.map((item) => (
            <button
              key={item.id}
              className={`nav-item ${page === item.id ? 'active' : ''}`}
              onClick={() => openPage(item.id)}
            >
              {item.icon} &nbsp; {item.label}
            </button>
          ))}
        </div>

        <div className="sidebar-bottom">
          <div className="profile">
            <div className="avatar">👤</div>
            <div>
              <strong>{profile?.full_name || 'Employee'}</strong>
              <span>{EMPLOYEE_ID} · {profile?.region || 'India'}</span>
            </div>
            <span className="online-dot"></span>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <span className="breadcrumb">Workspace /</span>
            <strong> {currentPage?.label}</strong>
          </div>

          <div className="topbar-right">
            <span className="status-indicator"></span>
            <span>PeopleOps Assistant</span>
            <div className="top-avatar">👤</div>
          </div>
        </header>

        {page === 'chat' && renderChat()}
        {page === 'dashboard' && renderDashboard()}
        {page === 'requests' && renderRequests()}
        {page === 'policies' && renderPolicies()}
      </main>
    </div>
  )
}

export default App
