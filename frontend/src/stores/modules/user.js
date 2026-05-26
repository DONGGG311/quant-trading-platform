import { defineStore } from 'pinia'
import { ref } from 'vue'
import { login as loginApi, register as registerApi, getUserInfo, logout as logoutApi } from '@/api/modules/auth'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('access_token') || '')
  const refreshTokenVal = ref(localStorage.getItem('refresh_token') || '')
  const userInfo = ref(null)

  function setToken(access, refresh) {
    token.value = access
    refreshTokenVal.value = refresh
    if (access) {
      localStorage.setItem('access_token', access)
    } else {
      localStorage.removeItem('access_token')
    }
    if (refresh) {
      localStorage.setItem('refresh_token', refresh)
    } else {
      localStorage.removeItem('refresh_token')
    }
  }

  function clearToken() {
    token.value = ''
    refreshTokenVal.value = ''
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
  }

  function _extractPayload(res) {
    return res.data || res
  }

  async function login(credentials) {
    const res = await loginApi(credentials)
    const payload = _extractPayload(res)
    setToken(payload.access, payload.refresh)
    userInfo.value = payload.user
    return payload
  }

  async function register(data) {
    const res = await registerApi(data)
    const payload = _extractPayload(res)
    setToken(payload.access, payload.refresh)
    userInfo.value = payload.user
    return payload
  }

  async function fetchUserInfo() {
    const res = await getUserInfo()
    userInfo.value = _extractPayload(res)
    return userInfo.value
  }

  async function logout() {
    try {
      if (refreshTokenVal.value) {
        await logoutApi({ refresh: refreshTokenVal.value })
      }
    } catch {
      // ignore logout errors
    }
    clearToken()
    userInfo.value = null
  }

  return {
    token,
    refreshTokenVal,
    userInfo,
    setToken,
    clearToken,
    login,
    register,
    fetchUserInfo,
    logout,
  }
})
