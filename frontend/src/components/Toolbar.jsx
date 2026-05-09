import { useState, useEffect } from 'react'
import PropTypes from 'prop-types'
import { ZoomIn, ZoomOut, RotateCcw, Download, Save, Sun, Moon } from 'lucide-react'
import client from '../api/client'

export function Toolbar({ onZoomIn, onZoomOut, onReset, onSaveSession, svgRef, darkMode, onToggleTheme }) {
  const [health, setHealth] = useState(null)
  const [modelInput, setModelInput] = useState('')
  const [updating, setUpdating] = useState(false)
  const [toast, setToast] = useState(null)

  useEffect(() => {
    client.get('/health').then((r) => {
      setHealth(r.data)
      setModelInput(r.data.llm_model)
    }).catch((err) => console.warn('Health check unavailable:', err))
  }, [])

  const updateModel = async () => {
    if (!modelInput.trim()) return
    setUpdating(true)
    try {
      const resp = await client.put('/settings', { llm_model: modelInput.trim(), llm_api_base: '' })
      setHealth(resp.data)
      setToast('Model updated!')
      setTimeout(() => setToast(null), 2500)
    } catch (_err) {
      setToast('Update failed.')
      setTimeout(() => setToast(null), 2500)
    } finally {
      setUpdating(false)
    }
  }

  const exportSvg = () => {
    const svg = svgRef?.current
    if (!svg) return
    const serializer = new XMLSerializer()
    const svgStr = serializer.serializeToString(svg)
    const blob = new Blob([svgStr], { type: 'image/svg+xml' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'mindmap.svg'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="toolbar">
      <div className="toolbar-actions">
        <button className="tool-btn" title="Zoom In" onClick={onZoomIn}><ZoomIn size={16} /></button>
        <button className="tool-btn" title="Zoom Out" onClick={onZoomOut}><ZoomOut size={16} /></button>
        <button className="tool-btn" title="Reset Layout" onClick={onReset}><RotateCcw size={16} /></button>
        <div className="divider" />
        <button className="tool-btn" title="Export SVG" onClick={exportSvg}><Download size={16} /></button>
        <button className="tool-btn" title="Save Session" onClick={onSaveSession}><Save size={16} /></button>
        <div className="divider" />
        <button
          className="tool-btn"
          title={darkMode ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
          onClick={onToggleTheme}
        >
          {darkMode ? <Sun size={16} /> : <Moon size={16} />}
        </button>
      </div>
      <div className="toolbar-model">
        {health && (
          <span className={`model-badge${health.llm_reachable ? ' ok' : ' err'}`}>
            {health.llm_reachable ? '●' : '○'} {health.llm_model}
          </span>
        )}
        <input
          className="model-input"
          value={modelInput}
          onChange={(e) => setModelInput(e.target.value)}
          placeholder="provider/model"
          onKeyDown={(e) => e.key === 'Enter' && updateModel()}
        />
        <button className="btn-small" disabled={updating} onClick={updateModel}>
          {updating ? '…' : 'Update'}
        </button>
        {toast && <span className="toast">{toast}</span>}
      </div>
    </div>
  )
}

Toolbar.propTypes = {
  onZoomIn: PropTypes.func.isRequired,
  onZoomOut: PropTypes.func.isRequired,
  onReset: PropTypes.func.isRequired,
  onSaveSession: PropTypes.func.isRequired,
  svgRef: PropTypes.shape({ current: PropTypes.instanceOf(Element) }).isRequired,
  darkMode: PropTypes.bool.isRequired,
  onToggleTheme: PropTypes.func.isRequired,
}
