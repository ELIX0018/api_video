<template>
  <div class="settings-page container">
    <div class="page-header">
      <h1 class="page-title">设置</h1>
      <p class="page-subtitle">自定义播放器和应用的外观</p>
    </div>
    
    <div class="card">
      <h2 class="card-title">播放器设置</h2>
      
      <div class="setting-item">
        <div class="setting-info">
          <h3 class="setting-name">进度条颜色</h3>
          <p class="setting-description">自定义视频播放进度条的颜色</p>
        </div>
        <div class="setting-control">
          <input
            type="color"
            v-model="localSettings.progressBarColor"
            class="color-picker"
            @input="handleColorChange"
            @change="saveSettings"
          />
          <span class="color-value">{{ localSettings.progressBarColor }}</span>
        </div>
      </div>
      
      <div class="setting-item">
        <div class="setting-info">
          <h3 class="setting-name">预设颜色</h3>
          <p class="setting-description">快速选择常用的颜色</p>
        </div>
        <div class="preset-colors">
          <button
            v-for="color in presetColors"
            :key="color.value"
            class="preset-color"
            :style="{ backgroundColor: color.value }"
            :class="{ active: localSettings.progressBarColor === color.value }"
            @click="selectPresetColor(color.value)"
          >
            <span v-if="localSettings.progressBarColor === color.value" class="check-mark">✓</span>
          </button>
        </div>
      </div>
      
      <div v-if="message" :class="['message', messageType]">
        {{ message }}
      </div>
    </div>
    
    <div class="card">
      <h2 class="card-title">预览</h2>
      <div class="preview-container">
        <div class="progress-bar-preview">
          <div 
            class="progress-bar-fill"
            :style="{ backgroundColor: localSettings.progressBarColor, width: '65%' }"
          ></div>
        </div>
        <p class="preview-label">预览效果 (65% 进度)</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, watch, onMounted } from 'vue'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()

const localSettings = reactive({
  progressBarColor: '#f75f7d'
})

const message = ref('')
const messageType = ref('')

const presetColors = [
  { name: '粉色', value: '#f75f7d' },
  { name: '红色', value: '#ff4d4f' },
  { name: '橙色', value: '#fa8c16' },
  { name: '蓝色', value: '#1890ff' },
  { name: '青色', value: '#13c2c2' },
  { name: '绿色', value: '#52c41a' },
  { name: '紫色', value: '#722ed1' },
  { name: '黑色', value: '#000000' }
]

const saveSettings = async () => {
  message.value = ''
  messageType.value = ''
  
  try {
    const result = await userStore.updateSettings({
      progressBarColor: localSettings.progressBarColor
    })
    
    if (result.success) {
      message.value = '设置已保存'
      messageType.value = 'message-success'
      setTimeout(() => {
        message.value = ''
      }, 3000)
    } else {
      message.value = result.message || '保存失败'
      messageType.value = 'message-error'
    }
  } catch (error) {
    message.value = error.response?.data?.message || '保存失败，请稍后重试'
    messageType.value = 'message-error'
  }
}

const selectPresetColor = (color) => {
  localSettings.progressBarColor = color
  saveSettings()
}

const handleColorChange = () => {
  message.value = ''
  messageType.value = ''
  saveSettings()
}

watch(() => userStore.settings, (newSettings) => {
  if (newSettings.progressBarColor) {
    localSettings.progressBarColor = newSettings.progressBarColor
  }
}, { deep: true, immediate: true })

onMounted(() => {
  if (userStore.settings.progressBarColor) {
    localSettings.progressBarColor = userStore.settings.progressBarColor
  }
})
</script>

<style scoped>
.settings-page {
  padding-top: 30px;
  padding-bottom: 30px;
}

.page-header {
  margin-bottom: 30px;
}

.page-title {
  font-size: 28px;
  color: #303133;
  margin-bottom: 8px;
}

.page-subtitle {
  color: #909399;
  font-size: 14px;
}

.card-title {
  font-size: 18px;
  color: #303133;
  margin-bottom: 24px;
  font-weight: 600;
}

.setting-item {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 20px 0;
  border-bottom: 1px solid #e4e7ed;
}

.setting-item:last-of-type {
  border-bottom: none;
}

.setting-info {
  flex: 1;
  padding-right: 20px;
}

.setting-name {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.setting-description {
  font-size: 14px;
  color: #909399;
}

.setting-control {
  display: flex;
  align-items: center;
  gap: 12px;
}

.color-picker {
  width: 50px;
  height: 50px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  padding: 0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.color-picker::-webkit-color-swatch-wrapper {
  padding: 0;
}

.color-picker::-webkit-color-swatch {
  border: none;
  border-radius: 8px;
}

.color-value {
  font-size: 14px;
  color: #606266;
  font-family: monospace;
  background: #f5f7fa;
  padding: 6px 12px;
  border-radius: 4px;
}

.preset-colors {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.preset-color {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  border: 2px solid transparent;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.preset-color:hover {
  transform: scale(1.1);
}

.preset-color.active {
  border-color: #303133;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}

.check-mark {
  color: white;
  font-size: 16px;
  font-weight: bold;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.5);
}

.preview-container {
  text-align: center;
  padding: 20px 0;
}

.progress-bar-preview {
  width: 100%;
  height: 8px;
  background: #e4e7ed;
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 12px;
}

.progress-bar-fill {
  height: 100%;
  border-radius: 4px;
  transition: background-color 0.3s ease;
}

.preview-label {
  font-size: 14px;
  color: #909399;
}
</style>
