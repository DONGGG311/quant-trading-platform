<template>
  <div class="trading-page">
    <el-row :gutter="16" class="summary-bar">
      <el-col :span="6">
        <div class="summary-item">
          <span class="summary-label">可用资金</span>
          <span class="summary-value cash">{{ formatMoney(account.available_cash) }}</span>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="summary-item">
          <span class="summary-label">持仓市值</span>
          <span class="summary-value">{{ formatMoney(account.total_market_value) }}</span>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="summary-item">
          <span class="summary-label">总资产</span>
          <span class="summary-value">{{ formatMoney(account.total_assets) }}</span>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="summary-item">
          <span class="summary-label">总盈亏</span>
          <span class="summary-value" :class="pnlClass">{{ formatPnl(account.total_pnl) }}</span>
        </div>
      </el-col>
    </el-row>

    <el-tabs v-model="activeTab" class="trading-tabs" @tab-change="onTabChange">
      <el-tab-pane label="下单" name="order">
        <el-card shadow="never">
          <el-form ref="orderFormRef" :model="orderForm" :rules="orderRules" label-width="90px" class="order-form">
            <el-row :gutter="24">
              <el-col :span="8">
                <el-form-item label="股票代码" prop="symbol">
                  <el-select
                    v-model="orderForm.symbol"
                    filterable
                    allow-create
                    placeholder="选择或输入股票代码"
                    style="width: 100%"
                    :loading="stockLoading"
                  >
                    <el-option
                      v-for="s in stockList"
                      :key="s.symbol"
                      :label="s.symbol"
                      :value="s.symbol"
                    />
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="买卖方向" prop="order_type">
                  <el-radio-group v-model="orderForm.order_type">
                    <el-radio-button value="BUY">
                      <el-icon><Top /></el-icon> 买入
                    </el-radio-button>
                    <el-radio-button value="SELL">
                      <el-icon><Bottom /></el-icon> 卖出
                    </el-radio-button>
                  </el-radio-group>
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="订单类型">
                  <el-radio-group v-model="orderForm.is_market">
                    <el-radio-button :value="true">市价单</el-radio-button>
                    <el-radio-button :value="false">限价单</el-radio-button>
                  </el-radio-group>
                </el-form-item>
              </el-col>
            </el-row>
            <el-row :gutter="24">
              <el-col :span="8">
                <el-form-item label="数量" prop="quantity">
                  <el-input-number v-model="orderForm.quantity" :min="1" :step="100" style="width: 100%" />
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="限价" prop="price" v-if="!orderForm.is_market">
                  <el-input-number v-model="orderForm.price" :min="0.01" :precision="2" :step="0.5" style="width: 100%" />
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item>
                  <el-button type="primary" :loading="orderSubmitting" @click="handlePlaceOrder" class="submit-btn">
                    确认下单
                  </el-button>
                </el-form-item>
              </el-col>
            </el-row>
          </el-form>
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="当前持仓" name="position">
        <el-card shadow="never">
          <el-table :data="positionList" stripe v-loading="positionLoading" size="small" empty-text="暂无持仓">
            <el-table-column prop="symbol" label="股票代码" width="120" />
            <el-table-column prop="quantity" label="持仓数量" width="100" />
            <el-table-column label="成本价" width="120">
              <template #default="{ row }">{{ Number(row.avg_cost).toFixed(2) }}</template>
            </el-table-column>
            <el-table-column label="最新价" width="120">
              <template #default="{ row }">{{ Number(row.latest_price || row.avg_cost).toFixed(2) }}</template>
            </el-table-column>
            <el-table-column label="持仓成本" width="140">
              <template #default="{ row }">{{ formatMoney(Number(row.avg_cost) * row.quantity) }}</template>
            </el-table-column>
            <el-table-column label="持仓市值" width="140">
              <template #default="{ row }">
                <template v-if="row.market_value !== undefined">
                  {{ formatMoney(row.market_value) }}
                </template>
                <span v-else>-</span>
              </template>
            </el-table-column>
            <el-table-column label="盈亏" width="120">
              <template #default="{ row }">
                <template v-if="row.pnl !== undefined">
                  <span :class="row.pnl >= 0 ? 'profit' : 'loss'">{{ formatPnl(row.pnl) }}</span>
                </template>
                <span v-else>-</span>
              </template>
            </el-table-column>
            <el-table-column label="盈亏(%)" width="100">
              <template #default="{ row }">
                <template v-if="row.pnl !== undefined && Number(row.avg_cost) * row.quantity > 0">
                  <span :class="row.pnl >= 0 ? 'profit' : 'loss'">
                    {{ (row.pnl / (Number(row.avg_cost) * row.quantity) * 100).toFixed(2) }}%
                  </span>
                </template>
                <span v-else>-</span>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="委托记录" name="history">
        <el-card shadow="never">
          <el-table :data="orderList" stripe v-loading="orderLoading" size="small" empty-text="暂无委托">
            <el-table-column type="index" label="#" width="50" />
            <el-table-column prop="symbol" label="股票代码" width="110" />
            <el-table-column label="方向" width="80">
              <template #default="{ row }">
                <el-tag :type="row.order_type === 'BUY' ? 'success' : 'danger'" size="small">
                  {{ row.order_type === 'BUY' ? '买入' : '卖出' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="quantity" label="数量" width="80" />
            <el-table-column label="价格" width="100">
              <template #default="{ row }">
                {{ row.price ? Number(row.price).toFixed(2) : '市价' }}
              </template>
            </el-table-column>
            <el-table-column label="状态" width="90">
              <template #default="{ row }">
                <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="提交时间" min-width="170" />
            <el-table-column label="操作" width="80">
              <template #default="{ row }">
                <el-popconfirm
                  v-if="row.status === 'PENDING'"
                  title="确定撤销该订单？"
                  @confirm="handleCancelOrder(row.id)"
                >
                  <template #reference>
                    <el-button text type="warning" size="small">撤单</el-button>
                  </template>
                </el-popconfirm>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { Top, Bottom } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { getStocks } from '@/api/modules/market'
import { placeOrder, getOrders, cancelOrder, getPositions, getAccountSummary } from '@/api/modules/trade'

const activeTab = ref('order')

const stockList = ref([])
const stockLoading = ref(false)

const orderFormRef = ref()
const orderSubmitting = ref(false)
const orderForm = reactive({
  symbol: '',
  order_type: 'BUY',
  is_market: true,
  quantity: 100,
  price: null,
})

const orderRules = {
  symbol: [{ required: true, message: '请选择股票代码', trigger: 'change' }],
  order_type: [{ required: true, message: '请选择买卖方向', trigger: 'change' }],
  quantity: [{ required: true, message: '请输入数量', trigger: 'blur' }],
  price: [{ required: true, message: '请输入限价', trigger: 'blur' }],
}

const positionList = ref([])
const positionLoading = ref(false)

const orderList = ref([])
const orderLoading = ref(false)

const account = reactive({
  available_cash: 0,
  total_market_value: 0,
  total_assets: 0,
  total_pnl: 0,
  total_return_pct: 0,
})

const pnlClass = computed(() => (account.total_pnl >= 0 ? 'profit' : 'loss'))

function formatMoney(val) {
  if (val == null) return '-'
  return '¥ ' + Number(val).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function formatPnl(val) {
  if (val == null) return '-'
  const prefix = val >= 0 ? '+' : ''
  return prefix + Number(val).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function statusType(status) {
  return { PENDING: 'info', FILLED: 'success', CANCELLED: 'warning' }[status] || 'info'
}

function statusLabel(status) {
  return { PENDING: '待成交', FILLED: '已成交', CANCELLED: '已撤销' }[status] || status
}

async function fetchStocks() {
  stockLoading.value = true
  try {
    const res = await getStocks()
    stockList.value = res.data?.results || res.results || []
  } catch {
    // ignore
  } finally {
    stockLoading.value = false
  }
}

async function handlePlaceOrder() {
  const valid = await orderFormRef.value.validate().catch(() => false)
  if (!valid) return

  orderSubmitting.value = true
  try {
    const payload = {
      symbol: orderForm.symbol,
      order_type: orderForm.order_type,
      quantity: orderForm.quantity,
    }
    if (!orderForm.is_market) {
      payload.price = orderForm.price
    }
    await placeOrder(payload)
    ElMessage.success('订单已提交')
    orderForm.quantity = 100
    orderForm.price = null
    fetchAccount()
  } catch {
    // 错误已在拦截器中处理
  } finally {
    orderSubmitting.value = false
  }
}

async function handleCancelOrder(id) {
  try {
    await cancelOrder(id)
    ElMessage.success('订单已撤销')
    fetchOrders()
  } catch {
    // ignore
  }
}

async function fetchPositions() {
  positionLoading.value = true
  try {
    const res = await getPositions()
    const data = res.data?.results || res.results || []
    positionList.value = data
  } catch {
    positionList.value = []
  } finally {
    positionLoading.value = false
  }
}

async function fetchOrders() {
  orderLoading.value = true
  try {
    const res = await getOrders()
    orderList.value = res.data?.results || res.results || []
  } catch {
    orderList.value = []
  } finally {
    orderLoading.value = false
  }
}

async function fetchAccount() {
  try {
    const res = await getAccountSummary()
    const data = res.data || res
    Object.assign(account, data)
    if (data.positions) {
      positionList.value = data.positions
    }
  } catch {
    // ignore
  }
}

function onTabChange(tab) {
  if (tab === 'position') {
    fetchPositions()
    fetchAccount()
  } else if (tab === 'history') {
    fetchOrders()
  }
}

onMounted(() => {
  fetchStocks()
  fetchAccount()
})
</script>

<style scoped>
.trading-page {
  padding: 4px;
}

.summary-bar {
  margin-bottom: 16px;
}

.summary-item {
  background: #fff;
  border-radius: 6px;
  padding: 16px 20px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
}

.summary-label {
  font-size: 13px;
  color: #909399;
}

.summary-value {
  font-size: 22px;
  font-weight: 700;
  color: #303133;
}

.summary-value.cash {
  color: #409eff;
}

.summary-value.profit {
  color: #e74c3c;
}

.summary-value.loss {
  color: #27ae60;
}

.order-form {
  max-width: 100%;
}

.submit-btn {
  width: 160px;
}

.profit {
  color: #e74c3c;
  font-weight: 600;
}

.loss {
  color: #27ae60;
  font-weight: 600;
}
</style>
