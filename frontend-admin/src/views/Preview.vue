<template>
  <div class="preview-page">
    <div class="preview-toolbar">
      <div class="toolbar-left">
        <el-icon class="toolbar-icon"><Monitor /></el-icon>
        <span class="toolbar-title">用户展示端预览</span>
        <el-tag type="success" effect="dark" size="small">实时</el-tag>
      </div>
      <div class="toolbar-right">
        <el-button @click="refreshPreview" :icon="Refresh" circle />
        <el-button type="primary" @click="openInNewWindow" :icon="TopRight">
          新窗口打开
        </el-button>
      </div>
    </div>
    <div class="preview-frame-wrapper">
      <iframe
        ref="previewFrame"
        :src="previewUrl"
        class="preview-frame"
        frameborder="0"
        allow="autoplay"
      ></iframe>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { Refresh, TopRight } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const previewFrame = ref(null)

const previewUrl = computed(() => {
  const loc = window.location
  if (loc.port && /^\d+$/.test(loc.port)) {
    return `${loc.protocol}//${loc.hostname}:8082`
  }
  return loc.origin.replace('8081', '8082')
})

function refreshPreview() {
  if (previewFrame.value) {
    previewFrame.value.src = previewUrl.value
    ElMessage({ message: '预览已刷新', type: 'success' })
  }
}

function openInNewWindow() {
  window.open(previewUrl.value, '_blank')
  ElMessage({ message: '已在新窗口打开', type: 'success' })
}
</script>

<style lang="scss" scoped>
.preview-page {
  height: calc(100vh - 64px - 48px);
  display: flex;
  flex-direction: column;
  animation: fadeIn 0.4s ease;
}

.preview-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: 12px 12px 0 0;

  .toolbar-left {
    display: flex;
    align-items: center;
    gap: 10px;

    .toolbar-icon {
      font-size: 20px;
      color: var(--gold-primary);
    }

    .toolbar-title {
      font-size: 16px;
      font-weight: 600;
      color: var(--text-primary);
    }
  }

  .toolbar-right {
    display: flex;
    align-items: center;
    gap: 8px;
  }
}

.preview-frame-wrapper {
  flex: 1;
  border: 1px solid var(--border-color);
  border-top: none;
  border-radius: 0 0 12px 12px;
  overflow: hidden;
  background: #000;
}

.preview-frame {
  width: 100%;
  height: 100%;
  border: none;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
