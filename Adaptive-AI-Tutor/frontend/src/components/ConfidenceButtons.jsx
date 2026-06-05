import React from 'react'

const OPTIONS = ['Low', 'Medium', 'High']

export default function ConfidenceButtons({ value, onChange }) {
  return (
    <div className="flex gap-3">
      {OPTIONS.map((option) => (
        <button
          key={option}
          type="button"
          onClick={() => onChange(option)}
          className={`rounded-full border px-4 py-2 text-sm font-medium transition ${
            value === option
              ? 'border-emerald-400 bg-emerald-400 text-slate-950'
              : 'border-slate-700 bg-slate-900 text-slate-200 hover:border-slate-500'
          }`}
        >
          {option}
        </button>
      ))}
    </div>
  )
}
