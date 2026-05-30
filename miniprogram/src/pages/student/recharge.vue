<template>
  <view class="container">
    <!-- 汇总卡片 -->
    <view class="card summary">
      <view class="summary-item">
        <text class="summary-label">累计充值</text>
        <text class="summary-value">¥{{ totalAmount.toFixed(2) }}</text>
      </view>
      <view class="summary-divider"></view>
      <view class="summary-item">
        <text class="summary-label">累计课时</text>
        <text class="summary-value">{{ totalSessions }}</text>
      </view>
      <view class="summary-divider"></view>
      <view class="summary-item">
        <text class="summary-label">充值次数</text>
        <text class="summary-value">{{ logs.length }}</text>
      </view>
    </view>

    <!-- 充值记录列表 -->
    <view class="card">
      <text class="section-title">充值明细</text>

      <view v-if="logs.length === 0 && !loading" class="empty">
        <text class="empty-icon">📋</text>
        <text>暂无充值记录</text>
      </view>

      <view v-for="log in logs" :key="log.id" class="recharge-item">
        <view class="item-header">
          <view class="amount-info">
            <text class="amount">¥{{ log.amount.toFixed(2) }}</text>
            <text class="sessions">+{{ log.sessions_added }} 课时</text>
          </view>
          <text class="date">{{ formatDate(log.created_at) }}</text>
        </view>
        <view class="item-detail">
          <view class="detail-row">
            <text class="label">课时单价</text>
            <text class="value">¥{{ log.price_per_session.toFixed(2) }}/课时</text>
          </view>
          <view v-if="log.remark" class="detail-row">
            <text class="label">备注</text>
            <text class="value remark">{{ log.remark }}</text>
          </view>
        </view>
      </view>

      <view v-if="loading" class="loading">
        <text>加载中...</text>
      </view>

      <view v-if="hasMore && !loading" class="load-more" @click="loadMore">
        <text>加载更多</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import request from '../../utils/request'

const logs = ref([])
const loading = ref(false)
const page = ref(1)
const pageSize = 20
const hasMore = ref(true)

const totalAmount = computed(() => {
  return logs.value.reduce((sum, log) => sum + log.amount, 0)
})

const totalSessions = computed(() => {
  return logs.value.reduce((sum, log) => sum + log.sessions_added, 0)
})

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  return dateStr.replace('T', ' ').substring(0, 16)
}

const loadLogs = async (isLoadMore = false) => {
  loading.value = true
  try {
    const res = await request({
      url: '/student/recharge-logs',
      data: { page: page.value, page_size: pageSize }
    })

    if (isLoadMore) {
      logs.value = [...logs.value, ...res.data.items]
    } else {
      logs.value = res.data.items
    }

    hasMore.value = logs.value.length < res.data.total
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const loadMore = () => {
  page.value++
  loadLogs(true)
}

loadLogs()
</script>

<style scoped>
.summary {
  display: flex;
  justify-content: space-around;
  align-items: center;
  padding: 40rpx 20rpx;
}

.summary-item {
  text-align: center;
}

.summary-label {
  display: block;
  font-size: 24rpx;
  color: #999;
  margin-bottom: 12rpx;
}

.summary-value {
  display: block;
  font-size: 36rpx;
  font-weight: bold;
  color: #667eea;
}

.summary-divider {
  width: 2rpx;
  height: 60rpx;
  background: #e5e5e5;
}

.section-title {
  display: block;
  font-size: 30rpx;
  font-weight: bold;
  margin-bottom: 20rpx;
  padding-bottom: 20rpx;
  border-bottom: 1rpx solid #f0f0f0;
}

.empty {
  text-align: center;
  padding: 80rpx 0;
}

.empty-icon {
  display: block;
  font-size: 80rpx;
  margin-bottom: 20rpx;
}

.empty text {
  color: #999;
  font-size: 28rpx;
}

.recharge-item {
  padding: 30rpx 0;
  border-bottom: 1rpx solid #f5f5f5;
}

.recharge-item:last-child {
  border-bottom: none;
}

.item-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16rpx;
}

.amount-info {
  display: flex;
  align-items: baseline;
  gap: 16rpx;
}

.amount {
  font-size: 36rpx;
  font-weight: bold;
  color: #333;
}

.sessions {
  font-size: 26rpx;
  color: #4caf50;
  background: #e8f5e9;
  padding: 4rpx 12rpx;
  border-radius: 8rpx;
}

.date {
  font-size: 24rpx;
  color: #999;
}

.item-detail {
  padding-left: 20rpx;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8rpx;
}

.label {
  font-size: 24rpx;
  color: #999;
}

.value {
  font-size: 24rpx;
  color: #666;
}

.value.remark {
  max-width: 400rpx;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.loading {
  text-align: center;
  padding: 40rpx;
  color: #999;
}

.load-more {
  text-align: center;
  padding: 30rpx;
  color: #667eea;
  font-size: 26rpx;
}
</style>
