import { useState, useRef } from 'react'
import { api } from '../api/client'

interface Tag {
  id: number
  name: string
  color: string
}

export default function DocUploader({ tags, onUploaded }: { tags: Tag[]; onUploaded: () => void }) {
  const [uploading, setUploading] = useState(false)
  const [selectedTags, setSelectedTags] = useState<number[]>([])
  const [fileName, setFileName] = useState('')
  const fileRef = useRef<HTMLInputElement>(null)

  const handleFileChange = () => {
    const file = fileRef.current?.files?.[0]
    setFileName(file ? file.name : '')
  }

  const handleUpload = async () => {
    const file = fileRef.current?.files?.[0]
    if (!file) return
    setUploading(true)
    try {
      await api.kb.upload(file, selectedTags.join(','))
      onUploaded()
      if (fileRef.current) fileRef.current.value = ''
      setFileName('')
      setSelectedTags([])
    } catch (err: any) {
      alert('上传失败: ' + (err.response?.data?.detail || err.message))
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="glass rounded-2xl p-6">
      <h3 className="text-lg font-semibold mb-4">上传文档</h3>
      <div className="border-2 border-dashed border-[var(--border-color)] rounded-xl p-8 text-center hover:border-[var(--accent)] transition-colors cursor-pointer"
           onClick={() => fileRef.current?.click()}>
        <input type="file" ref={fileRef} accept=".pdf" className="hidden" onChange={handleFileChange} />
        <svg className="w-10 h-10 mx-auto mb-3 text-[var(--text-muted)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
        </svg>
        {fileName ? (
          <p className="text-sm text-[var(--accent)]">{fileName}</p>
        ) : (
          <>
            <p className="text-sm text-[var(--text-secondary)]">点击上传 PDF 文件</p>
            <p className="text-xs text-[var(--text-muted)] mt-1">支持 ISO, SAE, Autosar 等标准文档</p>
          </>
        )}
      </div>

      {tags.length > 0 && (
        <div className="mt-4">
          <p className="text-sm text-[var(--text-secondary)] mb-2">选择标签：</p>
          <div className="flex flex-wrap gap-2">
            {tags.map((tag) => (
              <button key={tag.id}
                      onClick={() => setSelectedTags((prev) =>
                        prev.includes(tag.id) ? prev.filter((t) => t !== tag.id) : [...prev, tag.id]
                      )}
                      className="px-3 py-1.5 rounded-lg text-xs font-medium transition-all"
                      style={{
                        backgroundColor: selectedTags.includes(tag.id) ? tag.color + '20' : 'var(--bg-input)',
                        color: selectedTags.includes(tag.id) ? tag.color : 'var(--text-secondary)',
                        border: `1px solid ${selectedTags.includes(tag.id) ? tag.color : 'var(--border-color)'}`,
                      }}>
                {tag.name}
              </button>
            ))}
          </div>
        </div>
      )}

      <button onClick={handleUpload} disabled={uploading || !fileName}
              className="mt-4 w-full py-2.5 bg-gradient-to-r from-[var(--accent)] to-purple-600 text-white rounded-xl text-sm font-medium hover:opacity-90 transition-all disabled:opacity-50">
        {uploading ? '处理中...' : '开始处理'}
      </button>
    </div>
  )
}