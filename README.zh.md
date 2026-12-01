# Smart Screen 智能屏幕

[English](README.md) · **中文** · [Français](README.fr.md)

Smart Screen 是一套自托管的数字标牌系统，面向企业大堂和共享空间。它把公司文化、实时职场服务（时钟、天气、巴黎地铁/RER）、广告和员工公告集中在一块明亮、可配置的大屏上。

版式由一套简单模型驱动：**设备 → 版式 → 分区 → 播放列表 → 媒体**。一台设备可以使用五种内置版式之一，也可以使用自定义网格；每个媒体分区都有独立的有序播放列表。每个客户独立部署，拥有自己的 SQLite 数据库和上传目录。

**当前版本：`1.9.0`。**

## 现有功能

| 模块 | 能力 |
| --- | --- |
| 展示端 | 明亮、响应式播放器 `/display`；`?device=KEY` 选择已注册设备 |
| 版式 | 五种内置版式 + 自定义版式；实时分区预览；边界与重叠校验 |
| 分区 | `media` 分区承载播放列表；`service` 分区显示时钟、天气和地铁 |
| 媒体 | 图片按各自时长轮播（3–300 秒）；视频播放结束后切换；模糊背景与玻璃标题 |
| 广告 | JPG/PNG/GIF 图片，可加入任意媒体分区；默认 8 秒 |
| 公告 | 全部署共享的底部 ticker，支持通知、生日、活动、欢迎；优先级与生效时间窗 |
| 设备 | 一个部署可有多台设备，每台独立版式、服务设置、时区和语言 |
| 实时数据 | 默认 Open-Meteo 天气；配置 PRIM/Navitia key 后显示巴黎地铁和 RER |
| 管理端 | 五个标签页：内容库、广告库、公告、显示设备、版式 |
| 刷新 | 播放器每 60 秒拉取配置，无需手动刷新 |
| 韧性 | 最近一次有效配置缓存在 `localStorage`；Service Worker 缓存媒体和前端资源 |
| 多语言 | 展示端支持英语、法语、中文、德语、西班牙语 |
| 安全 | Basic Auth 管理登录；扩展名、MIME、文件签名三重校验；UUID 文件名 |
| 质量 | 26 项自动化测试：18 项 API + 8 项 provider |

## 架构

```text
浏览器（展示端 / 管理端）
        │  /api, /uploads
        ▼
   Nginx（同源反向代理，可选）
        │
        ▼
   Express 5 API ── SQLite（database.sqlite）
        │
        └── uploads/（磁盘媒体文件）
```

- **前端：** Vue 3 Composition API、Vue Router 5、Vite 8、Axios。
- **后端：** Node.js 22+、Express 5、Multer、`express-basic-auth`、`better-sqlite3`。
- **部署：** 每个客户一个 Node 进程和一个 SQLite 文件；Nginx 提供前端静态文件，并代理 `/api` 与 `/uploads`。

## 运行要求

- Node.js **22 或更新版本**，以及 npm。
- 可选：免费的 PRIM API key，用于真实巴黎地铁/RER。天气默认使用 Open-Meteo，无需 key。

## 快速启动

### 1. 后端

```powershell
cd backend
npm install
Copy-Item .env.example .env
# 编辑 .env，设置真实的 ADMIN_PASSWORD。
# 占位口令和包含 ":" 的口令会在启动时被拒绝。
npm start
```

API 监听 `http://localhost:3000`。可选演示媒体（仅在内容库为空时插入）：

```powershell
npm run seed
```

### 2. 前端

另开一个终端：

```powershell
cd frontend
npm install
npm run dev
```

打开：

- 默认大屏：`http://localhost:5173/display`
- 指定设备：`http://localhost:5173/display?device=branch-paris`
- 管理端：`http://localhost:5173/login`

Vite 开发服务器会把 `/api` 和 `/uploads` 代理到 3000 端口。

### 3. 首次配置

1. 在 `/login` 登录。
2. 打开 **Layouts**，选择内置版式，或新建自定义版式并添加分区。
   内置版式只读；需要修改时使用 **Duplicate**。
3. 打开 **Displays**，创建设备（key、名称、位置、版式），在大屏上打开它的播放器 URL。
4. 选中设备，配置 **Service settings**：天气位置、地铁站、时区和语言。
   点击 **Load lines**，勾选要展示的地铁/RER 线路并保存。不勾选表示显示所有线路。
5. 在每个媒体分区添加内容、调整顺序、设置图片时长，然后点击 **Save zone**。
6. 播放器会在 60 秒内自动更新。

## 实时数据

### 天气

默认使用 Open-Meteo，无需 key。默认位置是巴黎（`48.8566, 2.3522`）。可以用 `WEATHER_LAT` / `WEATHER_LON` 修改全局默认值，也可以在 **Displays → Service settings** 中为单台设备设置位置。

可选 provider：

- `WEATHER_PROVIDER=open-meteo`：默认，无需 key。
- `WEATHER_PROVIDER=qweather` 加 `QWEATHER_KEY`：可选。
- `WEATHER_PROVIDER=demo`：固定演示数据。

### 地铁与 RER

系统使用 Île-de-France Mobilités 官方的 PRIM Navitia API：

1. 在 <https://prim.iledefrance-mobilites.fr> 注册免费账号。
2. 创建应用并订阅 Navitia API。
3. 把 API key 写入 `backend/.env`：`PRIM_API_KEY=...`。
4. 把 `TRANSIT_STOP_AREA` 设为站名（如 `Gare de Lyon`）或 stop area id（如 `stop_area:IDFM:71364`）。
5. 重启后端。

后端使用 PRIM 的 `apikey: <token>` 请求头，班次缓存 4 分钟，单次请求超时 5 秒。默认配额约为每秒 5 次、每天 1,000 次。没有 key 时，服务区显示带 `DEMO` 标记的演示班次；上游失败时也会回退，并保留最近一次可用画面。

设备级设置会覆盖全局默认值。每台设备可以使用不同的站点、线路子集、时区和展示语言。

## 配置

后端（`backend/.env`）：

| 变量 | 必填 | 说明 |
| --- | --- | --- |
| `ADMIN_USERNAME` | 是 | 管理员用户名，默认 `admin` |
| `ADMIN_PASSWORD` | 是 | 真实口令；占位口令和 `:` 会被拒绝 |
| `PORT` | 否 | API 端口，默认 `3000` |
| `NODE_ENV` | 否 | `development` 或 `production` |
| `WEATHER_PROVIDER` | 否 | `open-meteo`（默认）、`qweather`、`demo` |
| `WEATHER_LAT` / `WEATHER_LON` | 否 | 默认坐标，默认巴黎 |
| `WEATHER_LOCATION` | 否 | 大屏显示的地点名，默认 `Paris, France` |
| `WEATHER_CACHE_TTL_MS` | 否 | 天气缓存时长，默认 10 分钟 |
| `QWEATHER_KEY` | 否 | 仅 `qweather` 需要 |
| `TRANSIT_PROVIDER` | 否 | `prim`（默认）或 `demo` |
| `PRIM_API_KEY` | 否 | PRIM token；为空时使用演示地铁 |
| `TRANSIT_STOP_AREA` | 否 | 站名或 `stop_area:IDFM:<id>`，默认 `Gare de Lyon` |
| `TRANSIT_STATION_NAME` | 否 | 使用原始 stop area id 时的屏幕显示名 |
| `TRANSIT_LINES` | 否 | 默认线路过滤，如 `1,14,A` |
| `TRANSIT_MAX_LINES` | 否 | 最多显示的线路数，默认 `3` |
| `TRANSIT_CACHE_TTL_MS` | 否 | 班次缓存时长，默认 4 分钟 |
| `CORS_ORIGIN` | 否 | 允许的来源，逗号分隔或 `*` |
| `DB_PATH` | 否 | SQLite 路径，便于测试或挂载卷 |
| `UPLOAD_DIR` | 否 | 上传目录，便于测试或挂载卷 |

前端构建（`frontend/.env.production`）：

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `VITE_API_BASE_URL` | `/api` | API 基础路径 |
| `VITE_UPLOADS_BASE_URL` | 空 | 上传文件来源；空表示同源 |

默认都是相对路径，客户更换域名时不需要重新构建。

## 测试与构建

```powershell
cd backend
npm test                 # 使用临时数据库和上传目录

cd ../frontend
npm run build            # 生产构建输出到 frontend/dist
```

API 测试覆盖上传校验、鉴权、展示契约、播放列表、设备、服务设置、地铁线路发现、自定义版式和公告。Provider 测试覆盖 Open-Meteo/QWeather 归一化、巴黎时间解析、站点解析和 PRIM 回退行为。

## 部署

单客户本地部署（Nginx + systemd + SQLite）见 [docs/deployment.md](docs/deployment.md) 和 [deploy/nginx.conf.example](deploy/nginx.conf.example)。

简要步骤：

1. `npm run build` 构建前端。
2. Nginx 提供 `frontend/dist`，并把 `/api`、`/uploads` 代理到 Node。
3. 用 systemd 运行后端，`backend/.env` 不进入版本库。
4. 同时备份 `backend/database.sqlite` 和 `backend/uploads/`。

## 文档

- [中文操作手册](docs/智慧企业信息展示系统_操作手册_V2.0.docx) / [PDF](docs/智慧企业信息展示系统_操作手册_V2.0.pdf)
- [English operator manual](docs/Smart-Screen_Operator-Manual_V2.0_en.docx) / [PDF](docs/Smart-Screen_Operator-Manual_V2.0_en.pdf)
- [数据 API](docs/data-apis.md)
- [部署指南](docs/deployment.md)
- [待开发清单](docs/BACKLOG.md) — 只记录方向，不排期
- [文档索引](docs/README.md)

## 项目结构

```text
smart-screen/
├── backend/
│   ├── config.js              # 环境变量校验
│   ├── db.js                  # SQLite 连接与迁移
│   ├── migrations/            # 有序 SQL 迁移
│   ├── lib/                   # 上传、展示、版式、天气、地铁、公告
│   ├── middleware/            # 鉴权与错误处理
│   ├── routes/                # 内容、广告、数据、展示、设备、版式、分区、公告
│   ├── scripts/seed.js        # 可选演示数据
│   ├── test/                  # API 与 provider 测试
│   └── app.js                 # Express 应用与优雅关闭
├── frontend/
│   ├── src/components/        # MediaZone、ServiceScreen、公告 ticker、版式编辑器
│   ├── src/views/             # Display、Admin、Login
│   ├── src/styles/theme.css   # 明亮工作室主题
│   ├── src/i18n.js            # 五种展示语言
│   ├── public/sw.js           # 离线媒体与资源缓存
│   └── vite.config.js
├── deploy/                    # Nginx 与 systemd 示例
├── docs/                      # 手册、API、部署、待开发清单
└── README.md
```

## 安全说明

- 每个客户使用独立的 `ADMIN_PASSWORD`，不要提交 `backend/.env`。
- 如果实例可从局域网外访问，请在 Nginx 终止 HTTPS。
- 上传文件使用 UUID 文件名，并校验扩展名、声明 MIME 和文件签名。
- 当前版本只有单个管理员账号，没有角色分离和审计日志。相关计划见 [待开发清单](docs/BACKLOG.md)。

## 许可证

内部项目。对外分发前请补充许可证。
