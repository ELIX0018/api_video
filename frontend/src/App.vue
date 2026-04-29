<template>
  <div class="app">
    <Header v-if="userStore.isLoggedIn" />
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useUserStore } from './stores/user'
import Header from './components/Header.vue'

const userStore = useUserStore()

onMounted(async () => {
  if (!userStore.isInitialized) {
    await userStore.checkAuth()
  }
})
</script>

<style>
.app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.main-content {
  flex: 1;
}
</style>
