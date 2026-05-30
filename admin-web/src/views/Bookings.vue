<template>
  <div>
    <el-card class="toolbar">
      <el-row :gutter="16" align="middle">
        <el-col :span="5">
          <el-date-picker v-model="filterDate" type="date" value-format="YYYY-MM-DD"
                          placeholder="选择日期" clearable @change="loadData" style="width:100%" />
        </el-col>
        <el-col :span="5">
          <el-select v-model="filterStatus" placeholder="状态筛选" clearable @change="loadData" style="width:100%">
            <el-option label="待确认" value="pending" />
            <el-option label="已确认" value="confirmed" />
            <el-option label="已完成" value="completed" />
            <el-option label="已取消" value="cancelled" />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-button @click="loadData"><el-icon><Refresh /></el-icon> 刷新</el-button>
        </el-col>
      </el-row>
    </el-card>

    <el-card style="margin-top:16px">
      <el-table :data="list" v-loading="loading" stripe>
        <el-table-column prop="booking_date" label="日期" width="120" />
        <el-table-column label="时段" width="140">
          <template #default="{ row }">{{ row.start_time }} - {{ row.end_time }}</template>
        </el-table-column>
        <el-table-column prop="student_name" label="学员" width="100" />
        <el-table-column prop="student_phone" label="学员电话" width="130" />
        <el-table-column prop="coach_name" label="教练" width="100" />
        <el-table-column prop="site_name" label="场地" width="140" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="cancel_reason" label="取消原因" min-width="140" show-overflow-tooltip />
        <el-table-column label="操作" fixed="right" width="100">
          <template #default="{ row }">
            <el-popconfirm v-if="row.status !== 'cancelled'" title="确认取消该预约?" @confirm="handleCancel(row.id)">
              <template #reference><el-button type="danger" text size="small">取消</el-button></template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-if="total > 0" style="margin-top:16px;justify-content:flex-end"
        background layout="total, prev, pager, next"
        :total="total" :page-size="pageSize" v-model:current-page="page"
        @current-change="loadData"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../utils/request'
import { ElMessage } from 'element-plus'

const list = ref([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const pageSize = 20
const filterDate = ref('')
const filterStatus = ref('')

const statusLabel = (s) => ({ pending: '待确认', confirmed: '已确认', completed: '已完成', cancelled: '已取消' }[s] || s)
const statusType = (s) => ({ pending: 'warning', confirmed: 'primary', completed: 'success', cancelled: 'info' }[s] || '')

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('/admin/bookings', {
      params: { date: filterDate.value, status: filterStatus.value, page: page.value, page_size: pageSize }
    })
    list.value = res.data.items
    total.value = res.data.total
  } finally { loading.value = false }
}

const handleCancel = async (id) => {
  await request.post(`/admin/bookings/${id}/cancel`, { cancel_reason: '管理员取消' })
  ElMessage.success('取消成功')
  loadData()
}

onMounted(loadData)
</script>

<style scoped>
.toolbar :deep(.el-card__body) { padding: 12px 20px; }
</style>
