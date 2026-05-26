import http from '../index'

export function getBacktests(params) {
  return http.get('/backtest/', { params })
}

export function createBacktest(data) {
  return http.post('/backtest/', data)
}

export function runBacktest(data) {
  return http.post('/backtest/run/', data)
}
