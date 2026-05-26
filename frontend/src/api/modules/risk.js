import http from '../index'

export function getRiskRules() {
  return http.get('/risk/rules/')
}

export function createRiskRule(data) {
  return http.post('/risk/rules/', data)
}

export function updateRiskRule(id, data) {
  return http.put(`/risk/rules/${id}/`, data)
}

export function deleteRiskRule(id) {
  return http.delete(`/risk/rules/${id}/`)
}
