import { ref } from 'vue'

export function formatBytes(bytes) {
  if (!bytes || bytes < 0) return '0 B'
  const units = ['B', 'KB', 'MB', 'GB']
  const index = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1)
  const value = bytes / 1024 ** index
  return `${value >= 10 || index === 0 ? Math.round(value) : value.toFixed(1)} ${units[index]}`
}

async function parseResponse(response) {
  let payload = null
  try {
    payload = await response.json()
  } catch {
    payload = null
  }
  if (!response.ok) {
    const error = new Error(payload?.detail || `Permintaan gagal (${response.status})`)
    error.code = payload?.code
    throw error
  }
  return payload
}

export function useJobApi() {
  const loading = ref(false)
  const error = ref('')

  async function createJob(tool, files, options, onProgress) {
    loading.value = true
    error.value = ''
    try {
      const body = new FormData()
      body.append('options', JSON.stringify(options))
      files.forEach((file) => body.append('files', file))
      const response = await fetch(`/api/jobs/${tool}`, { method: 'POST', body })
      const payload = await parseResponse(response)
      return await waitForJob(payload.job_id, onProgress)
    } catch (err) {
      error.value = err.message || 'Pemrosesan gagal.'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function waitForJob(jobId, onProgress) {
    for (;;) {
      const response = await fetch(`/api/jobs/${jobId}`)
      const state = await parseResponse(response)
      onProgress?.(state)
      if (state.status === 'done') {
        return { jobId, output: state.output }
      }
      if (state.status === 'error') {
        throw new Error(state.error?.message || 'Pemrosesan gagal.')
      }
      await new Promise((resolve) => setTimeout(resolve, 450))
    }
  }

  async function createPreview(file) {
    const body = new FormData()
    body.append('file', file)
    const response = await fetch('/api/preview', { method: 'POST', body })
    const payload = await parseResponse(response)
    const infoResponse = await fetch(`/api/preview/${payload.preview_id}/info`)
    const info = await parseResponse(infoResponse)
    return { id: payload.preview_id, ...info }
  }

  function pageUrl(previewId, page, thumb = true) {
    return `/api/preview/${previewId}/page/${page}?thumb=${thumb ? 1 : 0}`
  }

  return { loading, error, createJob, createPreview, pageUrl }
}
