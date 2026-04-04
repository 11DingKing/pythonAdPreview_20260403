import axios from "axios";
import { ElMessage } from "element-plus";
import { useUserStore } from "../stores/user";
import router from "../router";

const api = axios.create({
  baseURL: "",
  timeout: 30000,
});

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    const userStore = useUserStore();
    if (userStore.token) {
      config.headers.Authorization = `Bearer ${userStore.token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  },
);

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    const res = response.data;
    if (res.code !== 0) {
      ElMessage.error(res.message || "请求失败");
      return Promise.reject(new Error(res.message));
    }
    return res;
  },
  (error) => {
    if (error.response?.status === 401) {
      const userStore = useUserStore();
      userStore.logout();
      router.push("/login");
      ElMessage.error("登录已过期，请重新登录");
    } else {
      ElMessage.error(
        error.response?.data?.detail || error.message || "网络错误",
      );
    }
    return Promise.reject(error);
  },
);

export default api;

// API 方法
export const authApi = {
  login: (data) => api.post("/api/auth/login", data),
  logout: () => api.post("/api/auth/logout"),
  getMe: () => api.get("/api/auth/me"),
};

export const departmentApi = {
  getList: (params) => api.get("/api/departments", { params }),
  create: (data) => api.post("/api/departments", data),
  update: (id, data) => api.put(`/api/departments/${id}`, data),
  delete: (id) => api.delete(`/api/departments/${id}`),
};

export const advertisementApi = {
  getList: (params) => api.get("/api/advertisements", { params }),
  create: (data) => api.post("/api/advertisements", data),
  update: (id, data) => api.put(`/api/advertisements/${id}`, data),
  delete: (id) => api.delete(`/api/advertisements/${id}`),
  upload: (file) => {
    const formData = new FormData();
    formData.append("file", file);
    return api.post("/api/advertisements/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
  },
  reorder: (data) => api.post("/api/sort-history/reorder", data),
};

export const sortHistoryApi = {
  getList: (params) => api.get("/api/sort-history", { params }),
};

export const configApi = {
  get: (departmentId) => api.get(`/api/config/${departmentId}`),
  update: (departmentId, data) => api.put(`/api/config/${departmentId}`, data),
};
