<template>
  <div class="strategy-page">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span class="card-title">策略列表</span>
          <el-button type="primary" @click="openCreate">
            <el-icon><Plus /></el-icon> 新建策略
          </el-button>
        </div>
      </template>
      <el-table :data="tableData" stripe v-loading="loading" size="small">
        <el-table-column prop="name" label="策略名称" min-width="140" />
        <el-table-column prop="strategy_type" label="策略类型" width="120">
          <template #default="{ row }">
            <el-tag :type="row.strategy_type === 'MA_CROSS' ? 'success' : 'warning'" size="small">
              {{ typeLabel(row.strategy_type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="参数" min-width="160">
          <template #default="{ row }">
            <template v-if="row.params && Object.keys(row.params).length">
              <el-tag
                v-for="(val, key) in row.params"
                :key="key"
                size="small"
                class="param-tag"
              >
                {{ key }}: {{ val }}
              </el-tag>
            </template>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="170" />
        <el-table-column prop="updated_at" label="更新时间" width="170" />
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button text type="primary" size="small" @click="openEdit(row)">编辑</el-button>
            <el-popconfirm title="确定删除该策略？" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button text type="danger" size="small">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-if="!loading && tableData.length === 0" description="暂无策略，点击右上角新建" style="margin-top: 20px" />
    </el-card>

    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑策略' : '新建策略'"
      width="500px"
      :close-on-click-modal="false"
      destroy-on-close
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="策略名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入策略名称" />
        </el-form-item>
        <el-form-item label="策略类型" prop="strategy_type">
          <el-select v-model="form.strategy_type" placeholder="请选择策略类型" style="width: 100%" @change="onTypeChange">
            <el-option label="双均线交叉 (MA_CROSS)" value="MA_CROSS" />
            <el-option label="MACD" value="MACD" />
          </el-select>
        </el-form-item>

        <template v-if="form.strategy_type === 'MA_CROSS'">
          <el-divider content-position="left">均线参数</el-divider>
          <el-form-item label="短周期" prop="params.short_window">
            <el-input-number v-model="form.params.short_window" :min="2" :max="120" style="width: 100%" />
          </el-form-item>
          <el-form-item label="长周期" prop="params.long_window">
            <el-input-number v-model="form.params.long_window" :min="3" :max="250" style="width: 100%" />
          </el-form-item>
        </template>

        <template v-if="form.strategy_type === 'MACD'">
          <el-divider content-position="left">MACD 参数</el-divider>
          <el-form-item label="快线周期" prop="params.fast_period">
            <el-input-number v-model="form.params.fast_period" :min="2" :max="60" style="width: 100%" />
          </el-form-item>
          <el-form-item label="慢线周期" prop="params.slow_period">
            <el-input-number v-model="form.params.slow_period" :min="3" :max="120" style="width: 100%" />
          </el-form-item>
          <el-form-item label="信号线周期" prop="params.signal_period">
            <el-input-number v-model="form.params.signal_period" :min="2" :max="60" style="width: 100%" />
          </el-form-item>
        </template>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
          {{ isEdit ? '保存' : '创建' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { getStrategies, createStrategy, updateStrategy, deleteStrategy } from '@/api/modules/strategy'

const emptyMACrossParams = { short_window: 5, long_window: 20 }
const emptyMACDParams = { fast_period: 12, slow_period: 26, signal_period: 9 }

const defaultParamsByType = {
  MA_CROSS: { ...emptyMACrossParams },
  MACD: { ...emptyMACDParams },
}

function typeLabel(type) {
  return type === 'MA_CROSS' ? '均线交叉' : 'MACD'
}

const tableData = ref([])
const loading = ref(false)

const dialogVisible = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const submitLoading = ref(false)
const formRef = ref()

const form = reactive({
  name: '',
  strategy_type: 'MA_CROSS',
  params: { ...emptyMACrossParams },
})

const rules = {
  name: [
    { required: true, message: '请输入策略名称', trigger: 'blur' },
    { min: 2, max: 100, message: '名称长度2-100个字符', trigger: 'blur' },
  ],
  strategy_type: [
    { required: true, message: '请选择策略类型', trigger: 'change' },
  ],
  'params.short_window': [
    { required: true, message: '请输入短周期', trigger: 'blur' },
  ],
  'params.long_window': [
    { required: true, message: '请输入长周期', trigger: 'blur' },
  ],
  'params.fast_period': [
    { required: true, message: '请输入快线周期', trigger: 'blur' },
  ],
  'params.slow_period': [
    { required: true, message: '请输入慢线周期', trigger: 'blur' },
  ],
  'params.signal_period': [
    { required: true, message: '请输入信号线周期', trigger: 'blur' },
  ],
}

function onTypeChange(val) {
  form.params = { ...defaultParamsByType[val] }
  formRef.value?.clearValidate()
}

function resetForm() {
  form.name = ''
  form.strategy_type = 'MA_CROSS'
  form.params = { ...emptyMACrossParams }
}

async function fetchList() {
  loading.value = true
  try {
    const res = await getStrategies()
    tableData.value = res.data?.results || res.results || []
  } catch {
    // 错误已在拦截器中处理
  } finally {
    loading.value = false
  }
}

function openCreate() {
  isEdit.value = false
  editingId.value = null
  resetForm()
  dialogVisible.value = true
}

function openEdit(row) {
  isEdit.value = true
  editingId.value = row.id
  form.name = row.name
  form.strategy_type = row.strategy_type
  form.params = { ...defaultParamsByType[row.strategy_type], ...row.params }
  dialogVisible.value = true
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitLoading.value = true
  try {
    const payload = {
      name: form.name,
      strategy_type: form.strategy_type,
      params: form.params,
    }
    if (isEdit.value) {
      await updateStrategy(editingId.value, payload)
      ElMessage.success('保存成功')
    } else {
      await createStrategy(payload)
      ElMessage.success('创建成功')
    }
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
    await deleteStrategy(id)
    ElMessage.success('删除成功')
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
.strategy-page {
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

.param-tag {
  margin-right: 6px;
  margin-bottom: 4px;
}

.text-muted {
  color: #c0c4cc;
}
</style>
