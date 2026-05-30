<template>
  <div>
    <el-card class="toolbar">
      <el-row :gutter="16" align="middle">
        <el-col :span="8">
          <el-select v-model="selectedStudent" filterable placeholder="选择学员" @change="loadLogs" style="width:100%">
            <el-option v-for="s in students" :key="s.id" :label="`${s.name} (${s.phone})`" :value="s.id" />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-button type="primary" @click="openRecharge" :disabled="!selectedStudent">为选中学员充值</el-button>
        </el-col>
      </el-row>
    </el-card>

    <el-card style="margin-top:16px">
      <template #header>
        <span>充值记录{{ selectedStudentName ? ` - ${selectedStudentName}` : '' }}</span>
      </template>
      <el-table :data="logs" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="amount" label="金额(元)" width="120" align="right">
          <template #default="{ row }">¥{{ row.amount.toFixed(2) }}</template>
        </el-table-column>
        <el-table-column prop="sessions_added" label="增加课时" width="100" align="center" />
        <el-table-column prop="price_per_session" label="单价(元)" width="100" align="right">
          <template #default="{ row }">¥{{ row.price_per_session.toFixed(2) }}</template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" min-width="160" show-overflow-tooltip />
        <el-table-column prop="created_at" label="充值时间" width="180" />
      </el-table>
      <el-pagination
        v-if="total > 0" style="margin-top:16px;justify-content:flex-end"
        background layout="total, prev, pager, next"
        :total="total" :page-size="pageSize" v-model:current-page="page"
        @current-change="loadLogs"
      />
    </el-card>

    <el-dialog v-model="dialogVisible" title="学员充值" width="420px">
      <p style="margin-bottom:16px">学员：<strong>{{ selectedStudentName }}</strong></p>
      <el-form :model="rechargeForm" label-width="80px">
        <el-form-item label="充值金额"><el-input-number v-model="rechargeForm.amount" :min="1" :step="100" /></el-form-item>
        <el-form-item label="课时单价"><el-input-number v-model="rechargeForm.price_per_session" :min="1" :step="10" /></el-form-item>
        <el-form-item label="备注"><el-input v-model="rechargeForm.remark" /></el-form-item>
        <el-form-item>
          <span>预计增加 <strong>{{ Math.floor(rechargeForm.amount / rechargeForm.price_per_session) }}</strong> 课时</span>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleRecharge">确认充值</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import request from '../utils/request'
import { ElMessage } from 'element-plus'

const students = ref([])
const selectedStudent = ref(null)
const logs = ref([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const pageSize = 20

const selectedStudentName = computed(() => {
  const s = students.value.find(s => s.id === selectedStudent.value)
  return s ? s.name : ''
})

const dialogVisible = ref(false)
const rechargeForm = reactive({ amount: 2000, price_per_session: 200, remark: '' })

const loadStudents = async () => {
  const res = await request.get('/admin/students', { params: { page: 1, page_size: 200 } })
  students.value = res.data.items
}

const loadLogs = async () => {
  if (!selectedStudent.value) { logs.value = []; return }
  loading.value = true
  try {
    const res = await request.get(`/admin/recharge/${selectedStudent.value}`, {
      params: { page: page.value, page_size: pageSize }
    })
    logs.value = res.data.items
    total.value = res.data.total
  } finally { loading.value = false }
}

const openRecharge = () => {
  Object.assign(rechargeForm, { amount: 2000, price_per_session: 200, remark: '' })
  dialogVisible.value = true
}

const handleRecharge = async () => {
  await request.post('/admin/recharge', {
    student_id: selectedStudent.value,
    ...rechargeForm
  })
  ElMessage.success('充值成功')
  dialogVisible.value = false
  loadLogs()
}

onMounted(loadStudents)
</script>

<style scoped>
.toolbar :deep(.el-card__body) { padding: 12px 20px; }
</style>
