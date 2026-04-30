import React from 'react'
import { useAnalysisStore } from '@/store'
import ImageUploader from '@/components/ImageUploader'
import ResultsDisplay from '@/components/ResultsDisplay'
import ErrorAlert from '@/components/ErrorAlert'

const AnalysisDashboard = () => {
  const { result, loading, error, clearError } = useAnalysisStore()

  return (
    <div className="min-h-full py-12 px-4">
      <div className="max-w-[1200px] mx-auto">
        <div className="mb-12 bg-white/70 backdrop-blur rounded-3xl p-8 border border-slate-200 shadow-sm text-center max-w-4xl mx-auto">
          <h1 className="text-5xl font-extrabold text-slate-900 mb-4 tracking-tight">
            District Analysis
          </h1>
          <p className="text-xl text-slate-600">
            Upload a district area map to rapidly analyze partisan gerrymandering metrics
          </p>
        </div>

        {error && <ErrorAlert message={error} onDismiss={clearError} />}

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <div>
            <ImageUploader />
          </div>

          <div>
            {loading && <LoadingState />}
            {result && !loading && <ResultsDisplay result={result} />}
            {!loading && !result && <EmptyState />}
          </div>
        </div>
      </div>
    </div>
  )
}

const LoadingState = () => (
  <div className="bg-white/90 backdrop-blur rounded-3xl shadow-sm border border-slate-200 p-12">
    <div className="space-y-6">
      <div className="flex items-center justify-center">
        <div className="relative w-20 h-20">
          <div className="absolute inset-0 rounded-full border-4 border-slate-100"></div>
          <div className="absolute inset-0 rounded-full border-4 border-transparent border-t-indigo-600 animate-spin"></div>
        </div>
      </div>
      <p className="text-center text-slate-800 text-lg font-bold tracking-wide">
        Analyzing district geometry...
      </p>
      <p className="text-center text-sm text-slate-500 font-medium">
        This may take a few moments
      </p>
    </div>
  </div>
)

const EmptyState = () => (
  <div className="bg-slate-50 rounded-3xl border border-slate-200/60 border-dashed p-16 text-center shadow-inner h-full flex flex-col justify-center items-center">
    <div className="mb-6 text-7xl opacity-80">📊</div>
    <h3 className="text-2xl font-extrabold text-slate-800 mb-3">
      Upload to Begin Analysis
    </h3>
    <p className="text-slate-500 text-lg max-w-sm">
      Use the uploader to evaluate mathematical compactness
    </p>
  </div>
)

export default AnalysisDashboard
