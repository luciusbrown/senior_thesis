// Thresholds: < 0.35 gerrymandered, 0.35–0.65 moderate, >= 0.65 fair
export const getFairnessColor = (score) => {
  if (score < 0.35) return 'bg-red-500'
  if (score < 0.65) return 'bg-amber-400'
  return 'bg-green-600'
}

export const getFairnessLabel = (score) => {
  if (score < 0.35) return 'Likely Gerrymandered'
  if (score < 0.65) return 'Moderate'
  return 'Fair'
}
