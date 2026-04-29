<template>
  <div class="video-player-modal" @click.self="handleClose">
    <div class="player-container">
      <button class="close-btn" @click="handleClose">×</button>
      
      <div class="video-wrapper" @mouseenter="showControls = true" @mouseleave="handleMouseLeave">
        <video
          ref="videoRef"
          class="video-element"
          :poster="video.thumbnailUrl"
          @click="togglePlay"
          @timeupdate="onTimeUpdate"
          @loadedmetadata="onLoadedMetadata"
          @play="onPlay"
          @pause="onPause"
          @ended="onEnded"
          @volumechange="onVolumeChange"
        >
          <source :src="video.videoUrl" type="video/mp4" />
          您的浏览器不支持视频播放
        </video>
        
        <div 
          class="play-overlay" 
          v-show="!isPlaying && !isSeeking"
          @click="togglePlay"
        >
          <div class="play-icon">▶</div>
        </div>
        
        <div 
          class="controls-overlay" 
          :class="{ 'controls-visible': showControls || !isPlaying }"
        >
          <div class="progress-container" @click="handleProgressClick">
            <div class="progress-bar">
              <div 
                class="progress-buffered"
                :style="{ width: bufferedPercent + '%' }"
              ></div>
              <div 
                class="progress-fill"
                :style="{ width: progressPercent + '%', backgroundColor: progressBarColor }"
              ></div>
            </div>
            <div 
              class="progress-thumb"
              :style="{ left: progressPercent + '%', backgroundColor: progressBarColor }"
              v-show="showControls || hoveringProgress"
            ></div>
          </div>
          
          <div class="controls-bar">
            <div class="controls-left">
              <button class="control-btn play-btn" @click="togglePlay">
                {{ isPlaying ? '⏸' : '▶' }}
              </button>
              
              <div class="volume-control">
                <button class="control-btn volume-btn" @click="toggleMute">
                  {{ isMuted || volume === 0 ? '🔇' : volume < 0.5 ? '🔉' : '🔊' }}
                </button>
                <div class="volume-slider-container" v-show="showVolumeSlider">
                  <input 
                    type="range" 
                    class="volume-slider"
                    min="0" 
                    max="1" 
                    step="0.01"
                    :value="volume"
                    @input="handleVolumeChange"
                  />
                </div>
              </div>
              
              <div class="time-display">
                <span class="current-time">{{ formatTime(currentTime) }}</span>
                <span class="time-separator">/</span>
                <span class="duration">{{ formatTime(duration) }}</span>
              </div>
            </div>
            
            <div class="controls-right">
              <button class="control-btn fullscreen-btn" @click="toggleFullscreen">
                ⛶
              </button>
            </div>
          </div>
        </div>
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
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'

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
const isPlaying = ref(false)
const currentTime = ref(0)
const duration = ref(0)
const volume = ref(1)
const isMuted = ref(false)
const showControls = ref(false)
const showVolumeSlider = ref(false)
const hoveringProgress = ref(false)
const isSeeking = ref(false)
const bufferedPercent = ref(0)

let hideControlsTimeout = null

const progressPercent = computed(() => {
  if (duration.value === 0) return 0
  return (currentTime.value / duration.value) * 100
})

const handleClose = () => {
  emit('close')
}

const togglePlay = () => {
  if (videoRef.value) {
    if (isPlaying.value) {
      videoRef.value.pause()
    } else {
      videoRef.value.play()
    }
  }
}

const onTimeUpdate = () => {
  if (videoRef.value) {
    currentTime.value = videoRef.value.currentTime
  }
}

const onLoadedMetadata = () => {
  if (videoRef.value) {
    duration.value = videoRef.value.duration
  }
}

const onPlay = () => {
  isPlaying.value = true
  pauseOtherVideos()
}

const onPause = () => {
  isPlaying.value = false
}

const onEnded = () => {
  isPlaying.value = false
}

const onVolumeChange = () => {
  if (videoRef.value) {
    volume.value = videoRef.value.volume
    isMuted.value = videoRef.value.muted
  }
}

const pauseOtherVideos = () => {
  const allVideos = document.querySelectorAll('video')
  allVideos.forEach(v => {
    if (v !== videoRef.value) {
      v.pause()
    }
  })
}

const handleProgressClick = (event) => {
  if (!videoRef.value || duration.value === 0) return
  
  const rect = event.currentTarget.getBoundingClientRect()
  const clickX = event.clientX - rect.left
  const width = rect.width
  const percent = clickX / width
  
  videoRef.value.currentTime = percent * duration.value
  isSeeking.value = true
  setTimeout(() => {
    isSeeking.value = false
  }, 100)
}

const handleVolumeChange = (event) => {
  if (videoRef.value) {
    const newVolume = parseFloat(event.target.value)
    videoRef.value.volume = newVolume
    videoRef.value.muted = newVolume === 0
  }
}

const toggleMute = () => {
  if (videoRef.value) {
    videoRef.value.muted = !videoRef.value.muted
  }
}

const toggleFullscreen = () => {
  const playerContainer = document.querySelector('.player-container')
  if (!playerContainer) return
  
  if (!document.fullscreenElement) {
    playerContainer.requestFullscreen().catch(err => {
      console.log('全屏请求失败:', err)
    })
  } else {
    document.exitFullscreen()
  }
}

const formatTime = (seconds) => {
  if (isNaN(seconds) || seconds === Infinity) return '00:00'
  
  const hrs = Math.floor(seconds / 3600)
  const mins = Math.floor((seconds % 3600) / 60)
  const secs = Math.floor(seconds % 60)
  
  if (hrs > 0) {
    return `${hrs}:${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
  }
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
}

const handleMouseLeave = () => {
  showControls.value = false
  showVolumeSlider.value = false
}

const resetHideControlsTimeout = () => {
  if (hideControlsTimeout) {
    clearTimeout(hideControlsTimeout)
  }
  hideControlsTimeout = setTimeout(() => {
    if (isPlaying.value) {
      showControls.value = false
    }
  }, 3000)
}

watch(() => props.video, async () => {
  await nextTick()
  if (videoRef.value) {
    videoRef.value.load()
    isPlaying.value = false
    currentTime.value = 0
    duration.value = 0
  }
}, { immediate: true })

onMounted(() => {
  document.body.style.overflow = 'hidden'
  
  const updateBuffered = () => {
    if (videoRef.value && videoRef.value.buffered.length > 0) {
      const bufferedEnd = videoRef.value.buffered.end(videoRef.value.buffered.length - 1)
      bufferedPercent.value = (bufferedEnd / videoRef.value.duration) * 100
    }
  }
  
  const video = videoRef.value
  if (video) {
    video.addEventListener('progress', updateBuffered)
  }
  
  const playerWrapper = document.querySelector('.video-wrapper')
  if (playerWrapper) {
    playerWrapper.addEventListener('mousemove', () => {
      showControls.value = true
      resetHideControlsTimeout()
    })
  }
})

onUnmounted(() => {
  document.body.style.overflow = ''
  if (hideControlsTimeout) {
    clearTimeout(hideControlsTimeout)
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
  background: rgba(0, 0, 0, 0.92);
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
  z-index: 100;
  transition: background 0.2s ease;
}

.close-btn:hover {
  background: rgba(0, 0, 0, 0.8);
}

.video-wrapper {
  position: relative;
  width: 100%;
  background: #000;
  cursor: pointer;
}

.video-element {
  width: 100%;
  max-height: 70vh;
  display: block;
  background: #000;
  object-fit: contain;
}

.play-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.3);
  pointer-events: none;
}

.play-icon {
  width: 80px;
  height: 80px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  color: #333;
  padding-left: 8px;
  pointer-events: auto;
  cursor: pointer;
  transition: transform 0.2s ease, background 0.2s ease;
}

.play-icon:hover {
  transform: scale(1.1);
  background: white;
}

.controls-overlay {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: linear-gradient(transparent, rgba(0, 0, 0, 0.8));
  padding: 40px 16px 16px;
  opacity: 0;
  transition: opacity 0.3s ease;
  pointer-events: none;
}

.controls-visible {
  opacity: 1;
  pointer-events: auto;
}

.progress-container {
  position: relative;
  height: 8px;
  margin-bottom: 12px;
  cursor: pointer;
  display: flex;
  align-items: center;
}

.progress-bar {
  position: relative;
  width: 100%;
  height: 4px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 2px;
  overflow: hidden;
  transition: height 0.2s ease;
}

.progress-container:hover .progress-bar {
  height: 6px;
}

.progress-buffered {
  position: absolute;
  top: 0;
  left: 0;
  height: 100%;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 2px;
}

.progress-fill {
  position: absolute;
  top: 0;
  left: 0;
  height: 100%;
  border-radius: 2px;
  transition: background-color 0.3s ease;
}

.progress-thumb {
  position: absolute;
  top: 50%;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  transform: translate(-50%, -50%);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
  transition: transform 0.1s ease;
}

.progress-container:hover .progress-thumb {
  transform: translate(-50%, -50%) scale(1.2);
}

.controls-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.controls-left,
.controls-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.control-btn {
  width: 36px;
  height: 36px;
  background: transparent;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background 0.2s ease;
}

.control-btn:hover {
  background: rgba(255, 255, 255, 0.1);
}

.play-btn {
  font-size: 20px;
}

.volume-control {
  position: relative;
  display: flex;
  align-items: center;
}

.volume-slider-container {
  position: absolute;
  left: 100%;
  margin-left: 8px;
  background: rgba(0, 0, 0, 0.8);
  padding: 8px 12px;
  border-radius: 4px;
}

.volume-slider {
  width: 80px;
  height: 4px;
  -webkit-appearance: none;
  appearance: none;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 2px;
  cursor: pointer;
}

.volume-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 12px;
  height: 12px;
  background: white;
  border-radius: 50%;
  cursor: pointer;
}

.volume-slider::-moz-range-thumb {
  width: 12px;
  height: 12px;
  background: white;
  border-radius: 50%;
  cursor: pointer;
  border: none;
}

.time-display {
  color: white;
  font-size: 13px;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  margin-left: 8px;
}

.time-separator {
  margin: 0 4px;
  color: rgba(255, 255, 255, 0.6);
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

:fullscreen .player-container {
  max-width: 100%;
  max-height: 100%;
  height: 100%;
}

:fullscreen .video-element {
  max-height: calc(100vh - 80px);
}
</style>
