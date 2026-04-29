<template>
  <header class="header">
    <div class="container header-content">
      <router-link to="/" class="logo">
        🎬 在线视频播放器
      </router-link>
      
      <nav class="nav">
        <router-link to="/" class="nav-link" active-class="active">
          首页
        </router-link>
        <router-link to="/api-manager" class="nav-link" active-class="active">
          API管理
        </router-link>
        <router-link to="/settings" class="nav-link" active-class="active">
          设置
        </router-link>
      </nav>
      
      <div class="user-section">
        <span class="username">{{ userStore.user?.username }}</span>
        <button class="btn btn-default logout-btn" @click="handleLogout">
          退出
        </button>
      </div>
    </div>
  </header>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
const router = useRouter()

const handleLogout = async () => {
  await userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 15px 20px;
}

.logo {
  font-size: 20px;
  font-weight: 600;
  color: white;
}

.nav {
  display: flex;
  gap: 30px;
}

.nav-link {
  color: rgba(255, 255, 255, 0.8);
  font-weight: 500;
  transition: color 0.2s ease;
}

.nav-link:hover {
  color: white;
}

.nav-link.active {
  color: white;
  position: relative;
}

.nav-link.active::after {
  content: '';
  position: absolute;
  bottom: -5px;
  left: 0;
  right: 0;
  height: 2px;
  background: white;
  border-radius: 1px;
}

.user-section {
  display: flex;
  align-items: center;
  gap: 15px;
}

.username {
  font-weight: 500;
}

.logout-btn {
  background: rgba(255, 255, 255, 0.2);
  border: none;
  color: white;
  padding: 6px 16px;
}

.logout-btn:hover {
  background: rgba(255, 255, 255, 0.3);
  color: white;
}
</style>
