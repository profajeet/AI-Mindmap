import { useState, useCallback } from 'react'

let nodeCounter = 0
const nextId = () => `node-${nodeCounter++}`

function buildTree(response) {
  nodeCounter = 0
  const root = {
    id: nextId(),
    label: response.rootLabel,
    color: '#7C6AF7',
    depth: 0,
    x: 0,
    y: 0,
    collapsed: false,
    children: (response.topics || []).map((topic) => ({
      id: nextId(),
      label: topic.title,
      color: topic.color,
      depth: 1,
      x: 0,
      y: 0,
      collapsed: false,
      children: (topic.points || []).map((point) => ({
        id: nextId(),
        label: point.point,
        color: topic.color,
        depth: 2,
        x: 0,
        y: 0,
        collapsed: false,
        children: (point.details || []).map((detail) => ({
          id: nextId(),
          label: detail,
          color: topic.color,
          depth: 3,
          x: 0,
          y: 0,
          collapsed: false,
          children: [],
        })),
      })),
    })),
  }
  return root
}

function applyLayout(node, cx, cy, startAngle, endAngle, radius, depth) {
  node.x = cx
  node.y = cy
  if (node.collapsed || node.children.length === 0) return

  const count = node.children.length
  const angleStep = count > 1 ? (endAngle - startAngle) / count : 0
  const childRadius = depth === 0 ? 200 : depth === 1 ? 150 : 110

  node.children.forEach((child, i) => {
    const angle = count === 1
      ? (startAngle + endAngle) / 2
      : startAngle + angleStep * i + angleStep / 2
    const nx = cx + Math.cos(angle) * childRadius
    const ny = cy + Math.sin(angle) * childRadius
    const spread = angleStep * 0.8 || Math.PI / 4
    applyLayout(child, nx, ny, angle - spread / 2, angle + spread / 2, childRadius, depth + 1)
  })
}

function flattenTree(node, acc = []) {
  acc.push(node)
  if (!node.collapsed) node.children.forEach((c) => flattenTree(c, acc))
  return acc
}

function cloneTree(node) {
  return { ...node, children: node.children.map(cloneTree) }
}

function toggleNode(tree, id) {
  if (tree.id === id) return { ...tree, collapsed: !tree.collapsed }
  return { ...tree, children: tree.children.map((c) => toggleNode(c, id)) }
}

function dragNode(tree, id, dx, dy) {
  if (tree.id === id) return { ...tree, x: tree.x + dx, y: tree.y + dy }
  return { ...tree, children: tree.children.map((c) => dragNode(c, id, dx, dy)) }
}

export function useMindMap() {
  const [tree, setTree] = useState(null)

  const loadResponse = useCallback((response) => {
    const root = buildTree(response)
    applyLayout(root, 0, 0, 0, Math.PI * 2, 200, 0)
    setTree(root)
  }, [])

  const toggle = useCallback((id) => {
    setTree((t) => t ? toggleNode(t, id) : t)
  }, [])

  const drag = useCallback((id, dx, dy) => {
    setTree((t) => t ? dragNode(t, id, dx, dy) : t)
  }, [])

  const resetLayout = useCallback(() => {
    setTree((t) => {
      if (!t) return t
      const fresh = cloneTree(t)
      applyLayout(fresh, 0, 0, 0, Math.PI * 2, 200, 0)
      return fresh
    })
  }, [])

  const getNodeStates = useCallback(() => {
    if (!tree) return []
    return flattenTree(tree).map((n) => ({
      id: n.id,
      collapsed: n.collapsed,
      x: n.x,
      y: n.y,
    }))
  }, [tree])

  const loadSession = useCallback((session) => {
    const stateMap = {}
    ;(session.nodeStates || []).forEach((ns) => { stateMap[ns.id] = ns })

    nodeCounter = 0
    function rebuild(topics) {
      const root = buildTree({ rootLabel: session.mapData.rootLabel, topics: session.mapData.topics })
      function applyStates(node) {
        const ns = stateMap[node.id]
        if (ns) { node.x = ns.x; node.y = ns.y; node.collapsed = ns.collapsed }
        node.children.forEach(applyStates)
      }
      applyStates(root)
      return root
    }

    const root = rebuild()
    setTree(root)
  }, [])

  return { tree, loadResponse, loadSession, toggle, drag, resetLayout, getNodeStates }
}
