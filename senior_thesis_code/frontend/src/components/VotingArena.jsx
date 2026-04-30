import React, { useEffect } from 'react'
import { useGameStore } from '@/store'
import ErrorAlert from '@/components/ErrorAlert'

const VotingArena = () => {
  const {
    loading,
    error,
    matchups,
    currentIndex,
    submitting,
    score,
    clearError,
    loadMatchups,
    submitVote,
  } = useGameStore()

  useEffect(() => {
    loadMatchups()
  }, [loadMatchups])

  if (loading) {
    return (
      <div className="min-h-full bg-gradient-to-br from-purple-50 to-pink-50 flex items-center justify-center px-4">
        <div className="text-center">
          <div className="relative w-16 h-16 mx-auto mb-4">
            <div className="absolute inset-0 rounded-full border-4 border-gray-200"></div>
            <div className="absolute inset-0 rounded-full border-4 border-transparent border-t-purple-500 animate-spin"></div>
          </div>
          <p className="text-gray-600 text-lg font-medium">
            Loading voting matchups...
          </p>
        </div>
      </div>
    )
  }

  if (currentIndex >= matchups.length && matchups.length > 0) {
    const total = score.correct + score.incorrect
    const pct = total > 0 ? Math.round((score.correct / total) * 100) : 0
    const grade = pct >= 80 ? '🏆' : pct >= 60 ? '🎯' : pct >= 40 ? '🤔' : '📚'

    return (
      <div className="min-h-full flex items-center justify-center px-4 py-16">
        <div className="max-w-lg w-full bg-white/90 backdrop-blur rounded-3xl shadow-sm border border-slate-200 p-12 text-center">
          <div className="text-7xl mb-6">{grade}</div>
          <h2 className="text-4xl font-extrabold text-slate-900 mb-2 tracking-tight">Round Complete!</h2>
          <p className="text-slate-500 text-lg mb-10">Here's how you did on this round of 5 matchups</p>

          <div className="grid grid-cols-3 gap-4 mb-10">
            <div className="bg-emerald-50 border border-emerald-100 rounded-2xl p-5">
              <p className="text-4xl font-extrabold text-emerald-600">{score.correct}</p>
              <p className="text-sm font-bold text-emerald-700 mt-1">Correct</p>
            </div>
            <div className="bg-slate-50 border border-slate-100 rounded-2xl p-5">
              <p className="text-4xl font-extrabold text-slate-700">{pct}%</p>
              <p className="text-sm font-bold text-slate-500 mt-1">Accuracy</p>
            </div>
            <div className="bg-rose-50 border border-rose-100 rounded-2xl p-5">
              <p className="text-4xl font-extrabold text-rose-500">{score.incorrect}</p>
              <p className="text-sm font-bold text-rose-600 mt-1">Incorrect</p>
            </div>
          </div>

          <p className="text-slate-500 text-base mb-8">
            {pct >= 80
              ? 'Good job!'
              : pct >= 60
              ? 'Not bad!'
              : pct >= 40
              ? 'Better luck next time!'
              : 'Oof!'}
          </p>

          <button
            onClick={() => loadMatchups()}
            className="w-full py-4 px-8 bg-gradient-to-r from-indigo-500 to-blue-600 hover:from-indigo-600 hover:to-blue-700 text-white font-extrabold text-lg rounded-2xl transition-all duration-300 shadow-sm hover:shadow-lg"
          >
            Play Another Round →
          </button>
        </div>
      </div>
    )
  }

  const currentMatchup = matchups[currentIndex]

  return (
    <div className="min-h-full py-12 px-4 max-w-7xl mx-auto">
      <div className="max-w-5xl mx-auto">
        <div className="mb-12 text-center bg-white/70 backdrop-blur rounded-3xl p-8 border border-slate-200 shadow-sm">
          <h1 className="text-5xl font-extrabold text-slate-900 mb-4 tracking-tight">Voting Game</h1>
          <p className="text-xl text-slate-600">
            Test your understanding by voting on real districts
          </p>
        </div>

        {error && <ErrorAlert message={error} onDismiss={clearError} />}

        {currentMatchup && (
          <div>
            <div className="mb-10">
              <div className="bg-white/80 backdrop-blur border border-slate-200 rounded-2xl shadow-sm p-6 text-center">
                <div className="flex justify-between items-center mb-4 px-2">
                  <p className="text-lg font-bold text-slate-700">
                    Matchup {currentIndex + 1} of {matchups.length}
                  </p>
                  <p className="text-lg font-extrabold text-slate-900 bg-slate-100 px-4 py-1.5 rounded-full">
                    Score: <span className="text-emerald-600">{score.correct} Correct</span> <span className="text-slate-300 mx-2">|</span> <span className="text-rose-500">{score.incorrect} Incorrect</span>
                  </p>
                </div>
                <div className="w-full bg-slate-100 rounded-full h-3 mt-2 overflow-hidden shadow-inner">
                  <div
                    className="bg-gradient-to-r from-blue-500 to-indigo-600 h-full transition-all duration-500 ease-out"
                    style={{
                      width: `${((currentIndex) / matchups.length) * 100}%`,
                    }}
                  ></div>
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
              <DistrictCard
                district={currentMatchup.district_a}
                index="A"
                matchupId={currentMatchup.id}
                onVote={submitVote}
                disabled={submitting}
              />
              <DistrictCard
                district={currentMatchup.district_b}
                index="B"
                matchupId={currentMatchup.id}
                onVote={submitVote}
                disabled={submitting}
              />
            </div>

            <div className="text-center">
              <p className="text-gray-600">
                {submitting ? (
                  <span className="flex items-center justify-center gap-2">
                    <div className="w-4 h-4 border-2 border-purple-600 border-t-transparent rounded-full animate-spin"></div>
                    Recording your vote...
                  </span>
                ) : (
                  'Choose the district that is less fair'
                )}
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

const DistrictCard = ({ district, index, matchupId, onVote, disabled }) => {
  const handleVote = async (voteType) => {
    if (disabled) return
    await onVote(district.id, voteType)
  }

  return (
    <div className="bg-white rounded-3xl shadow-sm border border-slate-200 overflow-hidden">
      <div className="relative bg-slate-50 h-80">
        {district.image_url ? (
          <img
            src={district.image_url}
            alt={`District ${index}`}
            className="w-full h-full object-contain p-6 mix-blend-multiply opacity-90"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-slate-400">
            <span className="text-lg font-medium">District {index}</span>
          </div>
        )}
        <div className="absolute top-6 left-6 bg-white border border-slate-200 text-slate-800 font-bold px-4 py-1.5 rounded-full shadow-sm">
          District {index}
        </div>
      </div>

      <div className="p-8 space-y-4">
        <div className="flex justify-between items-center">
          {district.state && (
            <div>
              <p className="text-sm text-slate-500 font-semibold">State</p>
              <p className="text-2xl font-extrabold text-slate-900">
                {district.state}
              </p>
            </div>
          )}

          {district.district_number && (
            <div className="text-right">
              <p className="text-sm text-slate-500 font-semibold">District</p>
              <p className="text-2xl font-extrabold text-slate-900">
                #{district.district_number}
              </p>
            </div>
          )}
        </div>

        <div className="border-t pt-4 space-y-2">
          <p className="text-sm font-semibold text-gray-700 mb-3">
            Compared to District {index === 'A' ? 'B' : 'A'}, is this one:
          </p>

          <button
            onClick={() => handleVote('more_gerrymandered_absolute')}
            disabled={disabled}
            className={`w-full py-2 px-4 rounded-lg font-semibold text-sm transition-colors text-left ${
              disabled
                ? 'bg-gray-100 text-gray-400 cursor-not-allowed'
                : 'bg-red-100 text-red-700 hover:bg-red-200 active:bg-red-300'
            }`}
          >
            🚫 More Gerrymandered & Actually Gerrymandered
          </button>

          <button
            onClick={() => handleVote('more_gerrymandered_relative')}
            disabled={disabled}
            className={`w-full py-2 px-4 rounded-lg font-semibold text-sm transition-colors text-left ${
              disabled
                ? 'bg-gray-100 text-gray-400 cursor-not-allowed'
                : 'bg-orange-100 text-orange-700 hover:bg-orange-200 active:bg-orange-300'
            }`}
          >
            ⚠️ More Gerrymandered, but overall Fair
          </button>
        </div>
      </div>
    </div>
  )
}

export default VotingArena
