# -*- coding: utf-8 -*-
"""Appendices: API reference, project layout, command cheat sheet,
handover checklist, glossary."""
from docx_helpers import Manual


def appendices(m: Manual):
    # ============================================================== 附录 A
    m.appendix("附录 A　系统接口参考", "A")

    m.p("接口分为公开读接口与鉴权写接口两类。所有接口以 `/api` 为前缀，"
        "生产环境经 Nginx 反向代理后地址为 `https://<域名>/api/...`。"
        "鉴权方式为 HTTP Basic Auth。")

    m.table(
        ["方法", "路径", "鉴权", "说明"],
        [
            ["GET", "`/api/auth-check`", "是", "校验凭据，成功返回 `{\"success\":true}`"],
            ["GET", "`/api/content`", "否", "全部内容，按 `sort_order` 排序"],
            ["GET", "`/api/content/screen/:type`", "否", "按屏幕类型筛选（`culture` / `service`）"],
            ["POST", "`/api/content`", "是", "上传内容（multipart/form-data）"],
            ["DELETE", "`/api/content/:id`", "是", "删除内容及物理文件"],
            ["GET", "`/api/ad`", "否", "全部广告"],
            ["POST", "`/api/ad`", "是", "上传广告（multipart/form-data）"],
            ["DELETE", "`/api/ad/:id`", "是", "删除广告及物理文件"],
            ["GET", "`/api/data/weather`", "否", "天气数据，支持 `?location=` 参数"],
            ["GET", "`/api/data/metro`", "否", "地铁到站数据（当前为演示数据）"],
            ["GET", "`/uploads/:filename`", "否", "媒体文件静态访问"],
        ],
        widths=(1.8, 6.4, 1.8, 6.0),
        caption="接口清单",
        font=8.5,
        align_center=[0, 2],
    )

    m.h2("A.1　认证")
    m.p("登录页先向后端发起一次探测请求，成功后才写入会话。等效的 curl 验证如下：")
    m.code("""curl -i -u admin:<密码> https://screen.corp.local/api/auth-check

HTTP/1.1 200 OK
Content-Type: application/json

{"success":true,"message":"Authenticated successfully."}""",
           "认证探测请求")
    m.p("失败时返回 `401` 与 `{\"error\":\"Unauthorized access.\"}`。"
        "前端据此提示登录失败并清除会话。")

    m.h2("A.2　内容接口")
    m.p("**GET /api/content** 返回数组：")
    m.code("""[
  {
    "id": 1,
    "title": "卓越品质 · 共创未来",
    "type": "image",
    "file_path": "/uploads/1794903526924_banner.jpg",
    "screen_type": "culture",
    "sort_order": 0,
    "created_at": "2026-11-17 09:12:33"
  }
]""", "内容列表响应")
    m.p("**POST /api/content** 使用 `multipart/form-data`，字段如下：")
    m.table(
        ["字段", "类型", "必填", "说明"],
        [
            ["`title`", "text", "否", "标题，缺省为 `Untitled`"],
            ["`type`", "text", "是", "`image` 或 `video`"],
            ["`screen_type`", "text", "是", "`culture` 或 `service`"],
            ["`sort_order`", "text", "否", "整数，默认 0"],
            ["`file`", "file", "是", "JPG / PNG / GIF / MP4，≤ 10 MB"],
        ],
        widths=(3.0, 2.4, 2.0, 8.6),
        caption="内容上传字段",
        font=8.5,
        align_center=[1, 2],
    )
    m.code("""curl -u admin:<密码> \\
  -F "title=企业文化海报" \\
  -F "type=image" \\
  -F "screen_type=culture" \\
  -F "file=@banner.jpg" \\
  https://screen.corp.local/api/content

{"id": 12}""", "内容上传示例")
    m.p("**DELETE /api/content/:id** 删除记录并尝试删除对应物理文件；"
        "文件不存在时仍会删除记录。成功返回 `{\"success\":true}`。")

    m.h2("A.3　广告接口")
    m.p("除字段更少外，与内容接口一致：`title`、`sort_order`、`file`。"
        "广告文件保存为 `ad_<时间戳>_<原文件名>`。")
    m.code("""curl -u admin:<密码> \\
  -F "title=2026 Q4 合作伙伴" \\
  -F "file=@ad.jpg" \\
  https://screen.corp.local/api/ad""", "广告上传示例")

    m.h2("A.4　数据接口")
    m.p("**GET /api/data/weather** 支持 `location` 查询参数，格式为 `经度,纬度`"
        "（或和风天气 LocationID）。未配置密钥时返回演示数据。")
    m.code("""curl "https://screen.corp.local/api/data/weather?location=2.35,48.85"

{
  "code": "200",
  "now": { "temp": "16", "text": "Partly Cloudy", "humidity": "65" },
  "location": "2.35,48.85"
}""", "天气接口示例")
    m.p("**GET /api/data/metro** 返回固定的演示数据结构，真实接入后应保持字段不变（见 6.5 节）。")

    m.h2("A.5　状态码约定")
    m.table(
        ["状态码", "含义", "前端表现"],
        [
            ["200", "成功", "正常渲染"],
            ["400", "参数缺失或文件为空", "上传失败提示"],
            ["401", "未认证或凭据错误", "登录失败 / 跳转登录页"],
            ["404", "资源不存在", "列表为空或页面回退 index.html"],
            ["413", "请求体超过 Nginx 限制", "上传失败，日志可见 413"],
            ["500", "服务端异常", "删除或上传失败提示"],
        ],
        widths=(2.2, 6.2, 7.6),
        caption="接口状态码",
        font=8.5,
        align_center=[0],
    )

    # ============================================================== 附录 B
    m.appendix("附录 B　项目结构与文件职责", "B")

    m.p("了解目录结构有助于快速定位配置、日志与静态资源。以下为交付包的标准结构。")
    m.code("""smart-screen/
├── backend/                     # Node.js + Express 后端
│   ├── app.js                   # 应用入口：中间件、路由挂载、监听端口
│   ├── db.js                    # SQLite 初始化与建表
│   ├── middleware/
│   │   └── auth.js              # 共享 Basic Auth 中间件
│   ├── routes/
│   │   ├── content.js           # 内容接口（上传 / 查询 / 删除）
│   │   ├── ad.js                # 广告接口
│   │   └── data.js              # 天气 / 地铁数据接口
│   ├── uploads/                 # 上传的媒体文件
│   ├── database.sqlite          # SQLite 数据库（首次启动自动创建）
│   ├── .env                     # 运行配置（勿提交到代码库）
│   └── package.json
│
└── frontend/                    # Vue 3 + Vite 前端
    ├── index.html               # 页面入口
    ├── vite.config.js           # 开发端口与代理配置
    ├── public/
    │   ├── captions.vtt         # 字幕轨
    │   └── descriptions.vtt     # 画面描述轨
    └── src/
        ├── main.js              # 应用挂载
        ├── App.vue              # 根组件与全局样式
        ├── router.js            # 路由与登录守卫
        ├── api.js               # Axios 实例与请求拦截器
        ├── views/
        │   ├── Display.vue      # 展示端布局
        │   ├── Login.vue        # 登录页
        │   └── Admin.vue        # 管理后台
        └── components/
            ├── CultureScreen.vue# 文化轮播
            ├── ServiceScreen.vue# 时钟 / 天气 / 地铁
            └── AdScreen.vue     # 广告轮播""", "项目目录结构")

    m.table(
        ["文件", "职责", "修改风险"],
        [
            ["`app.js`", "挂载路由、静态目录、鉴权端点", "高：影响全站"],
            ["`middleware/auth.js`", "账号密码读取与 Basic Auth", "高：影响登录"],
            ["`routes/content.js`", "内容上传、删除、查询", "中"],
            ["`routes/ad.js`", "广告上传、删除、查询", "中"],
            ["`routes/data.js`", "天气 / 地铁数据源", "中：影响信息准确性"],
            ["`db.js`", "建表语句", "高：涉及数据结构"],
            ["`api.js`", "接口基址与凭据注入", "中"],
            ["`router.js`", "路由与登录守卫", "中"],
            ["`Display.vue`", "展示端网格布局", "低：纯样式"],
            ["`CultureScreen.vue`", "轮播逻辑与视频事件", "中"],
            ["`ServiceScreen.vue`", "时钟、天气、地铁渲染与进度条", "中"],
            ["`AdScreen.vue`", "广告轮播", "低"],
        ],
        widths=(5.0, 7.6, 3.4),
        caption="关键文件职责",
        font=8.5,
        align_center=[2],
    )

    # ============================================================== 附录 C
    m.appendix("附录 C　命令与配置速查", "C")

    m.h2("C.1　服务管理")
    m.table(
        ["操作", "Linux（systemd）", "Windows（NSSM）"],
        [
            ["启动", "`sudo systemctl start smart-screen-api`", "`nssm start SmartScreenAPI`"],
            ["停止", "`sudo systemctl stop smart-screen-api`", "`nssm stop SmartScreenAPI`"],
            ["重启", "`sudo systemctl restart smart-screen-api`", "`nssm restart SmartScreenAPI`"],
            ["状态", "`systemctl status smart-screen-api`", "`nssm status SmartScreenAPI`"],
            ["开机自启", "`sudo systemctl enable smart-screen-api`", "`nssm set SmartScreenAPI Start SERVICE_AUTO_START`"],
            ["查看日志", "`journalctl -u smart-screen-api -f`", "查看 `logs/api.log`"],
        ],
        widths=(2.6, 7.2, 6.2),
        caption="服务管理命令",
        font=8,
    )

    m.h2("C.2　Nginx 运维")
    m.table(
        ["操作", "命令"],
        [
            ["语法检查", "`sudo nginx -t`"],
            ["重载配置", "`sudo nginx -s reload` 或 `sudo systemctl reload nginx`"],
            ["启动 / 停止", "`sudo systemctl start|stop nginx`"],
            ["查看错误日志", "`sudo tail -f /var/log/nginx/error.log`"],
            ["统计状态码", "`awk '{print $9}' access.log | sort | uniq -c`"],
        ],
        widths=(4.0, 12.0),
        caption="Nginx 常用命令",
        font=8.5,
    )

    m.h2("C.3　网络诊断")
    m.table(
        ["目的", "Windows PowerShell", "Linux"],
        [
            ["解析域名", "`Resolve-DnsName screen.corp.local`", "`dig screen.corp.local`"],
            ["测试端口", "`Test-NetConnection 192.168.10.10 -Port 443`", "`nc -zv 192.168.10.10 443`"],
            ["查看监听", "`Get-NetTCPConnection -State Listen`", "`ss -lntp`"],
            ["HTTP 状态", "`curl.exe -sk -o NUL -w \"%{http_code}\" https://...`",
             "`curl -sk -o /dev/null -w \"%{http_code}\" https://...`"],
            ["路由追踪", "`tracert 192.168.10.10`", "`traceroute 192.168.10.10`"],
        ],
        widths=(3.2, 6.6, 6.2),
        caption="网络诊断命令对照",
        font=8,
    )

    m.h2("C.4　数据库")
    m.code("""# 进入数据库
sqlite3 /opt/smart-screen/backend/database.sqlite

.tables                       # 查看表
.schema content              # 查看表结构
SELECT id, title, type FROM content;
SELECT COUNT(*) FROM ad;
.quit""", "SQLite 常用操作")
    m.note("note", "操作前备份　",
           "直接修改数据库前请先备份文件。删除素材应通过管理端完成，"
           "以便同时清理 `uploads/` 中的物理文件；直接删库记录会留下孤儿文件。")

    m.h2("C.5　关键配置项速查")
    m.table(
        ["配置项", "位置", "默认", "作用"],
        [
            ["`PORT`", "`backend/.env`", "3000", "后端监听端口"],
            ["`ADMIN_USERNAME`", "`backend/.env`", "admin", "管理员账号"],
            ["`ADMIN_PASSWORD`", "`backend/.env`", "无", "管理员密码（必填）"],
            ["`QWEATHER_KEY`", "`backend/.env`", "空", "天气密钥"],
            ["`VITE_API_BASE_URL`", "`frontend/.env.production`", "/api", "接口基址"],
            ["`VITE_UPLOADS_BASE_URL`", "`frontend/.env.production`", "空", "媒体文件前缀"],
            ["`client_max_body_size`", "Nginx", "12m", "上传大小上限"],
            ["`root`", "Nginx", "dist 路径", "前端静态资源根目录"],
        ],
        widths=(5.0, 5.0, 2.4, 3.6),
        caption="关键配置项速查",
        font=8.5,
    )

    # ============================================================== 附录 D
    m.appendix("附录 D　运维交接清单", "D")

    m.p("项目移交时，交付方与接收方应共同核对以下内容，并签字确认。"
        "涉及密码的条目应以加密方式单独交接，不写入本手册。")
    m.table(
        ["序号", "交接项", "内容", "确认"],
        [
            ["1", "服务器信息", "IP、主机名、操作系统、登录方式", "☐"],
            ["2", "域名与证书", "域名、CA、证书路径与到期日", "☐"],
            ["3", "账号密码", "管理端账号、密码、修改方式", "☐"],
            ["4", "接口密钥", "QWeather Key 与配额", "☐"],
            ["5", "部署目录", "代码、`dist/`、`uploads/`、数据库路径", "☐"],
            ["6", "服务配置", "systemd / NSSM 单元、启动参数", "☐"],
            ["7", "Nginx 配置", "站点配置文件路径与备份", "☐"],
            ["8", "备份策略", "备份目录、周期、保留期、恢复步骤", "☐"],
            ["9", "监控接入", "监控平台、告警接收人", "☐"],
            ["10", "素材规范", "分辨率、大小、命名约定", "☐"],
            ["11", "终端清单", "终端位置、IP、浏览器与 Kiosk 配置", "☐"],
            ["12", "联系人", "交付方、运维方、厂商支持电话", "☐"],
        ],
        widths=(1.4, 3.6, 8.6, 2.4),
        caption="运维交接清单",
        font=8.5,
        align_center=[0, 3],
    )

    m.p("交接完成后，接收方应在测试环境独立完成一次“部署 → 上传 → 展示 → 备份 → 恢复”"
        "闭环，方可视为具备自主运维能力。")

    # ============================================================== 附录 E
    m.appendix("附录 E　术语与缩略语", "E")

    m.table(
        ["术语", "全称 / 英文", "说明"],
        [
            ["数字标牌", "Digital Signage", "通过屏幕集中发布信息的系统"],
            ["SPA", "Single Page Application", "单页应用，路由在前端切换"],
            ["Basic Auth", "HTTP Basic Authentication",
             "以 Base64 编码 `用户名:密码` 的简单认证方式"],
            ["Kiosk 模式", "Kiosk Mode", "浏览器全屏锁定，隐藏地址栏与系统界面"],
            ["反向代理", "Reverse Proxy", "Nginx 接收请求后转发给后端服务"],
            ["TLS", "Transport Layer Security", "HTTPS 的加密协议"],
            ["HSTS", "HTTP Strict Transport Security", "强制浏览器使用 HTTPS"],
            ["SPA 回退", "History Fallback", "刷新深链接时回退到 `index.html`"],
            ["SQLite", "—", "单文件关系型数据库，无需独立服务"],
            ["Multer", "—", "Express 的文件上传中间件"],
            ["WebVTT", "Web Video Text Tracks", "视频字幕文件格式"],
            ["CDN", "Content Delivery Network", "内容分发网络（本系统未使用）"],
            ["NTP", "Network Time Protocol", "网络时间同步协议"],
            ["DPIA", "Data Protection Impact Assessment", "数据保护影响评估"],
            ["PIPL", "个人信息保护法", "中国个人信息保护法律"],
        ],
        widths=(3.4, 6.6, 6.0),
        caption="术语与缩略语",
        font=8.5,
    )

    m.p("— 手册正文结束 —")
