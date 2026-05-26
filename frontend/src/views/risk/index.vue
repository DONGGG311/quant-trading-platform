<template>
  <div class="risk-page">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span class="card-title">风控规则</span>
          <el-button type="primary" @click="openCreate">
            <el-icon><Plus /></el-icon> 新增规则
          </el-button>
        </div>
      </template>
      <el-table :data="tableData" stripe v-loading="loading" size="small" empty-text="暂无规则，点击右上角新增">
        <el-table-column type="index" label="#" width="50" />
        <el-table-column label="规则类型" min-width="200">
          <template #default="{ row }">
            <el-tag type="primary" size="small">{{ row.rule_type_label || typeLabel(row.rule_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="阈值" width="120">
          <template #default="{ row }">
            <span class="rule-value">{{ formatValue(row.rule_type, row.value) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="说明" min-width="260">
          <template #default="{ row }">
            <span class="rule-desc">{{ getDescription(row.rule_type, row.value) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="170" />
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-popconfirm title="确定删除该规则？" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button text type="danger" size="small">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog
      v-model="dialogVisible"
      title="新增风控规则"
      width="480px"
      :close-on-click-modal="false"
      destroy-on-close
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px">
        <el-form-item label="规则类型" prop="rule_type">
          <el-select v-model="form.rule_type" placeholder="请选择规则类型" style="width: 100%">
            <el-option label="单只股票最大仓位比例" value="max_position_percent" />
            <el-option label="止损比例" value="stop_loss_percent" />
          </el-select>
        </el-form-item>
        <el-form-item label="阈值" prop="value">
          <el-input v-model="form.value" placeholder="如 0.2 表示20%">
            <template #append>%</template>
          </el-input>
          <div class="form-hint">{{ valueHint }}</div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { getRiskRules, createRiskRule, deleteRiskRule } from '@/api/modules/risk'

const typeLabels = {
  max_position_percent: '最大仓位限制',
  stop_loss_percent: '止损线',
}

function typeLabel(type) {
  return typeLabels[type] || type
}

function formatValue(type, val) {
  if (val == null) return '-'
  return Number(val * 100).toFixed(0) + '%'
}

function getDescription(type, val) {
  if (val == null) return '-'
  const pct = Number(val * 100).toFixed(0)
  if (type === 'max_position_percent') return `单只股票持仓不超过总资产的 ${pct}%`
  if (type === 'stop_loss_percent') return `浮亏达到 ${pct}% 时触发止损信号`
  return '-'
}

const tableData = ref([])
const loading = ref(false)

const dialogVisible = ref(false)
const submitLoading = ref(false)
const formRef = ref()

const form = reactive({
  rule_type: 'max_position_percent',
  value: '',
})

const rules = {
  rule_type: [{ required: true, message: '请选择规则类型', trigger: 'change' }],
  value: [
    { required: true, message: '请输入阈值', trigger: 'blur' },
  ],
}

const valueHint = computed(() => {
  if (!form.value || isNaN(Number(form.value))) return ''
  const num = Number(form.value)
  if (num <= 0) return '阈值必须大于 0'
  if (num >= 1) return '阈值过大，建议在 0.01 ~ 0.5 之间'
  return '买入下单时，后端会依据此规则校验仓位'
})

function resetForm() {
  form.rule_type = 'max_position_percent'
  form.value = ''
}

async function fetchList() {
  loading.value = true
  try {
    const res = await getRiskRules()
    tableData.value = res.data?.results || res.results || []
  } catch {
    // 错误已在拦截器中处理
  } finally {
    loading.value = false
  }
}

function openCreate() {
  resetForm()
  dialogVisible.value = true
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  const val = Number(form.value)
  if (isNaN(val) || val <= 0 || val >= 1) {
    ElMessage.warning('请输入合理的阈值，范围 0.01 ~ 0.99')
    return
  }

  submitLoading.value = true
  try {
    await createRiskRule({
      rule_type: form.rule_type,
      value: val,
    })
    ElMessage.success('规则已创建')
    dialogVisible.value = false
    fetchList()
  } catch {
    // 错误已在拦截器中处理
  } finally {
    submitLoading.value = false
  }
}

async function handleDelete(id) {
  try {
    await deleteRiskRule(id)
    ElMessage.success('规则已删除')
    fetchList()
  } catch {
    // 错误已在拦截器中处理
  }
}

onMounted(() => {
  fetchList()
})
</script>

<style scoped>
.risk-page {
  padding: 4px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
}

.rule-value {
  font-size: 16px;
  font-weight: 700;
  color: #409eff;
}

.rule-desc {
  font-size: 13px;
  color: #606266;
}

.form-hint {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
  line-height: 1.4;
}
</style>
