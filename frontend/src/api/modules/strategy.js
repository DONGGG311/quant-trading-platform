import http from '../index'

export function getStrategies(params) {
  return http.get('/strategies/', { params })
}

export function createStrategy(data) {
  return http.post('/strategies/', data)
}

export function updateStrategy(id, data) {
  return http.put(`/strategies/${id}/`, data)
}

export function deleteStrategy(id) {
  return http.delete(`/strategies/${id}/`)
}
