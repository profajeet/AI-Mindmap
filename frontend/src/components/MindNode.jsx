import { useRef } from 'react'
import PropTypes from 'prop-types'

const SIZES = {
  0: { rx: 44, ry: 24, fontSize: 13, maxChars: 14 },
  1: { rx: 32, ry: 18, fontSize: 12, maxChars: 12 },
  2: { rx: 24, ry: 14, fontSize: 11, maxChars: 10 },
  3: { rx: 18, ry: 10, fontSize: 10, maxChars: 10 },
}

function wrapText(text, maxChars) {
  const words = text.split(' ')
  const lines = []
  let line = ''
  for (const word of words) {
    if ((line + ' ' + word).trim().length > maxChars) {
      if (line) lines.push(line)
      line = word
    } else {
      line = (line + ' ' + word).trim()
    }
  }
  if (line) lines.push(line)
  return lines
}

export function MindNode({ node, onToggle, onDrag }) {
  const size = SIZES[node.depth] || SIZES[3]
  const lines = wrapText(node.label, size.maxChars)
  const lineHeight = size.fontSize + 3
  const hasChildren = node.children && node.children.length > 0

  const dragRef = useRef({ dragging: false, startX: 0, startY: 0, moved: false })

  const onPointerDown = (e) => {
    if (e.button !== 0) return
    e.stopPropagation() // prevent SVG's pan handler from firing
    e.currentTarget.setPointerCapture(e.pointerId) // own the pointer during drag
    dragRef.current = { dragging: true, startX: e.clientX, startY: e.clientY, moved: false }
  }

  const onPointerMove = (e) => {
    if (!dragRef.current.dragging) return
    const dx = e.clientX - dragRef.current.startX
    const dy = e.clientY - dragRef.current.startY
    if (Math.abs(dx) > 4 || Math.abs(dy) > 4) {
      dragRef.current.moved = true
      dragRef.current.startX = e.clientX
      dragRef.current.startY = e.clientY
      onDrag(node.id, dx, dy)
    }
  }

  const onPointerUp = () => {
    if (!dragRef.current.moved) onToggle(node.id)
    dragRef.current.dragging = false
  }

  return (
    <g
      transform={`translate(${node.x},${node.y})`}
      style={{ cursor: 'pointer' }}
      onPointerDown={onPointerDown}
      onPointerMove={onPointerMove}
      onPointerUp={onPointerUp}
      onPointerCancel={() => { dragRef.current.dragging = false }}
    >
      <ellipse
        rx={size.rx + 4}
        ry={size.ry + 4}
        fill={node.color}
        opacity={0.18}
        filter="url(#glow)"
      />
      <ellipse rx={size.rx} ry={size.ry} fill={node.color} opacity={0.85} />
      <ellipse rx={size.rx} ry={size.ry} fill="none" stroke={node.color} strokeWidth={1.5} />
      {lines.map((line, i) => (
        <text
          key={`${node.id}-line-${i}`}
          textAnchor="middle"
          dominantBaseline="middle"
          y={(i - (lines.length - 1) / 2) * lineHeight}
          fontSize={size.fontSize}
          style={{ fill: 'var(--text)' }}
          fontFamily="DM Mono, monospace"
        >
          {line}
        </text>
      ))}
      {hasChildren && (
        <text
          x={size.rx - 2}
          y={-(size.ry - 2)}
          fontSize={10}
          fontFamily="DM Mono, monospace"
          textAnchor="middle"
          dominantBaseline="middle"
          style={{ fill: 'var(--text)', userSelect: 'none' }}
        >
          {node.collapsed ? '+' : '−'}
        </text>
      )}
    </g>
  )
}

MindNode.propTypes = {
  node: PropTypes.shape({
    id: PropTypes.string.isRequired,
    label: PropTypes.string.isRequired,
    color: PropTypes.string.isRequired,
    depth: PropTypes.number.isRequired,
    x: PropTypes.number.isRequired,
    y: PropTypes.number.isRequired,
    collapsed: PropTypes.bool.isRequired,
    children: PropTypes.array.isRequired,
  }).isRequired,
  onToggle: PropTypes.func.isRequired,
  onDrag: PropTypes.func.isRequired,
}
