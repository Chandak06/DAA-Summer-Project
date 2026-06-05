import React from 'react'

export default function WeakTopicsCard({ weakTopics = [] }) {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-950/70 p-5">
      <h3 className="text-lg font-semibold text-white">Weak Topics</h3>
      <div className="mt-4 space-y-3">
        {weakTopics.length === 0 ? (
          <p className="text-sm text-slate-400">No weak topics detected yet.</p>
        ) : (
          weakTopics.map((item, index) => (
            <div key={`${item.topic}-${index}`} className="rounded-xl bg-slate-900 p-3">
              <div className="flex items-center justify-between text-sm text-slate-200">
                <span>{item.topic}</span>
                <span>{item.mastery}%</span>
              </div>
              <p className="mt-1 text-xs text-slate-500">Attempts: {item.attempts}</p>
            </div>
          ))
        )}
      </div>
    </div>
  )
}
