import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/modules/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录' },
  },
  {
    path: '/',
    component: () => import('@/layouts/DefaultLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '工作台' },
      },
      {
        path: 'market',
        name: 'Market',
        component: () => import('@/views/market/index.vue'),
        meta: { title: '行情中心' },
      },
      {
        path: 'strategy',
        name: 'Strategy',
        component: () => import('@/views/strategy/index.vue'),
        meta: { title: '策略管理' },
      },
      {
        path: 'backtest',
        name: 'Backtest',
        component: () => import('@/views/backtest/index.vue'),
        meta: { title: '策略回测' },
      },
      {
        path: 'trade',
        name: 'Trade',
        component: () => import('@/views/trade/index.vue'),
        meta: { title: '交易中心' },
      },
      {
        path: 'risk',
        name: 'Risk',
        component: () => import('@/views/risk/index.vue'),
        meta: { title: '风控管理' },
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/views/UserProfile.vue'),
        meta: { title: '个人信息', requiresAuth: true },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})

router.beforeEach(async (to, _from, next) => {
  document.title = `${to.meta.title || ''} - 量化交易平台`
  const userStore = useUserStore()

  if (to.path === '/login') {
    if (userStore.token) {
      next('/dashboard')
    } else {
      next()
    }
    return
  }

  if (!userStore.token) {
    next('/login')
    return
  }

  if (!userStore.userInfo) {
    try {
      await userStore.fetchUserInfo()
    } catch {
      userStore.logout()
      next('/login')
      return
    }
  }

  next()
})

export default router
