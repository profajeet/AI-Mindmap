import client from '../api/client'

export function useMapSession() {
  const exportSession = async (response, nodeStates) => {
    const session = {
      version: '1.0',
      createdAt: response.generatedAt,
      updatedAt: new Date().toISOString(),
      sourceInfo: response.sourceInfo,
      provider: response.provider,
      model: response.model,
      mapData: {
        rootLabel: response.rootLabel,
        topics: response.topics,
      },
      nodeStates,
    }

    try {
      const resp = await client.post('/export', session, { responseType: 'blob' })
      const disposition = resp.headers['content-disposition'] || ''
      const match = disposition.match(/filename="([^"]+)"/)
      const filename = match ? match[1] : 'mindmap.mindmap'
      const url = URL.createObjectURL(resp.data)
      const a = document.createElement('a')
      a.href = url
      a.download = filename
      a.click()
      URL.revokeObjectURL(url)
    } catch (e) {
      throw new Error(e.response?.data?.detail || 'Export failed.')
    }
  }

  const importSession = async (file) => {
    const form = new FormData()
    form.append('file', file)
    try {
      const resp = await client.post('/import', form)
      return resp.data
    } catch (e) {
      throw new Error(e.response?.data?.detail || 'Import failed.')
    }
  }

  return { exportSession, importSession }
}
