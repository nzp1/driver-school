<template>
  <div>
    <!-- 搜索 + 新增 -->
    <el-card class="toolbar">
      <el-row :gutter="16" align="middle">
        <el-col :span="8">
          <el-input v-model="keyword" placeholder="搜索姓名/手机号" clearable @clear="loadData" @keyup.enter="loadData">
            <template #append><el-button @click="loadData"><el-icon><Search /></el-icon></el-button></template>
          </el-input>
        </el-col>
        <el-col :span="16" style="text-align:right">
          <el-button type="primary" @click="openDialog()">+ 新增学员</el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- 表格 -->
    <el-card style="margin-top:16px">
      <el-table :data="list" v-loading="loading" stripe>
        <el-table-column prop="name" label="姓名" width="120" />
        <el-table-column prop="phone" label="手机号" width="140" />
        <el-table-column prop="license_type" label="驾照类型" width="100" />
        <el-table-column prop="total_sessions" label="总课时" width="80" align="center" />
        <el-table-column prop="used_sessions" label="已用" width="80" align="center" />
        <el-table-column prop="remaining_sessions" label="剩余" width="80" align="center" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">
              {{ { active: '正常', exhausted: '课时用完', expired: '已过期', disabled: '已禁用' }[row.status] || row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="170" />
        <el-table-column label="操作" fixed="right" width="200">
          <template #default="{ row }">
            <el-button type="primary" text size="small" @click="openRecharge(row)">充值</el-button>
            <el-button type="primary" text size="small" @click="openDialog(row)">编辑</el-button>
            <el-popconfirm title="确认删除?" @confirm="handleDelete(row.id)">
              <template #reference><el-button type="danger" text size="small">删除</el-button></template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-if="total > 0"
        style="margin-top:16px;justify-content:flex-end"
        background layout="total, prev, pager, next"
        :total="total" :page-size="pageSize" v-model:current-page="page"
        @current-change="loadData"
      />
    </el-card>

    <!-- 新增/编辑弹窗 -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑学员' : '新增学员'" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="80px">
        <el-form-item label="姓名" prop="name"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="手机号" prop="phone"><el-input v-model="form.phone" :disabled="isEdit" /></el-form-item>
        <el-form-item v-if="!isEdit" label="密码" prop="password"><el-input v-model="form.password" type="password" show-password /></el-form-item>
        <el-form-item label="身份证"><el-input v-model="form.id_card" /></el-form-item>
        <el-form-item label="驾照类型">
          <el-radio-group v-model="form.license_type">
            <el-radio value="C1">C1</el-radio>
            <el-radio value="C2">C2</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- 充值弹窗 -->
    <el-dialog v-model="rechargeVisible" title="学员充值" width="420px">
      <p style="margin-bottom:12px">学员：<strong>{{ rechargeStudent?.name }}</strong>（剩余 {{ rechargeStudent?.remaining_sessions }} 课时）</p>
      <el-form :model="rechargeForm" label-width="80px">
        <el-form-item label="充值金额"><el-input-number v-model="rechargeForm.amount" :min="1" :step="100" /></el-form-item>
        <el-form-item label="课时单价"><el-input-number v-model="rechargeForm.price_per_session" :min="1" :step="10" /></el-form-item>
        <el-form-item label="备注"><el-input v-model="rechargeForm.remark" /></el-form-item>
        <el-form-item>
          <span>预计增加 <strong>{{ Math.floor(rechargeForm.amount / rechargeForm.price_per_session) }}</strong> 课时</span>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="rechargeVisible = false">取消</el-button>
        <el-button type="primary" @click="handleRecharge">确认充值</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import request from '../utils/request'
import { ElMessage } from 'element-plus'

const list = ref([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const pageSize = 20
const keyword = ref('')

// 表单
const dialogVisible = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const formRef = ref()
const submitting = ref(false)
const form = reactive({ name: '', phone: '', password: '', id_card: '', license_type: 'C1' })
const rules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  phone: [{ required: true, message: '请输入手机号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
  license_type: [{ required: true, message: '请选择驾照类型', trigger: 'change' }]
}

// 充值
const rechargeVisible = ref(false)
const rechargeStudent = ref(null)
const rechargeForm = reactive({ amount: 2000, price_per_session: 200, remark: '' })

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('/admin/students', {
      params: { keyword: keyword.value, page: page.value, page_size: pageSize }
    })
    list.value = res.data.items
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

const openDialog = (row) => {
  isEdit.value = !!row
  editingId.value = row?.id || null
  Object.assign(form, {
    name: row?.name || '',
    phone: row?.phone || '',
    password: '',
    id_card: row?.id_card || '',
    license_type: row?.license_type || 'C1'
  })
  dialogVisible.value = true
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    if (isEdit.value) {
      await request.put(`/admin/students/${editingId.value}`, {
        name: form.name, id_card: form.id_card, license_type: form.license_type
      })
    } else {
      await request.post('/admin/students', form)
    }
    ElMessage.success(isEdit.value ? '编辑成功' : '创建成功')
    dialogVisible.value = false
    loadData()
  } finally {
    submitting.value = false
  }
}

const handleDelete = async (id) => {
  await request.delete(`/admin/students/${id}`)
  ElMessage.success('删除成功')
  loadData()
}

const openRecharge = (row) => {
  rechargeStudent.value = row
  Object.assign(rechargeForm, { amount: 2000, price_per_session: 200, remark: '' })
  rechargeVisible.value = true
}

const handleRecharge = async () => {
  await request.post('/admin/recharge', {
    student_id: rechargeStudent.value.id,
    ...rechargeForm
  })
  ElMessage.success('充值成功')
  rechargeVisible.value = false
  loadData()
}

onMounted(loadData)
</script>

<style scoped>
.toolbar :deep(.el-card__body) { padding: 12px 20px; }
</style>
