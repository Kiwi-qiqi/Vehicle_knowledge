import SourceCitation from './SourceCitation'

interface Message {
  id?: number
  role: 'user' | 'assistant'
  content: string
  sources?: Array<{
    document_name: string
    page_number: number
    section_title?: string
    snippet: string
    content_type?: string
  }>
}

export default function ChatMessage({ message }: { message: Message }) {
  const isUser = message.role === 'user'

  return (
    <div className={`animate-in flex gap-4 ${isUser ? 'justify-end' : 'justify-start'}`}>
      {!isUser && (
        <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-[var(--accent)] to-purple-600 flex items-center justify-center shrink-0">
          <svg className="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
          </svg>
        </div>
      )}
      <div className={`max-w-[75%] ${isUser ? 'order-first' : ''}`}>
        <div className={`px-5 py-3.5 rounded-2xl ${
          isUser
            ? 'bg-gradient-to-r from-[var(--accent)] to-blue-700 text-white'
            : 'glass text-[var(--text-primary)]'
        }`}>
          <div className="whitespace-pre-wrap text-sm leading-relaxed">{message.content}</div>
        </div>
        {message.sources && message.sources.length > 0 && (
          <SourceCitation sources={message.sources} />
        )}
      </div>
      {isUser && (
        <div className="w-9 h-9 rounded-xl bg-[var(--bg-card)] flex items-center justify-center shrink-0 text-sm font-medium text-[var(--text-secondary)]">
          U
        </div>
      )}
    </div>
  )
}