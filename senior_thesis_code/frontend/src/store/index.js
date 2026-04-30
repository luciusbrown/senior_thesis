import { create } from 'zustand'
import { classifyDistrict, submitVote, getMatchups } from '@/api/client'

// Analysis store
export const useAnalysisStore = create((set, get) => ({
  file: null,
  loading: false,
  error: null,
  result: null,
  lastUploadTime: 0,

  setFile: (file) => set({ file }),
  clearFile: () => set({ file: null }),

  setError: (error) => set({ error }),
  clearError: () => set({ error: null }),

  resetResult: () => set({ result: null, error: null }),

  classifyImage: async (file) => {
    const state = get()
    const now = Date.now()

    // Rate limiting check (1 second between uploads)
    if (now - state.lastUploadTime < 1000) {
      set({
        error: 'Please wait a moment before uploading another image.',
      })
      return false
    }

    set({ loading: true, error: null })
    try {
      const data = await classifyDistrict(file)
      set({
        result: data,
        loading: false,
        lastUploadTime: now,
      })
      return true
    } catch (err) {
      set({
        error: err.message || 'Failed to classify district',
        loading: false,
      })
      return false
    }
  },
}))

// Game/Voting store
export const useGameStore = create((set, get) => ({
  matchups: [],
  currentIndex: 0,
  loading: false,
  error: null,
  submitting: false,
  votes: [],
  score: { correct: 0, incorrect: 0 },

  setError: (error) => set({ error }),
  clearError: () => set({ error: null }),

  loadMatchups: async () => {
    set({ loading: true, error: null })
    try {
      const data = await getMatchups(5)
      set({
        matchups: data.matchups || [],
        currentIndex: 0,
        loading: false,
        score: { correct: 0, incorrect: 0 },
        votes: [],
      })
    } catch (err) {
      set({
        error: err.message || 'Failed to load matchups',
        loading: false,
      })
    }
  },

  submitVote: async (districtId, vote) => {
    const state = get()
    if (state.currentIndex >= state.matchups.length) return false

    set({ submitting: true })
    const currentMatchup = state.matchups[state.currentIndex]

    try {
      const data = await submitVote(currentMatchup.id, districtId, vote)
      const newVotes = [...state.votes, { matchupId: currentMatchup.id, districtId, vote, isCorrect: data.is_correct }]
      const newIndex = state.currentIndex + 1

      let newScore = { ...state.score }
      if (data.is_correct === true) {
        newScore.correct += 1
      } else if (data.is_correct === false) {
        newScore.incorrect += 1
      }

      set({
        currentIndex: newIndex,
        votes: newVotes,
        score: newScore,
        submitting: false,
      })
      return true
    } catch (err) {
      set({
        error: err.message || 'Failed to submit vote',
        submitting: false,
      })
      return false
    }
  },

  getCurrentMatchup: () => {
    const state = get()
    return state.matchups[state.currentIndex] || null
  },
}))

// Map explorer store
export const useMapStore = create((set) => ({
  selectedDistrict: null,
  districtDetails: null,
  loadingDetails: false,
  error: null,

  selectDistrict: (districtId) =>
    set({
      selectedDistrict: districtId,
      districtDetails: null,
      loadingDetails: true,
    }),

  clearSelection: () => set({ selectedDistrict: null, districtDetails: null }),

  setDistrictDetails: (details) =>
    set({ districtDetails: details, loadingDetails: false }),

  setError: (error) => set({ error }),
  clearError: () => set({ error: null }),
}))
