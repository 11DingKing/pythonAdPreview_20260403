<template>
  <div class="page-card">
    <div class="page-header">
      <h2>部门管理</h2>
      <el-button type="primary" @click="openDialog()">
        <el-icon><Plus /></el-icon>
        新建部门
      </el-button>
    </div>
    
    <el-table :data="departments" v-loading="loading" class="data-table">
      <el-table-column prop="name" label="部门名称" min-width="150">
        <template #default="{ row }">
          <div class="dept-cell">
            <div class="dept-avatar">{{ row.name.charAt(0) }}</div>
            <div class="dept-info">
              <span class="dept-name">{{ row.name }}</span>
              <span class="dept-code">{{ row.code }}</span>
            </div>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="sort_order" label="排序" width="100">
        <template #default="{ row }">
          <span class="sort-badge">{{ row.sort_order }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="ad_count" label="广告数量" width="120">
        <template #default="{ row }">
          <div class="count-badge">
            <el-icon><Picture /></el-icon>
            <span>{{ row.ad_count }} 个</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="is_active" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'info'" effect="dark">
            {{ row.is_active ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="160">
        <template #default="{ row }">
          <div class="table-actions">
            <el-button type="primary" link @click="openDialog(row)">
              <el-icon><Edit /></el-icon>
              编辑
            </el-button>
            <el-popconfirm
              title="确定删除该部门吗？"
              confirm-button-text="确定"
              cancel-button-text="取消"
              @confirm="handleDelete(row.id)"
            >
              <template #reference>
                <el-button type="danger" link>
                  <el-icon><Delete /></el-icon>
                  删除
                </el-button>
              </template>
            </el-popconfirm>
          </div>
        </template>
      </el-table-column>
    </el-table>
    
    <!-- 编辑弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑部门' : '新建部门'"
      width="500px"
      destroy-on-close
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="80px"
        class="dialog-form"
      >
        <el-form-item label="部门名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入部门名称" />
        </el-form-item>
        <el-form-item label="部门代码" prop="code">
          <el-input v-model="form.code" placeholder="请输入部门代码（字母、数字、下划线）" />
          <div class="form-tip">代码必须以字母或下划线开头，只能包含字母、数字和下划线</div>
        </el-form-item>
        <el-form-item label="排序" prop="sort_order">
          <el-input-number v-model="form.sort_order" :min="0" :max="999" />
          <div class="form-tip">数值越小排序越靠前</div>
        </el-form-item>
        <el-form-item label="状态" prop="is_active">
          <el-switch 
            v-model="form.is_active" 
            active-text="启用" 
            inactive-text="禁用"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">
          {{ isEdit ? '保存修改' : '创建部门' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { departmentApi } from '../api'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const departments = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitting = ref(false)
const formRef = ref()
const editId = ref(null)

const form = reactive({
  name: '',
  code: '',
  sort_order: 0,
  is_active: true
})

const rules = {
  name: [{ required: true, message: '请输入部门名称', trigger: 'blur' }],
  code: [
    { required: true, message: '请输入部门代码', trigger: 'blur' },
    { pattern: /^[a-zA-Z_][a-zA-Z0-9_]*$/, message: '代码必须以字母或下划线开头，且只能包含字母、数字和下划线', trigger: 'blur' }
  ]
}

async function fetchData() {
  loading.value = true
  try {
    const res = await departmentApi.getList({ include_inactive: true })
    departments.value = res.data
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

function openDialog(row = null) {
  isEdit.value = !!row
  editId.value = row?.id || null
  
  if (row) {
    Object.assign(form, {
      name: row.name,
      code: row.code,
      sort_order: row.sort_order,
      is_active: row.is_active
    })
  } else {
    Object.assign(form, {
      name: '',
      code: '',
      sort_order: 0,
      is_active: true
    })
  }
  
  dialogVisible.value = true
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitting.value = true
  try {
    if (isEdit.value) {
      await departmentApi.update(editId.value, form)
      ElMessage({ message: '部门更新成功', type: 'success' })
    } else {
      await departmentApi.create(form)
      ElMessage({ message: '部门创建成功', type: 'success' })
    }
    dialogVisible.value = false
    fetchData()
  } catch (e) {
    console.error(e)
    // 显示后端返回的错误消息
    const msg = e.response?.data?.detail || '操作失败'
    ElMessage.error(msg)
  } finally {
    submitting.value = false
  }
}

async function handleDelete(id) {
  try {
    await departmentApi.delete(id)
    ElMessage({ message: '部门删除成功', type: 'success' })
    fetchData()
  } catch (e) {
    console.error(e)
  }
}

onMounted(fetchData)
</script>

<style lang="scss" scoped>
.data-table {
  .dept-cell {
    display: flex;
    align-items: center;
    gap: 12px;
    
    .dept-avatar {
      width: 40px;
      height: 40px;
      background: linear-gradient(135deg, #D4AF37, #B8962E);
      border-radius: 10px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #0D0D0D;
      font-weight: 700;
      font-size: 16px;
      flex-shrink: 0;
    }
    
    .dept-info {
      display: flex;
      flex-direction: column;
      
      .dept-name {
        font-weight: 600;
        color: var(--text-primary);
      }
      
      .dept-code {
        font-size: 12px;
        color: var(--text-muted);
        font-family: 'Monaco', 'Consolas', monospace;
      }
    }
  }
  
  .sort-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 32px;
    height: 24px;
    padding: 0 8px;
    background: var(--bg-tertiary);
    border-radius: 6px;
    font-size: 13px;
    font-weight: 500;
    color: var(--text-secondary);
  }
  
  .count-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 12px;
    background: rgba(212, 175, 55, 0.1);
    border-radius: 20px;
    color: var(--gold-primary);
    font-size: 13px;
    font-weight: 500;
  }
}

.dialog-form {
  .form-tip {
    font-size: 12px;
    color: var(--text-muted);
    margin-top: 4px;
  }
}
</style>
