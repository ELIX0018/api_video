import { defineStore } from 'pinia'
import axios from 'axios'

export const useUserStore = defineStore('user', {
  state: () => ({
    user: null,
    isLoggedIn: false,
    isInitialized: false,
    settings: {
      progressBarColor: '#f75f7d'
    }
  }),

  actions: {
    async checkAuth() {
      try {
        const response = await axios.get('/api/user', { withCredentials: true })
        if (response.data.success) {
          this.user = response.data.user
          this.isLoggedIn = true
          if (response.data.user.settings) {
            this.settings = response.data.user.settings
          }
        }
      } catch (error) {
        console.error('Check auth error:', error)
      } finally {
        this.isInitialized = true
      }
    },

    async login(username, password) {
      const response = await axios.post('/api/login', 
        { username, password }, 
        { withCredentials: true }
      )
      
      if (response.data.success) {
        this.user = response.data.user
        this.isLoggedIn = true
        if (response.data.user.settings) {
          this.settings = response.data.user.settings
        }
      }
      
      return response.data
    },

    async register(username, password) {
      const response = await axios.post('/api/register', 
        { username, password },
        { withCredentials: true }
      )
      
      return response.data
    },

    async logout() {
      try {
        await axios.post('/api/logout', {}, { withCredentials: true })
      } catch (error) {
        console.error('Logout error:', error)
      } finally {
        this.user = null
        this.isLoggedIn = false
        this.settings = {
          progressBarColor: '#f75f7d'
        }
      }
    },

    async updateSettings(newSettings) {
      const response = await axios.put('/api/settings', newSettings, {
        withCredentials: true
      })
      
      if (response.data.success) {
        this.settings = response.data.settings
      }
      
      return response.data
    }
  }
})
