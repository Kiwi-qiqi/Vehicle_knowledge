import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'

export default function LoginPage() {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const { login } = useAuth()
  const navigate = useNavigate()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await login(username, password)
      navigate('/chat')
    } catch (err: any) {
      setError(err.response?.data?.detail || '登录失败')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-[var(--bg-primary)]"
         style={{ backgroundImage: 'radial-gradient(ellipse at 50% 0%, rgba(59,130,246,0.08) 0%, transparent 60%)' }}>
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        {[...Array(20)].map((_, i) => (
          <div key={i} className="absolute rounded-full bg-[var(--accent)] opacity-10"
               style={{
                 width: Math.random() * 4 + 1 + 'px', height: Math.random() * 4 + 1 + 'px',
                 left: Math.random() * 100 + '%', top: Math.random() * 100 + '%',
                 animation: `pulse ${Math.random() * 3 + 2}s infinite`,
               }} />
        ))}
      </div>

      <div className="glass p-10 rounded-2xl w-full max-w-md relative z-10">
        <div className="text-center mb-8">
          <div className="w-16 h-16 mx-auto mb-4 rounded-2xl bg-gradient-to-br from-[var(--accent)] to-purple-600 flex items-center justify-center">
            <svg className="w-8 h-8 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
          </div>
          <h1 className="text-2xl font-bold text-[var(--text-primary)]">车载知识库</h1>
          <p className="text-[var(--text-secondary)] mt-2">Automotive Knowledge Base</p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-5">
          <div>
            <label className="block text-sm text-[var(--text-secondary)] mb-2">用户名</label>
            <input type="text" value={username} onChange={(e) => setUsername(e.target.value)}
                   className="w-full px-4 py-3 bg-[var(--bg-input)] border border-[var(--border-color)] rounded-xl text-[var(--text-primary)] focus:outline-none focus:border-[var(--accent)] transition-colors"
                   placeholder="输入用户名" required />
          </div>
          <div>
            <label className="block text-sm text-[var(--text-secondary)] mb-2">密码</label>
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)}
                   className="w-full px-4 py-3 bg-[var(--bg-input)] border border-[var(--border-color)] rounded-xl text-[var(--text-primary)] focus:outline-none focus:border-[var(--accent)] transition-colors"
                   placeholder="输入密码" required />
          </div>
          {error && <p className="text-[var(--danger)] text-sm">{error}</p>}
          <button type="submit" disabled={loading}
                  className="w-full py-3 bg-gradient-to-r from-[var(--accent)] to-purple-600 text-white rounded-xl font-medium hover:opacity-90 transition-all disabled:opacity-50">
            {loading ? '登录中...' : '登 录'}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-[var(--text-muted)]">
          还没有账号？<Link to="/register" className="text-[var(--accent)] hover:underline">立即注册</Link>
        </p>
        <p className="mt-2 text-center text-xs text-[var(--text-muted)]">
          管理员: admin / admin123
        </p>
      </div>
    </div>
  )
}