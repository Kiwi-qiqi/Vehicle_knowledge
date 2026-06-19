import { useState, useRef } from 'react'
import { Navigate } from 'react-router-dom'
import { api } from '../api/client'
import { useAuth } from '../contexts/AuthContext'
import Layout from '../components/Layout'

export default function ReviewPage() {
  const { user, loading } = useAuth()
  const [reviewing, setReviewing] = useState(false)
  const [htmlReport, setHtmlReport] = useState('')
  const [fileName, setFileName] = useState('')
  const fileRef = useRef<HTMLInputElement>(null)

  if (loading) return null
  if (!user) return <Navigate to="/login" />

  const handleFileChange = () => {
    const file = fileRef.current?.files?.[0]
    setFileName(file ? file.name : '')
  }

  const handleReview = async () => {
    const file = fileRef.current?.files?.[0]
    if (!file) return
    setReviewing(true)
    try {
      const res = await api.review.review(file)
      setHtmlReport(res.data.html_report)
    } catch (err: any) {
      alert('审查失败: ' + (err.response?.data?.detail || err.message))
    } finally {
      setReviewing(false)
    }
  }

  return (
    <Layout>
      <div className="p-6 max-w-5xl mx-auto space-y-6">
        <h1 className="text-2xl font-bold">文档审查</h1>

        <div className="glass rounded-2xl p-6">
          <h3 className="text-lg font-semibold mb-4">上传待审查文档</h3>
          <p className="text-sm text-[var(--text-secondary)] mb-4">
            上传代码文件、需求文档或功能规格，系统将自动与知识库中的标准进行对比审查。
          </p>
          <div className="border-2 border-dashed border-[var(--border-color)] rounded-xl p-8 text-center hover:border-[var(--accent)] transition-colors cursor-pointer"
               onClick={() => fileRef.current?.click()}>
            <input type="file" ref={fileRef} accept=".txt,.md,.c,.h,.cpp,.py,.json,.xml,.arxml" className="hidden" onChange={handleFileChange} />
            <svg className="w-10 h-10 mx-auto mb-3 text-[var(--text-muted)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            {fileName ? (
              <p className="text-sm text-[var(--accent)]">{fileName}</p>
            ) : (
              <p className="text-sm text-[var(--text-secondary)]">点击上传文档</p>
            )}
          </div>
          <button onClick={handleReview} disabled={reviewing || !fileName}
                  className="mt-4 w-full py-2.5 bg-gradient-to-r from-[var(--accent)] to-purple-600 text-white rounded-xl text-sm font-medium hover:opacity-90 transition-all disabled:opacity-50">
            {reviewing ? '审查中...' : '开始审查'}
          </button>
        </div>

        {htmlReport && (
          <div className="glass rounded-2xl p-6">
            <h3 className="text-lg font-semibold mb-4">审查结果</h3>
            <div dangerouslySetInnerHTML={{ __html: htmlReport }} className="overflow-x-auto" />
          </div>
        )}
      </div>
    </Layout>
  )
}