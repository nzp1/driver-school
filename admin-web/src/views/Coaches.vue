<template>
  <div>
    <el-card class="toolbar">
      <el-row :gutter="16" align="middle">
        <el-col :span="8">
          <el-input v-model="keyword" placeholder="搜索姓名/手机号" clearable @clear="loadData" @keyup.enter="loadData">
            <template #append><el-button @click="loadData"><el-icon><Search /></el-icon></el-button></template>
          </el-input>
        </el-col>
        <el-col :span="16" style="text-align:right">
          <el-button type="primary" @click="openDialog()">+ 新增教练</el-button>
        </el-col>
      </el-row>
    </el-card>

    <el-card style="margin-top:16px">
      <el-table :data="list" v-loading="loading" stripe>
        <el-table-column prop="name" label="姓名" width="120" />
        <el-table-column prop="phone" label="手机号" width="140" />
        <el-table-column prop="license_no" label="教练证号" width="140" />
        <el-table-column prop="max_daily_sessions" label="日排课上限" width="110" align="center" />
        <el-table-column prop="service_areas" label="服务区域" min-width="160">
          <template #default="{ row }">
            <el-tag v-for="a in row.service_areas" :key="a" size="small" style="margin-right:4px">{{ a }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">
              {{ row.status === 'active' ? '在职' : '离职' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="160">
          <template #default="{ row }">
            <el-button type="primary" text size="small" @click="openDialog(row)">编辑</el-button>
            <el-popconfirm title="确认删除?" @confirm="handleDelete(row.id)">
              <template #reference><el-button type="danger" text size="small">删除</el-button></template>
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

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑教练' : '新增教练'" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="90px">
        <el-form-item label="姓名" prop="name"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="手机号" prop="phone"><el-input v-model="form.phone" :disabled="isEdit" /></el-form-item>
        <el-form-item v-if="!isEdit" label="密码" prop="password"><el-input v-model="form.password" type="password" show-password /></el-form-item>
        <el-form-item label="教练证号"><el-input v-model="form.license_no" /></el-form-item>
        <el-form-item label="日排课上限"><el-input-number v-model="form.max_daily_sessions" :min="1" :max="20" /></el-form-item>
        <el-form-item label="服务区域">
          <el-select v-model="form.service_areas" multiple filterable allow-create style="width:100%">
            <el-option v-for="a in ['城东','城西','城南','城北','市中心']" :key="a" :label="a" :value="a" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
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

const dialogVisible = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const formRef = ref()
const submitting = ref(false)
const form = reactive({ name: '', phone: '', password: '', license_no: '', max_daily_sessions: 8, service_areas: [] })
const rules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  phone: [{ required: true, message: '请输入手机号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('/admin/coaches', { params: { keyword: keyword.value, page: page.value, page_size: pageSize } })
    list.value = res.data.items
    total.value = res.data.total
  } finally { loading.value = false }
}

const openDialog = (row) => {
  isEdit.value = !!row
  editingId.value = row?.id || null
  Object.assign(form, {
    name: row?.name || '', phone: row?.phone || '', password: '',
    license_no: row?.license_no || '', max_daily_sessions: row?.max_daily_sessions || 8,
    service_areas: row?.service_areas || []
  })
  dialogVisible.value = true
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    if (isEdit.value) {
      await request.put(`/admin/coaches/${editingId.value}`, {
        name: form.name, license_no: form.license_no,
        max_daily_sessions: form.max_daily_sessions, service_areas: form.service_areas
      })
    } else {
      await request.post('/admin/coaches', form)
    }
    ElMessage.success(isEdit.value ? '编辑成功' : '创建成功')
    dialogVisible.value = false
    loadData()
  } finally { submitting.value = false }
}

const handleDelete = async (id) => {
  await request.delete(`/admin/coaches/${id}`)
  ElMessage.success('删除成功')
  loadData()
}

onMounted(loadData)
</script>

<style scoped>
.toolbar :deep(.el-card__body) { padding: 12px 20px; }
</style>
