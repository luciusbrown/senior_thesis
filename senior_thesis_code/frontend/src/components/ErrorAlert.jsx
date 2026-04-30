import React from 'react'

const ErrorAlert = ({ message, onDismiss }) => {
  return (
    <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg flex items-start gap-3">
      <div className="flex-shrink-0 text-red-600 text-xl">⚠️</div>
      <div className="flex-1">
        <p className="text-red-800 font-medium">{message}</p>
      </div>
      <button
        onClick={onDismiss}
        className="text-red-600 hover:text-red-700 font-semibold text-lg"
      >
        ✕
      </button>
    </div>
  )
}

export default ErrorAlert
