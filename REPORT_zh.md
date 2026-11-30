# Smart Enterprise Information Display · 初版项目报告

> **报告对象**： 
> **报告版本**：v1.3.0  
> **报告日期**：2026-11-09  

---

## 一、项目概述

**Smart Enterprise Information Display（智慧企业信息展示系统）** 是一套面向企业办公场景的数字标牌（Digital Signage）全栈 Web 应用。系统通过统一的大屏看板，集中展示**企业文化媒体、员工实时服务信息（天气、地铁）、商业广告**三大板块，并配套**带鉴权的后台管理面板**实现内容的上传、轮播与删除。

技术栈为前后端分离架构：前端 Vue 3 + Vite，后端 Node.js + Express 5 + SQLite，适合在企业内网服务器集中部署、客户端大屏仅需浏览器访问的轻量场景。系统已完成四轮迭代，当前版本达到"客户试点部署"标准。

---

## 二、目标用户与使用场景

| 角色 | 场景 |
|------|------|
| 企业行政 / 品牌部门 | 在办公区大屏轮播企业文化宣传图 / 视频 |
| 员工 | 通勤时查看天气、地铁到站、企业公告 |
| 广告投放方 | 在指定广告位轮播商业广告 |
| 系统管理员 | 通过 Admin 面板登录后上传 / 删除素材，无需改代码 |

---

## 三、功能范围（v1.3.0）

### 3.1 展示端（`/display`）

- **顶部全局状态栏**：品牌标识 + 系统在线指示灯
- **左侧大区**：企业文化媒体轮播
  - 图片：6 秒自动切换
  - 视频：播完自动切下一条（`@ended` 事件驱动，无 loop 冲突）
  - 支持 WebVTT 字幕轨（captions / descriptions）
- **右上**：数字时钟（en-GB 24 小时制）、日期、天气（温度 / 描述）
- **右下**：广告轮播（8 秒切换，带 "Advertisement" 合规标识）
- **地铁卡片**：实时到站进度条（按剩余分钟动态计算宽度，带平滑过渡）

### 3.2 管理端（`/login` → `/admin`）

- **登录页**：用户 / 密码表单，提交后向后端 `GET /api/auth-check` 发起真实探测验证，成功才写入会话并跳转；失败提示 "Invalid username or password"
- **路由守卫**：访问 `/admin` 前异步调用 `api.checkAuth()` 二次校验，凭据失效自动清 session 并踢回登录页
- **内容管理**：标题、类型（图片 / 视频）、目标屏幕（culture / service）、文件上传、列表查看、删除（级联删除物理文件）
- **广告管理**：标题、文件上传、列表查看、删除（同样级联删除物理文件）
- **上传前校验**：格式白名单（JPG / PNG / GIF / MP4）、大小 ≤ 10MB，前后端双重限制
- **交互细节**：上传按钮 loading 态（内容 / 广告两个状态独立）、失败弹窗提示、删除二次确认

### 3.3 后端 API

| 方法 | 路径 | 鉴权 | 说明 |
|------|------|------|------|
| GET | `/api/auth-check` | ✅ Basic Auth | 登录凭据探测 |
| GET | `/api/content` | ❌ | 全部内容 |
| GET | `/api/content/screen/:type` | ❌ | 按屏幕类型筛选 |
| POST | `/api/content` | ✅ | 上传内容 |
| DELETE | `/api/content/:id` | ✅ | 删除内容 + 物理文件 |
| GET | `/api/ad` | ❌ | 全部广告 |
| POST | `/api/ad` | ✅ | 上传广告 |
| DELETE | `/api/ad/:id` | ✅ | 删除广告 + 物理文件 |
| GET | `/api/data/weather` | ❌ | 天气（QWeather，未配 Key 时返回 mock） |
| GET | `/api/data/metro` | ❌ | 地铁（当前 mock） |

> **读接口公开、写接口鉴权**：展示端无需登录即可轮播，管理端写操作受 Basic Auth 保护，符合数字标牌"公屏 + 私管"的常规安全模型。

---

## 四、技术架构

```text
浏览器（Display / Login / Admin）
        │  HTTP (axios，拦截器自动注入 Basic Auth)
        ▼
Vite Dev Server :5173 ──proxy──► Express :3000
                                    │
                    ┌───────────────┼───────────────┐
                    ▼               ▼               ▼
              /api/content      /api/ad         /api/data
                    │               │               │
                    ▼               ▼               ▼
              better-sqlite3    uploads/       QWeather / mock
              (database.sqlite)
                    │
                    ▼
           middleware/auth.js（共享 Basic Auth）
```

- **数据层**：SQLite 单文件库，`content`、`ad` 两张表，`sort_order` 字段预留排序能力
- **文件层**：Multer 落盘至 `backend/uploads/`，DB 存相对路径，通过 `/uploads` 静态目录暴露
- **鉴权层**：`backend/middleware/auth.js` 单点定义 Basic Auth，`app.js` / `content.js` / `ad.js` 三处共用，改密码只需改一处
- **配置层**：前后端各一份 `.env.example`，后端含 `PORT` / `ADMIN_USERNAME` / `ADMIN_PASSWORD` / `QWEATHER_KEY`，前端含 `VITE_API_BASE_URL` / `VITE_UPLOADS_BASE_URL`
- **前后端解耦**：前端可独立 `npm run build` 静态托管，后端可独立部署至企业服务器

---

## 五、交付完成度评估

| 维度 | 评分 | 说明 |
|------|------|------|
| 核心展示功能 | ★★★★★ | 三大板块齐全，图片 / 视频轮播逻辑健壮 |
| 内容管理 | ★★★★★ | 增删查完整，含校验、loading、错误处理、级联删文件 |
| 数据接入 | ★★★★☆ | 天气参数化 + mock 兜底；地铁为 mock（真实数据需另接） |
| 安全性 | ★★★★★ | 写接口 Basic Auth、登录真实探测、路由守卫二次校验、凭据单点配置 |
| 部署就绪度 | ★★★★★ | API / 资源基址可配、环境变量模板齐全、Node 版本对齐 |
| 无障碍 / 合规 | ★★★★☆ | 有 aria 标签、广告合规标识、视频字幕轨（vtt 已提供） |
| 文档 | ★★★★☆ | README 完整，含环境变量、运行步骤、部署说明、协议限制提示 |

**综合：可进入客户试点部署（Pilot Ready）。**

---

## 六、运行与部署

### 6.1 环境要求

- **Node.js ≥ 22**（`better-sqlite3@13` 硬性要求）
- npm（随 Node 安装）

### 6.2 本地运行（两个终端）

**终端 1 · 后端**

```bash
cd backend
cp .env.example .env        # 然后编辑 .env，务必设置 ADMIN_PASSWORD
npm install
npm start                   # http://localhost:3000
```

**终端 2 · 前端**

```bash
cd frontend
cp .env.example .env        # 默认值即可用于本地开发
npm install
npm run dev                 # http://localhost:5173
```

### 6.3 访问入口

- 展示大屏：`http://localhost:5173/display`
- 管理登录：`http://localhost:5173/login`（凭据见 `backend/.env`）

### 6.4 生产部署要点

- **前端**：`npm run build` 产出静态文件，Nginx / Apache 托管；客户端大屏仅需浏览器，**无需本地 Node 环境**
- **后端**：部署于企业内网服务器，暴露 `3000`（或自定义 `PORT`）
- **资源基址**：生产环境需在 `frontend/.env` 设置 `VITE_API_BASE_URL`（如 `https://api.example.com/api`）与 `VITE_UPLOADS_BASE_URL`（如 `https://api.example.com`）
- **备份**：定期备份 `backend/database.sqlite` 与 `backend/uploads/` 目录

### 6.5 关键配置注意事项

1. `ADMIN_PASSWORD` **必须设置**，无内置默认密码；密码**不要含冒号 `:`**（HTTP Basic Auth 协议限制）
2. 若修改后端 `PORT`，需同步修改 `frontend/vite.config.js` 的 proxy target
3. 天气默认定位为巴黎（`2.35,48.85`），可通过 `?location=` 传经纬度或 QWeather LocationID
4. 字幕文件须置于 `frontend/public/`，格式为合法 WebVTT（UTF-8，首行 `WEBVTT`）

---

## 七、已知限制与后续迭代建议

### 7.1 已知限制（建议写入验收单）

| 项 | 说明 |
|----|------|
| 地铁数据 | 当前为模拟数据，非真实到站；真实接入需另签数据源（如 Citymapper / RATP API） |
| 天气数据 | 未配 `QWEATHER_KEY` 时返回固定 mock；配置后走 QWeather 实时接口 |
| 鉴权模型 | Basic Auth 单账号，适合内网试点；多账号 / 权限分级 / 审计日志需下一阶段 |
| 内容编辑 | 当前仅支持"上传 + 删除"，不支持编辑标题 / 排序；`sort_order` 字段已预留 |
| AQI | 已移除以避免误导（如需展示需接 QWeather 空气质量接口） |

### 7.2 后续迭代建议（按优先级）

**P1（首个正式版可考虑）**

1. 内容编辑与拖拽排序 UI（复用 `sort_order` 字段）
2. 地铁真实数据接入（视客户数据源情况）
3. 展示端接口异常 / 断网兜底 UI（当前仅控制台报错）

**P2（中长期）**

4. 多账号 + 角色权限（管理员 / 内容编辑 / 只读）
5. 操作审计日志（谁在何时上传 / 删除了什么）
6. 广告排期与投放时段控制
7. 内容多语言（当前 en-GB，可扩展 fr-FR）
8. 大屏远程监控与心跳上报（设备在线状态、播放日志）

---