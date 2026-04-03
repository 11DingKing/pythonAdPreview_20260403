<template>
  <div class="config-page">
    <!-- 配置说明 -->
    <div class="info-banner">
      <div class="info-icon">
        <el-icon :size="24"><InfoFilled /></el-icon>
      </div>
      <div class="info-content">
        <h4>实时同步</h4>
        <p>修改配置后，展示端会实时同步更新，无需刷新页面。</p>
      </div>
    </div>
    
    <div class="page-card">
      <div class="page-header">
        <h2>播放配置</h2>
      </div>
      
      <el-tabs v-model="activeDepartment" @tab-change="handleTabChange" class="config-tabs">
        <el-tab-pane
          v-for="dept in departments"
          :key="dept.id"
          :label="dept.name"
          :name="dept.id"
        >
          <div class="config-content">
            <!-- 配置表单 -->
            <div class="config-form">
              <div class="form-section">
                <h3>
                  <el-icon><VideoPlay /></el-icon>
                  播放模式
                </h3>
                <div class="mode-selector">
                  <div 
                    class="mode-item" 
                    :class="{ active: config.play_mode === 'loop' }"
                    @click="setPlayMode('loop')"
                  >
                    <div class="mode-icon">
                      <el-icon :size="24"><RefreshRight /></el-icon>
                    </div>
                    <div class="mode-info">
                      <span class="mode-name">循环播放</span>
                      <span class="mode-desc">自动循环播放所有广告</span>
                    </div>
                  </div>
                  <div 
                    class="mode-item" 
                    :class="{ active: config.play_mode === 'once' }"
                    @click="setPlayMode('once')"
                  >
                    <div class="mode-icon">
                      <el-icon :size="24"><VideoPlay /></el-icon>
                    </div>
                    <div class="mode-info">
                      <span class="mode-name">单次播放</span>
                      <span class="mode-desc">播放一轮后停止</span>
                    </div>
                  </div>
                  <div 
                    class="mode-item" 
                    :class="{ active: config.play_mode === 'manual' }"
                    @click="setPlayMode('manual')"
                  >
                    <div class="mode-icon">
                      <el-icon :size="24"><Pointer /></el-icon>
                    </div>
                    <div class="mode-info">
                      <span class="mode-name">手动翻看</span>
                      <span class="mode-desc">用户手动切换广告</span>
                    </div>
                  </div>
                </div>
              </div>
              
              <div class="form-section" v-if="config.play_mode !== 'manual'">
                <h3>
                  <el-icon><Timer /></el-icon>
                  播放间隔
                </h3>
                <div class="interval-control">
                  <el-slider
                    v-model="config.interval_seconds"
                    :min="1"
                    :max="30"
                    :step="1"
                    :marks="intervalMarks"
                    @change="handleConfigChange"
                  />
                  <div class="interval-value">
                    <span class="value">{{ config.interval_seconds }}</span>
                    <span class="unit">秒</span>
                  </div>
                </div>
              </div>
              
              <div class="form-section" v-if="config.play_mode !== 'manual'">
                <h3>
                  <el-icon><Switch /></el-icon>
                  自动播放
                </h3>
                <div class="auto-play-control">
                  <el-switch
                    v-model="config.auto_play"
                    @change="handleConfigChange"
                    active-text="开启"
                    inactive-text="关闭"
                    size="large"
                  />
                  <span class="control-hint">页面加载后自动开始播放</span>
                </div>
              </div>
            </div>
            
            <!-- 广告预览 -->
            <div class="preview-section">
              <h3>
                <el-icon><Picture /></el-icon>
                当前部门广告 ({{ currentAds.length }})
              </h3>
              <div class="ad-preview-list" v-if="currentAds.length">
                <div
                  v-for="(ad, index) in currentAds"
                  :key="ad.id"
                  class="ad-preview-item"
                  :style="{ aspectRatio: ad.aspect_ratio.replace(':', '/') }"
                >
                  <div class="ad-index">{{ index + 1 }}</div>
                  <el-image :src="ad.image_path" fit="contain" />
                  <div class="ad-overlay">
                    <span class="ad-title">{{ ad.title }}</span>
                  </div>
                </div>
              </div>
              <el-empty v-else description="该部门暂无广告" :image-size="80">
                <el-button type="primary" @click="$router.push('/advertisements')">
                  去添加广告
                </el-button>
              </el-empty>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { departmentApi, advertisementApi, configApi } from '../api'
import { ElMessage } from 'element-plus'

const departments = ref([])
const activeDepartment = ref(null)
const currentAds = ref([])

const config = reactive({
  play_mode: 'loop',
  interval_seconds: 5,
  auto_play: true
})

const intervalMarks = {
  1: '1秒',
  5: '5秒',
  10: '10秒',
  15: '15秒',
  20: '20秒',
  30: '30秒'
}

async function fetchDepartments() {
  try {
    const res = await departmentApi.getList()
    departments.value = res.data
    if (res.data.length > 0) {
      activeDepartment.value = res.data[0].id
      await fetchConfig(res.data[0].id)
      await fetchAds(res.data[0].id)
    }
  } catch (e) {
    console.error(e)
  }
}

async function fetchConfig(departmentId) {
  try {
    const res = await configApi.get(departmentId)
    Object.assign(config, res.data)
  } catch (e) {
    console.error(e)
  }
}

async function fetchAds(departmentId) {
  try {
    const res = await advertisementApi.getList({ department_id: departmentId })
    currentAds.value = res.data
  } catch (e) {
    console.error(e)
  }
}

async function handleTabChange(departmentId) {
  await fetchConfig(departmentId)
  await fetchAds(departmentId)
}

function setPlayMode(mode) {
  config.play_mode = mode
  handleConfigChange()
}

async function handleConfigChange() {
  try {
    await configApi.update(activeDepartment.value, {
      play_mode: config.play_mode,
      interval_seconds: config.interval_seconds,
      auto_play: config.auto_play
    })
    ElMessage({ message: '配置已保存并同步', type: 'success' })
  } catch (e) {
    console.error(e)
  }
}

onMounted(fetchDepartments)
</script>

<style lang="scss" scoped>
.config-page {
  animation: fadeIn 0.4s ease;
}

// 信息横幅
.info-banner {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px 24px;
  background: linear-gradient(135deg, rgba(212, 175, 55, 0.15), rgba(184, 150, 46, 0.05));
  border: 1px solid rgba(212, 175, 55, 0.2);
  border-radius: 12px;
  margin-bottom: 24px;
  
  .info-icon {
    width: 48px;
    height: 48px;
    background: linear-gradient(135deg, #D4AF37, #B8962E);
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #0D0D0D;
    flex-shrink: 0;
  }
  
  .info-content {
    h4 {
      font-size: 15px;
      font-weight: 600;
      color: var(--gold-primary);
      margin-bottom: 4px;
    }
    
    p {
      font-size: 13px;
      color: var(--text-secondary);
    }
  }
}

// 配置标签页
.config-tabs {
  :deep(.el-tabs__header) {
    margin-bottom: 24px;
  }
}

.config-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 32px;
}

// 配置表单
.config-form {
  .form-section {
    margin-bottom: 32px;
    
    &:last-child {
      margin-bottom: 0;
    }
    
    h3 {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 14px;
      font-weight: 600;
      color: var(--text-secondary);
      margin-bottom: 16px;
      
      .el-icon {
        color: var(--gold-primary);
      }
    }
  }
}

// 模式选择器
.mode-selector {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.mode-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  background: var(--bg-tertiary);
  border: 2px solid var(--border-color);
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  
  &:hover {
    border-color: rgba(212, 175, 55, 0.3);
  }
  
  &.active {
    border-color: var(--gold-primary);
    background: rgba(212, 175, 55, 0.1);
    
    .mode-icon {
      background: linear-gradient(135deg, #D4AF37, #B8962E);
      color: #0D0D0D;
    }
    
    .mode-name {
      color: var(--gold-primary);
    }
  }
  
  .mode-icon {
    width: 48px;
    height: 48px;
    background: var(--bg-secondary);
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--text-muted);
    transition: all 0.3s ease;
  }
  
  .mode-info {
    display: flex;
    flex-direction: column;
    
    .mode-name {
      font-size: 15px;
      font-weight: 600;
      color: var(--text-primary);
      margin-bottom: 4px;
    }
    
    .mode-desc {
      font-size: 12px;
      color: var(--text-muted);
    }
  }
}

// 间隔控制
.interval-control {
  display: flex;
  align-items: center;
  gap: 24px;
  padding: 20px;
  background: var(--bg-tertiary);
  border-radius: 12px;
  
  .el-slider {
    flex: 1;
  }
  
  .interval-value {
    display: flex;
    align-items: baseline;
    gap: 4px;
    min-width: 60px;
    
    .value {
      font-size: 32px;
      font-weight: 700;
      color: var(--gold-primary);
    }
    
    .unit {
      font-size: 14px;
      color: var(--text-muted);
    }
  }
}

// 自动播放控制
.auto-play-control {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  background: var(--bg-tertiary);
  border-radius: 12px;
  
  .control-hint {
    font-size: 13px;
    color: var(--text-muted);
  }
}

// 预览区域
.preview-section {
  h3 {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 14px;
    font-weight: 600;
    color: var(--text-secondary);
    margin-bottom: 16px;
    
    .el-icon {
      color: var(--gold-primary);
    }
  }
}

.ad-preview-list {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.ad-preview-item {
  position: relative;
  border-radius: 10px;
  overflow: hidden;
  background: var(--bg-secondary);
  
  .ad-index {
    position: absolute;
    top: 8px;
    left: 8px;
    width: 24px;
    height: 24px;
    background: linear-gradient(135deg, #D4AF37, #B8962E);
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    font-weight: 700;
    color: #0D0D0D;
    z-index: 1;
  }
  
  .el-image {
    width: 100%;
    height: 100%;
  }
  
  .ad-overlay {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    padding: 8px 12px;
    background: linear-gradient(transparent, rgba(0, 0, 0, 0.8));
    
    .ad-title {
      font-size: 12px;
      color: #fff;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
  }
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
