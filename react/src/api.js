import axios from 'axios'

const API_BASE = 'http://127.0.0.1:8000'

// Get dashboard statistics
export const getStats = async () => {
  const response = await axios.get(`${API_BASE}/stats`)
  return response.data
}

// Get incidents with pagination
export const getIncidents = async (page = 1, limit = 20, status = null) => {
  const params = new URLSearchParams({ page, limit })
  if (status) params.append('status', status)
  const response = await axios.get(`${API_BASE}/incidents?${params}`)
  return response.data
}

// Get single incident by ID
export const getIncidentById = async (id) => {
  const response = await axios.get(`${API_BASE}/incidents/${id}`)
  return response.data
}

// Update incident status
export const updateIncidentStatus = async (id, status) => {
  const response = await axios.put(`${API_BASE}/incidents/${id}`, { status })
  return response.data
}

// Get daily trends analytics
export const getDailyTrends = async () => {
  const response = await axios.get(`${API_BASE}/analytics/daily-trends`)
  return response.data
}

// Get frequent errors analytics
export const getFrequentErrors = async () => {
  const response = await axios.get(`${API_BASE}/analytics/frequent-errors`)
  return response.data
}
