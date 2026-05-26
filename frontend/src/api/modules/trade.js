import http from '../index'

export function getOrders(params) {
  return http.get('/trade/orders/', { params })
}

export function placeOrder(data) {
  return http.post('/trade/orders/place/', data)
}

export function cancelOrder(id) {
  return http.patch(`/trade/orders/${id}/`, { status: 'CANCELLED' })
}

export function getPositions() {
  return http.get('/trade/positions/')
}

export function getAccountSummary() {
  return http.get('/trade/account/')
}
