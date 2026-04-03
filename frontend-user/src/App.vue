<template>
  <div class="app-container">
    <!-- 顶部栏 -->
    <header class="header">
      <div class="logo">
        <svg viewBox="0 0 40 40" class="logo-icon">
          <rect width="40" height="40" rx="8" fill="currentColor"/>
          <text x="20" y="27" font-size="18" text-anchor="middle" fill="#0D0D0D" font-weight="bold">AD</text>
        </svg>
        <span class="logo-text">广告展示</span>
      </div>
      
      <div class="department-selector">
        <button
          v-for="dept in departments"
          :key="dept.id"
          :class="['dept-btn', { active: currentDepartment === dept.id }]"
          @click="switchDepartment(dept.id)"
        >
          {{ dept.name }}
        </button>
      </div>
      
      <div class="header-right">
        <span class="connection-status" :class="{ connected: wsConnected }">
          {{ wsConnected ? '已连接' : '连接中...' }}
        </span>
      </div>
    </header>
    
    <!-- 主内容区 -->
    <main class="main-content">
      <div class="slideshow-container" v-if="ads.length > 0">
        <!-- 图片展示 -->
        <transition name="fade" mode="out-in">
          <div
            :key="currentIndex"
            class="slide"
            :class="[`ratio-${currentAd?.aspect_ratio?.replace(':', '-')}`]"
          >
            <img
              :src="currentAd?.image_path"
              :alt="currentAd?.title"
              @load="imageLoaded = true"
            />
            <div class="slide-title">{{ currentAd?.title }}</div>
          </div>
        </transition>
        
        <!-- 进度条 -->
        <div class="progress-bar" v-if="config.play_mode !== 'manual' && config.auto_play">
          <div
            class="progress-fill"
            :style="{ width: `${progress}%` }"
          ></div>
        </div>
        
        <!-- 指示器 -->
        <div class="indicators">
          <button
            v-for="(ad, index) in ads"
            :key="ad.id"
            :class="['indicator', { active: index === currentIndex }]"
            @click="goToSlide(index)"
          ></button>
        </div>
      </div>
      
      <!-- 空状态 -->
      <div class="empty-state" v-else>
        <svg viewBox="0 0 100 100" class="empty-icon">
          <rect x="10" y="20" width="80" height="60" rx="8" fill="none" stroke="currentColor" stroke-width="2"/>
          <circle cx="35" cy="45" r="8" fill="currentColor"/>
          <path d="M25 65 L45 50 L60 60 L85 40" fill="none" stroke="currentColor" stroke-width="2"/>
        </svg>
        <p>暂无广告内容</p>
        <span>请在管理后台添加广告</span>
      </div>
    </main>
    
    <!-- 控制栏 -->
    <footer class="controls">
      <div class="control-group">
        <button class="btn-icon" @click="prevSlide" :disabled="ads.length <= 1">
          <svg viewBox="0 0 24 24" width="20" height="20">
            <path fill="currentColor" d="M15.41 7.41L14 6l-6 6 6 6 1.41-1.41L10.83 12z"/>
          </svg>
        </button>
        
        <button
          class="btn-icon"
          :class="{ active: isPlaying }"
          @click="togglePlay"
          :disabled="config.play_mode === 'manual'"
        >
          <svg v-if="isPlaying" viewBox="0 0 24 24" width="20" height="20">
            <path fill="currentColor" d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/>
          </svg>
          <svg v-else viewBox="0 0 24 24" width="20" height="20">
            <path fill="currentColor" d="M8 5v14l11-7z"/>
          </svg>
        </button>
        
        <button class="btn-icon" @click="nextSlide" :disabled="ads.length <= 1">
          <svg viewBox="0 0 24 24" width="20" height="20">
            <path fill="currentColor" d="M10 6L8.59 7.41 13.17 12l-4.58 4.59L10 18l6-6z"/>
          </svg>
        </button>
      </div>
      
      <div class="control-info">
        <span class="slide-counter">{{ currentIndex + 1 }} / {{ ads.length }}</span>
        <span class="play-mode">
          {{ playModeText }}
        </span>
      </div>
      
      <div class="control-group">
        <button
          v-for="mode in playModes"
          :key="mode.value"
          :class="['btn-icon', { active: config.play_mode === mode.value }]"
          @click="setPlayMode(mode.value)"
          :title="mode.label"
        >
          <svg viewBox="0 0 24 24" width="18" height="18" v-html="mode.icon"></svg>
        </button>
      </div>
    </footer>
    
    <!-- Toast 提示 -->
    <transition name="fade">
      <div v-if="toast.show" :class="['toast', toast.type]">
        {{ toast.message }}
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'

// 状态
const departments = ref([])
const currentDepartment = ref(null)
const ads = ref([])
const config = ref({
  play_mode: 'loop',
  interval_seconds: 5,
  auto_play: true
})
const currentIndex = ref(0)
const isPlaying = ref(true)
const progress = ref(0)
const wsConnected = ref(false)
const imageLoaded = ref(false)
const toast = ref({ show: false, message: '', type: 'info' })

let ws = null
let playTimer = null
let progressTimer = null

// 计算属性
const currentAd = computed(() => ads.value[currentIndex.value])

const playModeText = computed(() => {
  const modes = {
    loop: '循环播放',
    once: '单次播放',
    manual: '手动翻看'
  }
  return modes[config.value.play_mode] || ''
})

const playModes = [
  { value: 'loop', label: '循环播放', icon: '<path fill="currentColor" d="M12 4V1L8 5l4 4V6c3.31 0 6 2.69 6 6 0 1.01-.25 1.97-.7 2.8l1.46 1.46C19.54 15.03 20 13.57 20 12c0-4.42-3.58-8-8-8zm0 14c-3.31 0-6-2.69-6-6 0-1.01.25-1.97.7-2.8L5.24 7.74C4.46 8.97 4 10.43 4 12c0 4.42 3.58 8 8 8v3l4-4-4-4v3z"/>' },
  { value: 'once', label: '单次播放', icon: '<path fill="currentColor" d="M6 6h2v12H6zm3.5 6l8.5 6V6z"/>' },
  { value: 'manual', label: '手动翻看', icon: '<path fill="currentColor" d="M9 11.24V7.5C9 6.12 10.12 5 11.5 5S14 6.12 14 7.5v3.74c1.21-.81 2-2.18 2-3.74C16 5.01 13.99 3 11.5 3S7 5.01 7 7.5c0 1.56.79 2.93 2 3.74zm9.84 4.63l-4.54-2.26c-.17-.07-.35-.11-.54-.11H13v-6c0-.83-.67-1.5-1.5-1.5S10 6.67 10 7.5v10.74l-3.43-.72c-.08-.01-.15-.03-.24-.03-.31 0-.59.13-.79.33l-.79.8 4.94 4.94c.27.27.65.44 1.06.44h6.79c.75 0 1.33-.55 1.44-1.28l.75-5.27c.01-.07.02-.14.02-.21 0-.59-.34-1.11-.84-1.35z"/>' }
]

// 方法
function showToast(message, type = 'info') {
  toast.value = { show: true, message, type }
  setTimeout(() => {
    toast.value.show = false
  }, 2000)
}

async function fetchDepartments() {
  try {
    const res = await fetch('/api/display/departments')
    const data = await res.json()
    if (data.code === 0) {
      departments.value = data.data
      if (data.data.length > 0 && !currentDepartment.value) {
        currentDepartment.value = data.data[0].id
        await fetchAds(data.data[0].id)
      }
    }
  } catch (e) {
    console.error('获取部门失败:', e)
  }
}

async function fetchAds(departmentId) {
  try {
    const res = await fetch(`/api/display/${departmentId}/ads`)
    const data = await res.json()
    if (data.code === 0) {
      ads.value = data.data.ads
      Object.assign(config.value, data.data.config)
      currentIndex.value = 0
      resetProgress()
      
      if (config.value.auto_play && config.value.play_mode !== 'manual') {
        startPlay()
      }
    }
  } catch (e) {
    console.error('获取广告失败:', e)
  }
}

function switchDepartment(departmentId) {
  if (currentDepartment.value === departmentId) return
  
  currentDepartment.value = departmentId
  stopPlay()
  fetchAds(departmentId)
  
  // 通知 WebSocket 切换部门
  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify({
      type: 'switch_department',
      department_id: departmentId
    }))
  }
  
  showToast(`已切换到 ${departments.value.find(d => d.id === departmentId)?.name}`)
}

function connectWebSocket() {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const wsUrl = `${protocol}//${window.location.host}/api/display/ws?department_id=${currentDepartment.value || 0}`
  
  ws = new WebSocket(wsUrl)
  
  ws.onopen = () => {
    wsConnected.value = true
    console.log('WebSocket 已连接')
  }
  
  ws.onmessage = (event) => {
    const data = JSON.parse(event.data)
    handleWsMessage(data)
  }
  
  ws.onclose = () => {
    wsConnected.value = false
    console.log('WebSocket 已断开，5秒后重连...')
    setTimeout(connectWebSocket, 5000)
  }
  
  ws.onerror = (error) => {
    console.error('WebSocket 错误:', error)
  }
}

function handleWsMessage(data) {
  switch (data.type) {
    case 'config_update':
      if (data.department_id === currentDepartment.value) {
        Object.assign(config.value, data.data)
        showToast('播放配置已更新', 'success')
        
        if (config.value.play_mode === 'manual') {
          stopPlay()
        } else if (config.value.auto_play) {
          startPlay()
        }
      }
      break
    
    case 'ads_update':
      if (data.department_id === currentDepartment.value) {
        ads.value = data.data
        if (currentIndex.value >= ads.value.length) {
          currentIndex.value = 0
        }
        showToast('广告列表已更新', 'success')
      }
      break
    
    case 'departments_update':
      fetchDepartments()
      showToast('部门列表已更新', 'info')
      break
    
    case 'department_switched':
      console.log('部门切换确认:', data.department_id)
      break
    
    case 'pong':
      // 心跳响应
      break
  }
}

function startPlay() {
  if (ads.value.length <= 1 || config.value.play_mode === 'manual') return
  
  isPlaying.value = true
  resetProgress()
  
  playTimer = setInterval(() => {
    nextSlide()
  }, config.value.interval_seconds * 1000)
  
  // 进度条动画
  const step = 100 / (config.value.interval_seconds * 20)
  progressTimer = setInterval(() => {
    progress.value = Math.min(progress.value + step, 100)
  }, 50)
}

function stopPlay() {
  isPlaying.value = false
  clearInterval(playTimer)
  clearInterval(progressTimer)
  playTimer = null
  progressTimer = null
}

function resetProgress() {
  progress.value = 0
}

function togglePlay() {
  if (isPlaying.value) {
    stopPlay()
  } else {
    startPlay()
  }
}

function nextSlide() {
  if (ads.value.length === 0) return
  
  resetProgress()
  
  if (currentIndex.value < ads.value.length - 1) {
    currentIndex.value++
  } else {
    if (config.value.play_mode === 'loop') {
      currentIndex.value = 0
    } else if (config.value.play_mode === 'once') {
      stopPlay()
    }
  }
}

function prevSlide() {
  if (ads.value.length === 0) return
  
  resetProgress()
  
  if (currentIndex.value > 0) {
    currentIndex.value--
  } else {
    currentIndex.value = ads.value.length - 1
  }
}

function goToSlide(index) {
  currentIndex.value = index
  resetProgress()
}

function setPlayMode(mode) {
  config.value.play_mode = mode
  
  if (mode === 'manual') {
    stopPlay()
  } else if (config.value.auto_play) {
    stopPlay()
    startPlay()
  }
  
  showToast(`已切换为${playModeText.value}`)
}

// 心跳
function startHeartbeat() {
  setInterval(() => {
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({ type: 'ping' }))
    }
  }, 30000)
}

// 生命周期
onMounted(async () => {
  await fetchDepartments()
  connectWebSocket()
  startHeartbeat()
})

onUnmounted(() => {
  stopPlay()
  if (ws) {
    ws.close()
  }
})
</script>

<style lang="scss" scoped>
.app-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--bg-primary);
}

// 顶部栏
.header {
  height: 60px;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
  
  .logo {
    display: flex;
    align-items: center;
    gap: 12px;
    
    .logo-icon {
      width: 36px;
      height: 36px;
      color: var(--gold-primary);
    }
    
    .logo-text {
      font-size: 18px;
      font-weight: 600;
      color: var(--gold-primary);
    }
  }
  
  .department-selector {
    display: flex;
    gap: 8px;
    
    .dept-btn {
      padding: 8px 20px;
      border: 1px solid var(--border-color);
      border-radius: 20px;
      background: transparent;
      color: var(--text-secondary);
      font-size: 14px;
      cursor: pointer;
      transition: var(--transition);
      
      &:hover {
        border-color: var(--gold-primary);
        color: var(--gold-primary);
      }
      
      &.active {
        background: var(--gold-primary);
        border-color: var(--gold-primary);
        color: var(--bg-primary);
      }
    }
  }
  
  .connection-status {
    font-size: 12px;
    color: var(--text-muted);
    
    &::before {
      content: '';
      display: inline-block;
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: #f56c6c;
      margin-right: 6px;
    }
    
    &.connected::before {
      background: #67c23a;
    }
  }
}

// 主内容区
.main-content {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  overflow: hidden;
}

.slideshow-container {
  position: relative;
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.slide {
  position: relative;
  max-width: 100%;
  max-height: 100%;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5);
  border: 2px solid var(--border-color);
  animation: slideIn 0.5s ease;
  
  img {
    display: block;
    max-width: 100%;
    max-height: calc(100vh - 200px);
    object-fit: contain;
  }
  
  .slide-title {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    padding: 16px 24px;
    background: linear-gradient(transparent, rgba(0, 0, 0, 0.8));
    color: var(--text-primary);
    font-size: 16px;
  }
  
  // 不同比例样式
  &.ratio-16-9 img {
    aspect-ratio: 16/9;
  }
  
  &.ratio-4-3 img {
    aspect-ratio: 4/3;
  }
  
  &.ratio-1-1 img {
    aspect-ratio: 1/1;
  }
  
  &.ratio-9-16 img {
    aspect-ratio: 9/16;
  }
}

.progress-bar {
  position: absolute;
  bottom: 80px;
  left: 50%;
  transform: translateX(-50%);
  width: 200px;
  height: 4px;
  background: var(--bg-tertiary);
  border-radius: 2px;
  overflow: hidden;
  
  .progress-fill {
    height: 100%;
    background: linear-gradient(90deg, var(--gold-primary), var(--gold-light));
    transition: width 0.05s linear;
  }
}

.indicators {
  position: absolute;
  bottom: 40px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  gap: 8px;
  
  .indicator {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    border: none;
    background: var(--bg-tertiary);
    cursor: pointer;
    transition: var(--transition);
    
    &:hover {
      background: var(--gold-dark);
    }
    
    &.active {
      background: var(--gold-primary);
      transform: scale(1.2);
    }
  }
}

// 空状态
.empty-state {
  text-align: center;
  color: var(--text-muted);
  
  .empty-icon {
    width: 120px;
    height: 120px;
    color: var(--border-color);
    margin-bottom: 24px;
  }
  
  p {
    font-size: 18px;
    color: var(--text-secondary);
    margin-bottom: 8px;
  }
  
  span {
    font-size: 14px;
  }
}

// 控制栏
.controls {
  height: 70px;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: var(--bg-secondary);
  border-top: 1px solid var(--border-color);
  
  .control-group {
    display: flex;
    gap: 12px;
  }
  
  .control-info {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    
    .slide-counter {
      font-size: 16px;
      font-weight: 600;
      color: var(--gold-primary);
    }
    
    .play-mode {
      font-size: 12px;
      color: var(--text-muted);
    }
  }
}

// Toast
.toast {
  position: fixed;
  top: 80px;
  left: 50%;
  transform: translateX(-50%);
  padding: 12px 24px;
  border-radius: 8px;
  font-size: 14px;
  z-index: 1000;
  animation: slideIn 0.3s ease;
  
  &.info {
    background: var(--bg-tertiary);
    border: 1px solid var(--border-color);
    color: var(--text-primary);
  }
  
  &.success {
    background: rgba(103, 194, 58, 0.2);
    border: 1px solid #67c23a;
    color: #67c23a;
  }
}

// 响应式
@media (max-width: 768px) {
  .header {
    padding: 0 16px;
    
    .logo-text {
      display: none;
    }
    
    .department-selector {
      .dept-btn {
        padding: 6px 12px;
        font-size: 12px;
      }
    }
  }
  
  .main-content {
    padding: 16px;
  }
  
  .controls {
    padding: 0 16px;
  }
}
</style>
