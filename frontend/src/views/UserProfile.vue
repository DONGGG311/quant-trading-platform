<template>
  <div class="profile-page">
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card shadow="never">
          <template #header>
            <span class="card-title">基本信息</span>
          </template>
          <el-form label-width="80px" :model="profileForm">
            <el-form-item label="用户名">
              <el-input v-model="profileForm.username" disabled />
            </el-form-item>
            <el-form-item label="邮箱">
              <el-input v-model="profileForm.email" disabled />
            </el-form-item>
            <el-form-item label="注册时间">
              <el-input v-model="profileForm.date_joined" disabled />
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card shadow="never">
          <template #header>
            <span class="card-title">编辑信息</span>
          </template>
          <el-form
            ref="editFormRef"
            :model="editForm"
            :rules="editRules"
            label-width="80px"
          >
            <el-form-item label="用户名" prop="username">
              <el-input v-model="editForm.username" placeholder="请输入新用户名" />
            </el-form-item>
            <el-form-item label="邮箱" prop="email">
              <el-input v-model="editForm.email" placeholder="请输入新邮箱" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="editLoading" @click="handleUpdateProfile">
                保 存
              </el-button>
              <el-button @click="handleCancelEdit">重置</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>

    <el-row style="margin-top: 20px">
      <el-col :span="12">
        <el-card shadow="never">
          <template #header>
            <span class="card-title">修改密码</span>
          </template>
          <el-form
            ref="pwdFormRef"
            :model="pwdForm"
            :rules="pwdRules"
            label-width="100px"
          >
            <el-form-item label="旧密码" prop="old_password">
              <el-input
                v-model="pwdForm.old_password"
                type="password"
                placeholder="请输入旧密码"
                show-password
              />
            </el-form-item>
            <el-form-item label="新密码" prop="new_password1">
              <el-input
                v-model="pwdForm.new_password1"
                type="password"
                placeholder="至少6位"
                show-password
              />
            </el-form-item>
            <el-form-item label="确认新密码" prop="new_password2">
              <el-input
                v-model="pwdForm.new_password2"
                type="password"
                placeholder="再次输入新密码"
                show-password
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="pwdLoading" @click="handleChangePassword">
                修改密码
              </el-button>
              <el-button @click="handleCancelPwd">清空</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted } from 'vue'
import { useUserStore } from '@/stores/modules/user'
import { updateProfile, changePassword } from '@/api/modules/auth'
import { ElMessage } from 'element-plus'

const userStore = useUserStore()

const profileForm = reactive({
  username: '',
  email: '',
  date_joined: '',
})

const editFormRef = ref()
const editLoading = ref(false)
const editForm = reactive({
  username: '',
  email: '',
})

const editRules = {
  username: [
    { min: 3, max: 20, message: '用户名长度3-20个字符', trigger: 'blur' },
  ],
  email: [
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' },
  ],
}

const pwdFormRef = ref()
const pwdLoading = ref(false)
const pwdForm = reactive({
  old_password: '',
  new_password1: '',
  new_password2: '',
})

const validateNewPassword2 = (_rule, value, callback) => {
  if (value !== pwdForm.new_password1) {
    callback(new Error('两次输入的新密码不一致'))
  } else {
    callback()
  }
}

const pwdRules = {
  old_password: [
    { required: true, message: '请输入旧密码', trigger: 'blur' },
  ],
  new_password1: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' },
  ],
  new_password2: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    { validator: validateNewPassword2, trigger: 'blur' },
  ],
}

function loadProfile() {
  const info = userStore.userInfo || {}
  profileForm.username = info.username || ''
  profileForm.email = info.email || ''
  profileForm.date_joined = info.date_joined || ''
  editForm.username = info.username || ''
  editForm.email = info.email || ''
}

async function handleUpdateProfile() {
  const valid = await editFormRef.value.validate().catch(() => false)
  if (!valid) return
  editLoading.value = true
  try {
    await updateProfile({
      username: editForm.username,
      email: editForm.email,
    })
    await userStore.fetchUserInfo()
    loadProfile()
    ElMessage.success('信息更新成功')
  } catch {
    // 错误已在拦截器中处理
  } finally {
    editLoading.value = false
  }
}

function handleCancelEdit() {
  editForm.username = profileForm.username
  editForm.email = profileForm.email
  editFormRef.value?.resetFields()
}

async function handleChangePassword() {
  const valid = await pwdFormRef.value.validate().catch(() => false)
  if (!valid) return
  pwdLoading.value = true
  try {
    await changePassword({
      old_password: pwdForm.old_password,
      new_password1: pwdForm.new_password1,
      new_password2: pwdForm.new_password2,
    })
    ElMessage.success('密码修改成功')
    pwdFormRef.value.resetFields()
  } catch {
    // 错误已在拦截器中处理
  } finally {
    pwdLoading.value = false
  }
}

function handleCancelPwd() {
  pwdFormRef.value?.resetFields()
}

onMounted(() => {
  loadProfile()
})
</script>

<style scoped>
.profile-page {
  padding: 4px;
}

.card-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
}
</style>
