import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'

export default function RegisterPage() {
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [success, setSuccess] = useState(false)
  const { register } = useAuth()
  const navigate = useNavigate()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await register(username, email, password)
      setSuccess(true)
      setTimeout(() => navigate('/login'), 2000)
    } catch (err: any) {
      setError(err.response?.data?.detail || '注册失败')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-[var(--bg-primary)]"
         style={{ backgroundImage: 'radial-gradient(ellipse at 50% 0%, rgba(59,130,246,0.08) 0%, transparent 60%)' }}>
      <div className="glass p-10 rounded-2xl w-full max-w-md">
        <div className="text-center mb-8">
          <h1 className="text-2xl font-bold text-[var(--text-primary)]">创建账号</h1>
          <p className="text-[var(--text-secondary)] mt-2">注册车载知识库系统</p>
        </div>

        {success ? (
          <div className="text-center py-8">
            <div className="w-16 h-16 mx-auto mb-4 rounded-full bg-[var(--success)]/20 flex items-center justify-center">
              <svg className="w-8 h-8 text-[var(--success)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
            </div>
            <p className="text-[var(--text-primary)]">注册成功！正在跳转...</p>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label className="block text-sm text-[var(--text-secondary)] mb-2">用户名</label>
              <input type="text" value={username} onChange={(e) => setUsername(e.target.value)}
                     className="w-full px-4 py-3 bg-[var(--bg-input)] border border-[var(--border-color)] rounded-xl text-[var(--text-primary)] focus:outline-none focus:border-[var(--accent)] transition-colors"
                     placeholder="输入用户名" required />
            </div>
            <div>
              <label className="block text-sm text-[var(--text-secondary)] mb-2">邮箱</label>
              <input type="email" value={email} onChange={(e) => setEmail(e.target.value)}
                     className="w-full px-4 py-3 bg-[var(--bg-input)] border border-[var(--border-color)] rounded-xl text-[var(--text-primary)] focus:outline-none focus:border-[var(--accent)] transition-colors"
                     placeholder="输入邮箱" required />
            </div>
            <div>
              <label className="block text-sm text-[var(--text-secondary)] mb-2">密码</label>
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)}
                     className="w-full px-4 py-3 bg-[var(--bg-input)] border border-[var(--border-color)] rounded-xl text-[var(--text-primary)] focus:outline-none focus:border-[var(--accent)] transition-colors"
                     placeholder="输入密码（至少6位）" required minLength={6} />
            </div>
            {error && <p className="text-[var(--danger)] text-sm">{error}</p>}
            <button type="submit" disabled={loading}
                    className="w-full py-3 bg-gradient-to-r from-[var(--accent)] to-purple-600 text-white rounded-xl font-medium hover:opacity-90 transition-all disabled:opacity-50">
              {loading ? '注册中...' : '注 册'}
            </button>
          </form>
        )}
        <p className="mt-6 text-center text-sm text-[var(--text-muted)]">
          已有账号？<Link to="/login" className="text-[var(--accent)] hover:underline">立即登录</Link>
        </p>
      </div>
    </div>
  )
}