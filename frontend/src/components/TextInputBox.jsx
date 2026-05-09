import { useState } from 'react'

const MIN_CHARS = 50
const MAX_CHARS = 50000

export function TextInputBox({ onSubmit, loading }) {
  const [text, setText] = useState('')

  const wordCount = text.trim() ? text.trim().split(/\s+/).length : 0
  const canSubmit = text.length >= MIN_CHARS && !loading

  return (
    <div className="text-input-box">
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value.slice(0, MAX_CHARS))}
        placeholder="Paste or type your text here…"
        rows={10}
      />
      <div className="text-input-meta">
        <span className="muted">{wordCount} words · {text.length}/{MAX_CHARS} chars</span>
        <button
          className="btn-primary"
          disabled={!canSubmit}
          onClick={() => onSubmit(text)}
        >
          {loading ? 'Generating…' : 'Generate Mind Map'}
        </button>
      </div>
    </div>
  )
}
