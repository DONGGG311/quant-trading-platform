import axios from 'axios'
import { ElMessage } from 'element-plus'
import { useUserStore as getUserStore } from '@/stores/modules/user'

const http = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

let isRefreshing = false
let pendingRequests = []

function resolvePendingRequests(token) {
  pendingRequests.forEach(({ resolve }) => resolve(token))
  pendingRequests = []
}

function rejectPendingRequests() {
  pendingRequests.forEach(({ reject }) => reject(new Error('刷新token失败')))
  pendingRequests = []
}

http.interceptors.request.use((config) => {
  const userStore = getUserStore()
  if (userStore.token) {
    config.headers.Authorization = `Bearer ${userStore.token}`
  }
  return config
})

http.interceptors.response.use(
  (response) => response.data,
  async (error) => {
    const originalRequest = error.config
    if (error.response?.status === 401 && !originalRequest._retry) {
      const userStore = getUserStore()

      if (!userStore.refreshTokenVal) {
        userStore.logout()
        window.location.href = '/login'
        return Promise.reject(error)
      }

      if (!isRefreshing) {
        isRefreshing = true
        originalRequest._retry = true

        try {
          const res = await axios.post('/api/users/refresh/', { refresh: userStore.refreshTokenVal })
          const payload = res.data.data || res.data
          const newAccess = payload.access
          const newRefresh = payload.refresh || userStore.refreshTokenVal

          userStore.setToken(newAccess, newRefresh)

          resolvePendingRequests(newAccess)

          originalRequest.headers.Authorization = `Bearer ${newAccess}`
          return http(originalRequest)
        } catch (refreshError) {
          rejectPendingRequests()
          userStore.logout()
          window.location.href = '/login'
          return Promise.reject(refreshError)
        } finally {
          isRefreshing = false
        }
      } else {
        return new Promise((resolve, reject) => {
          pendingRequests.push({ resolve, reject })
        })
          .then((token) => {
            originalRequest.headers.Authorization = `Bearer ${token}`
            return http(originalRequest)
          })
      }
    }

    const message = error.response?.data?.message || '请求失败，请稍后再试'
    ElMessage.error(message)
    return Promise.reject(error)
  }
)

export default http
