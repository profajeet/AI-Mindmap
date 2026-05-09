import { useRef, useState, useEffect } from 'react'
import { InputPanel } from './components/InputPanel'
import { MindMapCanvas } from './components/MindMapCanvas'
import { Toolbar } from './components/Toolbar'
import { useInputHandler } from './hooks/useInputHandler'
import { useMindMap } from './hooks/useMindMap'
import { useMapSession } from './hooks/useMapSession'

export default function App() {
  const [stage, setStage] = useState('upload')
  const [error, setError] = useState(null)
  const [response, setResponse] = useState(null)
  const [zoom, setZoom] = useState(1)
  const [darkMode, setDarkMode] = useState(true)
  const [resetKey, setResetKey] = useState(0)
  const svgRef = useRef(null)

  const { submitFile, submitText, loading } = useInputHandler()
  const { tree, loadResponse, loadSession, toggle, drag, resetLayout, getNodeStates } = useMindMap()
  const { exportSession, importSession } = useMapSession()

  useEffect(() => {
    document.documentElement.dataset.theme = darkMode ? 'dark' : 'light'
  }, [darkMode])

  const handleResult = (data) => {
    if (!data) return
    setResponse(data)
    loadResponse(data)
    setStage('map')
  }

  const handleFile = async (file) => {
    setStage('loading')
    setError(null)
    const data = await submitFile(file)
    if (data) handleResult(data)
    else { setStage('upload'); setError('Upload failed.') }
  }

  const handleText = async (text) => {
    setStage('loading')
    setError(null)
    const data = await submitText(text)
    if (data) handleResult(data)
    else { setStage('upload'); setError('Upload failed.') }
  }

  const handleImport = async (file) => {
    setError(null)
    try {
      const session = await importSession(file)
      loadSession(session)
      setResponse({
        rootLabel: session.mapData.rootLabel,
        sourceInfo: session.sourceInfo,
        topics: session.mapData.topics,
        generatedAt: session.createdAt,
        provider: session.provider,
        model: session.model,
      })
      setStage('map')
    } catch (e) {
      setError(e.message || 'Import failed.')
    }
  }

  const handleSaveSession = async () => {
    if (!response) return
    try {
      await exportSession(response, getNodeStates())
    } catch (e) {
      setError(e.message || 'Export failed.')
    }
  }

  return (
    <div className="app">
      {error && (
        <div className="error-banner">
          {error}
          <button onClick={() => setError(null)}>✕</button>
        </div>
      )}

      {(stage === 'upload' || stage === 'loading') && (
        <div className="upload-page">
          <InputPanel
            onFile={handleFile}
            onText={handleText}
            onImport={handleImport}
            loading={loading || stage === 'loading'}
          />
          {(loading || stage === 'loading') && (
            <div className="spinner-overlay">
              <div className="spinner" />
              <p>Generating mind map…</p>
            </div>
          )}
        </div>
      )}

      {stage === 'map' && (
        <div className="map-page">
          <Toolbar
            svgRef={svgRef}
            onZoomIn={() => setZoom((z) => Math.min(3, z + 0.15))}
            onZoomOut={() => setZoom((z) => Math.max(0.3, z - 0.15))}
            onReset={() => { resetLayout(); setZoom(1); setResetKey((k) => k + 1) }}
            onSaveSession={handleSaveSession}
            darkMode={darkMode}
            onToggleTheme={() => setDarkMode((d) => !d)}
          />
          <MindMapCanvas
            tree={tree}
            zoom={zoom}
            onZoomChange={setZoom}
            onToggle={toggle}
            onDrag={drag}
            svgRef={svgRef}
            resetKey={resetKey}
          />
          <button className="back-btn" onClick={() => setStage('upload')}>← New Map</button>
        </div>
      )}
    </div>
  )
}
