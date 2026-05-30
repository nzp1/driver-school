<template>
  <view class="container">
    <!-- 日期选择 -->
    <view class="card">
      <text class="section-title">选择日期</text>
      <scroll-view scroll-x class="date-scroll">
        <view v-for="d in dates" :key="d"
              :class="['date-item', { active: selectedDate === d }]"
              @click="selectDate(d)">
          <text>{{ formatDate(d) }}</text>
        </view>
      </scroll-view>
    </view>

    <!-- 场地选择 -->
    <view class="card" v-if="sites.length > 0">
      <text class="section-title">选择场地</text>
      <view v-for="site in sites" :key="site.id" class="site-item">
        <view :class="['site-header', { active: selectedSite === site.id }]"
              @click="selectSite(site)">
          <text class="site-name">{{ site.name }}</text>
          <text class="site-address">{{ site.address }}</text>
        </view>

        <!-- 时段列表 -->
        <view v-if="selectedSite === site.id" class="slots">
          <view v-for="slot in site.slots" :key="slot.start" class="slot-group">
            <text class="slot-time">{{ slot.start }} - {{ slot.end }}</text>
            <view class="coaches">
              <view v-for="coach in slot.available_coaches" :key="coach.id"
                    :class="['coach-item', { disabled: !coach.is_available, selected: selectedCoach === coach.id && selectedSlot === slot.start }]"
                    @click="selectCoach(coach, slot)">
                <text>{{ coach.name }}</text>
                <text v-if="!coach.is_available" class="unavailable">已满</text>
              </view>
            </view>
          </view>
        </view>
      </view>
    </view>

    <!-- 确认预约 -->
    <view class="card" v-if="selectedCoach && selectedSlot">
      <text class="section-title">确认预约</text>
      <view class="confirm-info">
        <text>日期：{{ selectedDate }}</text>
        <text>时段：{{ selectedSlot }} - {{ selectedEndTime }}</text>
        <text>教练：{{ selectedCoachName }}</text>
      </view>
      <button class="btn-primary" @click="submitBooking" :loading="submitting">确认预约</button>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import request from '../../utils/request'

const dates = ref([])
const selectedDate = ref('')
const sites = ref([])
const selectedSite = ref(null)
const selectedCoach = ref(null)
const selectedCoachName = ref('')
const selectedSlot = ref('')
const selectedEndTime = ref('')
const submitting = ref(false)

// 生成未来7天日期
const initDates = () => {
  const result = []
  for (let i = 1; i <= 7; i++) {
    const d = new Date()
    d.setDate(d.getDate() + i)
    result.push(d.toISOString().split('T')[0])
  }
  dates.value = result
  if (result.length > 0) {
    selectDate(result[0])
  }
}

const formatDate = (dateStr) => {
  const d = new Date(dateStr)
  const weekDays = ['日', '一', '二', '三', '四', '五', '六']
  return `${d.getMonth() + 1}/${d.getDate()} 周${weekDays[d.getDay()]}`
}

const selectDate = async (date) => {
  selectedDate.value = date
  selectedSite.value = null
  selectedCoach.value = null
  selectedSlot.value = ''

  const res = await request({ url: '/student/available', data: { date } })
  sites.value = res.data.sites
}

const selectSite = (site) => {
  selectedSite.value = site.id
  selectedCoach.value = null
  selectedSlot.value = ''
}

const selectCoach = (coach, slot) => {
  if (!coach.is_available) {
    uni.showToast({ title: '该教练此时段不可用', icon: 'none' })
    return
  }
  selectedCoach.value = coach.id
  selectedCoachName.value = coach.name
  selectedSlot.value = slot.start
  selectedEndTime.value = slot.end
}

const submitBooking = async () => {
  submitting.value = true
  try {
    await request({
      url: '/student/bookings',
      method: 'POST',
      data: {
        coach_id: selectedCoach.value,
        site_id: selectedSite.value,
        booking_date: selectedDate.value,
        start_time: selectedSlot.value,
        end_time: selectedEndTime.value
      }
    })

    uni.showToast({ title: '预约成功', icon: 'success' })
    uni.$emit('refreshBookings')

    setTimeout(() => {
      uni.navigateBack()
    }, 1000)
  } catch (e) {
    console.error(e)
  } finally {
    submitting.value = false
  }
}

initDates()
</script>

<style scoped>
.section-title {
  display: block;
  font-size: 30rpx;
  font-weight: bold;
  margin-bottom: 20rpx;
}
.date-scroll {
  white-space: nowrap;
}
.date-item {
  display: inline-block;
  padding: 16rpx 24rpx;
  margin-right: 16rpx;
  border: 2rpx solid #e5e5e5;
  border-radius: 12rpx;
  font-size: 24rpx;
}
.date-item.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border-color: transparent;
}
.site-item {
  margin-bottom: 20rpx;
}
.site-header {
  padding: 20rpx;
  border: 2rpx solid #e5e5e5;
  border-radius: 12rpx;
}
.site-header.active {
  border-color: #667eea;
  background: #f0f4ff;
}
.site-name {
  display: block;
  font-size: 28rpx;
  font-weight: bold;
  margin-bottom: 8rpx;
}
.site-address {
  font-size: 24rpx;
  color: #999;
}
.slots {
  margin-top: 20rpx;
  padding: 20rpx;
  background: #fafafa;
  border-radius: 12rpx;
}
.slot-group {
  margin-bottom: 20rpx;
}
.slot-time {
  display: block;
  font-size: 26rpx;
  font-weight: bold;
  margin-bottom: 12rpx;
}
.coaches {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}
.coach-item {
  padding: 12rpx 24rpx;
  border: 2rpx solid #e5e5e5;
  border-radius: 8rpx;
  font-size: 24rpx;
}
.coach-item.selected {
  background: #667eea;
  color: #fff;
  border-color: transparent;
}
.coach-item.disabled {
  opacity: 0.5;
}
.unavailable {
  color: #f56c6c;
  margin-left: 8rpx;
  font-size: 20rpx;
}
.confirm-info {
  margin-bottom: 30rpx;
}
.confirm-info text {
  display: block;
  margin-bottom: 12rpx;
  font-size: 28rpx;
}
</style>
