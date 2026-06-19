import { useState, useEffect } from 'react'
import { Navigate } from 'react-router-dom'
import { api } from '../api/client'
import { useAuth } from '../contexts/AuthContext'
import Layout from '../components/Layout'
import DocUploader from '../components/DocUploader'
import TagManager from '../components/TagManager'

export default function AdminDashboard() {
  const { user, loading } = useAuth()
  const [documents, setDocuments] = useState<any[]>([])
  const [tags, setTags] = useState<any[]>([])
  const [activeTab, setActiveTab] = useState<'documents' | 'tags'>('documents')

  const loadData = () => {
    api.kb.listDocuments().then((res) => setDocuments(res.data)).catch(() => {})
    api.kb.listTags().then((res) => setTags(res.data)).catch(() => {})
  }

  useEffect(() => { loadData() }, [])

  if (loading) return null
  if (!user?.is_admin) return <Navigate to="/chat" />

  return (
    <Layout>
      <div className="p-6 max-w-6xl mx-auto space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">知识库管理</h1>
          <div className="flex gap-2">
            <button onClick={() => setActiveTab('documents')}
                    className={`px-4 py-2 rounded-xl text-sm transition-all ${
                      activeTab === 'documents' ? 'bg-[var(--accent)] text-white' : 'glass text-[var(--text-secondary)]'
                    }`}>
              文档管理
            </button>
            <button onClick={() => setActiveTab('tags')}
                    className={`px-4 py-2 rounded-xl text-sm transition-all ${
                      activeTab === 'tags' ? 'bg-[var(--accent)] text-white' : 'glass text-[var(--text-secondary)]'
                    }`}>
              标签管理
            </button>
          </div>
        </div>

        {activeTab === 'documents' && (
          <div className="grid grid-cols-3 gap-6">
            <div className="col-span-1">
              <DocUploader tags={tags} onUploaded={loadData} />
            </div>
            <div className="col-span-2">
              <div className="glass rounded-2xl p-6">
                <h3 className="text-lg font-semibold mb-4">文档列表 ({documents.length})</h3>
                <div className="space-y-3">
                  {documents.map((doc) => (
                    <div key={doc.id} className="flex items-center justify-between p-4 rounded-xl bg-[var(--bg-input)]">
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium text-[var(--text-primary)] truncate">{doc.original_name}</p>
                        <div className="flex items-center gap-3 mt-1 flex-wrap">
                          <span className="text-xs text-[var(--text-muted)]">{doc.page_count} 页</span>
                          <span className="text-xs text-[var(--text-muted)]">{doc.chunk_count} 切片</span>
                          <span className={`text-xs px-2 py-0.5 rounded-full ${
                            doc.status === 'completed' ? 'bg-[var(--success)]/15 text-[var(--success)]' :
                            doc.status === 'processing' ? 'bg-[var(--warning)]/15 text-[var(--warning)]' :
                            doc.status === 'failed' ? 'bg-[var(--danger)]/15 text-[var(--danger)]' :
                            'bg-gray-500/15 text-gray-400'
                          }`}>
                            {doc.status}
                          </span>
                          {doc.tags?.map((t: any) => (
                            <span key={t.id} className="text-xs px-2 py-0.5 rounded-full"
                                  style={{ backgroundColor: t.color + '20', color: t.color }}>
                              {t.name}
                            </span>
                          ))}
                        </div>
                      </div>
                      <button
                        onClick={async () => { await api.kb.deleteDocument(doc.id); loadData() }}
                        className="ml-4 text-xs text-[var(--text-muted)] hover:text-[var(--danger)] transition-colors">
                        删除
                      </button>
                    </div>
                  ))}
                  {documents.length === 0 && (
                    <p className="text-center text-sm text-[var(--text-muted)] py-8">暂无文档，请上传 PDF 文件</p>
                  )}
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'tags' && (
          <TagManager tags={tags} onChanged={loadData} />
        )}
      </div>
    </Layout>
  )
}