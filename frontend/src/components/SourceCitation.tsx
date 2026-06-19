interface Source {
  document_name: string
  page_number: number
  section_title?: string
  snippet: string
  content_type?: string
}

export default function SourceCitation({ sources }: { sources: Source[] }) {
  return (
    <div className="mt-3 space-y-2">
      <p className="text-xs text-[var(--text-muted)] font-medium">引用来源：</p>
      {sources.map((src, i) => (
        <div key={i} className="glass rounded-xl p-3 text-xs">
          <div className="flex items-center gap-2 mb-1 flex-wrap">
            <span className="px-2 py-0.5 rounded-md bg-[var(--accent)]/15 text-[var(--accent)] text-[11px] font-medium">
              {src.content_type === 'table' ? '表格' : src.content_type === 'ocr_text' ? '图片OCR' : '文本'}
            </span>
            <span className="text-[var(--text-secondary)]">{src.document_name}</span>
            {src.page_number > 0 && <span className="text-[var(--text-muted)]">· 第{src.page_number}页</span>}
            {src.section_title && <span className="text-[var(--text-muted)]">· {src.section_title}</span>}
          </div>
          <p className="text-[var(--text-secondary)] leading-relaxed line-clamp-3">{src.snippet}</p>
        </div>
      ))}
    </div>
  )
}