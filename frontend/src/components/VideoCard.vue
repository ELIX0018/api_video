<template>
  <div class="video-card" @click="handleClick">
    <div class="video-thumbnail">
      <img 
        v-if="video.thumbnailUrl" 
        :src="video.thumbnailUrl" 
        :alt="video.title"
        @error="handleImageError"
      />
      <div v-else class="thumbnail-placeholder">
        <span class="placeholder-icon">🎬</span>
      </div>
      <div class="play-overlay">
        <span class="play-button">▶</span>
      </div>
      <div v-if="video.fileSizeFormatted" class="file-size">
        {{ video.fileSizeFormatted }}
      </div>
    </div>
    <div class="video-info">
      <h3 class="video-title" :title="video.title">{{ video.title }}</h3>
      <div class="video-meta">
        <span v-if="video.date" class="meta-item">{{ video.date }}</span>
        <span v-if="video.sourceName" class="meta-item source">
          来源: {{ video.sourceName }}
        </span>
      </div>
      <div v-if="video.tags && video.tags.length > 0" class="video-tags">
        <span 
          v-for="tag in video.tags.slice(0, 3)" 
          :key="tag.id" 
          class="video-tag"
          :title="`${tag.name} (赞成: ${tag.upvotes}, 反对: ${tag.downvotes})`"
        >
          {{ tag.name }}
        </span>
        <span v-if="video.tags.length > 3" class="more-tags">
          +{{ video.tags.length - 3 }}
        </span>
      </div>
    </div>
  </div>
</template>

<script setup>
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

const emit = defineEmits(['play'])

const handleClick = () => {
  emit('play', props.video)
}

const handleImageError = (e) => {
  const target = e.target
  const parent = target.parentElement
  target.style.display = 'none'
  
  let placeholder = parent.querySelector('.thumbnail-placeholder')
  if (!placeholder) {
    placeholder = document.createElement('div')
    placeholder.className = 'thumbnail-placeholder'
    placeholder.innerHTML = '<span class="placeholder-icon">🎬</span>'
    parent.insertBefore(placeholder, target)
  }
  placeholder.style.display = 'flex'
}
</script>

<style scoped>
.video-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.video-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.video-thumbnail {
  position: relative;
  width: 100%;
  padding-top: 56.25%;
  background: #f0f0f0;
  overflow: hidden;
}

.video-thumbnail img {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.thumbnail-placeholder {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.placeholder-icon {
  font-size: 48px;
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
  opacity: 0;
  transition: opacity 0.2s ease;
}

.video-card:hover .play-overlay {
  opacity: 1;
}

.play-button {
  width: 60px;
  height: 60px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: #333;
  padding-left: 6px;
}

.file-size {
  position: absolute;
  bottom: 8px;
  right: 8px;
  background: rgba(0, 0, 0, 0.7);
  color: white;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}

.video-info {
  padding: 16px;
}

.video-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.video-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.meta-item {
  font-size: 12px;
  color: #909399;
}

.meta-item.source {
  background: #f0f2f5;
  padding: 2px 8px;
  border-radius: 4px;
}

.video-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #f0f2f5;
}

.video-tag {
  font-size: 11px;
  color: #606266;
  background: #f5f7fa;
  padding: 3px 10px;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.video-tag:hover {
  background: #e4e7ed;
  color: #409eff;
}

.more-tags {
  font-size: 11px;
  color: #909399;
  padding: 3px 6px;
}
</style>
