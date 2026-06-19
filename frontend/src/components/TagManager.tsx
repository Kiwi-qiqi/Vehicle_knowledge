import { useState } from 'react'
import { api } from '../api/client'

const TAG_CATEGORIES = [
  { value: 'standard_type', label: '标准类型' },
  { value: 'tech_domain', label: '技术领域' },
  { value: 'doc_type', label: '文档类型' },
]

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#06b6d4']

export default function TagManager({ tags, onChanged }: { tags: any[]; onChanged: () => void }) {
  const [name, setName] = useState('')
  const [category, setCategory] = useState('tech_domain')
  const [color, setColor] = useState('#3b82f6')

  const handleCreate = async () => {
    if (!name.trim()) return
    const form = new FormData()
    form.append('name', name)
    form.append('category', category)
    form.append('color', color)
    await api.kb.createTag(form)
    setName('')
    onChanged()
  }

  const handleDelete = async (id: number) => {
    await api.kb.deleteTag(id)
    onChanged()
  }

  return (
    <div className="glass rounded-2xl p-6">
      <h3 className="text-lg font-semibold mb-4">标签管理</h3>

      <div className="flex gap-2 mb-4 flex-wrap">
        <input type="text" value={name} onChange={(e) => setName(e.target.value)}
               placeholder="标签名称"
               className="flex-1 min-w-[120px] px-3 py-2 bg-[var(--bg-input)] border border-[var(--border-color)] rounded-lg text-sm text-[var(--text-primary)] focus:outline-none focus:border-[var(--accent)]" />
        <select value={category} onChange={(e) => setCategory(e.target.value)}
                className="px-3 py-2 bg-[var(--bg-input)] border border-[var(--border-color)] rounded-lg text-sm text-[var(--text-primary)]">
          {TAG_CATEGORIES.map((c) => (
            <option key={c.value} value={c.value}>{c.label}</option>
          ))}
        </select>
        <div className="flex gap-1 items-center">
          {COLORS.map((c) => (
            <button key={c} onClick={() => setColor(c)}
                    className="w-6 h-6 rounded-full border-2 transition-all"
                    style={{ backgroundColor: c, borderColor: color === c ? 'white' : 'transparent' }} />
          ))}
        </div>
        <button onClick={handleCreate}
                className="px-4 py-2 bg-[var(--accent)] text-white rounded-lg text-sm hover:opacity-90">
          添加
        </button>
      </div>

      <div className="space-y-2">
        {tags.map((tag) => (
          <div key={tag.id} className="flex items-center justify-between px-4 py-2.5 rounded-lg bg-[var(--bg-input)]">
            <div className="flex items-center gap-3">
              <div className="w-3 h-3 rounded-full" style={{ backgroundColor: tag.color }} />
              <span className="text-sm text-[var(--text-primary)]">{tag.name}</span>
              <span className="text-xs text-[var(--text-muted)]">
                {TAG_CATEGORIES.find(c => c.value === tag.category)?.label}
              </span>
            </div>
            <button onClick={() => handleDelete(tag.id)}
                    className="text-xs text-[var(--text-muted)] hover:text-[var(--danger)] transition-colors">
              删除
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}