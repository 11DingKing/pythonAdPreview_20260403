<template>
  <el-container class="main-layout">
    <!-- 侧边栏 -->
    <el-aside width="240px" class="sidebar">
      <!-- Logo -->
      <div class="logo">
        <div class="logo-icon">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <rect x="3" y="3" width="7" height="7" rx="1" fill="currentColor"/>
            <rect x="14" y="3" width="7" height="7" rx="1" fill="currentColor" opacity="0.7"/>
            <rect x="3" y="14" width="7" height="7" rx="1" fill="currentColor" opacity="0.7"/>
            <rect x="14" y="14" width="7" height="7" rx="1" fill="currentColor" opacity="0.4"/>
          </svg>
        </div>
        <div class="logo-text">
          <span class="title">广告管理</span>
          <span class="subtitle">AD Manager</span>
        </div>
      </div>
      
      <!-- 导航菜单 -->
      <nav class="nav-menu">
        <router-link 
          v-for="item in menuItems" 
          :key="item.path"
          :to="item.path" 
          class="nav-item"
          :class="{ active: route.path === item.path }"
        >
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.title }}</span>
        </router-link>
      </nav>
      
      <!-- 底部预览入口 -->
      <div class="sidebar-footer">
        <button class="preview-btn" @click="openPreview">
          <el-icon><Monitor /></el-icon>
          <span>打开预览页面</span>
          <el-icon class="arrow"><ArrowRight /></el-icon>
        </button>
      </div>
    </el-aside>
    
    <!-- 主内容区 -->
    <el-container class="main-container">
      <!-- 顶部栏 -->
      <el-header class="header">
        <div class="header-left">
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/dashboard' }">
              <el-icon><HomeFilled /></el-icon>
              <span>首页</span>
            </el-breadcrumb-item>
            <el-breadcrumb-item>{{ currentTitle }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        
        <div class="header-right">
          <!-- 系统状态 -->
          <div class="system-status">
            <span class="status-dot"></span>
            <span class="status-text">系统运行中</span>
          </div>
          
          <!-- 用户信息 -->
          <el-dropdown @command="handleCommand" trigger="click">
            <div class="user-info">
              <el-avatar :size="36" class="user-avatar">
                {{ userStore.user?.username?.charAt(0)?.toUpperCase() }}
              </el-avatar>
              <div class="user-detail">
                <span class="username">{{ userStore.user?.username }}</span>
                <span class="role">管理员</span>
              </div>
              <el-icon class="dropdown-icon"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="logout">
                  <el-icon><SwitchButton /></el-icon>
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      
      <!-- 内容区 -->
      <el-main class="main-content">
        <transition name="fade" mode="out-in">
          <router-view />
        </transition>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { authApi } from '../api'
import { ElMessage } from 'element-plus'
import { DataAnalysis, OfficeBuilding, Picture, Setting } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const menuItems = [
  { path: '/dashboard', title: '仪表盘', icon: 'DataAnalysis' },
  { path: '/departments', title: '部门管理', icon: 'OfficeBuilding' },
  { path: '/advertisements', title: '广告管理', icon: 'Picture' },
  { path: '/config', title: '播放配置', icon: 'Setting' }
]

const titleMap = {
  '/dashboard': '仪表盘',
  '/departments': '部门管理',
  '/advertisements': '广告管理',
  '/config': '播放配置',
  '/preview': '预览页面'
}

const currentTitle = computed(() => titleMap[route.path] || '')

function openPreview() {
  router.push('/preview')
}

async function handleCommand(command) {
  if (command === 'logout') {
    try {
      await authApi.logout()
    } catch (e) {}
    userStore.logout()
    router.push('/login')
    ElMessage({ message: '已安全退出登录', type: 'success', duration: 2000 })
  }
}
</script>

<style lang="scss" scoped>
.main-layout {
  height: 100vh;
  background: #0D0D0D;
}

// 侧边栏
.sidebar {
  background: linear-gradient(180deg, #1A1A1A 0%, #0D0D0D 100%);
  border-right: 1px solid #333333;
  display: flex;
  flex-direction: column;
  
  // Logo
  .logo {
    height: 72px;
    display: flex;
    align-items: center;
    padding: 0 20px;
    gap: 12px;
    border-bottom: 1px solid #333333;
    
    .logo-icon {
      width: 42px;
      height: 42px;
      background: linear-gradient(135deg, #D4AF37, #B8962E);
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      box-shadow: 0 4px 15px rgba(212, 175, 55, 0.3);
      
      svg {
        width: 24px;
        height: 24px;
        color: #0D0D0D;
      }
    }
    
    .logo-text {
      display: flex;
      flex-direction: column;
      
      .title {
        font-size: 17px;
        font-weight: 700;
        color: #FFFFFF;
        letter-spacing: 1px;
      }
      
      .subtitle {
        font-size: 11px;
        color: #D4AF37;
        text-transform: uppercase;
        letter-spacing: 2px;
        font-weight: 500;
      }
    }
  }
  
  // 导航菜单
  .nav-menu {
    flex: 1;
    padding: 20px 12px;
    display: flex;
    flex-direction: column;
    gap: 6px;
    
    .nav-item {
      display: flex;
      align-items: center;
      gap: 12px;
      height: 48px;
      padding: 0 16px;
      border-radius: 10px;
      color: #CCCCCC;
      text-decoration: none;
      font-size: 14px;
      font-weight: 500;
      transition: all 0.3s ease;
      position: relative;
      
      .el-icon {
        font-size: 18px;
      }
      
      &:hover {
        background: rgba(212, 175, 55, 0.1);
        color: #D4AF37;
      }
      
      &.active {
        background: linear-gradient(135deg, rgba(212, 175, 55, 0.2), rgba(184, 150, 46, 0.1));
        color: #D4AF37;
        
        &::before {
          content: '';
          position: absolute;
          left: 0;
          top: 50%;
          transform: translateY(-50%);
          width: 3px;
          height: 24px;
          background: linear-gradient(180deg, #D4AF37, #B8962E);
          border-radius: 0 2px 2px 0;
        }
      }
    }
  }
  
  // 底部预览按钮
  .sidebar-footer {
    padding: 16px;
    border-top: 1px solid #333333;
    
    .preview-btn {
      width: 100%;
      height: 46px;
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 0 16px;
      background: rgba(212, 175, 55, 0.1);
      border: 1px dashed rgba(212, 175, 55, 0.4);
      border-radius: 10px;
      color: #D4AF37;
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.3s ease;
      
      .arrow {
        margin-left: auto;
        font-size: 12px;
        transition: transform 0.3s ease;
      }
      
      &:hover {
        background: rgba(212, 175, 55, 0.15);
        border-color: #D4AF37;
        box-shadow: 0 0 20px rgba(212, 175, 55, 0.2);
        
        .arrow {
          transform: translateX(4px);
        }
      }
    }
  }
}

// 主容器
.main-container {
  background: #0D0D0D;
}

// 顶部栏
.header {
  height: 64px;
  background: #1A1A1A;
  border-bottom: 1px solid #333333;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  
  .header-left {
    :deep(.el-breadcrumb) {
      .el-breadcrumb__item {
        .el-breadcrumb__inner {
          display: flex;
          align-items: center;
          gap: 6px;
          color: #888888;
          
          &:hover {
            color: #D4AF37;
          }
        }
        
        &:last-child .el-breadcrumb__inner {
          color: #CCCCCC;
        }
      }
      
      .el-breadcrumb__separator {
        color: #555555;
      }
    }
  }
  
  .header-right {
    display: flex;
    align-items: center;
    gap: 24px;
    
    // 系统状态
    .system-status {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 8px 16px;
      background: rgba(103, 194, 58, 0.1);
      border: 1px solid rgba(103, 194, 58, 0.2);
      border-radius: 20px;
      
      .status-dot {
        width: 8px;
        height: 8px;
        background: #67C23A;
        border-radius: 50%;
        animation: pulse 2s ease-in-out infinite;
      }
      
      .status-text {
        font-size: 12px;
        color: #67C23A;
        font-weight: 500;
      }
    }
    
    // 用户信息
    .user-info {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 6px 14px 6px 6px;
      background: #252525;
      border: 1px solid #333333;
      border-radius: 30px;
      cursor: pointer;
      transition: all 0.3s ease;
      
      &:hover {
        background: rgba(212, 175, 55, 0.1);
        border-color: rgba(212, 175, 55, 0.3);
      }
      
      .user-avatar {
        background: linear-gradient(135deg, #D4AF37, #B8962E);
        color: #0D0D0D;
        font-weight: 700;
        font-size: 14px;
      }
      
      .user-detail {
        display: flex;
        flex-direction: column;
        
        .username {
          font-size: 13px;
          font-weight: 600;
          color: #FFFFFF;
        }
        
        .role {
          font-size: 11px;
          color: #D4AF37;
        }
      }
      
      .dropdown-icon {
        color: #888888;
        font-size: 12px;
      }
    }
  }
}

// 内容区
.main-content {
  background: #0D0D0D;
  padding: 24px;
  overflow-y: auto;
}

// 脉冲动画
@keyframes pulse {
  0%, 100% {
    opacity: 1;
    transform: scale(1);
  }
  50% {
    opacity: 0.6;
    transform: scale(1.1);
  }
}

// 页面过渡
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(10px);
}
</style>
