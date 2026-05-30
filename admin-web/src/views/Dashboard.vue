<template>
  <div class="dashboard">
    <!-- 今日概览 -->
    <el-row :gutter="20" class="stat-row">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background:#409EFF"><el-icon><Calendar /></el-icon></div>
          <div class="stat-info">
            <p class="stat-num">{{ data.today?.total_bookings || 0 }}</p>
            <p class="stat-label">今日预约</p>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background:#67C23A"><el-icon><CircleCheck /></el-icon></div>
          <div class="stat-info">
            <p class="stat-num">{{ data.today?.completed_bookings || 0 }}</p>
            <p class="stat-label">今日完成</p>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background:#E6A23C"><el-icon><Wallet /></el-icon></div>
          <div class="stat-info">
            <p class="stat-num">¥{{ data.month?.recharge_amount || 0 }}</p>
            <p class="stat-label">本月充值</p>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background:#F56C6C"><el-icon><TrendCharts /></el-icon></div>
          <div class="stat-info">
            <p class="stat-num">{{ data.month?.sessions_consumed || 0 }}</p>
            <p class="stat-label">本月课时消耗</p>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 总览 -->
    <el-row :gutter="20" style="margin-top:20px">
      <el-col :span="8">
        <el-card>
          <template #header>活跃学员</template>
          <p class="big-num">{{ data.overview?.active_students || 0 }}</p>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header>在职教练</template>
          <p class="big-num">{{ data.overview?.active_coaches || 0 }}</p>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header>训练场地</template>
          <p class="big-num">{{ data.overview?.active_sites || 0 }}</p>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../utils/request'

const data = ref({})

const loadData = async () => {
  const res = await request.get('/admin/dashboard')
  data.value = res.data
}

onMounted(loadData)
</script>

<style scoped>
.stat-card :deep(.el-card__body) {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
}
.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 24px;
  flex-shrink: 0;
}
.stat-num {
  font-size: 24px;
  font-weight: 700;
  color: #333;
}
.stat-label {
  font-size: 13px;
  color: #999;
  margin-top: 4px;
}
.big-num {
  font-size: 36px;
  font-weight: 700;
  text-align: center;
  color: #409EFF;
  padding: 20px 0;
}
</style>
