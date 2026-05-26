import http from '../index'

export function getStocks(params) {
  return http.get('/market/stocks/', { params })
}

export function getKLines(params) {
  return http.get('/market/klines/', { params })
}

export function getMarketPrices(params) {
  return http.get('/market/prices/', { params })
}

export function getPrices(symbol, params) {
  return http.get(`/prices/${symbol}/`, { params })
}
