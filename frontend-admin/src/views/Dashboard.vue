<template>
  <div class="dashboard">
    <!-- 欢迎横幅 -->
    <div class="welcome-banner">
      <div class="welcome-content">
        <h1>欢迎回来，{{ userStore.user?.username }} 👋</h1>
        <p>今天是 {{ currentDate }}，祝您工作愉快！</p>
      </div>
      <div class="welcome-decoration">
        <div class="deco-circle"></div>
        <div class="deco-circle"></div>
      </div>
    </div>
    
    <!-- 统计卡片 -->
    <div class="stat-cards">
      <div class="stat-card" v-for="(stat, index) in statList" :key="index">
        <div class="stat-icon" :style="{ background: stat.gradient }">
          <el-icon :size="24"><component :is="stat.icon" /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stat.value }}</div>
          <div class="stat-label">{{ stat.label }}</div>
        </div>
        <div class="stat-trend" v-if="stat.trend">
          <el-icon><TrendCharts /></el-icon>
          <span>{{ stat.trend }}</span>
        </div>
      </div>
    </div>
    
    <!-- 快捷操作 -->
    <div class="section-card">
      <div class="section-header">
        <h3>
          <el-icon><Operation /></el-icon>
          快捷操作
        </h3>
      </div>
      <div class="quick-actions">
        <div class="action-item" @click="$router.push('/departments')">
          <div class="action-icon" style="background: linear-gradient(135deg, #D4AF37, #B8962E)">
            <el-icon :size="24"><Plus /></el-icon>
          </div>
          <span class="action-text">新建部门</span>
        </div>
        <div class="action-item" @click="$router.push('/advertisements')">
          <div class="action-icon" style="background: linear-gradient(135deg, #67C23A, #5DAF34)">
            <el-icon :size="24"><Upload /></el-icon>
          </div>
          <span class="action-text">上传广告</span>
        </div>
        <div class="action-item" @click="$router.push('/config')">
          <div class="action-icon" style="background: linear-gradient(135deg, #E6A23C, #CF9236)">
            <el-icon :size="24"><Setting /></el-icon>
          </div>
          <span class="action-text">播放配置</span>
        </div>
        <div class="action-item" @click="openPreview">
          <div class="action-icon" style="background: linear-gradient(135deg, #409EFF, #337ECC)">
            <el-icon :size="24"><Monitor /></el-icon>
          </div>
          <span class="action-text">预览页面</span>
        </div>
      </div>
    </div>
    
    <!-- 部门广告统计 -->
    <div class="section-card">
      <div class="section-header">
        <h3>
          <el-icon><DataLine /></el-icon>
          部门广告统计
        </h3>
      </div>
      <el-table :data="departments" v-loading="loading" class="data-table">
        <el-table-column prop="name" label="部门名称" min-width="120">
          <template #default="{ row }">
            <div class="dept-name">
              <div class="dept-avatar">{{ row.name.charAt(0) }}</div>
              <span>{{ row.name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="code" label="部门代码" min-width="100">
          <template #default="{ row }">
            <code class="code-tag">{{ row.code }}</code>
          </template>
        </el-table-column>
        <el-table-column prop="ad_count" label="广告数量" min-width="100">
          <template #default="{ row }">
            <div class="count-badge">
              <el-icon><Picture /></el-icon>
              <span>{{ row.ad_count }} 个</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="is_active" label="状态" min-width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'info'" effect="dark">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button type="primary" link @click="$router.push('/advertisements')">
              管理广告
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { departmentApi, advertisementApi } from '../api'
import { useUserStore } from '../stores/user'

const router = useRouter()

const userStore = useUserStore()
const loading = ref(false)

const stats = ref({
  departmentCount: 0,
  adCount: 0,
  activeCount: 0
})

const departments = ref([])

const currentDate = computed(() => {
  const now = new Date()
  const options = { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' }
  return now.toLocaleDateString('zh-CN', options)
})

const statList = computed(() => [
  {
    icon: 'OfficeBuilding',
    label: '部门总数',
    value: stats.value.departmentCount,
    gradient: 'linear-gradient(135deg, #D4AF37, #B8962E)',
    trend: '+2 本月'
  },
  {
    icon: 'Picture',
    label: '广告总数',
    value: stats.value.adCount,
    gradient: 'linear-gradient(135deg, #67C23A, #5DAF34)',
    trend: '+5 本周'
  },
  {
    icon: 'View',
    label: '启用广告',
    value: stats.value.activeCount,
    gradient: 'linear-gradient(135deg, #E6A23C, #CF9236)',
    trend: '运行中'
  }
])

async function fetchData() {
  loading.value = true
  try {
    const [deptRes, adRes] = await Promise.all([
      departmentApi.getList({ include_inactive: true }),
      advertisementApi.getList({ include_inactive: true })
    ])
    
    departments.value = deptRes.data
    stats.value.departmentCount = deptRes.data.length
    stats.value.adCount = adRes.data.length
    stats.value.activeCount = adRes.data.filter(ad => ad.is_active).length
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

function openPreview() {
  router.push('/preview')
}

onMounted(fetchData)
</script>

<style lang="scss" scoped>
.dashboard {
  animation: fadeIn 0.4s ease;
}

// 欢迎横幅
.welcome-banner {
  background: linear-gradient(135deg, rgba(212, 175, 55, 0.15), rgba(184, 150, 46, 0.05));
  border: 1px solid rgba(212, 175, 55, 0.2);
  border-radius: 16px;
  padding: 32px;
  margin-bottom: 24px;
  position: relative;
  overflow: hidden;
  
  .welcome-content {
    position: relative;
    z-index: 1;
    
    h1 {
      font-size: 24px;
      font-weight: 700;
      color: var(--text-primary);
      margin-bottom: 8px;
    }
    
    p {
      color: var(--text-secondary);
      font-size: 14px;
    }
  }
  
  .welcome-decoration {
    position: absolute;
    right: 0;
    top: 0;
    bottom: 0;
    width: 300px;
    
    .deco-circle {
      position: absolute;
      border-radius: 50%;
      background: radial-gradient(circle, rgba(212, 175, 55, 0.2) 0%, transparent 70%);
      
      &:first-child {
        width: 200px;
        height: 200px;
        right: -50px;
        top: -50px;
      }
      
      &:last-child {
        width: 150px;
        height: 150px;
        right: 50px;
        bottom: -30px;
      }
    }
  }
}

// 统计卡片
.stat-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.stat-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: 16px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  transition: all 0.3s ease;
  
  &:hover {
    border-color: rgba(212, 175, 55, 0.3);
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.3);
    transform: translateY(-2px);
  }
  
  .stat-icon {
    width: 56px;
    height: 56px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #0D0D0D;
    flex-shrink: 0;
  }
  
  .stat-info {
    flex: 1;
    
    .stat-value {
      font-size: 32px;
      font-weight: 700;
      color: var(--text-primary);
      line-height: 1;
    }
    
    .stat-label {
      font-size: 13px;
      color: var(--text-muted);
      margin-top: 6px;
    }
  }
  
  .stat-trend {
    display: flex;
    align-items: center;
    gap: 4px;
    padding: 4px 10px;
    background: rgba(103, 194, 58, 0.1);
    border-radius: 20px;
    color: #67C23A;
    font-size: 12px;
    font-weight: 500;
  }
}

// 区块卡片
.section-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 24px;
  
  .section-header {
    margin-bottom: 20px;
    
    h3 {
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 16px;
      font-weight: 600;
      color: var(--text-primary);
      
      .el-icon {
        color: var(--gold-primary);
      }
    }
  }
}

// 快捷操作
.quick-actions {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.action-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 24px 16px;
  background: var(--bg-tertiary);
  border: 1px solid var(--border-color);
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  
  &:hover {
    border-color: var(--gold-primary);
    background: rgba(212, 175, 55, 0.05);
    transform: translateY(-4px);
    
    .action-icon {
      transform: scale(1.1);
    }
  }
  
  .action-icon {
    width: 52px;
    height: 52px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
    transition: transform 0.3s ease;
  }
  
  .action-text {
    font-size: 14px;
    font-weight: 500;
    color: var(--text-secondary);
  }
}

// 数据表格
.data-table {
  .dept-name {
    display: flex;
    align-items: center;
    gap: 10px;
    
    .dept-avatar {
      width: 32px;
      height: 32px;
      background: linear-gradient(135deg, #D4AF37, #B8962E);
      border-radius: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #0D0D0D;
      font-weight: 700;
      font-size: 14px;
    }
  }
  
  .code-tag {
    padding: 4px 10px;
    background: var(--bg-tertiary);
    border-radius: 6px;
    font-family: 'Monaco', 'Consolas', monospace;
    font-size: 12px;
    color: var(--gold-primary);
  }
  
  .count-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 12px;
    background: rgba(212, 175, 55, 0.1);
    border-radius: 20px;
    color: var(--gold-primary);
    font-size: 13px;
    font-weight: 500;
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
