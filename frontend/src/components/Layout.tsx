import { useAuth } from '../contexts/AuthContext'
import { useNavigate } from 'react-router-dom'
import Sidebar from './Sidebar'

export default function Layout({ children }: { children: React.ReactNode }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  return (
    <div className="flex h-screen bg-[var(--bg-primary)]">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-16 glass flex items-center justify-between px-6 shrink-0">
          <h2 className="text-lg font-semibold text-[var(--text-primary)]">车载知识库</h2>
          <div className="flex items-center gap-4">
            <span className="text-sm text-[var(--text-secondary)]">
              {user?.username} {user?.is_admin && <span className="text-[var(--accent)]">(管理员)</span>}
            </span>
            <button onClick={() => { logout(); navigate('/login') }}
                    className="px-4 py-2 text-sm text-[var(--text-secondary)] hover:text-[var(--danger)] transition-colors">
              退出
            </button>
          </div>
        </header>
        <main className="flex-1 overflow-hidden">{children}</main>
      </div>
    </div>
  )
}