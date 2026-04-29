<template>
  <div class="home-page container">
    <div class="page-header">
      <h1 class="page-title">视频列表</h1>
      <p class="page-subtitle">共 {{ videos.length }} 个视频</p>
    </div>
    
    <div v-if="loading" class="loading">正在加载视频...</div>
    
    <div v-else-if="videos.length === 0" class="empty-state">
      <h3>暂无视频</h3>
      <p>请先在 <router-link to="/api-manager" class="link">API管理</router-link> 中添加视频API地址</p>
    </div>
    
    <div v-else class="video-grid">
      <VideoCard
        v-for="video in videos"
        :key="video.id"
        :video="video"
        :progress-bar-color="userStore.settings.progressBarColor"
        @play="handleVideoPlay"
      />
    </div>
    
    <VideoPlayer
      v-if="currentVideo"
      :video="currentVideo"
      :progress-bar-color="userStore.settings.progressBarColor"
      @close="handleClosePlayer"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useUserStore } from '../stores/user'
import VideoCard from '../components/VideoCard.vue'
import VideoPlayer from '../components/VideoPlayer.vue'

const userStore = useUserStore()
const videos = ref([])
const loading = ref(false)
const currentVideo = ref(null)

const loadVideos = async () => {
  loading.value = true
  try {
    const response = await axios.get('/api/videos', { withCredentials: true })
    if (response.data.success) {
      videos.value = response.data.videos
    }
  } catch (error) {
    console.error('Failed to load videos:', error)
  } finally {
    loading.value = false
  }
}

const handleVideoPlay = (video) => {
  currentVideo.value = video
}

const handleClosePlayer = () => {
  currentVideo.value = null
}

onMounted(() => {
  loadVideos()
})
</script>

<style scoped>
.home-page {
  padding-top: 30px;
  padding-bottom: 30px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.page-title {
  font-size: 28px;
  color: #303133;
}

.page-subtitle {
  color: #909399;
  font-size: 14px;
}

.video-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 24px;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #909399;
}

.empty-state h3 {
  margin-bottom: 16px;
  color: #606266;
}

.link {
  color: #409eff;
  font-weight: 500;
}

.link:hover {
  color: #66b1ff;
}
</style>
