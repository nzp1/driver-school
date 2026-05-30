<template>
  <view class="login-page">
    <view class="login-header">
      <text class="title">驾校陪练</text>
      <text class="subtitle">在线预约 · 轻松学车</text>
    </view>

    <view class="login-form">
      <view class="form-item">
        <input v-model="phone" type="number" placeholder="请输入手机号" maxlength="11" class="input" />
      </view>
      <view class="form-item">
        <input v-model="password" type="text" password placeholder="请输入密码" class="input" />
      </view>
      <button class="btn-primary" @click="handleLogin" :loading="loading">登 录</button>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import request from '../../utils/request'

const phone = ref('')
const password = ref('')
const loading = ref(false)

const handleLogin = async () => {
  if (!phone.value || !password.value) {
    uni.showToast({ title: '请输入手机号和密码', icon: 'none' })
    return
  }

  loading.value = true
  try {
    const res = await request({
      url: '/auth/login',
      method: 'POST',
      data: { phone: phone.value, password: password.value }
    })

    uni.setStorageSync('token', res.data.access_token)
    uni.setStorageSync('user', JSON.stringify(res.data.user))

    uni.showToast({ title: '登录成功', icon: 'success' })

    // 根据角色跳转
    setTimeout(() => {
      if (res.data.user.role === 'student') {
        uni.switchTab({ url: '/pages/student/index' })
      } else if (res.data.user.role === 'coach') {
        uni.redirectTo({ url: '/pages/coach/index' })
      } else {
        uni.showToast({ title: '管理员请使用Web后台', icon: 'none' })
      }
    }, 500)
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 120rpx 60rpx;
}
.login-header {
  text-align: center;
  margin-bottom: 100rpx;
}
.title {
  display: block;
  font-size: 56rpx;
  font-weight: bold;
  color: #fff;
  margin-bottom: 20rpx;
}
.subtitle {
  font-size: 28rpx;
  color: rgba(255,255,255,0.8);
}
.login-form {
  background: #fff;
  border-radius: 24rpx;
  padding: 60rpx 40rpx;
}
.form-item {
  margin-bottom: 30rpx;
}
.input {
  border: 2rpx solid #e5e5e5;
  border-radius: 12rpx;
  padding: 24rpx 30rpx;
  font-size: 30rpx;
}
</style>
