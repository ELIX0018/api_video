<template>
  <div class="register-page">
    <div class="register-card">
      <h1 class="page-title">注册</h1>
      
      <form @submit.prevent="handleRegister">
        <div class="form-group">
          <label for="username">用户名</label>
          <input
            v-model="formData.username"
            type="text"
            id="username"
            placeholder="请输入用户名"
            required
          />
        </div>
        
        <div class="form-group">
          <label for="password">密码</label>
          <input
            v-model="formData.password"
            type="password"
            id="password"
            placeholder="请输入密码"
            required
          />
        </div>
        
        <div class="form-group">
          <label for="confirmPassword">确认密码</label>
          <input
            v-model="formData.confirmPassword"
            type="password"
            id="confirmPassword"
            placeholder="请再次输入密码"
            required
          />
        </div>
        
        <div v-if="message" :class="['message', messageType]">
          {{ message }}
        </div>
        
        <button type="submit" class="btn btn-primary btn-block" :disabled="loading">
          {{ loading ? '注册中...' : '注册' }}
        </button>
      </form>
      
      <div class="link-section">
        已有账号？
        <router-link to="/login" class="link">立即登录</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()

const formData = reactive({
  username: '',
  password: '',
  confirmPassword: ''
})

const loading = ref(false)
const message = ref('')
const messageType = ref('')

const handleRegister = async () => {
  if (formData.password !== formData.confirmPassword) {
    message.value = '两次输入的密码不一致'
    messageType.value = 'message-error'
    return
  }
  
  loading.value = true
  message.value = ''
  messageType.value = ''
  
  try {
    const result = await userStore.register(formData.username, formData.password)
    
    if (result.success) {
      message.value = '注册成功，正在跳转登录...'
      messageType.value = 'message-success'
      setTimeout(() => {
        router.push('/login')
      }, 1000)
    } else {
      message.value = result.message
      messageType.value = 'message-error'
    }
  } catch (error) {
    message.value = error.response?.data?.message || '注册失败，请稍后重试'
    messageType.value = 'message-error'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.register-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
  padding: 40px;
  width: 100%;
  max-width: 400px;
}

.page-title {
  text-align: center;
  margin-bottom: 30px;
  color: #303133;
  font-size: 28px;
}

.btn-block {
  width: 100%;
  padding: 12px;
  font-size: 16px;
}

.link-section {
  text-align: center;
  margin-top: 20px;
  color: #909399;
  font-size: 14px;
}

.link {
  color: #409eff;
  font-weight: 500;
}

.link:hover {
  color: #66b1ff;
}
</style>
