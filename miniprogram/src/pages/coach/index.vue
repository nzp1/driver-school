<template>
  <view class="container">
    <!-- 日期选择 -->
    <view class="card">
      <picker mode="date" :value="selectedDate" @change="onDateChange">
        <view class="date-picker">
          <text class="date-text">{{ selectedDate }}</text>
          <text class="date-icon">📅</text>
        </view>
      </picker>
    </view>

    <!-- 排课列表 -->
    <view v-if="bookings.length === 0 && !loading" class="empty">
      <text>当天暂无排课</text>
    </view>

    <view v-for="item in bookings" :key="item.id" class="card booking-card">
      <view class="booking-header">
        <text class="time">{{ item.start_time }} - {{ item.end_time }}</text>
        <text :class="['status', `status-${item.status}`]">{{ statusLabel(item.status) }}</text>
      </view>
      <view class="booking-info">
        <view class="info-row">
          <text class="label">学员</text>
          <text class="value">{{ item.student_name }}</text>
        </view>
        <view class="info-row">
          <text class="label">电话</text>
          <text class="value phone" @click="callPhone(item.student_phone)">{{ item.student_phone }}</text>
        </view>
        <view class="info-row">
          <text class="label">场地</text>
          <text class="value">{{ item.site_name }}</text>
        </view>
      </view>
      <view v-if="item.status === 'pending'" class="booking-actions">
        <button size="mini" class="btn-reject" @click="rejectBooking(item.id)">拒绝</button>
        <button size="mini" class="btn-confirm" @click="confirmBooking(item.id)">确认</button>
      </view>
    </view>

    <view v-if="loading" class="loading">
      <text>加载中...</text>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import request from '../../utils/request'

const selectedDate = ref(new Date().toISOString().split('T')[0])
const bookings = ref([])
const loading = ref(false)

const statusLabel = (s) => ({
  pending: '待确认', confirmed: '已确认', completed: '已完成', cancelled: '已取消'
}[s] || s)

const loadSchedule = async () => {
  loading.value = true
  try {
    const res = await request({
      url: '/coach/schedule',
      data: { date: selectedDate.value }
    })
    bookings.value = res.data.bookings
  } finally {
    loading.value = false
  }
}

const onDateChange = (e) => {
  selectedDate.value = e.detail.value
  loadSchedule()
}

const callPhone = (phone) => {
  uni.makePhoneCall({ phoneNumber: phone })
}

const confirmBooking = async (id) => {
  uni.showModal({
    title: '确认预约',
    content: '确认接受该预约？',
    success: async (res) => {
      if (res.confirm) {
        await request({
          url: `/coach/bookings/${id}/confirm`,
          method: 'POST'
        })
        uni.showToast({ title: '已确认', icon: 'success' })
        loadSchedule()
      }
    }
  })
}

const rejectBooking = async (id) => {
  uni.showModal({
    title: '拒绝预约',
    editable: true,
    placeholderText: '请输入拒绝原因',
    success: async (res) => {
      if (res.confirm) {
        await request({
          url: `/coach/bookings/${id}/reject`,
          method: 'POST',
          data: { cancel_reason: res.content || '教练拒绝' }
        })
        uni.showToast({ title: '已拒绝', icon: 'success' })
        loadSchedule()
      }
    }
  })
}

loadSchedule()
</script>

<style scoped>
.date-picker {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10rpx 0;
}
.date-text {
  font-size: 32rpx;
  font-weight: bold;
}
.date-icon {
  font-size: 36rpx;
}
.empty {
  text-align: center;
  padding: 100rpx 0;
  color: #999;
}
.booking-card {
  margin-bottom: 20rpx;
}
.booking-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20rpx;
  padding-bottom: 20rpx;
  border-bottom: 1rpx solid #f0f0f0;
}
.time {
  font-size: 32rpx;
  font-weight: bold;
}
.status {
  font-size: 24rpx;
  padding: 6rpx 16rpx;
  border-radius: 20rpx;
}
.status-pending { background: #fff3e0; color: #ff9800; }
.status-confirmed { background: #e3f2fd; color: #2196f3; }
.status-completed { background: #e8f5e9; color: #4caf50; }
.status-cancelled { background: #f5f5f5; color: #999; }
.info-row {
  display: flex;
  margin-bottom: 12rpx;
}
.label {
  width: 100rpx;
  color: #999;
  font-size: 26rpx;
}
.value {
  font-size: 26rpx;
  color: #333;
}
.value.phone {
  color: #667eea;
}
.booking-actions {
  margin-top: 20rpx;
  display: flex;
  justify-content: flex-end;
  gap: 16rpx;
}
.btn-confirm {
  background: #4caf50;
  color: #fff;
  border: none;
  border-radius: 30rpx;
}
.btn-reject {
  background: #fff;
  color: #f56c6c;
  border: 2rpx solid #f56c6c;
  border-radius: 30rpx;
}
.loading {
  text-align: center;
  padding: 40rpx;
  color: #999;
}
</style>
