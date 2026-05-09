import { useRef, useState, useCallback, useEffect } from 'react'
import PropTypes from 'prop-types'
import { MindNode } from './MindNode'

function flattenVisible(node, acc = []) {
  acc.push(node)
  if (!node.collapsed) node.children.forEach((c) => flattenVisible(c, acc))
  return acc
}

function collectEdges(node, edges = []) {
  if (node.collapsed) return edges
  node.children.forEach((child) => {
    edges.push({ x1: node.x, y1: node.y, x2: child.x, y2: child.y, color: child.color, id: `${node.id}-${child.id}` })
    collectEdges(child, edges)
  })
  return edges
}

export function MindMapCanvas({ tree, zoom, onZoomChange, onToggle, onDrag, svgRef, resetKey }) {
  const [pan, setPan] = useState({ x: 0, y: 0 })
  const [panning, setPanning] = useState(false)
  const panRef = useRef({ active: false, startX: 0, startY: 0 })
  const containerRef = useRef(null)
  const zoomRef = useRef(zoom)
  useEffect(() => { zoomRef.current = zoom }, [zoom])

  useEffect(() => {
    if (resetKey > 0) setPan({ x: 0, y: 0 })
  }, [resetKey])

  // Wheel zoom on the container div
  useEffect(() => {
    const el = containerRef.current
    if (!el) return
    const onWheel = (e) => {
      e.preventDefault()
      onZoomChange?.((z) => Math.min(3, Math.max(0.3, z - e.deltaY * 0.001)))
    }
    el.addEventListener('wheel', onWheel, { passive: false })
    return () => el.removeEventListener('wheel', onWheel)
  }, [onZoomChange])

  // --- Pan via Pointer Events + setPointerCapture ---
  // Node onPointerDown calls stopPropagation, so only background clicks reach here.
  const onPointerDown = useCallback((e) => {
    if (e.button !== 0) return
    e.preventDefault()
    e.currentTarget.setPointerCapture(e.pointerId) // track movement even outside SVG
    panRef.current = { active: true, startX: e.clientX, startY: e.clientY }
    setPanning(true)
  }, [])

  const onPointerMove = useCallback((e) => {
    if (!panRef.current.active) return
    const dx = e.clientX - panRef.current.startX
    const dy = e.clientY - panRef.current.startY
    setPan((p) => ({ x: p.x + dx, y: p.y + dy }))
    panRef.current.startX = e.clientX
    panRef.current.startY = e.clientY
  }, [])

  const onPointerUp = useCallback(() => {
    panRef.current.active = false
    setPanning(false)
  }, [])

  // Scale drag deltas from screen pixels → SVG coordinate space
  const scaledDrag = useCallback((id, dx, dy) => {
    onDrag(id, dx / zoomRef.current, dy / zoomRef.current)
  }, [onDrag])

  if (!tree) return null

  const nodes = flattenVisible(tree)
  const edges = collectEdges(tree)

  const w = containerRef.current?.clientWidth || 800
  const h = containerRef.current?.clientHeight || 600
  const centerX = pan.x + w / 2
  const centerY = pan.y + h / 2

  return (
    <div
      ref={containerRef}
      style={{
        position: 'absolute',
        inset: 0,
        overflow: 'hidden',
        background: 'var(--bg)',
        userSelect: 'none',
      }}
    >
      <svg
        ref={svgRef}
        width="100%"
        height="100%"
        style={{ display: 'block', cursor: panning ? 'grabbing' : 'grab', touchAction: 'none' }}
        onPointerDown={onPointerDown}
        onPointerMove={onPointerMove}
        onPointerUp={onPointerUp}
        onPointerCancel={onPointerUp}
      >
        <defs>
          <filter id="glow">
            <feGaussianBlur stdDeviation="4" result="coloredBlur" />
            <feMerge>
              <feMergeNode in="coloredBlur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>
        <rect width="100%" height="100%" fill="transparent" pointerEvents="all" />
        <g transform={`translate(${centerX},${centerY}) scale(${zoom})`}>
          {edges.map((e) => (
            <line
              key={e.id}
              x1={e.x1} y1={e.y1} x2={e.x2} y2={e.y2}
              stroke={e.color}
              strokeWidth={1.5}
              strokeOpacity={0.4}
            />
          ))}
          {nodes.map((node) => (
            <MindNode key={node.id} node={node} onToggle={onToggle} onDrag={scaledDrag} />
          ))}
        </g>
      </svg>
    </div>
  )
}

MindMapCanvas.propTypes = {
  tree: PropTypes.object,
  zoom: PropTypes.number.isRequired,
  onZoomChange: PropTypes.func.isRequired,
  onToggle: PropTypes.func.isRequired,
  onDrag: PropTypes.func.isRequired,
  svgRef: PropTypes.shape({ current: PropTypes.instanceOf(Element) }).isRequired,
  resetKey: PropTypes.number.isRequired,
}

MindMapCanvas.defaultProps = {
  tree: null,
}
