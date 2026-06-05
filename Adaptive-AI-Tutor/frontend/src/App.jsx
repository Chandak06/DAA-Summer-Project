import React, { useEffect, useMemo, useState } from 'react'
import ConfidenceButtons from './components/ConfidenceButtons'
import ProgressBar from './components/ProgressBar'
import WeakTopicsCard from './components/WeakTopicsCard'
import { api } from './services/api'

const PAGES = {
  LOGIN: 'login',
  DASHBOARD: 'dashboard',
  QUESTION: 'question',
  RESULT: 'result',
  ANALYTICS: 'analytics',
}

const DEFAULT_QUESTION = {
  question: 'Start a session to receive an adaptive question.',
  answer: '',
  hint: '',
  explanation: '',
  topic: 'Arrays',
  level: 'understanding',
  difficulty: 'medium',
}

export default function App() {
  const [page, setPage] = useState(PAGES.LOGIN)
  const [studentName, setStudentName] = useState('')
  const [topic, setTopic] = useState('Arrays')
  const [sessionId, setSessionId] = useState('')
  const [topics, setTopics] = useState([])
  const [currentQuestion, setCurrentQuestion] = useState(DEFAULT_QUESTION)
  const [answer, setAnswer] = useState('')
  const [confidence, setConfidence] = useState('Medium')
  const [usedHint, setUsedHint] = useState(false)
  const [result, setResult] = useState(null)
  const [analytics, setAnalytics] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api.topics()
      .then((data) => {
        const subject = data?.subjects?.[0]
        const topicList = subject?.topics?.map((item) => item.name) || ['Arrays', 'Stack', 'Queue', 'Linked List']
        setTopics(topicList)
        setTopic(topicList[0] || 'Arrays')
      })
      .catch(() => {
        setTopics(['Arrays', 'Stack', 'Queue', 'Linked List'])
      })
  }, [])

  const weakTopics = useMemo(() => analytics?.weak_topics || [], [analytics])
  const masteryValue = result?.mastery?.mastery_score ?? 0

  const startSession = async () => {
    setError('')
    try {
      const payload = await api.startSession({ student_name: studentName, topic })
      setSessionId(payload.session_id)
      setCurrentQuestion(payload.current_question)
      setPage(PAGES.QUESTION)
    } catch (err) {
      setError('Could not start session. Make sure the backend is running on port 8000.')
    }
  }

  const requestHint = async () => {
    try {
      const payload = await api.hint(currentQuestion)
      setCurrentQuestion((prev) => ({ ...prev, hint: payload.hint }))
      setUsedHint(true)
    } catch {
      setError('Hint service unavailable.')
    }
  }

  const submitAnswer = async () => {
    setError('')
    try {
      const payload = await api.submitAnswer({
        session_id: sessionId,
        answer,
        confidence_level: confidence,
        used_hint: usedHint,
      })
      setResult(payload.result)
      setCurrentQuestion(payload.current_question)
      setAnswer('')
      setUsedHint(false)
      setPage(PAGES.RESULT)
    } catch {
      setError('Could not submit answer. Check backend connection.')
    }
  }

  const loadAnalytics = async () => {
    try {
      const data = await api.analytics(sessionId)
      setAnalytics(data)
      setPage(PAGES.ANALYTICS)
    } catch {
      setError('Analytics unavailable for this session.')
    }
  }

  const goToQuestion = () => setPage(PAGES.QUESTION)

  return (
    <div className="min-h-screen text-slate-100">
      <div className="mx-auto flex max-w-7xl flex-col gap-6 px-4 py-6 lg:px-8">
        <header className="rounded-3xl border border-white/10 bg-white/5 p-6 shadow-2xl backdrop-blur">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <p className="text-sm uppercase tracking-[0.3em] text-emerald-300">Adaptive AI Learning Assistant</p>
              <h1 className="mt-2 text-3xl font-bold text-white">Hierarchical Questioning with Confidence-Based Personalization</h1>
              <p className="mt-2 max-w-3xl text-sm text-slate-300">
                Local-only academic prototype with adaptive question routing, weak-topic detection, AI support, and analytics.
              </p>
            </div>
            <div className="grid grid-cols-2 gap-3 text-sm text-slate-300 lg:min-w-[360px]">
              <div className="rounded-2xl bg-slate-900/80 p-4">
                <p className="text-slate-400">Session</p>
                <p className="mt-1 font-semibold text-white">{sessionId || 'Not started'}</p>
              </div>
              <div className="rounded-2xl bg-slate-900/80 p-4">
                <p className="text-slate-400">Topic</p>
                <p className="mt-1 font-semibold text-white">{topic}</p>
              </div>
            </div>
          </div>
        </header>

        {error ? <div className="rounded-2xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-200">{error}</div> : null}

        {page === PAGES.LOGIN && (
          <section className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
            <div className="rounded-3xl border border-white/10 bg-slate-950/80 p-6">
              <h2 className="text-2xl font-semibold text-white">Login</h2>
              <div className="mt-5 space-y-4">
                <input
                  className="w-full rounded-2xl border border-slate-800 bg-slate-900 px-4 py-3 text-white outline-none focus:border-emerald-400"
                  placeholder="Student name"
                  value={studentName}
                  onChange={(event) => setStudentName(event.target.value)}
                />
                <select
                  className="w-full rounded-2xl border border-slate-800 bg-slate-900 px-4 py-3 text-white outline-none focus:border-emerald-400"
                  value={topic}
                  onChange={(event) => setTopic(event.target.value)}
                >
                  {topics.map((item) => (
                    <option key={item} value={item}>{item}</option>
                  ))}
                </select>
                <button
                  className="rounded-2xl bg-emerald-400 px-5 py-3 font-semibold text-slate-950 transition hover:bg-emerald-300"
                  onClick={startSession}
                >
                  Start Adaptive Session
                </button>
              </div>
            </div>

            <div className="rounded-3xl border border-white/10 bg-slate-950/80 p-6">
              <h3 className="text-lg font-semibold text-white">How it adapts</h3>
              <ul className="mt-4 space-y-3 text-sm text-slate-300">
                <li>Correct + High confidence: harder question</li>
                <li>Correct + Low confidence: explanation + similar question</li>
                <li>Wrong + High confidence: misconception correction</li>
                <li>Wrong + Low confidence: hint + easier question</li>
              </ul>
            </div>
          </section>
        )}

        {page === PAGES.QUESTION && (
          <section className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
            <div className="rounded-3xl border border-white/10 bg-slate-950/80 p-6">
              <div className="flex items-center justify-between gap-4">
                <div>
                  <p className="text-sm text-slate-400">Question Screen</p>
                  <h2 className="text-2xl font-semibold text-white">{currentQuestion.topic}</h2>
                </div>
                <div className="rounded-full border border-slate-700 px-4 py-2 text-sm text-slate-300">{currentQuestion.level} / {currentQuestion.difficulty}</div>
              </div>

              <p className="mt-5 rounded-2xl bg-slate-900 p-5 text-lg text-slate-100">{currentQuestion.question}</p>

              {currentQuestion.hint ? (
                <div className="mt-4 rounded-2xl border border-emerald-500/30 bg-emerald-500/10 p-4 text-sm text-emerald-100">
                  <strong>Hint:</strong> {currentQuestion.hint}
                </div>
              ) : null}

              <div className="mt-5 space-y-4">
                <textarea
                  rows="5"
                  className="w-full rounded-2xl border border-slate-800 bg-slate-900 px-4 py-3 text-white outline-none focus:border-emerald-400"
                  placeholder="Type your answer here"
                  value={answer}
                  onChange={(event) => setAnswer(event.target.value)}
                />
                <div>
                  <p className="mb-2 text-sm text-slate-400">Confidence</p>
                  <ConfidenceButtons value={confidence} onChange={setConfidence} />
                </div>
                <div className="flex flex-wrap gap-3">
                  <button className="rounded-2xl border border-slate-700 px-4 py-2 text-slate-200" onClick={requestHint}>Get Hint</button>
                  <button className="rounded-2xl bg-emerald-400 px-5 py-2 font-semibold text-slate-950" onClick={submitAnswer}>Submit Answer</button>
                  <button className="rounded-2xl border border-slate-700 px-4 py-2 text-slate-200" onClick={loadAnalytics}>View Analytics</button>
                </div>
              </div>
            </div>

            <div className="space-y-6">
              <div className="rounded-3xl border border-white/10 bg-slate-950/80 p-6">
                <h3 className="text-lg font-semibold text-white">Learning Path</h3>
                <ProgressBar value={masteryValue} label="Mastery" />
                <div className="mt-4 text-sm text-slate-300">
                  <p>Explanation: {currentQuestion.explanation || 'Answer first to see adaptive explanation.'}</p>
                </div>
              </div>
              <WeakTopicsCard weakTopics={weakTopics} />
            </div>
          </section>
        )}

        {page === PAGES.RESULT && result && (
          <section className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
            <div className="rounded-3xl border border-white/10 bg-slate-950/80 p-6">
              <h2 className="text-2xl font-semibold text-white">Result Screen</h2>
              <div className="mt-4 space-y-4 text-sm text-slate-300">
                <p>Correct: <span className="text-white">{String(result.correct)}</span></p>
                <p>Mastery Level: <span className="text-white">{result.mastery_level}</span></p>
                <p>Next Difficulty: <span className="text-white">{result.decision.next_difficulty}</span></p>
                <p>Reason: <span className="text-white">{result.decision.reason.join(', ')}</span></p>
                <p>Recommendation: <span className="text-white">{result.recommendation.action} → {result.recommendation.recommended_topic}</span></p>
              </div>
              <div className="mt-4 flex flex-wrap gap-3">
                <button className="rounded-2xl bg-emerald-400 px-5 py-2 font-semibold text-slate-950" onClick={goToQuestion}>Next Question</button>
                <button className="rounded-2xl border border-slate-700 px-4 py-2 text-slate-200" onClick={loadAnalytics}>Analytics</button>
              </div>
            </div>
            <div className="rounded-3xl border border-white/10 bg-slate-950/80 p-6">
              <h3 className="text-lg font-semibold text-white">Adaptive Feedback</h3>
              <p className="mt-3 text-sm text-slate-300">{result.difficulty?.explanation || 'No difficulty explanation available.'}</p>
              <div className="mt-4 rounded-2xl bg-slate-900 p-4 text-sm text-slate-300">
                <p>Confidence Score: {result.confidence.score}</p>
                <p>Confidence Level: {result.confidence.level}</p>
                <p>Expected Time: {result.confidence.expected_time}s</p>
              </div>
            </div>
          </section>
        )}

        {page === PAGES.ANALYTICS && analytics && (
          <section className="grid gap-6 lg:grid-cols-[1fr_0.8fr]">
            <div className="rounded-3xl border border-white/10 bg-slate-950/80 p-6">
              <h2 className="text-2xl font-semibold text-white">Analytics Screen</h2>
              <div className="mt-4 grid gap-4 md:grid-cols-2">
                <div className="rounded-2xl bg-slate-900 p-4">
                  <p className="text-slate-400">Attempts</p>
                  <p className="text-3xl font-bold text-white">{analytics.total_attempts}</p>
                </div>
                <div className="rounded-2xl bg-slate-900 p-4">
                  <p className="text-slate-400">Accuracy</p>
                  <p className="text-3xl font-bold text-white">{analytics.accuracy}%</p>
                </div>
                <div className="rounded-2xl bg-slate-900 p-4">
                  <p className="text-slate-400">Average Confidence</p>
                  <p className="text-3xl font-bold text-white">{analytics.average_confidence}</p>
                </div>
                <div className="rounded-2xl bg-slate-900 p-4">
                  <p className="text-slate-400">Calibration</p>
                  <p className="text-3xl font-bold text-white">{analytics.confidence_calibration}</p>
                </div>
              </div>
              <div className="mt-5 grid gap-3">
                {Object.entries(analytics.difficulty_distribution || {}).map(([difficultyName, count]) => (
                  <div key={difficultyName} className="space-y-1">
                    <div className="flex items-center justify-between text-sm text-slate-300">
                      <span>{difficultyName}</span>
                      <span>{count}</span>
                    </div>
                    <ProgressBar value={Math.min(100, count * 25)} label="Distribution" />
                  </div>
                ))}
              </div>
            </div>
            <WeakTopicsCard weakTopics={analytics.weak_topics || []} />
          </section>
        )}
      </div>
    </div>
  )
}
