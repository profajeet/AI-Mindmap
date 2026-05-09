import { useState, useRef } from 'react'
import { Upload } from 'lucide-react'

const ACCEPTED = '.xlsx,.xls,.csv,.docx,.doc,.pdf'
const TYPE_COLORS = {
  xlsx: 'var(--xlsx)', xls: 'var(--xlsx)', csv: 'var(--xlsx)',
  docx: 'var(--docx)', doc: 'var(--docx)',
  pdf: 'var(--pdf)',
}

export function DropZone({ onFile }) {
  const [dragging, setDragging] = useState(false)
  const [selected, setSelected] = useState(null)
  const inputRef = useRef(null)

  const handleFile = (file) => {
    if (!file) return
    const ext = file.name.split('.').pop().toLowerCase()
    setSelected({ name: file.name, ext, size: (file.size / 1024).toFixed(1) + ' KB' })
    onFile(file)
  }

  return (
    <div
      className={`dropzone${dragging ? ' dragging' : ''}`}
      onClick={() => inputRef.current?.click()}
      onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => { e.preventDefault(); setDragging(false); handleFile(e.dataTransfer.files[0]) }}
    >
      <input
        ref={inputRef}
        type="file"
        accept={ACCEPTED}
        style={{ display: 'none' }}
        onChange={(e) => handleFile(e.target.files[0])}
      />
      {selected ? (
        <div className="dropzone-selected">
          <span className="type-badge" style={{ background: TYPE_COLORS[selected.ext] || 'var(--accent)' }}>
            .{selected.ext}
          </span>
          <span className="file-name">{selected.name}</span>
          <span className="file-size">{selected.size}</span>
        </div>
      ) : (
        <>
          <Upload size={28} color="var(--muted)" />
          <p>Drop a file or click to browse</p>
          <p className="muted">xlsx · xls · csv · docx · doc · pdf</p>
        </>
      )}
    </div>
  )
}
