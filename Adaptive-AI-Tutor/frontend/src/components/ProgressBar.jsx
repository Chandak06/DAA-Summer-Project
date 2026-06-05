import React from 'react'

export default function ProgressBar({ value = 0, label = 'Progress' }) {
  const percentage = Math.max(0, Math.min(100, Number(value) || 0))

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between text-sm text-slate-300">
        <span>{label}</span>
        <span>{percentage}%</span>
      </div>
      <div className="h-2 w-full overflow-hidden rounded-full bg-slate-800">
        <div className="h-full rounded-full bg-emerald-400 transition-all" style={{ width: `${percentage}%` }} />
      </div>
    </div>
  )
}
