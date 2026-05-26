<template>
  <div class="market-center">
    <el-row :gutter="16" style="height: 100%">
      <el-col :span="6" class="left-panel">
        <el-card shadow="never" class="search-card">
          <el-input
            v-model="keyword"
            placeholder="输入股票代码搜索"
            clearable
            @clear="handleSearch"
            @keyup.enter="handleSearch"
          >
            <template #append>
              <el-button :icon="Search" @click="handleSearch" />
            </template>
          </el-input>
        </el-card>

        <el-card shadow="never" class="list-card" v-loading="listLoading">
          <template #header>
            <span class="card-title">股票列表 ({{ stockList.length }})</span>
          </template>
          <div
            v-for="item in stockList"
            :key="item.symbol"
            class="stock-item"
            :class="{ active: activeSymbol === item.symbol }"
            @click="selectStock(item.symbol)"
          >
            <span class="stock-symbol">{{ item.symbol }}</span>
            <span class="stock-name">{{ item.name }}</span>
          </div>
          <el-empty v-if="!listLoading && stockList.length === 0" description="暂无数据" />
        </el-card>
      </el-col>

      <el-col :span="18" class="right-panel">
        <template v-if="activeSymbol">
          <el-card shadow="never" class="filter-card">
            <el-form inline>
              <el-form-item label="股票">
                <el-tag size="large" type="info">{{ activeSymbol }}</el-tag>
              </el-form-item>
              <el-form-item label="日期范围">
                <el-date-picker
                  v-model="dateRange"
                  type="daterange"
                  range-separator="至"
                  start-placeholder="开始"
                  end-placeholder="结束"
                  value-format="YYYY-MM-DD"
                  @change="fetchPrices"
                />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" :loading="priceLoading" @click="fetchPrices">
                  <el-icon><Refresh /></el-icon> 查询
                </el-button>
              </el-form-item>
            </el-form>
          </el-card>

          <el-card shadow="never" class="chart-card" v-loading="priceLoading">
            <template #header>
              <span class="card-title">K线图 - {{ activeSymbol }}</span>
            </template>
            <v-chart v-if="candleOption" :option="candleOption" autoresize style="height: 420px" />
            <el-empty v-else description="暂无数据，请选择日期范围后查询" />
          </el-card>
        </template>

        <el-card v-else shadow="never" class="empty-card">
          <el-empty description="请从左侧列表选择股票查看详情" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { Search, Refresh } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { CandlestickChart, BarChart, LineChart } from 'echarts/charts'
import {
  GridComponent,
  TooltipComponent,
  LegendComponent,
  DataZoomComponent,
  ToolboxComponent,
  MarkPointComponent,
} from 'echarts/components'
import { getStocks, getMarketPrices } from '@/api/modules/market'

use([
  CanvasRenderer,
  CandlestickChart,
  BarChart,
  LineChart,
  GridComponent,
  TooltipComponent,
  LegendComponent,
  DataZoomComponent,
  ToolboxComponent,
  MarkPointComponent,
])

const keyword = ref('')
const stockList = ref([])
const listLoading = ref(false)
const activeSymbol = ref('')
const priceLoading = ref(false)
const priceData = ref([])
const dateRange = ref([])

async function handleSearch() {
  listLoading.value = true
  try {
    const params = {}
    if (keyword.value) {
      params.search = keyword.value.trim()
    }
    const res = await getStocks(params)
    stockList.value = res.data?.results || res.results || []
  } catch {
    // 错误已在拦截器中处理
  } finally {
    listLoading.value = false
  }
}

function selectStock(symbol) {
  activeSymbol.value = symbol
  dateRange.value = []
  priceData.value = []
  fetchPrices()
}

async function fetchPrices() {
  if (!activeSymbol.value) return
  priceLoading.value = true
  try {
    const params = { symbol: activeSymbol.value }
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    const res = await getMarketPrices(params)
    priceData.value = res.data?.results || res.results || []
    if (priceData.value.length === 0) {
      ElMessage.warning('未查询到数据')
    }
  } catch {
    // 错误已在拦截器中处理
  } finally {
    priceLoading.value = false
  }
}

const candleOption = computed(() => {
  if (!priceData.value.length) return null

  const dates = priceData.value.map((d) => d.date)
  const ohlc = priceData.value.map((d) => [d.open, d.close, d.low, d.high])
  const volumes = priceData.value.map((d) => d.volume)
  const ma5 = computeMA(priceData.value.map((d) => d.close), 5)
  const ma10 = computeMA(priceData.value.map((d) => d.close), 10)
  const ma20 = computeMA(priceData.value.map((d) => d.close), 20)

  return {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' },
      formatter(params) {
        const k = params.find((p) => p.seriesName === 'K线')
        const d = params.find((p) => p.seriesName === '成交量')
        if (!k) return ''
        const vals = k.data
        return [
          `<strong>${k.axisValue}</strong>`,
          `开盘: ${vals[1]}`,
          `收盘: ${vals[2]}`,
          `最低: ${vals[3]}`,
          `最高: ${vals[4]}`,
          '',
          `成交量: ${d ? (d.value / 10000).toFixed(0) + '万' : '-'}`,
        ].join('<br/>')
      },
    },
    legend: {
      data: ['K线', 'MA5', 'MA10', 'MA20'],
      top: 0,
    },
    grid: [
      { left: 60, right: 40, top: 40, height: '55%' },
      { left: 60, right: 40, top: '72%', height: '20%' },
    ],
    xAxis: [
      {
        type: 'category',
        data: dates,
        boundaryGap: true,
        axisLine: { onZero: false },
        axisLabel: { rotate: 30, fontSize: 10 },
        gridIndex: 0,
      },
      {
        type: 'category',
        data: dates,
        boundaryGap: true,
        axisLabel: { show: false },
        gridIndex: 1,
      },
    ],
    yAxis: [
      {
        type: 'value',
        scale: true,
        splitLine: { lineStyle: { color: '#eee', type: 'dashed' } },
        gridIndex: 0,
      },
      {
        type: 'value',
        splitLine: { show: false },
        axisLabel: { formatter: (v) => (v / 10000).toFixed(0) + '万' },
        gridIndex: 1,
      },
    ],
    dataZoom: [
      { type: 'inside', xAxisIndex: [0, 1], start: 0, end: 100 },
      { type: 'slider', xAxisIndex: [0, 1], start: 0, end: 100, bottom: 0 },
    ],
    toolbox: {
      feature: { saveAsImage: { title: '保存' } },
      right: 10,
    },
    series: [
      {
        name: 'K线',
        type: 'candlestick',
        data: ohlc,
        xAxisIndex: 0,
        yAxisIndex: 0,
        itemStyle: {
          color: '#e74c3c',
          color0: '#27ae60',
          borderColor: '#e74c3c',
          borderColor0: '#27ae60',
        },
      },
      {
        name: 'MA5',
        type: 'line',
        data: ma5,
        xAxisIndex: 0,
        yAxisIndex: 0,
        smooth: true,
        showSymbol: false,
        lineStyle: { width: 1, color: '#f5a623' },
      },
      {
        name: 'MA10',
        type: 'line',
        data: ma10,
        xAxisIndex: 0,
        yAxisIndex: 0,
        smooth: true,
        showSymbol: false,
        lineStyle: { width: 1, color: '#409eff' },
      },
      {
        name: 'MA20',
        type: 'line',
        data: ma20,
        xAxisIndex: 0,
        yAxisIndex: 0,
        smooth: true,
        showSymbol: false,
        lineStyle: { width: 1, color: '#9b59b6' },
      },
      {
        name: '成交量',
        type: 'bar',
        data: volumes,
        xAxisIndex: 1,
        yAxisIndex: 1,
        itemStyle: {
          color: (params) => {
            const k = ohlc[params.dataIndex]
            return k[1] > k[0] ? '#e74c3c' : '#27ae60'
          },
        },
      },
    ],
  }
})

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

onMounted(() => {
  handleSearch()
})
</script>

<style scoped>
.market-center {
  height: calc(100vh - 60px - 40px);
}

.left-panel {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.search-card {
  margin-bottom: 12px;
}

.list-card {
  flex: 1;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.list-card :deep(.el-card__body) {
  flex: 1;
  overflow-y: auto;
  padding: 0;
}

.stock-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  cursor: pointer;
  border-bottom: 1px solid #f0f0f0;
  transition: background 0.15s;
}

.stock-item:hover {
  background: #f5f7fa;
}

.stock-item.active {
  background: #ecf5ff;
  border-left: 3px solid #409eff;
}

.stock-symbol {
  font-weight: 600;
  font-size: 14px;
  color: #303133;
}

.stock-name {
  font-size: 12px;
  color: #909399;
}

.right-panel {
  height: 100%;
  overflow-y: auto;
}

.filter-card {
  margin-bottom: 12px;
}

.chart-card {
  margin-bottom: 0;
}

.empty-card {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.card-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
}
</style>
