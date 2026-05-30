<template>
  <view class="container">
    <!-- 顶部操作 -->
    <view class="card">
      <view class="header-row">
        <text class="section-title">我的预约</text>
        <button class="btn-book" size="mini" @click="goBook">+ 预约课程</button>
      </view>
    </view>

    <!-- 预约列表 -->
    <view v-if="bookings.length === 0 && !loading" class="empty">
      <text>暂无预约记录</text>
    </view>

    <view v-for="item in bookings" :key="item.id" class="card booking-card">
      <view class="booking-header">
        <text class="date">{{ item.booking_date }}</text>
        <text :class="['status', `status-${item.status}`]">{{ statusLabel(item.status) }}</text>
      </view>
      <view class="booking-info">
        <view class="info-row">
          <text class="label">时段</text>
          <text class="value">{{ item.start_time }} - {{ item.end_time }}</text>
        </view>
        <view class="info-row">
          <text class="label">教练</text>
          <text class="value">{{ item.coach_name }}</text>
        </view>
        <view class="info-row">
          <text class="label">场地</text>
          <text class="value">{{ item.site_name }}</text>
        </view>
      </view>
      <view v-if="item.status === 'pending' || item.status === 'confirmed'" class="booking-action">
        <button size="mini" class="btn-cancel" @click="cancelBooking(item.id)">取消预约</button>
      </view>
    </view>

    <!-- 下拉刷新 -->
    <view v-if="loading" class="loading">
      <text>加载中...</text>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import request from '../../utils/request'

const bookings = ref([])
const loading = ref(false)

const statusLabel = (s) => ({
  pending: '待确认', confirmed: '已确认', completed: '已完成', cancelled: '已取消'
}[s] || s)

const loadBookings = async () => {
  loading.value = true
  try {
    const res = await request({ url: '/student/bookings', data: { page: 1, page_size: 50 } })
    bookings.value = res.data.items
  } finally {
    loading.value = false
  }
}

const goBook = () => {
  uni.navigateTo({ url: '/pages/student/book' })
}

const cancelBooking = async (id) => {
  uni.showModal({
    title: '提示',
    content: '确认取消该预约？课时将退回。',
    success: async (res) => {
      if (res.confirm) {
        await request({
          url: `/student/bookings/${id}/cancel`,
          method: 'POST',
          data: { cancel_reason: '学员取消' }
        })
        uni.showToast({ title: '取消成功', icon: 'success' })
        loadBookings()
      }
    }
  })
}

// 页面显示时刷新
uni.$on('refreshBookings', loadBookings)

loadBookings()
</script>

<style scoped>
.header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.section-title {
  font-size: 32rpx;
  font-weight: bold;
}
.btn-book {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border: none;
  border-radius: 30rpx;
  font-size: 24rpx;
  padding: 0 24rpx;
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
.date {
  font-size: 32rpx;
  font-weight: bold;
}
.status {
  font-size: 24rpx;
  padding: 6rpx 16rpx;
  border-radius: 20rpx;
}
.status-pending {
  background: #fff3e0;
  color: #ff9800;
}
.status-confirmed {
  background: #e3f2fd;
  color: #2196f3;
}
.status-completed {
  background: #e8f5e9;
  color: #4caf50;
}
.status-cancelled {
  background: #f5f5f5;
  color: #999;
}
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
.booking-action {
  margin-top: 20rpx;
  text-align: right;
}
.btn-cancel {
  background: #fff;
  color: #f56c6c;
  border: 2rpx solid #f56c6c;
  border-radius: 30rpx;
  font-size: 24rpx;
}
.loading {
  text-align: center;
  padding: 40rpx;
  color: #999;
}
</style>
