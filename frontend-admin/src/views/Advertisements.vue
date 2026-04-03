<template>
  <div class="page-card">
    <div class="page-header">
      <h2>广告管理</h2>
      <div class="header-actions">
        <el-select 
          v-model="filterDepartment" 
          placeholder="全部部门" 
          clearable 
          style="width: 160px"
        >
          <el-option
            v-for="dept in departments"
            :key="dept.id"
            :label="dept.name"
            :value="dept.id"
          />
        </el-select>
        <el-button type="primary" @click="openDialog()">
          <el-icon><Plus /></el-icon>
          新建广告
        </el-button>
      </div>
    </div>
    
    <!-- 广告列表 -->
    <div class="ad-grid" v-if="filteredAds.length" v-loading="loading">
      <div 
        class="ad-card" 
        v-for="ad in filteredAds" 
        :key="ad.id"
      >
        <div class="ad-image" :style="{ aspectRatio: ad.aspect_ratio.replace(':', '/') }">
          <el-image 
            :src="ad.image_path" 
            :preview-src-list="[ad.image_path]"
            preview-teleported
            fit="contain"
          />
          <div class="ad-ratio">{{ ad.aspect_ratio }}</div>
          <div class="ad-status" :class="{ active: ad.is_active }">
            {{ ad.is_active ? '启用' : '禁用' }}
          </div>
        </div>
        <div class="ad-content">
          <h4 class="ad-title">{{ ad.title }}</h4>
          <div class="ad-meta">
            <span class="ad-dept">
              <el-icon><OfficeBuilding /></el-icon>
              {{ ad.department_name }}
            </span>
            <span class="ad-sort">排序: {{ ad.sort_order }}</span>
          </div>
        </div>
        <div class="ad-actions">
          <el-button type="primary" link @click="openDialog(ad)">
            <el-icon><Edit /></el-icon>
            编辑
          </el-button>
          <el-popconfirm
            title="确定删除该广告吗？"
            confirm-button-text="确定"
            cancel-button-text="取消"
            @confirm="handleDelete(ad.id)"
          >
            <template #reference>
              <el-button type="danger" link>
                <el-icon><Delete /></el-icon>
                删除
              </el-button>
            </template>
          </el-popconfirm>
        </div>
      </div>
    </div>
    
    <!-- 空状态 -->
    <el-empty v-else-if="!loading" description="暂无广告数据">
      <el-button type="primary" @click="openDialog()">
        <el-icon><Plus /></el-icon>
        创建第一个广告
      </el-button>
    </el-empty>
    
    <!-- 编辑弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑广告' : '新建广告'"
      width="600px"
      destroy-on-close
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="80px"
        class="dialog-form"
      >
        <el-form-item label="所属部门" prop="department_id">
          <el-select v-model="form.department_id" placeholder="请选择部门" style="width: 100%">
            <el-option
              v-for="dept in departments"
              :key="dept.id"
              :label="dept.name"
              :value="dept.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="广告标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入广告标题" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="广告图片" prop="image_path">
          <div class="upload-area">
            <el-upload
              :show-file-list="false"
              :before-upload="handleUpload"
              accept="image/*"
              :disabled="uploading"
            >
              <div 
                class="upload-trigger" 
                :class="{ 'has-image': form.image_path }"
                :style="previewStyle"
              >
                <el-image
                  v-if="form.image_path"
                  :src="form.image_path"
                  fit="contain"
                  class="preview-image"
                />
                <div v-else class="upload-placeholder">
                  <el-icon :size="32" v-if="!uploading"><Upload /></el-icon>
                  <el-icon :size="32" v-else class="is-loading"><Loading /></el-icon>
                  <span>{{ uploading ? '上传中...' : '点击上传图片' }}</span>
                  <span class="upload-hint">支持 JPG、PNG、GIF 格式</span>
                </div>
              </div>
            </el-upload>
            <el-button 
              v-if="form.image_path" 
              type="danger" 
              link 
              @click="form.image_path = ''"
              class="remove-btn"
            >
              <el-icon><Delete /></el-icon>
              移除图片
            </el-button>
          </div>
        </el-form-item>
        <el-form-item label="图片比例" prop="aspect_ratio">
          <el-radio-group v-model="form.aspect_ratio" class="ratio-group">
            <el-radio-button value="16:9">16:9 宽屏</el-radio-button>
            <el-radio-button value="4:3">4:3 标准</el-radio-button>
            <el-radio-button value="1:1">1:1 正方</el-radio-button>
            <el-radio-button value="9:16">9:16 竖屏</el-radio-button>
          </el-radio-group>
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
          {{ isEdit ? '保存修改' : '创建广告' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { departmentApi, advertisementApi } from '../api'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const uploading = ref(false)
const departments = ref([])
const advertisements = ref([])
const filterDepartment = ref(null)
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitting = ref(false)
const formRef = ref()
const editId = ref(null)

const previewStyle = computed(() => {
  const ratioMap = {
    '16:9': '16/9',
    '4:3': '4/3',
    '1:1': '1/1',
    '9:16': '9/16'
  }
  return {
    aspectRatio: ratioMap[form.aspect_ratio] || '16/9',
    height: 'auto',
    minHeight: '180px'
  }
})

const form = reactive({
  department_id: null,
  title: '',
  image_path: '',
  aspect_ratio: '16:9',
  sort_order: 0,
  is_active: true
})

const rules = {
  department_id: [{ required: true, message: '请选择部门', trigger: 'change' }],
  title: [{ required: true, message: '请输入广告标题', trigger: 'blur' }],
  image_path: [{ required: true, message: '请上传广告图片', trigger: 'change' }]
}

const filteredAds = computed(() => {
  if (!filterDepartment.value) return advertisements.value
  return advertisements.value.filter(ad => ad.department_id === filterDepartment.value)
})

async function fetchData() {
  loading.value = true
  try {
    const [deptRes, adRes] = await Promise.all([
      departmentApi.getList(),
      advertisementApi.getList({ include_inactive: true })
    ])
    departments.value = deptRes.data
    advertisements.value = adRes.data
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
      department_id: row.department_id,
      title: row.title,
      image_path: row.image_path,
      aspect_ratio: row.aspect_ratio,
      sort_order: row.sort_order,
      is_active: row.is_active
    })
  } else {
    Object.assign(form, {
      department_id: null,
      title: '',
      image_path: '',
      aspect_ratio: '16:9',
      sort_order: 0,
      is_active: true
    })
  }
  
  dialogVisible.value = true
}

async function handleUpload(file) {
  uploading.value = true
  try {
    const res = await advertisementApi.upload(file)
    form.image_path = res.data.path
    ElMessage({ message: '图片上传成功', type: 'success' })
  } catch (e) {
    console.error(e)
  } finally {
    uploading.value = false
  }
  return false
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitting.value = true
  try {
    if (isEdit.value) {
      await advertisementApi.update(editId.value, form)
      ElMessage({ message: '广告更新成功', type: 'success' })
    } else {
      await advertisementApi.create(form)
      ElMessage({ message: '广告创建成功', type: 'success' })
    }
    dialogVisible.value = false
    fetchData()
  } catch (e) {
    console.error(e)
  } finally {
    submitting.value = false
  }
}

async function handleDelete(id) {
  try {
    await advertisementApi.delete(id)
    ElMessage({ message: '广告删除成功', type: 'success' })
    fetchData()
  } catch (e) {
    console.error(e)
  }
}

onMounted(fetchData)
</script>

<style lang="scss" scoped>
.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

// 广告网格
.ad-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.ad-card {
  background: var(--bg-tertiary);
  border: 1px solid var(--border-color);
  border-radius: 12px;
  overflow: hidden;
  transition: border-color 0.3s ease, box-shadow 0.3s ease, transform 0.3s ease;
  
  &:hover {
    border-color: rgba(212, 175, 55, 0.3);
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.3);
    transform: translateY(-4px);
  }
  
  .ad-image {
    position: relative;
    background: var(--bg-secondary);
    
    .el-image {
      width: 100%;
      height: 100%;
    }
    
    .ad-ratio {
      position: absolute;
      top: 10px;
      left: 10px;
      padding: 4px 10px;
      background: rgba(0, 0, 0, 0.7);
      backdrop-filter: blur(4px);
      border-radius: 6px;
      font-size: 12px;
      font-weight: 600;
      color: var(--gold-primary);
    }
    
    .ad-status {
      position: absolute;
      top: 10px;
      right: 10px;
      padding: 4px 10px;
      background: rgba(144, 147, 153, 0.9);
      border-radius: 6px;
      font-size: 12px;
      font-weight: 500;
      color: #fff;
      
      &.active {
        background: rgba(103, 194, 58, 0.9);
      }
    }
  }
  
  .ad-content {
    padding: 16px;
    
    .ad-title {
      font-size: 15px;
      font-weight: 600;
      color: var(--text-primary);
      margin-bottom: 10px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    
    .ad-meta {
      display: flex;
      justify-content: space-between;
      align-items: center;
      
      .ad-dept {
        display: flex;
        align-items: center;
        gap: 4px;
        font-size: 13px;
        color: var(--text-muted);
        
        .el-icon {
          color: var(--gold-primary);
        }
      }
      
      .ad-sort {
        font-size: 12px;
        color: var(--text-muted);
      }
    }
  }
  
  .ad-actions {
    display: flex;
    justify-content: flex-end;
    gap: 8px;
    padding: 12px 16px;
    border-top: 1px solid var(--border-color);
    background: var(--bg-secondary);
  }
}

// 上传区域
.upload-area {
  .upload-trigger {
    width: 100%;
    border: 2px dashed var(--border-color);
    border-radius: 12px;
    cursor: pointer;
    transition: all 0.3s ease;
    overflow: hidden;
    
    &:hover {
      border-color: var(--gold-primary);
    }
    
    &.has-image {
      border-style: solid;
      
      .preview-image {
        width: 100%;
        height: 100%;
      }
    }
    
    .upload-placeholder {
      height: 100%;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 8px;
      color: var(--text-muted);
      
      .el-icon {
        color: var(--gold-primary);
      }
      
      .upload-hint {
        font-size: 12px;
        color: var(--text-muted);
      }
    }
  }
  
  .remove-btn {
    margin-top: 8px;
  }
}

// 比例选择
.ratio-group {
  :deep(.el-radio-button__inner) {
    background: var(--bg-tertiary);
    border-color: var(--border-color);
    color: var(--text-secondary);
    
    &:hover {
      color: var(--gold-primary);
    }
  }
  
  :deep(.el-radio-button__original-radio:checked + .el-radio-button__inner) {
    background: var(--gold-gradient);
    border-color: var(--gold-primary);
    color: var(--bg-primary);
    box-shadow: none;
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
