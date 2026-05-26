<template>
  <div class="todo-placeholder">
    <el-empty :description="description" />
  </div>
</template>

<script setup>
defineProps({
  description: {
    type: String,
    default: '功能开发中...',
  },
})
</script>

<style scoped>
.todo-placeholder {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}
</style>
