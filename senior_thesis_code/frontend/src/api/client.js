import axios from 'axios'

const API_BASE = '/api'

const apiClient = axios.create({
  baseURL: API_BASE,
  timeout: 30000,
})

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 500 || error.response?.status === 504) {
      return Promise.reject({
        type: 'SERVER_ERROR',
        message: 'The server is temporarily unavailable. Please try again later.',
        originalError: error,
      })
    }
    if (error.code === 'ECONNABORTED') {
      return Promise.reject({
        type: 'TIMEOUT',
        message: 'Request timed out. Please check your connection and try again.',
        originalError: error,
      })
    }
    return Promise.reject({
      type: 'UNKNOWN',
      message: 'An unexpected error occurred.',
      originalError: error,
    })
  }
)

export const classifyDistrict = async (file) => {
  const formData = new FormData()
  formData.append('image', file)

  try {
    const response = await apiClient.post('/classify', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  } catch (error) {
    throw error
  }
}

export const submitVote = async (matchupId, districtId, userVote) => {
  try {
    const response = await apiClient.post('/vote', {
      matchup_id: matchupId,
      district_id: districtId,
      user_vote: userVote,
    })
    return response.data
  } catch (error) {
    throw error
  }
}

export const getDistricts = async (params = {}) => {
  try {
    const query = new URLSearchParams(params).toString()
    const url = query ? `/districts?${query}` : '/districts'
    const response = await apiClient.get(url)
    return response.data
  } catch (error) {
    throw error
  }
}

export const getDistrict = async (districtId) => {
  try {
    const response = await apiClient.get(`/district/${districtId}`)
    return response.data
  } catch (error) {
    throw error
  }
}

export const getMatchups = async (count = 5) => {
  try {
    const response = await apiClient.get(`/matchups?count=${count}`)
    return response.data
  } catch (error) {
    throw error
  }
}

