<template>
  <div class="api-manager-page container">
    <div class="page-header">
      <h1 class="page-title">API地址管理</h1>
      <p class="page-subtitle">管理您的视频API地址，系统将从这些地址获取视频列表</p>
    </div>
    
    <div class="card add-form-card">
      <h2 class="card-title">添加新的API地址</h2>
      
      <form @submit.prevent="handleAddApi" class="add-form">
        <div class="form-group">
          <label for="apiName">API名称（可选）</label>
          <input
            v-model="newApi.name"
            type="text"
            id="apiName"
            placeholder="例如：我的视频库"
          />
        </div>
        
        <div class="form-group">
          <label for="apiUrl">API地址</label>
          <input
            v-model="newApi.url"
            type="url"
            id="apiUrl"
            placeholder="例如：http://example.com/api/videos"
            required
          />
        </div>
        
        <button type="submit" class="btn btn-primary" :disabled="adding">
          {{ adding ? '添加中...' : '添加API' }}
        </button>
      </form>
      
      <div v-if="message" :class="['message', messageType]">
        {{ message }}
      </div>
    </div>
    
    <div class="card">
      <h2 class="card-title">已添加的API地址 ({{ apiAddresses.length }})</h2>
      
      <div v-if="loading" class="loading">加载中</div>
      
      <div v-else-if="apiAddresses.length === 0" class="empty-state">
        <p>暂无API地址，请先添加一个API地址</p>
      </div>
      
      <div v-else class="api-list">
        <div v-for="api in apiAddresses" :key="api.id" class="api-item">
          <div class="api-info">
            <div class="api-name">{{ api.name || '未命名API' }}</div>
            <div class="api-url">{{ api.url }}</div>
            <div class="api-date">添加时间：{{ formatDate(api.createdAt) }}</div>
          </div>
          <button 
            class="btn btn-danger delete-btn" 
            @click="handleDeleteApi(api.id, api.name)"
            :disabled="deletingId === api.id"
          >
            {{ deletingId === api.id ? '删除中...' : '删除' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import axios from 'axios'

const apiAddresses = ref([])
const loading = ref(false)
const adding = ref(false)
const deletingId = ref(null)
const message = ref('')
const messageType = ref('')

const newApi = reactive({
  name: '',
  url: ''
})

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const loadApiAddresses = async () => {
  loading.value = true
  try {
    const response = await axios.get('/api/api-addresses', { withCredentials: true })
    if (response.data.success) {
      apiAddresses.value = response.data.api_addresses
    }
  } catch (error) {
    console.error('Failed to load API addresses:', error)
    message.value = '加载API地址失败'
    messageType.value = 'message-error'
  } finally {
    loading.value = false
  }
}

const handleAddApi = async () => {
  if (!newApi.url.trim()) {
    message.value = 'API地址不能为空'
    messageType.value = 'message-error'
    return
  }
  
  adding.value = true
  message.value = ''
  messageType.value = ''
  
  try {
    const response = await axios.post('/api/api-addresses', {
      name: newApi.name.trim() || '未命名API',
      url: newApi.url.trim()
    }, { withCredentials: true })
    
    if (response.data.success) {
      message.value = 'API地址添加成功'
      messageType.value = 'message-success'
      newApi.name = ''
      newApi.url = ''
      await loadApiAddresses()
    } else {
      message.value = response.data.message
      messageType.value = 'message-error'
    }
  } catch (error) {
    message.value = error.response?.data?.message || '添加失败，请稍后重试'
    messageType.value = 'message-error'
  } finally {
    adding.value = false
  }
}

const handleDeleteApi = async (id, name) => {
  if (!confirm(`确定要删除API地址 "${name || '未命名API'}" 吗？`)) {
    return
  }
  
  deletingId.value = id
  message.value = ''
  messageType.value = ''
  
  try {
    const response = await axios.delete(`/api/api-addresses/${id}`, { withCredentials: true })
    
    if (response.data.success) {
      message.value = 'API地址删除成功'
      messageType.value = 'message-success'
      await loadApiAddresses()
    } else {
      message.value = response.data.message
      messageType.value = 'message-error'
    }
  } catch (error) {
    message.value = error.response?.data?.message || '删除失败，请稍后重试'
    messageType.value = 'message-error'
  } finally {
    deletingId.value = null
  }
}

onMounted(() => {
  loadApiAddresses()
})
</script>

<style scoped>
.api-manager-page {
  padding-top: 30px;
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
  margin-bottom: 20px;
  font-weight: 600;
}

.add-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.add-form .form-group {
  margin-bottom: 0;
}

.api-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.api-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
  border: 1px solid #e4e7ed;
}

.api-info {
  flex: 1;
}

.api-name {
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.api-url {
  color: #606266;
  font-size: 14px;
  word-break: break-all;
  margin-bottom: 4px;
}

.api-date {
  color: #909399;
  font-size: 12px;
}

.delete-btn {
  padding: 6px 16px;
  margin-left: 16px;
}

.empty-state {
  text-align: center;
  padding: 40px;
  color: #909399;
}

.add-form-card {
  margin-bottom: 30px;
}
</style>
