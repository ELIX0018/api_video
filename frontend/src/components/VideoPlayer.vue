<template>
  <div class="video-player-modal" @click.self="handleClose">
    <div class="player-container">
      <button class="close-btn" @click="handleClose">×</button>
      
      <div class="video-wrapper">
        <video
          ref="videoRef"
          class="video-element"
          :poster="video.thumbnailUrl"
          controls
          @play="handlePlay"
          @pause="handlePause"
          @ended="handleEnded"
        >
          <source :src="video.videoUrl" type="video/mp4" />
          您的浏览器不支持视频播放
        </video>
      </div>
      
      <div class="video-details">
        <h2 class="video-title">{{ video.title }}</h2>
        
        <div class="meta-info">
          <div v-if="video.date" class="meta-item">
            <span class="meta-label">日期：</span>
            {{ video.date }}
          </div>
          <div v-if="video.fileSizeFormatted" class="meta-item">
            <span class="meta-label">大小：</span>
            {{ video.fileSizeFormatted }}
          </div>
          <div v-if="video.sourceName" class="meta-item">
            <span class="meta-label">来源：</span>
            {{ video.sourceName }}
          </div>
          <div v-if="video.filename" class="meta-item">
            <span class="meta-label">文件名：</span>
            {{ video.filename }}
          </div>
        </div>
        
        <div v-if="video.description" class="description">
          <h4 class="description-title">描述</h4>
          <p>{{ video.description }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'

const props = defineProps({
  video: {
    type: Object,
    required: true
  },
  progressBarColor: {
    type: String,
    default: '#f75f7d'
  }
})

const emit = defineEmits(['close'])

const videoRef = ref(null)

const handleClose = () => {
  emit('close')
}

const handlePlay = () => {
  pauseOtherVideos()
}

const handlePause = () => {}

const handleEnded = () => {}

const pauseOtherVideos = () => {
  const allVideos = document.querySelectorAll('video')
  allVideos.forEach(v => {
    if (v !== videoRef.value) {
      v.pause()
    }
  })
}

const customizeProgressBar = () => {
  if (!videoRef.value) return
  
  const styleId = 'video-player-progress-style'
  let style = document.getElementById(styleId)
  if (!style) {
    style = document.createElement('style')
    style.id = styleId
    document.head.appendChild(style)
  }
  
  style.textContent = `
    .video-element::-webkit-media-controls-panel {
      background-image: linear-gradient(transparent, rgba(0,0,0,0.6)) !important;
    }
    .video-element::-webkit-media-controls-play-button {
      background-size: 30px 30px !important;
    }
    .video-element::-webkit-media-controls-current-time-display,
    .video-element::-webkit-media-controls-time-remaining-display {
      color: #fff !important;
    }
  `
  
  videoRef.value.style.setProperty('--progress-color', props.progressBarColor)
}

watch(() => props.video, async () => {
  await nextTick()
  if (videoRef.value) {
    videoRef.value.load()
    customizeProgressBar()
  }
}, { immediate: true })

onMounted(() => {
  document.body.style.overflow = 'hidden'
  customizeProgressBar()
})

onUnmounted(() => {
  document.body.style.overflow = ''
  const style = document.getElementById('video-player-progress-style')
  if (style) {
    style.remove()
  }
})
</script>

<style scoped>
.video-player-modal {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  padding: 20px;
}

.player-container {
  position: relative;
  width: 100%;
  max-width: 1000px;
  max-height: 90vh;
  background: #1a1a1a;
  border-radius: 12px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.close-btn {
  position: absolute;
  top: 16px;
  right: 16px;
  width: 40px;
  height: 40px;
  background: rgba(0, 0, 0, 0.6);
  color: white;
  border-radius: 50%;
  font-size: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10;
  transition: background 0.2s ease;
}

.close-btn:hover {
  background: rgba(0, 0, 0, 0.8);
}

.video-wrapper {
  position: relative;
  width: 100%;
  background: #000;
}

.video-element {
  width: 100%;
  max-height: 70vh;
  display: block;
  background: #000;
}

.video-details {
  padding: 24px;
  background: #1a1a1a;
  color: #fff;
  max-height: 200px;
  overflow-y: auto;
}

.video-title {
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 16px;
  color: #fff;
}

.meta-info {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  margin-bottom: 16px;
}

.meta-item {
  font-size: 14px;
  color: #909399;
}

.meta-label {
  color: #606266;
}

.description {
  padding-top: 16px;
  border-top: 1px solid #333;
}

.description-title {
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 8px;
  color: #c0c4cc;
}

.description p {
  font-size: 14px;
  color: #909399;
  line-height: 1.6;
}
</style>
