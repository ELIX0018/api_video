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
      
      <div class="video-details-wrapper">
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
          
          <div class="tags-section">
            <div class="section-header">
              <h4 class="section-title">标签</h4>
              <span class="tag-hint">（长按标签可投票）</span>
            </div>
            
            <div class="tags-container">
              <div 
                v-for="tag in tags" 
                :key="tag.id" 
                class="tag-item"
                :class="{ 
                  'tag-approved': tag.upvotes > tag.downvotes,
                  'tag-rejected': tag.downvotes > tag.upvotes
                }"
                @mousedown="startTagLongPress(tag, $event)"
                @mouseup="cancelTagLongPress(tag)"
                @mouseleave="cancelTagLongPress(tag)"
                @touchstart="startTagLongPress(tag, $event)"
                @touchend="cancelTagLongPress(tag)"
                :title="`标签: ${tag.name} | 赞成: ${tag.upvotes} | 反对: ${tag.downvotes}`"
              >
                <span class="tag-name">{{ tag.name }}</span>
                <span class="tag-votes">
                  <span class="vote-up" :class="{ 'my-vote': isMyVote(tag, 'up') }">▲{{ tag.upvotes }}</span>
                  <span class="vote-down" :class="{ 'my-vote': isMyVote(tag, 'down') }">▼{{ tag.downvotes }}</span>
                </span>
              </div>
              
              <div class="add-tag-container">
                <input 
                  v-model="newTagName" 
                  type="text" 
                  class="add-tag-input"
                  placeholder="添加标签..."
                  @keyup.enter="addTag"
                />
                <button class="add-tag-btn" @click="addTag" :disabled="!newTagName.trim()">+</button>
              </div>
            </div>
            
            <div v-if="activeTagForVote" class="vote-modal" @click.stop>
              <div class="vote-modal-content">
                <h4>为标签投票</h4>
                <p class="vote-tag-name">{{ activeTagForVote.name }}</p>
                <div class="vote-buttons">
                  <button 
                    class="vote-btn up" 
                    :class="{ active: isMyVote(activeTagForVote, 'up') }"
                    @click="voteTag(activeTagForVote, 'up')"
                  >
                    <span class="vote-icon">▲</span>
                    <span>赞成 ({{ activeTagForVote.upvotes }})</span>
                  </button>
                  <button 
                    class="vote-btn down" 
                    :class="{ active: isMyVote(activeTagForVote, 'down') }"
                    @click="voteTag(activeTagForVote, 'down')"
                  >
                    <span class="vote-icon">▼</span>
                    <span>反对 ({{ activeTagForVote.downvotes }})</span>
                  </button>
                </div>
                <button class="close-vote-modal" @click="closeVoteModal">取消</button>
              </div>
            </div>
          </div>
        </div>
        
        <div class="comments-section">
          <div class="section-header">
            <h4 class="section-title">评论 ({{ comments.length }})</h4>
          </div>
          
          <div class="add-comment-container">
            <textarea 
              v-model="newComment" 
              class="comment-input"
              placeholder="发表评论..."
              rows="3"
            ></textarea>
            <div class="comment-actions">
              <button class="submit-comment-btn" @click="submitComment" :disabled="!newComment.trim()">
                发表评论
              </button>
            </div>
          </div>
          
          <div class="comments-list" v-if="comments.length > 0">
            <div v-for="comment in comments" :key="comment.id" class="comment-item">
              <div class="comment-header">
                <span class="comment-author">{{ comment.username }}</span>
                <span class="comment-time">{{ formatCommentTime(comment.createdAt) }}</span>
              </div>
              <p class="comment-content">{{ comment.content }}</p>
              <div class="comment-footer">
                <button 
                  class="like-btn" 
                  :class="{ liked: isCommentLiked(comment) }"
                  @click="toggleCommentLike(comment)"
                >
                  <span class="like-icon">❤️</span>
                  <span class="like-count">{{ comment.likes }}</span>
                </button>
              </div>
            </div>
          </div>
          
          <div v-else class="no-comments">
            <p>暂无评论，快来发表第一条评论吧！</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import axios from 'axios'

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

const tags = ref([])
const comments = ref([])
const newTagName = ref('')
const newComment = ref('')
const activeTagForVote = ref(null)
const longPressTimer = ref(null)
const currentUser = ref(null)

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

const formatCommentTime = (isoString) => {
  if (!isoString) return ''
  const date = new Date(isoString)
  const now = new Date()
  const diff = now - date
  
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)} 分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)} 小时前`
  if (diff < 604800000) return `${Math.floor(diff / 86400000)} 天前`
  
  return date.toLocaleDateString('zh-CN')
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

const loadTags = async () => {
  if (!props.video.sourceId || !props.video.id) return
  
  try {
    const response = await axios.get('/api/tags', {
      params: {
        sourceId: props.video.sourceId,
        videoId: props.video.id
      },
      withCredentials: true
    })
    if (response.data.success) {
      tags.value = response.data.tags
    }
  } catch (error) {
    console.error('Failed to load tags:', error)
  }
}

const loadComments = async () => {
  if (!props.video.sourceId || !props.video.id) return
  
  try {
    const response = await axios.get('/api/comments', {
      params: {
        sourceId: props.video.sourceId,
        videoId: props.video.id
      },
      withCredentials: true
    })
    if (response.data.success) {
      comments.value = response.data.comments
    }
  } catch (error) {
    console.error('Failed to load comments:', error)
  }
}

const loadCurrentUser = async () => {
  try {
    const response = await axios.get('/api/user', { withCredentials: true })
    if (response.data.success) {
      currentUser.value = response.data.user
    }
  } catch (error) {
    console.error('Failed to load user:', error)
  }
}

const addTag = async () => {
  if (!newTagName.value.trim() || !props.video.sourceId || !props.video.id) return
  
  try {
    const response = await axios.post('/api/tags', {
      sourceId: props.video.sourceId,
      videoId: props.video.id,
      sourceUrl: props.video.sourceUrl,
      tagName: newTagName.value.trim()
    }, { withCredentials: true })
    
    if (response.data.success) {
      tags.value.push(response.data.tag)
      newTagName.value = ''
    }
  } catch (error) {
    console.error('Failed to add tag:', error)
    alert(error.response?.data?.message || '添加标签失败')
  }
}

const startTagLongPress = (tag, event) => {
  event.preventDefault()
  longPressTimer.value = setTimeout(() => {
    activeTagForVote.value = tag
  }, 500)
}

const cancelTagLongPress = (tag) => {
  if (longPressTimer.value) {
    clearTimeout(longPressTimer.value)
    longPressTimer.value = null
  }
}

const closeVoteModal = () => {
  activeTagForVote.value = null
}

const isMyVote = (tag, voteType) => {
  if (!tag.voters || !currentUser.value) return false
  return tag.voters[currentUser.value.username] === voteType
}

const voteTag = async (tag, voteType) => {
  try {
    const response = await axios.post(`/api/tags/${tag.id}/vote`, {
      voteType: voteType
    }, { withCredentials: true })
    
    if (response.data.success) {
      const index = tags.value.findIndex(t => t.id === tag.id)
      if (index !== -1) {
        tags.value[index] = response.data.tag
        activeTagForVote.value = response.data.tag
      }
    }
  } catch (error) {
    console.error('Failed to vote tag:', error)
  }
}

const submitComment = async () => {
  if (!newComment.value.trim() || !props.video.sourceId || !props.video.id) return
  
  try {
    const response = await axios.post('/api/comments', {
      sourceId: props.video.sourceId,
      videoId: props.video.id,
      sourceUrl: props.video.sourceUrl,
      content: newComment.value.trim()
    }, { withCredentials: true })
    
    if (response.data.success) {
      comments.value.unshift(response.data.comment)
      newComment.value = ''
    }
  } catch (error) {
    console.error('Failed to submit comment:', error)
    alert(error.response?.data?.message || '发表评论失败')
  }
}

const isCommentLiked = (comment) => {
  if (!comment.likedBy || !currentUser.value) return false
  return comment.likedBy.includes(currentUser.value.username)
}

const toggleCommentLike = async (comment) => {
  try {
    const response = await axios.post(`/api/comments/${comment.id}/like`, {}, {
      withCredentials: true
    })
    
    if (response.data.success) {
      const index = comments.value.findIndex(c => c.id === comment.id)
      if (index !== -1) {
        comments.value[index] = response.data.comment
      }
    }
  } catch (error) {
    console.error('Failed to like comment:', error)
  }
}

watch(() => props.video, async () => {
  await nextTick()
  if (videoRef.value) {
    videoRef.value.load()
    isPlaying.value = false
    currentTime.value = 0
    duration.value = 0
  }
  tags.value = []
  comments.value = []
  newTagName.value = ''
  newComment.value = ''
  activeTagForVote.value = null
  
  await loadCurrentUser()
  await loadTags()
  await loadComments()
}, { immediate: true })

onMounted(async () => {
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
  
  await loadCurrentUser()
  await loadTags()
  await loadComments()
})

onUnmounted(() => {
  document.body.style.overflow = ''
  if (hideControlsTimeout) {
    clearTimeout(hideControlsTimeout)
  }
  if (longPressTimer.value) {
    clearTimeout(longPressTimer.value)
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
  max-width: 1200px;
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
  border: none;
  cursor: pointer;
}

.close-btn:hover {
  background: rgba(0, 0, 0, 0.8);
}

.video-wrapper {
  position: relative;
  width: 100%;
  background: #000;
  cursor: pointer;
  flex-shrink: 0;
}

.video-element {
  width: 100%;
  max-height: 50vh;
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

.video-details-wrapper {
  display: grid;
  grid-template-columns: 1fr 350px;
  gap: 24px;
  padding: 24px;
  background: #1a1a1a;
  color: #fff;
  max-height: 40vh;
  overflow-y: auto;
}

.video-details {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.video-title {
  font-size: 20px;
  font-weight: 600;
  margin: 0;
  color: #fff;
}

.meta-info {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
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
  margin: 0;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  margin: 0;
  color: #e4e7ed;
}

.tag-hint {
  font-size: 12px;
  color: #606266;
}

.tags-container {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}

.tag-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  background: #303133;
  border-radius: 16px;
  cursor: pointer;
  transition: all 0.2s ease;
  user-select: none;
}

.tag-item:hover {
  background: #409eff;
}

.tag-approved {
  border-left: 3px solid #67c23a;
}

.tag-rejected {
  border-left: 3px solid #f56c6c;
  opacity: 0.7;
}

.tag-name {
  font-size: 13px;
  color: #e4e7ed;
}

.tag-votes {
  display: flex;
  gap: 4px;
  font-size: 11px;
}

.vote-up {
  color: #67c23a;
}

.vote-down {
  color: #f56c6c;
}

.vote-up.my-vote,
.vote-down.my-vote {
  font-weight: bold;
}

.add-tag-container {
  display: flex;
  align-items: center;
  gap: 6px;
}

.add-tag-input {
  width: 120px;
  padding: 6px 10px;
  background: #303133;
  border: 1px solid #444;
  border-radius: 16px;
  color: #e4e7ed;
  font-size: 13px;
  outline: none;
  transition: border-color 0.2s ease;
}

.add-tag-input:focus {
  border-color: #409eff;
}

.add-tag-input::placeholder {
  color: #606266;
}

.add-tag-btn {
  width: 28px;
  height: 28px;
  border: none;
  border-radius: 50%;
  background: #409eff;
  color: white;
  font-size: 18px;
  cursor: pointer;
  transition: background 0.2s ease;
}

.add-tag-btn:hover:not(:disabled) {
  background: #66b1ff;
}

.add-tag-btn:disabled {
  background: #444;
  cursor: not-allowed;
}

.vote-modal {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10000;
}

.vote-modal-content {
  background: #2a2a2a;
  border-radius: 12px;
  padding: 24px;
  text-align: center;
  min-width: 280px;
}

.vote-modal-content h4 {
  margin: 0 0 8px 0;
  color: #e4e7ed;
}

.vote-tag-name {
  font-size: 18px;
  color: #409eff;
  margin: 0 0 20px 0;
  font-weight: 600;
}

.vote-buttons {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.vote-btn {
  flex: 1;
  padding: 12px 16px;
  border: 2px solid #444;
  border-radius: 8px;
  background: transparent;
  color: #e4e7ed;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.vote-btn:hover {
  border-color: #409eff;
}

.vote-btn.up.active {
  border-color: #67c23a;
  background: rgba(103, 194, 58, 0.1);
}

.vote-btn.down.active {
  border-color: #f56c6c;
  background: rgba(245, 108, 108, 0.1);
}

.vote-icon {
  font-size: 24px;
}

.vote-btn.up .vote-icon {
  color: #67c23a;
}

.vote-btn.down .vote-icon {
  color: #f56c6c;
}

.close-vote-modal {
  padding: 8px 24px;
  border: none;
  border-radius: 6px;
  background: #444;
  color: #e4e7ed;
  cursor: pointer;
  transition: background 0.2s ease;
}

.close-vote-modal:hover {
  background: #555;
}

.comments-section {
  display: flex;
  flex-direction: column;
  gap: 16px;
  border-left: 1px solid #333;
  padding-left: 24px;
}

.add-comment-container {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.comment-input {
  width: 100%;
  padding: 12px;
  background: #303133;
  border: 1px solid #444;
  border-radius: 8px;
  color: #e4e7ed;
  font-size: 14px;
  outline: none;
  resize: none;
  transition: border-color 0.2s ease;
}

.comment-input:focus {
  border-color: #409eff;
}

.comment-input::placeholder {
  color: #606266;
}

.comment-actions {
  display: flex;
  justify-content: flex-end;
}

.submit-comment-btn {
  padding: 8px 20px;
  border: none;
  border-radius: 6px;
  background: #409eff;
  color: white;
  font-size: 14px;
  cursor: pointer;
  transition: background 0.2s ease;
}

.submit-comment-btn:hover:not(:disabled) {
  background: #66b1ff;
}

.submit-comment-btn:disabled {
  background: #444;
  cursor: not-allowed;
}

.comments-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  overflow-y: auto;
}

.comment-item {
  padding: 12px;
  background: #2a2a2a;
  border-radius: 8px;
}

.comment-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.comment-author {
  font-size: 14px;
  font-weight: 600;
  color: #409eff;
}

.comment-time {
  font-size: 12px;
  color: #606266;
}

.comment-content {
  font-size: 14px;
  color: #e4e7ed;
  line-height: 1.5;
  margin: 0 0 10px 0;
}

.comment-footer {
  display: flex;
  justify-content: flex-start;
}

.like-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  border: none;
  border-radius: 4px;
  background: transparent;
  color: #909399;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.like-btn:hover {
  color: #f56c6c;
  background: rgba(245, 108, 108, 0.1);
}

.like-btn.liked {
  color: #f56c6c;
}

.like-icon {
  font-size: 14px;
}

.like-count {
  font-size: 12px;
}

.no-comments {
  text-align: center;
  padding: 40px 20px;
  color: #606266;
}

.no-comments p {
  margin: 0;
  font-size: 14px;
}

:fullscreen .player-container {
  max-width: 100%;
  max-height: 100%;
  height: 100%;
}

:fullscreen .video-element {
  max-height: calc(100vh - 80px);
}

@media (max-width: 900px) {
  .video-details-wrapper {
    grid-template-columns: 1fr;
    max-height: 35vh;
  }
  
  .comments-section {
    border-left: none;
    border-top: 1px solid #333;
    padding-left: 0;
    padding-top: 16px;
  }
}
</style>
