import React from 'react'

const ResultsDisplay = ({ result }) => {
  const {
    prediction,
    confidence,
    metrics = {},
  } = result

  const getConfidenceColor = (conf) => {
    if (conf > 0.7) return 'text-red-600'
    if (conf > 0.5) return 'text-amber-600'
    return 'text-green-600'
  }

  const getPredictionBgColor = (pred) => {
    if (pred === 'Gerrymandered') return 'bg-red-50 border-red-200'
    return 'bg-green-50 border-green-200'
  }

  return (
    <div className="bg-white rounded-lg shadow-lg p-8 space-y-6">
      <div>
        <h3 className="text-xl font-bold text-gray-800 mb-4">Analysis Results</h3>
        <div
          className={`p-6 border-2 rounded-lg ${getPredictionBgColor(
            prediction
          )}`}
        >
          <p className="text-sm text-gray-600 mb-1">Prediction</p>
          <p className="text-3xl font-bold mb-3 text-gray-900">
            {prediction}
          </p>
          <div className="flex items-baseline gap-2">
            <span className={`text-2xl font-bold ${getConfidenceColor(confidence)}`}>
              {(confidence * 100).toFixed(1)}%
            </span>
            <span className="text-gray-600">confidence</span>
          </div>
        </div>
      </div>

      {(metrics.reock_score !== undefined ||
        metrics.convex_hull_ratio !== undefined) && (
        <div className="border-t pt-6">
          <h4 className="font-bold text-gray-800 mb-4">Geometric Metrics</h4>
          <div className="space-y-4">
            {metrics.reock_score !== undefined && (
              <MetricCard
                label="Reock Score"
                value={metrics.reock_score}
                max={1}
                description="Measures how compact the district is. Lower = more irregular."
              />
            )}
            {metrics.convex_hull_ratio !== undefined && (
              <MetricCard
                label="Convex Hull Ratio"
                value={metrics.convex_hull_ratio}
                max={1}
                description="Ratio of district area to convex hull. Higher = more compact."
              />
            )}
          </div>
        </div>
      )}

      <div className="bg-blue-50 border border-blue-200 p-4 rounded-lg">
        <p className="text-sm text-blue-800">
          <span className="font-semibold">About these metrics:</span> Reock
          Score and Convex Hull Ratio are geometric measures that help identify
          unusual district shapes. Combined with our ML model, they provide a
          comprehensive fairness assessment.
        </p>
      </div>
    </div>
  )
}

const MetricCard = ({ label, value, max, description }) => {
  const percentage = (value / max) * 100
  const getColor = () => {
    if (percentage < 40) return 'bg-red-500'
    if (percentage < 70) return 'bg-amber-500'
    return 'bg-green-500'
  }

  return (
    <div>
      <div className="flex justify-between items-baseline mb-2">
        <p className="font-semibold text-gray-800">{label}</p>
        <p className="text-2xl font-bold text-gray-900">
          {value.toFixed(3)}
        </p>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-2 overflow-hidden">
        <div
          className={`h-full ${getColor()} transition-all`}
          style={{ width: `${Math.min(percentage, 100)}%` }}
        ></div>
      </div>
      <p className="text-xs text-gray-600 mt-2">{description}</p>
    </div>
  )
}

export default ResultsDisplay
