import http from '../index'

export function login(data) {
  return http.post('/users/login/', data)
}

export function register(data) {
  return http.post('/users/register/', data)
}

export function refreshToken(data) {
  return http.post('/users/refresh/', data)
}

export function getUserInfo() {
  return http.get('/users/me/')
}

export function logout(data) {
  return http.post('/users/logout/', data)
}

export function updateProfile(data) {
  return http.put('/user/profile/update/', data)
}

export function changePassword(data) {
  return http.post('/user/change_password/', data)
}
