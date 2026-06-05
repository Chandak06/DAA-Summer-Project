const API_BASE = 'http://localhost:8000'

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  })

  if (!response.ok) {
    const text = await response.text()
    throw new Error(text || 'Request failed')
  }

  return response.json()
}

export const api = {
  health: () => request('/health'),
  topics: () => request('/topics'),
  startSession: (payload) => request('/session/start', { method: 'POST', body: JSON.stringify(payload) }),
  submitAnswer: (payload) => request('/session/answer', { method: 'POST', body: JSON.stringify(payload) }),
  nextQuestion: (payload) => request('/session/next', { method: 'POST', body: JSON.stringify(payload) }),
  analytics: (sessionId) => request(`/analytics/${sessionId}`),
  generateQuestion: (payload) => request('/ai/question', { method: 'POST', body: JSON.stringify(payload) }),
  hint: (payload) => request('/ai/hint', { method: 'POST', body: JSON.stringify(payload) }),
  explanation: (payload) => request('/ai/explanation', { method: 'POST', body: JSON.stringify(payload) }),
  adaptiveExplanation: (payload) => request('/ai/adaptive-explanation', { method: 'POST', body: JSON.stringify(payload) }),
  example: (payload) => request('/ai/example', { method: 'POST', body: JSON.stringify(payload) }),
  wrongAnswer: (payload) => request('/ai/wrong-answer', { method: 'POST', body: JSON.stringify(payload) }),
}
