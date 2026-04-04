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
          @change="handleDepartmentChange"
        >
          <el-option
            v-for="dept in departments"
            :key="dept.id"
            :label="dept.name"
            :value="dept.id"
          />
        </el-select>

        <el-button
          :type="sortMode ? 'warning' : 'default'"
          @click="toggleSortMode"
          :class="{ 'sort-mode-active': sortMode }"
        >
          <el-icon><Rank /></el-icon>
          {{ sortMode ? "退出排序" : "排序模式" }}
        </el-button>

        <el-button @click="openSortHistoryDialog">
          <el-icon><Clock /></el-icon>
          排序历史
        </el-button>

        <el-button type="primary" @click="openDialog()">
          <el-icon><Plus /></el-icon>
          新建广告
        </el-button>
      </div>
    </div>

    <!-- 排序模式提示条 -->
    <div v-if="sortMode" class="sort-mode-bar">
      <div class="sort-mode-info">
        <el-icon class="info-icon"><InfoFilled /></el-icon>
        <span>当前处于排序模式，拖拽卡片调整播放顺序</span>
      </div>
      <div class="sort-mode-actions">
        <el-button size="small" @click="cancelSortMode"> 取消 </el-button>
        <el-button
          type="primary"
          size="small"
          @click="saveSortOrder"
          :loading="savingSort"
        >
          <el-icon><Check /></el-icon>
          保存排序
        </el-button>
      </div>
    </div>

    <!-- 广告列表 -->
    <div class="ad-grid" v-if="displayAds.length" v-loading="loading">
      <!-- 排序模式 -->
      <Sortable
        :list="sortableAds"
        v-if="sortMode"
        item-key="id"
        :options="sortOptions"
        tag="div"
        class="sortable-grid"
        @update="handleSortUpdate"
      >
        <template #item="{ element: ad, index }">
          <div class="ad-card sort-mode-card">
            <div class="card-header">
              <div class="drag-handle">
                <el-icon class="drag-icon"><Rank /></el-icon>
                <span class="order-badge">{{ index + 1 }}</span>
              </div>
              <div class="card-title">{{ ad.title }}</div>
              <div class="card-status" :class="{ active: ad.is_active }">
                {{ ad.is_active ? "启用" : "禁用" }}
              </div>
            </div>
            <div
              class="ad-image"
              :style="{ aspectRatio: ad.aspect_ratio.replace(':', '/') }"
            >
              <el-image
                :src="ad.image_path"
                :preview-src-list="[ad.image_path]"
                preview-teleported
                fit="contain"
              />
              <div class="ad-ratio">{{ ad.aspect_ratio }}</div>
            </div>
            <div class="card-footer">
              <span class="dept-name">
                <el-icon><OfficeBuilding /></el-icon>
                {{ ad.department_name }}
              </span>
            </div>
          </div>
        </template>
      </Sortable>

      <!-- 普通模式 -->
      <template v-else>
        <div
          class="ad-card normal-card"
          v-for="(ad, index) in displayAds"
          :key="ad.id"
        >
          <div class="card-header">
            <div class="order-badge normal-order">
              {{ index + 1 }}
            </div>
            <div class="card-title">{{ ad.title }}</div>
            <div class="card-status" :class="{ active: ad.is_active }">
              {{ ad.is_active ? "启用" : "禁用" }}
            </div>
          </div>
          <div
            class="ad-image"
            :style="{ aspectRatio: ad.aspect_ratio.replace(':', '/') }"
          >
            <el-image
              :src="ad.image_path"
              :preview-src-list="[ad.image_path]"
              preview-teleported
              fit="contain"
            />
            <div class="ad-ratio">{{ ad.aspect_ratio }}</div>
          </div>
          <div class="card-footer">
            <span class="dept-name">
              <el-icon><OfficeBuilding /></el-icon>
              {{ ad.department_name }}
            </span>
            <div class="card-actions">
              <el-button
                type="primary"
                link
                size="small"
                @click="openDialog(ad)"
              >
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
                  <el-button type="danger" link size="small">
                    <el-icon><Delete /></el-icon>
                    删除
                  </el-button>
                </template>
              </el-popconfirm>
            </div>
          </div>
        </div>
      </template>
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
          <el-select
            v-model="form.department_id"
            placeholder="请选择部门"
            style="width: 100%"
          >
            <el-option
              v-for="dept in departments"
              :key="dept.id"
              :label="dept.name"
              :value="dept.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="广告标题" prop="title">
          <el-input
            v-model="form.title"
            placeholder="请输入广告标题"
            maxlength="50"
            show-word-limit
          />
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
                  <el-icon :size="32" v-else class="is-loading"
                    ><Loading
                  /></el-icon>
                  <span>{{ uploading ? "上传中..." : "点击上传图片" }}</span>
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
          {{ isEdit ? "保存修改" : "创建广告" }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 排序历史弹窗 -->
    <el-dialog
      v-model="sortHistoryVisible"
      title="排序历史"
      width="700px"
      destroy-on-close
    >
      <div class="sort-history-filter">
        <el-select
          v-model="historyFilterDepartment"
          placeholder="全部部门"
          clearable
          style="width: 160px"
          @change="fetchSortHistory"
        >
          <el-option
            v-for="dept in departments"
            :key="dept.id"
            :label="dept.name"
            :value="dept.id"
          />
        </el-select>
      </div>

      <div class="sort-history-list" v-loading="historyLoading">
        <div v-if="sortHistory.length === 0" class="empty-history">
          <el-empty description="暂无排序历史记录" />
        </div>
        <div v-else>
          <div class="history-item" v-for="item in sortHistory" :key="item.id">
            <div class="history-icon">
              <el-icon><Rank /></el-icon>
            </div>
            <div class="history-content">
              <div class="history-title">
                <span class="ad-name">{{ item.advertisement_title }}</span>
                <span class="position-change">
                  从第 <span class="old-pos">{{ item.old_position }}</span> 位
                  移到第 <span class="new-pos">{{ item.new_position }}</span> 位
                </span>
              </div>
              <div class="history-meta">
                <span class="operator">
                  <el-icon><User /></el-icon>
                  {{ item.operator_name }}
                </span>
                <span class="time">
                  <el-icon><Clock /></el-icon>
                  {{ formatTime(item.created_at) }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <template #footer>
        <el-button @click="sortHistoryVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from "vue";
import { departmentApi, advertisementApi, sortHistoryApi } from "../api";
import { ElMessage } from "element-plus";
import { Sortable } from "sortablejs-vue3";

const loading = ref(false);
const uploading = ref(false);
const departments = ref([]);
const advertisements = ref([]);
const filterDepartment = ref(null);
const dialogVisible = ref(false);
const isEdit = ref(false);
const submitting = ref(false);
const formRef = ref();
const editId = ref(null);

// 排序模式相关
const sortMode = ref(false);
const savingSort = ref(false);
const originalAds = ref([]);
const sortableAds = ref([]);

const sortOptions = {
  handle: ".drag-handle",
  ghostClass: "ghost",
  chosenClass: "chosen",
  animation: 200,
};

// 排序历史相关
const sortHistoryVisible = ref(false);
const sortHistory = ref([]);
const historyLoading = ref(false);
const historyFilterDepartment = ref(null);

const previewStyle = computed(() => {
  const ratioMap = {
    "16:9": "16/9",
    "4:3": "4/3",
    "1:1": "1/1",
    "9:16": "9/16",
  };
  return {
    aspectRatio: ratioMap[form.aspect_ratio] || "16/9",
    height: "auto",
    minHeight: "180px",
  };
});

const form = reactive({
  department_id: null,
  title: "",
  image_path: "",
  aspect_ratio: "16:9",
  sort_order: 0,
  is_active: true,
});

const rules = {
  department_id: [{ required: true, message: "请选择部门", trigger: "change" }],
  title: [{ required: true, message: "请输入广告标题", trigger: "blur" }],
  image_path: [
    { required: true, message: "请上传广告图片", trigger: "change" },
  ],
};

const filteredAds = computed(() => {
  let result = advertisements.value;
  if (filterDepartment.value) {
    result = result.filter((ad) => ad.department_id === filterDepartment.value);
  }
  return result;
});

// 显示用的广告列表
const displayAds = computed(() => {
  if (sortMode.value) {
    return sortableAds.value;
  }
  return filteredAds.value;
});

async function fetchData() {
  loading.value = true;
  try {
    const [deptRes, adRes] = await Promise.all([
      departmentApi.getList(),
      advertisementApi.getList({ include_inactive: true }),
    ]);
    departments.value = deptRes.data;
    advertisements.value = adRes.data;
  } catch (e) {
    console.error(e);
  } finally {
    loading.value = false;
  }
}

function openDialog(row = null) {
  isEdit.value = !!row;
  editId.value = row?.id || null;

  if (row) {
    Object.assign(form, {
      department_id: row.department_id,
      title: row.title,
      image_path: row.image_path,
      aspect_ratio: row.aspect_ratio,
      sort_order: row.sort_order,
      is_active: row.is_active,
    });
  } else {
    Object.assign(form, {
      department_id: null,
      title: "",
      image_path: "",
      aspect_ratio: "16:9",
      sort_order: 0,
      is_active: true,
    });
  }

  dialogVisible.value = true;
}

async function handleUpload(file) {
  uploading.value = true;
  try {
    const res = await advertisementApi.upload(file);
    form.image_path = res.data.path;
    ElMessage({ message: "图片上传成功", type: "success" });
  } catch (e) {
    console.error(e);
  } finally {
    uploading.value = false;
  }
  return false;
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false);
  if (!valid) return;

  submitting.value = true;
  try {
    if (isEdit.value) {
      await advertisementApi.update(editId.value, form);
      ElMessage({ message: "广告更新成功", type: "success" });
    } else {
      await advertisementApi.create(form);
      ElMessage({ message: "广告创建成功", type: "success" });
    }
    dialogVisible.value = false;
    fetchData();
  } catch (e) {
    console.error(e);
  } finally {
    submitting.value = false;
  }
}

async function handleDelete(id) {
  try {
    await advertisementApi.delete(id);
    ElMessage({ message: "广告删除成功", type: "success" });
    fetchData();
  } catch (e) {
    console.error(e);
  }
}

function handleDepartmentChange() {
  if (sortMode.value) {
    cancelSortMode();
  }
}

// 排序模式相关
function toggleSortMode() {
  if (sortMode.value) {
    cancelSortMode();
  } else {
    enterSortMode();
  }
}

function enterSortMode() {
  if (filteredAds.value.length < 2) {
    ElMessage.warning("至少需要2个广告才能排序");
    return;
  }
  // 深拷贝当前过滤后的广告列表到 sortableAds
  originalAds.value = JSON.parse(JSON.stringify(filteredAds.value));
  sortableAds.value = JSON.parse(JSON.stringify(filteredAds.value));
  sortMode.value = true;
}

function cancelSortMode() {
  sortMode.value = false;
  sortableAds.value = [];
  originalAds.value = [];
}

function handleSortUpdate(evt) {
  // 排序更新时触发，sortableAds 已经被 Sortable 组件修改
}

async function saveSortOrder() {
  if (sortableAds.value.length === 0) {
    sortMode.value = false;
    return;
  }

  // 检查是否有变化
  const hasChanged = sortableAds.value.some((ad, index) => {
    return originalAds.value[index]?.id !== ad.id;
  });

  if (!hasChanged) {
    ElMessage.info("顺序未发生变化");
    sortMode.value = false;
    sortableAds.value = [];
    originalAds.value = [];
    return;
  }

  savingSort.value = true;
  try {
    const adIds = sortableAds.value.map((ad) => ad.id);
    const departmentId =
      filterDepartment.value || sortableAds.value[0]?.department_id;

    await advertisementApi.reorder({
      department_id: departmentId,
      ad_ids: adIds,
    });

    ElMessage.success("排序保存成功");
    sortMode.value = false;
    sortableAds.value = [];
    originalAds.value = [];
    fetchData();
  } catch (e) {
    console.error(e);
  } finally {
    savingSort.value = false;
  }
}

// 排序历史相关
function openSortHistoryDialog() {
  sortHistoryVisible.value = true;
  historyFilterDepartment.value = filterDepartment.value;
  fetchSortHistory();
}

async function fetchSortHistory() {
  historyLoading.value = true;
  try {
    const params = { limit: 20 };
    if (historyFilterDepartment.value) {
      params.department_id = historyFilterDepartment.value;
    }
    const res = await sortHistoryApi.getList(params);
    sortHistory.value = res.data;
  } catch (e) {
    console.error(e);
  } finally {
    historyLoading.value = false;
  }
}

function formatTime(timeStr) {
  if (!timeStr) return "";
  const date = new Date(timeStr);
  return date.toLocaleString("zh-CN", {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
}

onMounted(fetchData);
</script>

<style lang="scss" scoped>
.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;

  .sort-mode-active {
    background: linear-gradient(135deg, #e6a23c, #d4af37);
    border-color: #d4af37;
    color: #fff;
  }
}

// 排序模式提示条
.sort-mode-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 20px;
  margin-bottom: 20px;
  background: linear-gradient(
    135deg,
    rgba(230, 162, 60, 0.15),
    rgba(212, 175, 55, 0.1)
  );
  border: 1px solid rgba(230, 162, 60, 0.4);
  border-radius: 10px;

  .sort-mode-info {
    display: flex;
    align-items: center;
    gap: 8px;

    .info-icon {
      color: #e6a23c;
      font-size: 18px;
    }

    span {
      color: var(--text-secondary);
      font-size: 14px;
    }
  }

  .sort-mode-actions {
    display: flex;
    gap: 8px;
  }
}

// 广告网格
.ad-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.sortable-grid {
  display: contents;
}

.ad-card {
  background: var(--bg-tertiary);
  border: 1px solid var(--border-color);
  border-radius: 12px;
  overflow: hidden;
  transition:
    border-color 0.3s ease,
    box-shadow 0.3s ease,
    transform 0.3s ease;

  &:hover {
    border-color: rgba(212, 175, 55, 0.3);
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.3);
    transform: translateY(-2px);
  }

  // 卡片头部
  .card-header {
    display: flex;
    align-items: center;
    padding: 12px 16px;
    background: var(--bg-secondary);
    border-bottom: 1px solid var(--border-color);

    .card-title {
      flex: 1;
      font-size: 14px;
      font-weight: 600;
      color: var(--text-primary);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      margin: 0 12px;
    }

    .card-status {
      padding: 3px 10px;
      background: rgba(144, 147, 153, 0.2);
      border-radius: 4px;
      font-size: 12px;
      font-weight: 500;
      color: #909399;
      flex-shrink: 0;

      &.active {
        background: rgba(103, 194, 58, 0.15);
        color: #67c23a;
      }
    }
  }

  // 排序模式卡片
  &.sort-mode-card {
    cursor: grab;

    &:active {
      cursor: grabbing;
    }

    .drag-handle {
      display: flex;
      align-items: center;
      gap: 6px;
      padding: 4px 10px;
      background: linear-gradient(135deg, #e6a23c, #d4af37);
      border-radius: 6px;
      color: #fff;
      cursor: grab;
      flex-shrink: 0;

      .drag-icon {
        font-size: 16px;
      }

      .order-badge {
        font-size: 13px;
        font-weight: 700;
        min-width: 20px;
        text-align: center;
      }
    }
  }

  // 普通模式卡片
  &.normal-card {
    .order-badge.normal-order {
      width: 28px;
      height: 28px;
      display: flex;
      align-items: center;
      justify-content: center;
      background: var(--bg-tertiary);
      border: 1px solid var(--border-color);
      border-radius: 6px;
      font-size: 13px;
      font-weight: 600;
      color: var(--gold-primary);
      flex-shrink: 0;
    }
  }

  .ad-image {
    position: relative;
    background: var(--bg-secondary);
    aspect-ratio: 16/9;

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
  }

  // 卡片底部
  .card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 16px;
    background: var(--bg-secondary);
    border-top: 1px solid var(--border-color);

    .dept-name {
      display: flex;
      align-items: center;
      gap: 4px;
      font-size: 13px;
      color: var(--text-muted);

      .el-icon {
        color: var(--gold-primary);
        font-size: 14px;
      }
    }

    .card-actions {
      display: flex;
      gap: 4px;
    }
  }
}

// 拖拽样式
:deep(.ghost) {
  opacity: 0.4;
  background: rgba(212, 175, 55, 0.1) !important;
  border: 2px dashed var(--gold-primary) !important;
}

:deep(.chosen) {
  transform: scale(1.02);
  box-shadow: 0 12px 40px rgba(212, 175, 55, 0.4);
  border-color: var(--gold-primary) !important;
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

// 排序历史
.sort-history-filter {
  margin-bottom: 16px;
}

.sort-history-list {
  max-height: 500px;
  overflow-y: auto;
}

.history-item {
  display: flex;
  gap: 12px;
  padding: 14px 16px;
  margin-bottom: 8px;
  background: var(--bg-tertiary);
  border: 1px solid var(--border-color);
  border-radius: 10px;
  transition: all 0.3s ease;

  &:hover {
    border-color: rgba(212, 175, 55, 0.3);
    background: rgba(212, 175, 55, 0.05);
  }

  .history-icon {
    width: 40px;
    height: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(
      135deg,
      rgba(212, 175, 55, 0.2),
      rgba(184, 150, 46, 0.1)
    );
    border-radius: 10px;
    color: var(--gold-primary);
    font-size: 20px;
    flex-shrink: 0;
  }

  .history-content {
    flex: 1;

    .history-title {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 6px;

      .ad-name {
        font-size: 14px;
        font-weight: 600;
        color: var(--text-primary);
      }

      .position-change {
        font-size: 13px;
        color: var(--text-secondary);

        .old-pos {
          color: #f56c6c;
          font-weight: 600;
        }

        .new-pos {
          color: #67c23a;
          font-weight: 600;
        }
      }
    }

    .history-meta {
      display: flex;
      gap: 16px;
      font-size: 12px;
      color: var(--text-muted);

      span {
        display: flex;
        align-items: center;
        gap: 4px;

        .el-icon {
          color: var(--gold-primary);
        }
      }
    }
  }
}

.empty-history {
  padding: 40px 0;
}
</style>
