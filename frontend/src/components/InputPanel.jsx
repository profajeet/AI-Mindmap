import { useState, useRef } from 'react'
import { DropZone } from './DropZone'
import { TextInputBox } from './TextInputBox'
import { FileText, Upload, FolderOpen } from 'lucide-react'

const TABS = [
  { id: 'file', label: 'Upload File', Icon: Upload },
  { id: 'text', label: 'Paste Text', Icon: FileText },
  { id: 'import', label: 'Import Session', Icon: FolderOpen },
]

export function InputPanel({ onFile, onText, onImport, loading }) {
  const [tab, setTab] = useState('file')
  const [pendingFile, setPendingFile] = useState(null)
  const importRef = useRef(null)

  return (
    <div className="input-panel">
      <div className="panel-header">
        <h1 className="logo">AI MindMap</h1>
        <p className="muted">Upload a document, paste text, or import a saved session.</p>
      </div>

      <div className="tabs">
        {TABS.map(({ id, label, Icon }) => (
          <button
            key={id}
            className={`tab${tab === id ? ' active' : ''}`}
            onClick={() => setTab(id)}
          >
            <Icon size={15} /> {label}
          </button>
        ))}
      </div>

      <div className="tab-content">
        {tab === 'file' && (
          <>
            <DropZone onFile={(f) => { setPendingFile(f) }} />
            <button
              className="btn-primary"
              style={{ marginTop: 12, width: '100%' }}
              disabled={!pendingFile || loading}
              onClick={() => pendingFile && onFile(pendingFile)}
            >
              {loading ? 'Generating…' : 'Generate Mind Map'}
            </button>
          </>
        )}
        {tab === 'text' && (
          <TextInputBox onSubmit={onText} loading={loading} />
        )}
        {tab === 'import' && (
          <div className="import-area">
            <input
              ref={importRef}
              type="file"
              accept=".mindmap"
              style={{ display: 'none' }}
              onChange={(e) => { if (e.target.files[0]) onImport(e.target.files[0]) }}
            />
            <button className="btn-primary" onClick={() => importRef.current?.click()}>
              <FolderOpen size={15} /> Choose .mindmap file
            </button>
            <p className="muted" style={{ marginTop: 8 }}>Restores exact node positions and collapsed state.</p>
          </div>
        )}
      </div>
    </div>
  )
}
