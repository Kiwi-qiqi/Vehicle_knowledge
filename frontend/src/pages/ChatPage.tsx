import { useState, useEffect, useRef } from 'react'
import { useParams, Navigate } from 'react-router-dom'
import { api } from '../api/client'
import { useAuth } from '../contexts/AuthContext'
import Layout from '../components/Layout'
import ChatMessage from '../components/ChatMessage'

interface Message {
  id?: number
  role: 'user' | 'assistant'
  content: string
  sources?: any[]
}

export default function ChatPage() {
  const { convId } = useParams()
  const { user, loading } = useAuth()
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [sending, setSending] = useState(false)
  const [conversations, setConversations] = useState<any[]>([])
  const [activeConvId, setActiveConvId] = useState<number | undefined>(convId ? Number(convId) : undefined)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    api.chat.listConversations().then((res) => setConversations(res.data)).catch(() => {})
  }, [])

  useEffect(() => {
    if (activeConvId) {
      api.chat.getMessages(activeConvId).then((res) => setMessages(res.data)).catch(() => {})
    } else {
      setMessages([])
    }
  }, [activeConvId])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  if (loading) return null
  if (!user) return <Navigate to="/login" />

  const handleSend = async () => {
    if (!input.trim() || sending) return
    const question = input.trim()
    setInput('')
    setMessages((prev) => [...prev, { role: 'user', content: question }])
    setSending(true)

    try {
      const res = await api.chat.ask({ question, conversation_id: activeConvId })
      setMessages((prev) => [...prev, {
        role: 'assistant',
        content: res.data.answer,
        sources: res.data.sources,
      }])
      if (!activeConvId) {
        setActiveConvId(res.data.conversation_id)
        api.chat.listConversations().then((r) => setConversations(r.data))
      }
    } catch {
      setMessages((prev) => [...prev, { role: 'assistant', content: '抱歉，请求失败，请检查后端服务是否正常运行。' }])
    } finally {
      setSending(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <Layout>
      <div className="flex h-full">
        {/* Conversation List */}
        <div className="w-64 border-r border-[var(--border-color)] flex flex-col shrink-0">
          <div className="p-4 border-b border-[var(--border-color)]">
            <button
              onClick={() => { setActiveConvId(undefined); setMessages([]) }}
              className="w-full py-2.5 bg-gradient-to-r from-[var(--accent)] to-purple-600 text-white rounded-xl text-sm font-medium hover:opacity-90 transition-all"
            >
              + 新对话
            </button>
          </div>
          <div className="flex-1 overflow-y-auto p-2 space-y-1">
            {conversations.map((conv) => (
              <button
                key={conv.id}
                onClick={() => setActiveConvId(conv.id)}
                className={`w-full text-left px-4 py-3 rounded-xl text-sm transition-all truncate ${
                  activeConvId === conv.id
                    ? 'bg-[var(--accent)]/15 text-[var(--accent)]'
                    : 'text-[var(--text-secondary)] hover:bg-[var(--bg-card)]'
                }`}
              >
                {conv.title}
              </button>
            ))}
          </div>
        </div>

        {/* Chat Area */}
        <div className="flex-1 flex flex-col min-w-0">
          <div className="flex-1 overflow-y-auto p-6 space-y-6">
            {messages.length === 0 && (
              <div className="flex flex-col items-center justify-center h-full text-center">
                <div className="w-20 h-20 rounded-3xl bg-gradient-to-br from-[var(--accent)] to-purple-600 flex items-center justify-center mb-6">
                  <svg className="w-10 h-10 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
                  </svg>
                </div>
                <h3 className="text-xl font-semibold text-[var(--text-primary)] mb-2">车载知识库助手</h3>
                <p className="text-[var(--text-secondary)] max-w-md">
                  向我提问关于 Autosar、UDS、CAN、ISO/SAE 标准等任何车载软件开发相关问题
                </p>
              </div>
            )}
            {messages.map((msg, i) => (
              <ChatMessage key={i} message={msg} />
            ))}
            {sending && (
              <div className="flex gap-4">
                <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-[var(--accent)] to-purple-600 flex items-center justify-center shrink-0">
                  <svg className="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                  </svg>
                </div>
                <div className="glass px-5 py-3 rounded-2xl flex items-center gap-2">
                  <div className="typing-dot" /><div className="typing-dot" /><div className="typing-dot" />
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input */}
          <div className="p-4 border-t border-[var(--border-color)]">
            <div className="flex gap-3">
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="输入你的问题... (Enter 发送，Shift+Enter 换行)"
                className="flex-1 px-4 py-3 bg-[var(--bg-input)] border border-[var(--border-color)] rounded-xl text-sm text-[var(--text-primary)] placeholder:text-[var(--text-muted)] focus:outline-none focus:border-[var(--accent)] resize-none transition-colors"
                rows={2}
              />
              <button
                onClick={handleSend}
                disabled={sending || !input.trim()}
                className="px-6 py-3 bg-gradient-to-r from-[var(--accent)] to-purple-600 text-white rounded-xl font-medium hover:opacity-90 transition-all disabled:opacity-50 shrink-0"
              >
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                </svg>
              </button>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  )
}