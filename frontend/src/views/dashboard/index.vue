<template>
  <div class="dashboard-page">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>策略总数</template>
          <div class="stat-number">{{ stats.strategyCount }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>当日订单</template>
          <div class="stat-number">{{ stats.todayOrders }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>总收益率</template>
          <div class="stat-number" :class="{ profit: stats.totalReturn > 0, loss: stats.totalReturn < 0 }">
            {{ stats.totalReturn }}%
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>运行中策略</template>
          <div class="stat-number">{{ stats.runningStrategies }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>收益走势</template>
          <div class="chart-placeholder">图表区域</div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>最近订单</template>
          <div class="order-list">
            <el-empty v-if="!recentOrders.length" description="暂无订单" />
            <div v-for="order in recentOrders" :key="order.id" class="order-item">
              <span :class="order.direction === 'buy' ? 'text-danger' : 'text-success'">
                {{ order.direction === 'buy' ? '买入' : '卖出' }}
              </span>
              <span>{{ order.stock_name }}</span>
              <span>{{ order.volume }}股</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

const stats = reactive({
  strategyCount: 0,
  todayOrders: 0,
  totalReturn: 0,
  runningStrategies: 0,
})

const recentOrders = reactive([])
</script>

<style scoped>
.stat-number {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}

.stat-number.profit {
  color: #67c23a;
}

.stat-number.loss {
  color: #f56c6c;
}

.chart-placeholder {
  height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
  color: #909399;
  border-radius: 4px;
}

.order-item {
  display: flex;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px solid #ebeef5;
}

.text-success {
  color: #67c23a;
}

.text-danger {
  color: #f56c6c;
}
</style>
