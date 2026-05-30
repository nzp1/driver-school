<template>
  <view class="container">
    <!-- 课时概览 -->
    <view class="card sessions-overview">
      <view class="session-stat">
        <text class="stat-num">{{ sessions.remaining_sessions }}</text>
        <text class="stat-label">剩余课时</text>
      </view>
      <view class="session-divider"></view>
      <view class="session-stat">
        <text class="stat-num">{{ sessions.total_sessions }}</text>
        <text class="stat-label">总课时</text>
      </view>
      <view class="session-divider"></view>
      <view class="session-stat">
        <text class="stat-num">{{ sessions.used_sessions }}</text>
        <text class="stat-label">已用课时</text>
      </view>
    </view>

    <!-- 充值记录 -->
    <view class="card">
      <view class="section-header">
        <text class="section-title">充值记录</text>
        <text class="view-all" @click="goRecharge">查看全部 ></text>
      </view>
      <view v-if="sessions.recharge_logs && sessions.recharge_logs.length === 0" class="empty">
        <text>暂无充值记录</text>
      </view>
      <view v-for="log in sessions.recharge_logs" :key="log.id" class="recharge-item">
        <view class="recharge-header">
          <text class="recharge-amount">+{{ log.sessions_added }} 课时</text>
          <text class="recharge-date">{{ formatDate(log.created_at) }}</text>
        </view>
        <text class="recharge-money">¥{{ log.amount }}</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import request from '../../utils/request'

const sessions = ref({
  total_sessions: 0,
  used_sessions: 0,
  remaining_sessions: 0,
  recharge_logs: []
})

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  return dateStr.split(' ')[0]
}

const goRecharge = () => {
  uni.navigateTo({ url: '/pages/student/recharge' })
}

const loadSessions = async () => {
  try {
    const res = await request({ url: '/student/sessions' })
    sessions.value = res.data
  } catch (e) {
    console.error(e)
  }
}

loadSessions()
</script>

<style scoped>
.sessions-overview {
  display: flex;
  justify-content: space-around;
  align-items: center;
  padding: 40rpx 20rpx;
}
.session-stat {
  text-align: center;
}
.stat-num {
  display: block;
  font-size: 48rpx;
  font-weight: bold;
  color: #667eea;
  margin-bottom: 8rpx;
}
.stat-label {
  font-size: 24rpx;
  color: #999;
}
.session-divider {
  width: 2rpx;
  height: 60rpx;
  background: #e5e5e5;
}
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20rpx;
}

.section-title {
  font-size: 30rpx;
  font-weight: bold;
}

.view-all {
  font-size: 24rpx;
  color: #667eea;
}
.empty {
  text-align: center;
  padding: 60rpx 0;
  color: #999;
}
.recharge-item {
  padding: 20rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}
.recharge-item:last-child {
  border-bottom: none;
}
.recharge-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8rpx;
}
.recharge-amount {
  font-size: 28rpx;
  font-weight: bold;
  color: #4caf50;
}
.recharge-date {
  font-size: 24rpx;
  color: #999;
}
.recharge-money {
  font-size: 24rpx;
  color: #666;
}
</style>
