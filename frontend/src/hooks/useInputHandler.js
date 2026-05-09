import { useState } from 'react'
import client from '../api/client'

export function useInputHandler() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const reset = () => setError(null)

  const submitFile = async (file) => {
    setLoading(true)
    setError(null)
    try {
      const form = new FormData()
      form.append('file', file)
      const resp = await client.post('/upload', form)
      return resp.data
    } catch (e) {
      const msg = e.response?.data?.detail || e.message || 'Upload failed.'
      setError(msg)
      return null
    } finally {
      setLoading(false)
    }
  }

  const submitText = async (text) => {
    setLoading(true)
    setError(null)
    try {
      const form = new FormData()
      form.append('text_input', text)
      const resp = await client.post('/upload', form)
      return resp.data
    } catch (e) {
      const msg = e.response?.data?.detail || e.message || 'Upload failed.'
      setError(msg)
      return null
    } finally {
      setLoading(false)
    }
  }

  return { submitFile, submitText, loading, error, reset }
}
