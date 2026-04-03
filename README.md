# 广告图片预览系统

## 1 How to Run

### Docker 一键部署

```bash
# 启动所有服务
docker-compose up --build -d

# 查看日志
docker-compose logs -f
```

### 访问地址

- **管理后台**: http://localhost:8081
- **用户展示端**: http://localhost:8082
- **后端 API**: http://localhost:8000/docs

## 2 Services

| 服务名称 | 目录 | 端口 | 说明 |
|----------|------|------|------|
| backend | `/backend` | 8000 | Python FastAPI 后端服务，提供 API 和 WebSocket 支持 |
| frontend-admin | `/frontend-admin` | 8081 | 管理后台，提供广告上传、部门管理和播放配置，黑金风格 UI |
| frontend-user | `/frontend-user` | 8082 | 用户展示端，大屏展示广告图片，支持实时配置同步，黑金风格 UI |

## 3 测试账号

| 角色 | 用户名 | 密码 | 说明 |
|------|--------|------|------|
| 管理员 | admin | admin123 | 拥有所有权限 |

## 4 题目内容

使用Python开发一个局域网访问的广告图片预览网页应用，具体需求如下：1. **核心功能**：- 实现广告图片预览功能，支持4:3、16:9等多种图片尺寸的自适应展示- 按部门分类展示广告图片（如A部门、B部门、C部门等）- 提供部门选择功能，用户可选择对应部门查看其广告图片- 支持多种图片播放模式：循环播放、单次播放、手动翻看2. **系统架构**：- 开发Python后端服务，实现图片管理、配置管理和实时数据同步功能- 构建前端网页界面，实现图片展示、播放控制和部门切换功能- 实现后端配置与前端展示的实时同步机制，确保后端修改后前端无需刷新即可更新3. **UI/UX要求**：- 采用黑金系设计风格，整体配色以黑色和金色为主- 界面设计需简洁大方，突出广告图片内容- 实现响应式布局，确保在不同设备上均有良好显示效果- 提供直观的播放控制按钮（播放/暂停、上一张/下一张、循环切换等）4. **技术要求**：- 后端可选用Python Web框架（如Flask、Django等）- 前端可使用HTML、CSS、JavaScript及相关框架（如Vue.js、React等）- 实现前后端数据通信，可考虑使用WebSocket技术实现实时同步- 图片存储可采用本地文件系统或轻量级数据库5. **部署要求**：- 确保应用可在局域网环境下稳定运行- 提供简单的部署和配置方法，方便在局域网内访问

---

## 详细功能特性

### 管理后台 (Frontend-Admin)
-   **部门管理**: 创建、修改、删除部门信息。
-   **广告管理**: 上传广告图片，关联部门，设置播放时长。
-   **播放配置**: 设置全局播放模式（循环、单次、手动），设置轮播间隔。
-   **实时预览**: 在管理后台直接预览播放效果。

### 用户展示端 (Frontend-User)
-   **自适应展示**: 支持 4:3, 16:9 等多种比例图片的完美展示。
-   **实时同步**: 通过 WebSocket 实时接收管理端的配置变更和内容更新。
-   **播放控制**: 支持暂停、播放、手动切换。
-   **沉浸式体验**: 全屏黑金风格设计。

### 后端 (Backend)
-   **RESTful API**: 提供标准的 HTTP 接口。
-   **WebSocket**: 实现配置和指令的实时推送。
-   **数据持久化**: 使用 SQLite 数据库。

## 项目结构

```
.
├── backend/                # Python FastAPI 后端服务
│   ├── app/                # 应用代码
│   │   ├── api/            # 路由定义
│   │   ├── core/           # 核心配置与工具
│   │   ├── models/         # 数据库模型
│   │   ├── schemas/        # Pydantic 数据模型
│   │   ├── services/       # 业务逻辑服务
│   │   └── main.py         # 入口文件
│   ├── Dockerfile          # 后端镜像构建文件
│   └── requirements.txt    # Python 依赖
├── frontend-admin/         # 管理后台 (Vue 3 + Element Plus)
│   ├── src/
│   │   ├── api/            # API 接口封装
│   │   ├── layouts/        # 页面布局
│   │   ├── views/          # 页面视图
│   │   └── App.vue         # 根组件
│   ├── Dockerfile          # 前端镜像构建文件 (多阶段构建)
│   ├── nginx.conf          # Nginx 配置
│   └── vite.config.js      # Vite 配置
├── frontend-user/          # 用户展示端 (Vue 3)
│   ├── src/
│   │   └── App.vue         # 核心逻辑与展示组件
│   ├── Dockerfile          # 前端镜像构建文件
│   ├── nginx.conf          # Nginx 配置
│   └── vite.config.js      # Vite 配置
├── docker-compose.yml      # 容器编排配置
├── .gitignore              # Git 忽略配置
└── README.md               # 项目文档
```
