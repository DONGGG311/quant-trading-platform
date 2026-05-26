<template>
  <div class="backtest-page">
    <el-card class="form-card" shadow="never">
      <template #header>
        <span class="card-title">策略回测</span>
      </template>
      <el-form :model="form" :rules="rules" ref="formRef" label-width="80px" inline>
        <el-form-item label="股票代码" prop="symbol">
          <el-input v-model="form.symbol" placeholder="如 AAPL / 600036" style="width: 140px" clearable />
        </el-form-item>
        <el-form-item label="日期范围" prop="dateRange">
          <el-date-picker
            v-model="form.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始"
            end-placeholder="结束"
            value-format="YYYY-MM-DD"
            style="width: 260px"
          />
        </el-form-item>
        <el-form-item label="初始资金" prop="initialCapital">
          <el-input-number v-model="form.initialCapital" :min="1000" :step="10000" style="width: 160px" />
        </el-form-item>
        <el-form-item label="手续费率" prop="commissionRate">
          <el-input-number v-model="form.commissionRate" :min="0" :max="0.1" :step="0.0001" :precision="4" style="width: 150px" />
        </el-form-item>
        <el-form-item label="短周期" prop="shortPeriod">
          <el-input-number v-model="form.shortPeriod" :min="2" :max="120" style="width: 100px" />
        </el-form-item>
        <el-form-item label="长周期" prop="longPeriod">
          <el-input-number v-model="form.longPeriod" :min="3" :max="250" style="width: 100px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleRun">
            <el-icon><CaretRight /></el-icon> 运行回测
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-row v-if="result" :gutter="16" class="metrics-row">
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card">
          <div class="metric-label">总收益率</div>
          <div class="metric-value" :class="summary.totalReturn >= 0 ? 'text-up' : 'text-down'">
            {{ summary.totalReturnPct }}%
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card">
          <div class="metric-label">最大回撤</div>
          <div class="metric-value text-down">{{ summary.maxDrawdownPct }}%</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card">
          <div class="metric-label">夏普比率</div>
          <div class="metric-value" :class="summary.sharpeRatio >= 1 ? 'text-up' : 'text-neutral'">
            {{ summary.sharpeRatio }}
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card">
          <div class="metric-label">交易次数</div>
          <div class="metric-value text-neutral">{{ summary.totalTrades }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row v-if="result" :gutter="16" class="chart-row">
      <el-col :span="14">
        <el-card shadow="never">
          <template #header><span class="card-title">价格走势与买卖信号</span></template>
          <v-chart :option="priceChartOption" autoresize style="height: 420px" />
        </el-card>
      </el-col>
      <el-col :span="10">
        <el-card shadow="never">
          <template #header><span class="card-title">资金曲线</span></template>
          <v-chart :option="equityChartOption" autoresize style="height: 420px" />
        </el-card>
      </el-col>
    </el-row>

    <el-card v-if="result && tradeRecords.length" shadow="never" class="trade-table-card">
      <template #header><span class="card-title">交易明细</span></template>
      <el-table :data="tradeRecords" size="small" stripe max-height="360">
        <el-table-column prop="date" label="日期" width="110" />
        <el-table-column prop="action" label="方向" width="70">
          <template #default="{ row }">
            <el-tag :type="row.action === 'buy' ? 'danger' : 'success'" size="small" effect="plain">
              {{ row.action === 'buy' ? '买入' : '卖出' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="price" label="价格" width="100" />
        <el-table-column prop="shares" label="数量" width="90" />
        <el-table-column prop="commission" label="手续费" width="90" />
        <el-table-column prop="cash_after" label="剩余现金" min-width="120" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { CaretRight } from '@element-plus/icons-vue'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart, ScatterChart } from 'echarts/charts'
import {
  GridComponent,
  TooltipComponent,
  LegendComponent,
  MarkPointComponent,
  ToolboxComponent,
} from 'echarts/components'
import { getPrices } from '@/api/modules/market'
import { runBacktest } from '@/api/modules/backtest'

use([
  CanvasRenderer,
  LineChart,
  ScatterChart,
  GridComponent,
  TooltipComponent,
  LegendComponent,
  MarkPointComponent,
  ToolboxComponent,
])

const formRef = ref()
const loading = ref(false)
const result = ref(null)

const form = reactive({
  symbol: '',
  dateRange: [],
  initialCapital: 100000,
  commissionRate: 0.0003,
  shortPeriod: 5,
  longPeriod: 20,
})

const rules = {
  symbol: [{ required: true, message: '请输入股票代码', trigger: 'blur' }],
  dateRange: [{ required: true, message: '请选择日期范围', trigger: 'change' }],
}

const summary = computed(() => {
  if (!result.value) return {}
  return {
    totalReturn: result.value.summary.total_return,
    totalReturnPct: result.value.summary.total_return_pct,
    maxDrawdownPct: result.value.summary.max_drawdown_pct,
    sharpeRatio: result.value.summary.sharpe_ratio,
    totalTrades: result.value.summary.total_trades,
    winRatePct: result.value.summary.win_rate_pct,
  }
})

const tradeRecords = computed(() => {
  return result.value?.trade_records || []
})

const priceData = ref([])

function computeMA(data, period) {
  const result = new Array(data.length).fill(null)
  for (let i = period - 1; i < data.length; i++) {
    let sum = 0
    for (let j = 0; j < period; j++) {
      sum += data[i - j]
    }
    result[i] = parseFloat((sum / period).toFixed(4))
  }
  return result
}

const priceChartOption = computed(() => {
  if (!result.value || !priceData.value.length) return {}

  const dates = priceData.value.map((d) => d.date)
  const closes = priceData.value.map((d) => d.close)
  const ma5 = computeMA(closes, form.shortPeriod)
  const ma20 = computeMA(closes, form.longPeriod)

  const buyData = (result.value.buy_points || []).map((p) => ({
    value: [p.date, p.price],
    symbol: 'triangle',
    symbolSize: 14,
    itemStyle: { color: '#e74c3c' },
  }))

  const sellData = (result.value.sell_points || []).map((p) => ({
    value: [p.date, p.price],
    symbol: 'triangle',
    symbolRotate: 180,
    symbolSize: 14,
    itemStyle: { color: '#27ae60' },
  }))

  return {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' },
    },
    legend: {
      data: ['收盘价', `MA${form.shortPeriod}`, `MA${form.longPeriod}`, '买入', '卖出'],
      top: 0,
    },
    grid: {
      left: 60,
      right: 40,
      top: 40,
      bottom: 40,
    },
    xAxis: {
      type: 'category',
      data: dates,
      axisLabel: { rotate: 30, fontSize: 10 },
      boundaryGap: false,
    },
    yAxis: {
      type: 'value',
      scale: true,
      splitLine: { lineStyle: { color: '#eee', type: 'dashed' } },
    },
    toolbox: {
      feature: {
        saveAsImage: { title: '保存' },
        dataZoom: { title: { zoom: '区域缩放', back: '还原' } },
      },
      right: 10,
    },
    series: [
      {
        name: '收盘价',
        type: 'line',
        data: closes,
        smooth: true,
        lineStyle: { width: 1.5, color: '#606266' },
        itemStyle: { color: '#606266' },
        symbol: 'none',
        z: 1,
      },
      {
        name: `MA${form.shortPeriod}`,
        type: 'line',
        data: ma5,
        smooth: true,
        lineStyle: { width: 1.2, color: '#409eff' },
        symbol: 'none',
        z: 2,
      },
      {
        name: `MA${form.longPeriod}`,
        type: 'line',
        data: ma20,
        smooth: true,
        lineStyle: { width: 1.2, color: '#e6a23c' },
        symbol: 'none',
        z: 2,
      },
      {
        name: '买入',
        type: 'scatter',
        data: buyData,
        z: 10,
      },
      {
        name: '卖出',
        type: 'scatter',
        data: sellData,
        z: 10,
      },
    ],
  }
})

const equityChartOption = computed(() => {
  if (!result.value) return {}

  const curve = result.value.equity_curve || []
  const dates = curve.map((d) => d.date)
  const values = curve.map((d) => d.equity)
  const initial = summary.value.totalReturn != null
    ? parseFloat((values[0] / (1 + (result.value.summary.total_return || 0))).toFixed(2))
    : values[0]

  return {
    tooltip: {
      trigger: 'axis',
      formatter: (params) => {
        const p = params[0]
        return `${p.axisValue}<br/>权益: ${p.value.toLocaleString()}`
      },
    },
    grid: {
      left: 70,
      right: 30,
      top: 20,
      bottom: 40,
    },
    xAxis: {
      type: 'category',
      data: dates,
      axisLabel: { rotate: 30, fontSize: 10 },
      boundaryGap: false,
    },
    yAxis: {
      type: 'value',
      splitLine: { lineStyle: { color: '#eee', type: 'dashed' } },
    },
    toolbox: {
      feature: { saveAsImage: { title: '保存' } },
      right: 10,
    },
    series: [
      {
        name: '资金曲线',
        type: 'line',
        data: values,
        smooth: true,
        lineStyle: { color: '#409eff', width: 2 },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(64,158,255,0.25)' },
              { offset: 1, color: 'rgba(64,158,255,0.02)' },
            ],
          },
        },
        symbol: 'none',
        markLine: {
          silent: true,
          data: [{ yAxis: initial, name: '初始资金', label: { formatter: '初始' } }],
          lineStyle: { color: '#909399', type: 'dashed' },
          label: { fontSize: 11 },
        },
      },
    ],
  }
})

async function handleRun() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  result.value = null
  priceData.value = []

  try {
    const [startDate, endDate] = form.dateRange
    const symbol = form.symbol.toUpperCase()

    const priceRes = await getPrices(symbol, {
      start_date: startDate,
      end_date: endDate,
      page_size: 500,
    })

    const records = priceRes.data?.results || priceRes.results || []
    if (!records.length) {
      ElMessage.warning('未获取到行情数据，请确认股票代码和日期范围')
      return
    }

    const ohlcv = records.map((r) => ({
      date: r.date,
      open: parseFloat(r.open),
      high: parseFloat(r.high),
      low: parseFloat(r.low),
      close: parseFloat(r.close),
      volume: parseInt(r.volume) || 0,
    }))

    priceData.value = ohlcv

    const backtestRes = await runBacktest({
      data: ohlcv,
      initial_capital: form.initialCapital,
      commission_rate: form.commissionRate,
      short_period: form.shortPeriod,
      long_period: form.longPeriod,
    })

    result.value = backtestRes.data
    ElMessage.success('回测完成')
  } catch (e) {
    ElMessage.error(e?.message || '回测运行失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.backtest-page {
  padding: 4px;
}

.form-card {
  margin-bottom: 16px;
}

.form-card .el-form {
  display: flex;
  flex-wrap: wrap;
}

.card-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
}

.metrics-row {
  margin-bottom: 16px;
}

.metric-card {
  text-align: center;
}

.metric-card :deep(.el-card__body) {
  padding: 20px 16px;
}

.metric-label {
  font-size: 13px;
  color: #909399;
  margin-bottom: 8px;
}

.metric-value {
  font-size: 26px;
  font-weight: 700;
  font-family: 'DIN Alternate', 'Helvetica Neue', sans-serif;
}

.text-up {
  color: #e74c3c;
}

.text-down {
  color: #27ae60;
}

.text-neutral {
  color: #409eff;
}

.chart-row {
  margin-bottom: 16px;
}

.trade-table-card {
  margin-top: 0;
}
</style>
