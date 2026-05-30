<template>
  <div>
    <el-card class="toolbar">
      <el-row align="middle">
        <el-col :span="24" style="text-align:right">
          <el-button type="primary" @click="openDialog()">+ 新增场地</el-button>
        </el-col>
      </el-row>
    </el-card>

    <el-card style="margin-top:16px">
      <el-table :data="list" v-loading="loading" stripe>
        <el-table-column prop="name" label="场地名称" width="160" />
        <el-table-column prop="address" label="地址" min-width="200" />
        <el-table-column prop="capacity" label="容量" width="80" align="center" />
        <el-table-column label="可用时段" min-width="240">
          <template #default="{ row }">
            <el-tag v-for="s in row.available_slots" :key="s.start" size="small" style="margin:2px">
              {{ s.start }}-{{ s.end }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">
              {{ row.status === 'active' ? '启用' : '停用' }}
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
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑场地' : '新增场地'" width="560px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="80px">
        <el-form-item label="场地名称" prop="name"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="地址" prop="address"><el-input v-model="form.address" /></el-form-item>
        <el-form-item label="经度"><el-input v-model.number="form.longitude" type="number" /></el-form-item>
        <el-form-item label="纬度"><el-input v-model.number="form.latitude" type="number" /></el-form-item>
        <el-form-item label="容量"><el-input-number v-model="form.capacity" :min="1" :max="20" /></el-form-item>
        <el-form-item label="可用时段">
          <div style="width:100%">
            <div v-for="(slot, i) in form.available_slots" :key="i" style="display:flex;gap:8px;margin-bottom:8px;align-items:center">
              <el-time-picker v-model="slot.start" format="HH:mm" value-format="HH:mm" placeholder="开始" style="width:140px" />
              <span>-</span>
              <el-time-picker v-model="slot.end" format="HH:mm" value-format="HH:mm" placeholder="结束" style="width:140px" />
              <el-button type="danger" text @click="form.available_slots.splice(i, 1)"><el-icon><Delete /></el-icon></el-button>
            </div>
            <el-button type="primary" text @click="form.available_slots.push({ start: '', end: '' })">+ 添加时段</el-button>
          </div>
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
const dialogVisible = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const formRef = ref()
const submitting = ref(false)

const form = reactive({
  name: '', address: '', longitude: null, latitude: null, capacity: 5,
  available_slots: [{ start: '08:00', end: '10:00' }, { start: '10:00', end: '12:00' }]
})
const rules = {
  name: [{ required: true, message: '请输入场地名称', trigger: 'blur' }],
  address: [{ required: true, message: '请输入地址', trigger: 'blur' }]
}

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('/admin/sites')
    list.value = res.data
  } finally { loading.value = false }
}

const openDialog = (row) => {
  isEdit.value = !!row
  editingId.value = row?.id || null
  Object.assign(form, {
    name: row?.name || '', address: row?.address || '',
    longitude: row?.longitude || null, latitude: row?.latitude || null,
    capacity: row?.capacity || 5,
    available_slots: row?.available_slots?.length ? JSON.parse(JSON.stringify(row.available_slots)) : []
  })
  dialogVisible.value = true
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    if (isEdit.value) {
      await request.put(`/admin/sites/${editingId.value}`, form)
    } else {
      await request.post('/admin/sites', form)
    }
    ElMessage.success(isEdit.value ? '编辑成功' : '创建成功')
    dialogVisible.value = false
    loadData()
  } finally { submitting.value = false }
}

const handleDelete = async (id) => {
  await request.delete(`/admin/sites/${id}`)
  ElMessage.success('删除成功')
  loadData()
}

onMounted(loadData)
</script>

<style scoped>
.toolbar :deep(.el-card__body) { padding: 12px 20px; }
</style>
