# -*- coding: utf-8 -*-
"""Chapters 1-7: document scope, overview, environment, network, deploy,
configuration, first run and acceptance."""
from docx.shared import Pt

from docx_helpers import Manual


def chapters_1_to_7(m: Manual):
    # ================================================================== 1
    m.h1("第 1 章　文档说明", page_break=False)

    m.h2("1.1　编写目的")
    m.p("本手册用于指导企业信息化与运维团队完成智慧企业信息展示系统"
        "（Smart Enterprise Information Display，以下简称“本系统”或“大屏系统”）的"
        "网络设定、服务部署、内容配置、日常操作与故障处置。手册以交付基线 v1.3.0 为准，"
        "目标是让一名具备基础服务器与网络知识的工程师，在不依赖原开发人员的情况下，"
        "独立完成从“机房上电”到“大屏正常轮播”的全过程。")

    m.h2("1.2　适用范围")
    m.p("本手册适用于以下场景：")
    m.bullets([
        "企业在办公区、前台、走廊或员工休息区部署数字标牌，通过内网服务器集中管理内容；",
        "已有 Windows 或 Linux 服务器，需要将本系统以反向代理方式发布为内网 HTTPS 站点；",
        "行政、品牌或内容运营人员需要通过浏览器完成素材上传、替换与下架；",
        "运维人员需要建立巡检、备份、升级和故障处置的标准化流程。",
    ])

    m.note("note", "不适用范围　",
           "本手册不包含：企业网络整体规划与机房建设；Windows / Linux 操作系统的安装与调优；"
           "企业统一身份认证（LDAP / AD / SSO）的对接；以及尚未交付的功能（见第 13 章）。"
           "上述内容请参照企业既有 IT 规范或另行立项。")

    m.h2("1.3　内容结构")
    m.table(
        ["章节", "内容", "主要产出"],
        [
            ["第 2 章", "系统定位、能力边界、架构与界面构成", "建立整体认知"],
            ["第 3 章", "硬件、软件、网络拓扑、IP 与端口规划", "网络与资源规划表"],
            ["第 4 章", "静态 IP、DNS、防火墙、反向代理与 HTTPS",
             "可用的内网 HTTPS 入口"],
            ["第 5 章", "依赖安装、前后端部署、服务注册、升级回滚",
             "生产环境可运行实例"],
            ["第 6 章", "环境变量、天气接入、地铁接口约定、展示参数",
             "完成业务配置"],
            ["第 7 章", "启动顺序、自检、验收用例与签字", "验收通过的系统"],
            ["第 8~9 章", "管理端与展示端的日常操作", "内容上线、大屏运行"],
            ["第 10~12 章", "巡检、备份、故障排查、安全合规", "可持续运营"],
            ["第 13 章", "功能状态矩阵与演进路线", "建设预期管理"],
            ["附录 A~E", "接口参考、目录结构、命令速查、交接清单、术语表",
             "落地与运维参考"],
        ],
        widths=(2.6, 8.6, 4.8),
        caption="手册内容结构",
        font=9,
        align_center=[0],
    )

    m.h2("1.4　支持与反馈")
    m.p("部署与使用过程中如遇本手册未覆盖的问题，请按以下顺序处理：")
    m.steps([
        "查阅第 11 章“故障排查”，按“网络 → 服务 → 应用 → 浏览器”的顺序逐层定位；",
        "收集现场信息：浏览器地址、错误提示截图、`docker`/服务日志、"
        "`curl` 返回结果（见 11.5 节）；",
        "联系项目交付联系人，并附上系统版本号与问题发生时间。",
    ])
    m.p("系统版本号可通过 `backend/package.json` 的 `version` 字段，"
        "或页面标题与交付报告确认。")

    # ================================================================== 2
    m.h1("第 2 章　系统概述")

    m.h2("2.1　产品定位")
    m.p("本系统是一套面向企业办公场景的**数字标牌（Digital Signage）全栈 Web 应用**。"
        "它把三块原本分散的信息集中到同一块大屏上：**企业文化宣传**、"
        "**员工实时服务信息**（时钟、天气、地铁到站）以及**商业广告位**。"
        "管理端通过浏览器完成素材上传与下架，展示端只需一个浏览器即可全屏运行，"
        "非常适合“服务器集中部署、终端零安装”的企业内网环境。")
    m.p("系统采用前后端分离架构：前端 Vue 3 单页应用负责渲染与轮播，"
        "后端 Express 提供内容、广告与数据接口，SQLite 保存元数据，"
        "上传的图片与视频以文件形式落盘。")

    m.h2("2.2　核心能力")
    m.table(
        ["能力域", "具体能力", "当前状态"],
        [
            ["企业宣传展示", "图片轮播（6 秒切换）、视频播放完自动切换、标题浮层",
             "已实现"],
            ["员工服务信息", "数字时钟与日期、天气卡片、地铁到站进度条", "已实现"],
            ["广告投放", "独立广告位轮播（8 秒切换）、合规标识", "已实现"],
            ["内容管理", "素材上传、列表查看、删除（级联删除物理文件）", "已实现"],
            ["广告管理", "广告图片上传、查看、删除", "已实现"],
            ["身份认证", "管理端 Basic Auth 登录、路由守卫二次校验", "已实现"],
            ["多屏分屏", "文化与服务独立成屏、按屏分配素材", "规划中"],
            ["真实数据接入", "天气已支持 QWeather（需密钥）；地铁为演示数据", "部分实现"],
            ["智能互动", "摄像头感知员工身份并按偏好展示内容", "规划中"],
        ],
        widths=(3.4, 9.6, 3.0),
        caption="系统核心能力与实现状态",
        font=9,
        align_center=[2],
    )

    m.h2("2.3　总体架构")
    m.p("系统自下而上分为四层：用户层、接入层、应用层和数据层；"
        "外部服务（天气、地铁）由应用层在服务端调用，密钥与业务逻辑不会暴露到浏览器。")
    m.figure("fig-2-1-architecture.png", "系统总体架构", 15.6)

    m.table(
        ["层次", "组成", "职责"],
        [
            ["用户层", "展示终端浏览器、管理终端浏览器",
             "全屏展示内容；登录后上传、删除素材"],
            ["接入层", "Nginx（80 / 443）",
             "TLS 终止、静态站点托管、`/api` 与 `/uploads` 反向代理"],
            ["应用层", "Vue 3 SPA、Express API（3000）",
             "页面渲染与轮播；提供 REST 接口、鉴权与文件上传"],
            ["数据层", "SQLite、`uploads/`",
             "保存内容元数据与素材原文件"],
            ["外部服务", "QWeather API、地铁数据源（预留）",
             "提供实时天气与到站数据"],
        ],
        widths=(2.4, 5.4, 8.2),
        caption="架构分层与职责",
        font=9,
        align_center=[0],
    )

    m.p("关键设计取舍：")
    m.bullets([
        "**读接口公开、写接口鉴权**：展示端无需登录即可轮播，"
        "上传与删除受 Basic Auth 保护，符合数字标牌“公屏 + 私管”的常规安全模型。",
        "**终端零安装**：展示端只需浏览器，不依赖 Node.js；所有升级在服务器侧完成。",
        "**单文件数据库**：SQLite 无需独立数据库服务，备份即拷贝一个文件，"
        "适合中小规模企业内网；并发写入能力有限，不适合高并发写入场景。",
    ])

    m.h2("2.4　展示端界面构成")
    m.p("展示端采用 2 : 1 的两栏网格布局：左侧跨两行为企业文化轮播区，"
        "右上为服务信息卡，右下为广告位，顶部为全局状态栏。")
    m.figure("fig-2-2-layout.png", "展示端界面区域划分（1920×1080 示意）", 15.6)

    m.table(
        ["编号", "区域", "展示内容", "更新方式"],
        [
            ["①", "顶部状态栏", "品牌标识、System Online 指示灯", "固定"],
            ["②", "企业文化轮播区", "图片 / 视频、标题浮层", "图片 6 s 切换；视频播完切换"],
            ["③", "时钟与日期", "24 小时制时间、星期与日期（en-GB）", "每秒刷新"],
            ["④", "天气卡片", "温度与天气描述", "进入页面时获取一次"],
            ["⑤", "地铁卡片", "线路、到站时间、进度条", "进入页面时获取一次"],
            ["⑥", "广告位", "广告图片、Advertisement 标识", "每 8 s 切换"],
        ],
        widths=(1.4, 3.4, 6.8, 4.4),
        caption="展示端区域说明",
        font=9,
        align_center=[0],
    )

    m.h2("2.5　角色与职责")
    m.table(
        ["角色", "职责", "系统内权限"],
        [
            ["系统管理员", "部署、升级、配置、备份与恢复", "服务器与配置文件全部权限"],
            ["内容运营", "上传、替换、下架宣传素材与广告", "管理端登录、上传、删除"],
            ["网络管理员", "IP、DNS、防火墙、证书与域名", "网络设备与服务器网络配置"],
            ["展示终端维护", "终端开机自启、全屏、清屏与重启", "终端浏览器，无管理权限"],
            ["员工 / 访客", "观看大屏信息", "仅访问展示端（只读）"],
        ],
        widths=(3.4, 8.4, 4.2),
        caption="角色与职责划分",
        font=9,
    )

    m.h2("2.6　数据与文件构成")
    m.p("系统只有两张业务表和一类文件，理解这一点对备份与故障定位非常重要。")
    m.table(
        ["对象", "位置", "说明"],
        [
            ["`content` 表", "`backend/database.sqlite`",
             "宣传素材：标题、类型、文件路径、目标屏幕、排序号、创建时间"],
            ["`ad` 表", "`backend/database.sqlite`",
             "广告素材：标题、文件路径、排序号、创建时间"],
            ["媒体文件", "`backend/uploads/`",
             "上传的 JPG / PNG / GIF / MP4，文件名 = 时间戳 + 原文件名"],
            ["运行配置", "`backend/.env`", "端口、管理员账号与密码、天气密钥"],
            ["前端构建产物", "`frontend/dist/`", "静态 HTML / JS / CSS，由 Nginx 托管"],
        ],
        widths=(3.2, 5.0, 7.4),
        caption="数据与文件构成",
        font=9,
    )

    m.h2("2.7　访问入口")
    m.table(
        ["入口", "URL（开发）", "URL（生产）", "说明"],
        [
            ["展示大屏", "`http://localhost:5173/display`",
             "`https://screen.corp.local/display`", "建议全屏 Kiosk 运行"],
            ["管理登录", "`http://localhost:5173/login`",
             "`https://screen.corp.local/login`", "需要账号密码"],
            ["管理后台", "`http://localhost:5173/admin`",
             "`https://screen.corp.local/admin`", "登录成功后可访问"],
            ["后端接口", "`http://localhost:3000/api`",
             "`https://screen.corp.local/api`", "由 Nginx 反向代理"],
        ],
        widths=(3.0, 5.4, 5.4, 3.8),
        caption="系统访问入口",
        font=8.5,
    )

    # ================================================================== 3
    m.h1("第 3 章　运行环境与网络规划")

    m.h2("3.1　部署形态")
    m.p("推荐采用“一台服务器 + 多台展示终端”的集中式部署：服务器部署 Nginx、"
        "Node.js 与 SQLite，展示终端与管理终端仅通过浏览器访问。"
        "对于 10 块屏以内的办公区场景，单台 2 核 4 GB 的服务器即可满足"
        "内容分发与接口请求；规模扩大时优先考虑拆分数据库与静态资源，"
        "而不是直接提高单机配置。")

    m.h2("3.2　硬件配置建议")
    m.table(
        ["对象", "最低配置", "推荐配置", "说明"],
        [
            ["应用服务器", "2 核 / 4 GB / 40 GB",
             "4 核 / 8 GB / 100 GB SSD", "CPU 与内存主要消耗在 Node 与图片传输"],
            ["展示终端", "任意支持 Chrome / Edge 的 PC 或 mini PC",
             "i3 及以上 / 8 GB / 双 HDMI", "需支持 1920×1080 输出与长时间运行"],
            ["显示设备", "1920×1080 商用显示器或拼接屏",
             "1080p 及以上、亮度 ≥ 350 nit", "办公区建议防眩光面板"],
            ["网络", "千兆到服务器", "服务器万兆上行 / 独立 VLAN", "大文件上传与多屏并发"],
        ],
        widths=(3.0, 4.6, 4.6, 5.8),
        caption="硬件配置建议",
        font=9,
    )

    m.h2("3.3　软件版本要求")
    m.table(
        ["软件", "版本要求", "用途", "备注"],
        [
            ["Node.js", "≥ 22（LTS）", "运行后端服务与前端构建",
             "`better-sqlite3` 13.x 的硬性要求"],
            ["npm", "随 Node 提供（≥ 10）", "安装依赖、构建", "可用 pnpm 替代"],
            ["Nginx", "1.20 及以上", "HTTPS、静态站点、反向代理", "Windows 可用官方 zip 版"],
            ["浏览器", "Chrome / Edge 100+", "展示端与管理端", "需支持 ES2020"],
            ["操作系统", "Windows Server 2019+ 或主流 Linux 发行版",
             "服务器运行环境", "Linux 推荐 Ubuntu 22.04 / Debian 12"],
        ],
        widths=(3.0, 4.2, 4.6, 6.2),
        caption="软件版本要求",
        font=9,
    )

    m.note("note", "Node.js 版本　",
           "请使用 **Node.js 22 LTS 或更高版本**。低于 22 时 `better-sqlite3` 可能缺少"
           "对应的预编译二进制，导致 `npm ci` 阶段编译失败。若必须使用其他版本，"
           "需预装 Python 3 与 C++ 构建工具链。")

    m.h2("3.4　网络拓扑")
    m.p("下图给出推荐的内网部署拓扑：服务器位于内网 VLAN，仅对终端开放 443；"
        "Node 的 3000 端口不对局域网开放；服务器按需出网访问天气接口。")
    m.figure("fig-3-1-topology.png", "企业内网部署拓扑（示意）", 15.6)

    m.h2("3.5　IP 地址规划")
    m.p("建议为服务器与展示终端分配**静态地址**或 DHCP 保留地址，避免因地址变化导致"
        "书签、证书与防火墙规则失效。下表为示例规划，请按企业实际网段替换。")
    m.table(
        ["设备", "IP 地址", "分配方式", "用途"],
        [
            ["核心交换机 / 网关", "192.168.10.1", "静态", "内网网关"],
            ["内网 DNS", "192.168.10.5", "静态", "解析 `screen.corp.local`"],
            ["应用服务器", "192.168.10.10", "静态", "Nginx、Node、SQLite"],
            ["管理终端", "192.168.10.50", "静态 / 保留", "内容管理"],
            ["展示终端 A~C", "192.168.10.31~33", "静态 / 保留", "大屏展示"],
            ["DHCP 保留段", "192.168.10.200~250", "—", "临时调试设备"],
        ],
        widths=(4.2, 4.4, 3.0, 4.4),
        caption="IP 地址规划示例",
        font=9,
        align_center=[1, 2],
    )

    m.h2("3.6　端口规划")
    m.table(
        ["端口", "协议", "服务", "开放范围", "说明"],
        [
            ["80", "TCP", "Nginx", "内网终端", "HTTP，仅用于跳转 HTTPS"],
            ["443", "TCP", "Nginx", "内网终端", "HTTPS，唯一对外服务端口"],
            ["3000", "TCP", "Node.js", "仅本机", "由 Nginx 反向代理，禁止直接暴露"],
            ["22 / 3389", "TCP", "SSH / RDP", "运维网段", "按企业规范限制来源"],
            ["53", "UDP/TCP", "DNS", "内网", "解析内网域名"],
        ],
        widths=(2.4, 2.6, 3.2, 3.0, 4.8),
        caption="端口规划",
        font=9,
        align_center=[0, 1, 2],
    )

    m.h2("3.7　域名与证书")
    m.p("建议为系统分配一个语义明确的内网域名，例如 `screen.corp.local`，"
        "并在内网 DNS 中添加 A 记录指向 `192.168.10.10`。证书有两种选择：")
    m.table(
        ["方案", "适用场景", "优点", "注意事项"],
        [
            ["企业内网 CA 签发", "推荐", "全终端信任，无浏览器告警",
             "需将根证书导入终端信任库"],
            ["公网 CA 证书", "内网域名可公网解析时", "兼容性最好",
             "需域名与 DNS 校验"],
            ["自签名证书", "试点 / 临时环境", "零成本，5 分钟完成",
             "会告警，需在每台终端手动信任"],
        ],
        widths=(4.0, 4.6, 4.4, 4.6),
        caption="HTTPS 证书方案",
        font=9,
    )
    m.p("证书有效期建议不少于 1 年，并在到期前 30 天完成续期；"
        "续期后只需替换证书文件并 `nginx -s reload`，无需重启 Node 服务。")

    m.h2("3.8　出网与带宽")
    m.p("系统对内网带宽要求不高，但有两个出网点需要注意：")
    m.bullets([
        "**天气数据**：服务器需能访问 `https://devapi.qweather.com:443`（HTTPS 出站）；"
        "若配置了企业代理，请参见 4.6 节的说明。",
        "**前端依赖**：仅在部署与升级阶段需要访问 npm 仓库；"
        "可提前在可出网机器上完成 `npm ci` 与 `npm run build`，将产物带入内网。",
    ])
    m.p("带宽估算：单张 1080p 图片约 300 KB~1.5 MB，一段 10 MB 的视频约需 1~2 秒"
        "（百兆内网）。10 块屏同时刷新时峰值约 20~50 Mbps，千兆内网余量充足。")

    m.h2("3.9　部署前置检查清单")
    m.table(
        ["序号", "检查项", "通过标准"],
        [
            ["1", "服务器已上架并接通电源、网络", "可远程登录"],
            ["2", "操作系统补丁与时间同步（NTP）已配置", "时间误差 < 5 s"],
            ["3", "静态 IP、网关、DNS 已配置", "`ping` 网关与 DNS 可达"],
            ["4", "内网域名已解析", "`nslookup screen.corp.local` 返回服务器 IP"],
            ["5", "防火墙策略已审批", "443 入站放行、3000 入站阻断"],
            ["6", "证书已签发并部署到服务器", "证书链完整、未过期"],
            ["7", "Node.js 22 已安装", "`node -v` 输出 v22.x"],
            ["8", "部署目录已创建并授权", "运行账号可读写 `backend/`"],
            ["9", "备份目录与策略已确定", "可写入、可恢复"],
            ["10", "展示终端已就位并支持 1080p", "浏览器可打开测试页"],
        ],
        widths=(1.4, 8.6, 5.8),
        caption="部署前置检查清单",
        font=9,
        align_center=[0],
    )

    # ================================================================== 4
    m.h1("第 4 章　网络设定")

    m.h2("4.1　设定流程")
    m.p("网络设定按以下顺序进行，前一步验证通过后再进入下一步，"
        "可避免“服务起不来但不知道是网络还是配置”的排查困境。")
    m.steps([
        "配置服务器静态 IP、网关与 DNS，并验证内网连通性；",
        "在内网 DNS 中为系统域名添加 A 记录，并在终端验证解析；",
        "配置防火墙：放行 443、阻断 3000 的局域网访问；",
        "安装 Nginx，配置 HTTP 跳转 HTTPS、静态站点与接口反向代理；",
        "部署证书并验证 HTTPS 访问；",
        "验证服务器到天气接口的出站连通性；",
        "配置展示终端与管理终端的网络、代理例外与时间同步。",
    ])

    m.h2("4.2　服务器静态 IP 配置")
    m.p("Windows Server 可通过图形界面或 PowerShell 配置。管理员身份打开 PowerShell：")
    m.code("""# 查看网卡名称
Get-NetAdapter | Select-Object Name, InterfaceDescription, Status

# 配置静态 IP（示例：192.168.10.10/24，网关 192.168.10.1）
New-NetIPAddress -InterfaceAlias "Ethernet0" -IPAddress 192.168.10.10 `
  -PrefixLength 24 -DefaultGateway 192.168.10.1

# 配置 DNS
Set-DnsClientServerAddress -InterfaceAlias "Ethernet0" `
  -ServerAddresses 192.168.10.5

# 验证
Get-NetIPConfiguration -InterfaceAlias "Ethernet0"
Test-NetConnection 192.168.10.1 -Port 443""", "Windows 配置静态 IP 与 DNS")

    m.p("Linux（Ubuntu 22.04 使用 netplan）编辑 `/etc/netplan/01-netcfg.yaml`：")
    m.code("""network:
  version: 2
  ethernets:
    eno1:
      addresses: [192.168.10.10/24]
      routes:
        - to: default
          via: 192.168.10.1
      nameservers:
        addresses: [192.168.10.5]
      dhcp4: false""", "netplan 静态地址配置")
    m.code("""sudo netplan try      # 先试运行，确认不会断连
sudo netplan apply
ip -br addr show eno1
resolvectl status | grep -A2 "DNS Servers" """, "应用并验证网络配置")

    m.note("warn", "远程操作风险　",
           "通过远程桌面或 SSH 修改网络配置时，错误的网关或掩码会立即断开连接。"
           "建议先配置带外管理（IPMI / iDRAC / 云控制台），或使用 `netplan try` 的"
           "120 秒自动回滚机制。")

    m.h2("4.3　DNS 与主机名")
    m.p("在多台终端上使用 IP 访问会导致证书域名不匹配、书签难维护。"
        "因此推荐为系统配置内网域名，并在内网 DNS 服务器添加记录：")
    m.table(
        ["记录类型", "名称", "值", "TTL"],
        [
            ["A", "`screen.corp.local`", "`192.168.10.10`", "300"],
            ["A（可选）", "`screen-admin.corp.local`", "`192.168.10.10`", "300"],
            ["PTR（可选）", "`10.10.168.192.in-addr.arpa`", "`screen.corp.local`", "300"],
        ],
        widths=(3.0, 6.6, 4.2, 2.0),
        caption="内网 DNS 记录",
        font=9,
        align_center=[0, 3],
    )
    m.p("若暂时没有内网 DNS，可在终端 `hosts` 文件中临时添加映射，"
        "但**不建议长期使用**：终端数量增加后维护成本高，且容易与证书冲突。")
    m.code("""# Windows: C:\\Windows\\System32\\drivers\\etc\\hosts
# Linux / macOS: /etc/hosts
192.168.10.10   screen.corp.local

# 验证解析
nslookup screen.corp.local
Resolve-DnsName screen.corp.local   # Windows PowerShell""",
           "临时主机名映射与解析验证")

    m.h2("4.4　防火墙与端口开放")
    m.p("最小暴露原则：只对终端开放 443，Node 的 3000 端口只允许本机访问。"
        "Windows 上执行：")
    m.code("""# 放行 443 入站（仅内网网段）
New-NetFirewallRule -DisplayName "SmartScreen HTTPS 443" `
  -Direction Inbound -Protocol TCP -LocalPort 443 `
  -RemoteAddress 192.168.10.0/24 -Action Allow

# 显式阻断 3000 的局域网访问
New-NetFirewallRule -DisplayName "SmartScreen Block Node 3000" `
  -Direction Inbound -Protocol TCP -LocalPort 3000 `
  -Action Block

# 查看规则
Get-NetFirewallRule -DisplayName "SmartScreen*" | Format-Table Name, Enabled""",
           "Windows 防火墙规则")

    m.p("Linux（ufw）：")
    m.code("""sudo ufw allow from 192.168.10.0/24 to any port 443 proto tcp
sudo ufw allow from 192.168.10.0/24 to any port 80  proto tcp
sudo ufw deny 3000/tcp
sudo ufw status numbered""", "ufw 防火墙规则")

    m.p("CentOS / RHEL（firewalld）：")
    m.code("""sudo firewall-cmd --permanent --add-rich-rule=\\
  'rule family="ipv4" source address="192.168.10.0/24" port port="443" protocol="tcp" accept'
sudo firewall-cmd --permanent --add-port=80/tcp
sudo firewall-cmd --reload
sudo firewall-cmd --list-all""", "firewalld 规则")

    m.note("tip", "云服务器 / 虚拟化平台　",
           "若服务器运行在云上或虚拟化平台，除操作系统防火墙外，还必须在**安全组**"
           "（或分布式防火墙）中放行 443。两层规则缺一不可，这是“本机能访问、"
           "终端打不开”的常见原因。")

    m.h2("4.5　Nginx 反向代理与 HTTPS")
    m.p("Nginx 承担三项职责：TLS 终止、静态站点托管、接口与文件反向代理。"
        "安装：")
    m.code("""# Ubuntu / Debian
sudo apt update && sudo apt install -y nginx
nginx -v

# Windows：下载官方 zip，解压到 C:\\nginx，命令行进入目录执行
nginx.exe -t
start nginx""", "安装 Nginx")

    m.p("将前端构建产物 `dist/` 放到 `/opt/smart-screen/frontend/dist`，"
        "然后创建站点配置 `/etc/nginx/conf.d/smart-screen.conf`：")
    m.code("""server {
    listen 80;
    server_name screen.corp.local;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    http2 on;                      # Nginx < 1.25 请改为 listen 443 ssl http2;
    server_name screen.corp.local;

    ssl_certificate     /etc/nginx/ssl/screen.crt;
    ssl_certificate_key /etc/nginx/ssl/screen.key;
    ssl_protocols       TLSv1.2 TLSv1.3;
    ssl_ciphers         HIGH:!aNULL:!MD5;
    ssl_session_cache   shared:SSL:10m;
    ssl_session_timeout 10m;

    add_header Strict-Transport-Security "max-age=15552000" always;
    add_header X-Content-Type-Options nosniff always;
    add_header X-Frame-Options SAMEORIGIN always;

    root  /opt/smart-screen/frontend/dist;
    index index.html;
    client_max_body_size 12m;      # 必须大于上传上限 10 MB

    gzip on;
    gzip_min_length 1024;
    gzip_types text/css application/javascript application/json image/svg+xml;

    # 单页应用：刷新 /display、/admin 等深链接时回退到 index.html
    location / {
        try_files $uri $uri/ /index.html;
    }

    # 构建产物带内容哈希，可长期缓存
    location /assets/ {
        expires 30d;
        add_header Cache-Control "public, immutable";
        try_files $uri =404;
    }

    # 接口反向代理（保留原始 URI，后端路由为 /api/...）
    location /api/ {
        proxy_pass http://127.0.0.1:3000;
        proxy_http_version 1.1;
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 60s;
    }

    # 上传文件访问
    location /uploads/ {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        expires 7d;
    }
}""", "Nginx 站点配置（HTTPS + 反向代理 + SPA 回退）")

    m.code("""sudo nginx -t          # 语法检查
sudo systemctl reload nginx
sudo nginx -s reload   # 非 systemd 环境""", "校验并重载配置")

    m.p("尚无企业 CA 时，可先签发自签名证书用于试点（生产建议替换为企业 CA）：")
    m.code("""sudo mkdir -p /etc/nginx/ssl
sudo openssl req -x509 -nodes -days 825 -newkey rsa:2048 \\
  -keyout /etc/nginx/ssl/screen.key \\
  -out    /etc/nginx/ssl/screen.crt \\
  -subj   "/CN=screen.corp.local" \\
  -addext "subjectAltName=DNS:screen.corp.local,DNS:screen,IP:192.168.10.10"
sudo chmod 600 /etc/nginx/ssl/screen.key""", "签发自签名证书（试点）")

    m.note("warn", "三处配置必须联动　",
           "① `.env` 中的 `PORT`；② `frontend/vite.config.js` 中的代理 target（仅开发模式）；"
           "③ Nginx 的 `proxy_pass`。任何一处改动而其余未同步，都会表现为 502 或接口 404。")

    m.h2("4.6　服务器出网与代理")
    m.p("天气接口由后端在服务端调用。若服务器不允许直接出网、必须经过企业代理，"
        "请注意：**Node.js 18+ 内置的 `fetch` 默认不读取 `HTTP_PROXY` / `HTTPS_PROXY` "
        "环境变量**，仅在 `.env` 中设置代理变量不会生效。可选方案：")
    m.table(
        ["方案", "做法", "适用性"],
        [
            ["直连放行", "防火墙放行服务器到 `devapi.qweather.com:443`", "推荐，最简单"],
            ["Nginx 中转", "由 Nginx 反向代理天气接口，后端改为请求本机路径",
             "适合统一出网审计"],
            ["代码内代理", "在 `routes/data.js` 中为 `fetch` 配置代理 Agent",
             "需开发介入，升级时注意合并"],
        ],
        widths=(3.6, 8.6, 3.6),
        caption="服务器出网方案",
        font=9,
    )

    m.h2("4.7　终端网络设定")
    m.p("展示终端的稳定性直接决定大屏可用性，建议遵循以下约定：")
    m.bullets([
        "**优先有线**：无线网络在漫游、休眠唤醒后易出现长连接中断；",
        "**固定地址**：DHCP 保留或静态 IP，便于排查与远程管理；",
        "**时间同步**：展示端时钟取自浏览器本地时间，必须开启 NTP 自动同步；",
        "**代理例外**：若终端配置了上网代理，请将 `screen.corp.local` 与内网网段加入例外；",
        "**关闭休眠**：电源计划设置为“从不睡眠”，关闭屏幕保护与自动锁屏；",
        "**禁止自动更新重启**：将系统更新安排在非营业时段，或使用 kiosk 模式锁定。",
    ])

    m.h2("4.8　连通性验证")
    m.p("完成上述配置后，按顺序执行下表验证。任何一项不符合预期，先解决该项再继续。")
    m.table(
        ["序号", "验证项", "命令 / 操作", "期望结果"],
        [
            ["1", "服务器到网关", "`ping 192.168.10.1`", "通，延迟 < 5 ms"],
            ["2", "DNS 解析", "`nslookup screen.corp.local`", "返回 192.168.10.10"],
            ["3", "端口监听", "`ss -lntp | grep 443`（Linux）",
             "Nginx 监听 443"],
            ["4", "HTTPS 可达", "浏览器访问 `https://screen.corp.local/display`",
             "正常显示，无证书告警"],
            ["5", "接口可达", "`curl -k https://screen.corp.local/api/content`",
             "返回 JSON 数组"],
            ["6", "后端直连", "`curl http://127.0.0.1:3000/api/content`",
             "返回 JSON 数组"],
            ["7", "3000 未暴露", "从管理终端 `Test-NetConnection 192.168.10.10 -Port 3000`",
             "失败（TcpTestSucceeded: False）"],
            ["8", "天气出网", "`curl https://devapi.qweather.com`",
             "返回 4xx / 200，说明网络可达"],
        ],
        widths=(1.4, 3.4, 6.6, 4.2),
        caption="网络连通性验证清单",
        font=8.5,
        align_center=[0],
    )

    m.note("note", "关于 curl 与证书　",
           "在终端尚未信任内网 CA 时，`curl` 会报证书错误，可临时加 `-k` 跳过校验；"
           "但浏览器访问必须解决信任问题，否则展示端会出现“您的连接不是私密连接”拦截页。")

    # ================================================================== 5
    m.h1("第 5 章　安装与部署")

    m.h2("5.1　部署流程")
    m.p("部署分为八个步骤，每一步都有明确的验证点。建议在测试环境完整走通一次，"
        "再在生产环境实施。")
    m.figure("fig-5-1-deploy-flow.png", "生产部署流程", 16.0)

    m.h2("5.2　获取交付包")
    m.p("交付包通常包含 `backend/`、`frontend/` 两个目录及说明文档。"
        "若通过 Git 交付，克隆后请确认分支与版本号：")
    m.code("""# 目录结构（交付包根目录）
smart-screen/
├── backend/          # Node.js + Express
├── frontend/         # Vue 3 + Vite
├── readme.md
└── REPORT_zh.md""", "交付包目录结构")
    m.p("放置到服务器约定目录（示例 `/opt/smart-screen`），并确保运行账号对该目录"
        "有读写权限，至少需要写 `backend/uploads/` 与 `backend/database.sqlite`。")

    m.h2("5.3　安装 Node.js 与依赖")
    m.p("Linux 推荐使用 NodeSource 或 nvm 安装 Node 22；Windows 使用官方 MSI。")
    m.code("""# Ubuntu / Debian（NodeSource）
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt install -y nodejs
node -v && npm -v

# 可选：使用 nvm 管理多版本
nvm install 22 && nvm use 22""", "安装 Node.js 22（Linux）")
    m.p("安装后端依赖。**推荐 `npm ci`**：严格按 `package-lock.json` 安装，"
        "版本可复现，避免 `npm install` 引入漂移。")
    m.code("""cd /opt/smart-screen/backend
npm ci --omit=dev      # 生产依赖
npm rebuild better-sqlite3   # 如遇二进制不匹配时执行""",
           "安装后端依赖")
    m.p("前端依赖包含构建工具，必须在有构建环境（可出网或已有缓存）的机器上安装：")
    m.code("""cd /opt/smart-screen/frontend
npm ci
npm run build
ls -lh dist/""", "安装前端依赖并构建")

    m.note("note", "better-sqlite3 编译失败　",
           "若出现 `node-gyp` 报错，说明当前 Node 版本没有匹配的预编译二进制。"
           "处理顺序：① 确认 Node ≥ 22；② `npm rebuild better-sqlite3 --build-from-source`，"
           "并安装 Python 3、make、g++（Linux）或 Visual Studio Build Tools（Windows）；"
           "③ 换用与服务器一致的 Node 版本重新安装。")

    m.h2("5.4　后端配置与启动")
    m.p("复制环境变量模板并填写。**`ADMIN_PASSWORD` 必须设置**，否则系统会退回到"
        "一个公开的占位密码，存在严重安全风险。")
    m.code("""cd /opt/smart-screen/backend
cp .env.example .env
# 编辑 .env
PORT=3000
ADMIN_USERNAME=admin
ADMIN_PASSWORD=<强密码，勿含冒号>
QWEATHER_KEY=<可选，天气接口密钥>""", "backend/.env 配置示例")
    m.p("以开发方式启动验证：")
    m.code("""node app.js
# 输出：Backend server running at http://localhost:3000""",
           "启动后端（前台）")
    m.p("生产环境不要使用前台进程，请按 5.8 节注册为系统服务。")

    m.h2("5.5　前端构建与变量")
    m.p("前端在构建时**将变量写入静态产物**，因此必须在 `npm run build` 之前确定。"
        "同域部署（推荐）使用相对路径：")
    m.code("""# frontend/.env.production
VITE_API_BASE_URL=/api
VITE_UPLOADS_BASE_URL=""", "前端生产环境变量（同域部署）")
    m.p("若接口与前端不同域，则填写完整地址：")
    m.code("""VITE_API_BASE_URL=https://api.example.com/api
VITE_UPLOADS_BASE_URL=https://api.example.com""", "前端生产环境变量（跨域部署）")
    m.note("warn", "交付包中的占位域名　",
           "`frontend/.env.production` 默认可能是 `https://api.yourdomain.com/api` 之类的"
           "占位地址。**直接构建会导致所有接口与图片 404**。构建前务必改成实际地址，"
           "或按同域方案改为 `/api` 与空字符串。")

    m.h2("5.6　发布前端静态资源")
    m.p("将构建产物放到 Nginx 的站点根目录，并设置只读权限：")
    m.code("""sudo mkdir -p /opt/smart-screen/frontend
sudo cp -r frontend/dist /opt/smart-screen/frontend/dist
sudo chown -R www-data:www-data /opt/smart-screen/frontend/dist
sudo chmod -R 755 /opt/smart-screen/frontend/dist""", "发布 dist 目录")
    m.p("随后按 4.5 节配置 Nginx 并重载。此时访问 `https://screen.corp.local/display` "
        "应能看到展示端界面；若内容为空，说明接口或上传目录尚未就绪，见第 11 章。")

    m.h2("5.7　生产部署结构")
    m.p("下图给出服务器上的进程、端口与目录关系，便于运维定位文件与日志。")
    m.figure("fig-5-2-deploy-structure.png", "生产部署结构与端口映射", 15.6)

    m.h2("5.8　注册系统服务")
    m.p("Linux 使用 systemd 托管 Node 进程，实现开机自启与异常重启。"
        "创建 `/etc/systemd/system/smart-screen-api.service`：")
    m.code("""[Unit]
Description=Smart Screen API Service
After=network.target

[Service]
Type=simple
User=smartscreen
WorkingDirectory=/opt/smart-screen/backend
EnvironmentFile=/opt/smart-screen/backend/.env
ExecStart=/usr/bin/node /opt/smart-screen/backend/app.js
Restart=always
RestartSec=3
StandardOutput=append:/var/log/smart-screen/api.log
StandardError=append:/var/log/smart-screen/api.err.log

[Install]
WantedBy=multi-user.target""", "systemd 服务单元")
    m.code("""sudo mkdir -p /var/log/smart-screen
sudo chown smartscreen:smartscreen /var/log/smart-screen
sudo systemctl daemon-reload
sudo systemctl enable --now smart-screen-api
sudo systemctl status smart-screen-api --no-pager""", "启用并检查服务")

    m.p("Windows 推荐使用 NSSM 将 Node 注册为服务：")
    m.code("""nssm install SmartScreenAPI "C:\\Program Files\\nodejs\\node.exe" ^
  "C:\\smart-screen\\backend\\app.js"
nssm set SmartScreenAPI AppDirectory "C:\\smart-screen\\backend"
nssm set SmartScreenAPI AppStdout "C:\\smart-screen\\logs\\api.log"
nssm set SmartScreenAPI AppStderr "C:\\smart-screen\\logs\\api.err.log"
nssm set SmartScreenAPI Start SERVICE_AUTO_START
nssm start SmartScreenAPI""", "Windows 使用 NSSM 注册服务")
    m.p("也可使用 PM2 作为轻量替代：`pm2 start app.js --name smart-screen-api`，"
        "再执行 `pm2 startup` 与 `pm2 save` 固化开机自启。")

    m.h2("5.9　升级与回滚")
    m.p("升级遵循“备份 → 部署 → 验证 → 观察”的流程，任何一步失败立即回滚。")
    m.steps([
        "备份 `backend/database.sqlite`、`backend/uploads/` 与 `backend/.env`；",
        "记录当前版本号与 `dist/` 的校验值（或整目录打包）；",
        "替换后端代码，执行 `npm ci --omit=dev`；如有数据库结构变更，先阅读变更说明；",
        "构建并替换前端 `dist/`；",
        "重启后端服务，`sudo nginx -s reload`；",
        "按第 7 章自检表逐项验证；",
        "观察 30 分钟日志，确认无 5xx 与异常重启。",
    ])
    m.code("""# 回滚示例：恢复上一版本
sudo systemctl stop smart-screen-api
sudo tar -xzf /backup/smart-screen/dist-previous.tar.gz -C /opt/smart-screen/frontend
sudo cp /backup/smart-screen/database-previous.sqlite \\
        /opt/smart-screen/backend/database.sqlite
sudo systemctl start smart-screen-api
sudo nginx -s reload""", "回滚命令示例")

    # ================================================================== 6
    m.h1("第 6 章　系统配置")

    m.h2("6.1　配置总览")
    m.p("系统配置只有三个位置：后端 `.env`、前端构建变量、Nginx 站点配置。"
        "修改 `.env` 或后端代码后必须重启 Node 服务；修改 Nginx 后 `reload` 即可；"
        "修改前端变量必须在重新构建后生效。")
    m.table(
        ["配置位置", "影响范围", "生效方式", "是否需重新构建"],
        [
            ["`backend/.env`", "端口、账号密码、天气密钥", "重启后端服务", "否"],
            ["`frontend/.env.production`", "接口地址、图片基址", "重新 `npm run build`", "是"],
            ["Nginx 站点配置", "域名、证书、上传大小、缓存", "`nginx -s reload`", "否"],
            ["`routes/data.js`", "天气 / 地铁数据源", "重启后端服务", "否"],
        ],
        widths=(4.2, 5.4, 3.8, 3.4),
        caption="配置位置与生效方式",
        font=9,
    )

    m.h2("6.2　后端环境变量")
    m.table(
        ["变量", "必填", "默认值", "说明"],
        [
            ["`PORT`", "否", "`3000`", "Node 监听端口；修改后需同步 Nginx `proxy_pass`"],
            ["`ADMIN_USERNAME`", "否", "`admin`", "管理端登录用户名"],
            ["`ADMIN_PASSWORD`", "**是**", "无（回退占位值）",
             "管理端密码；不得含冒号 `:`；建议 ≥ 12 位混合字符"],
            ["`QWEATHER_KEY`", "否", "空", "和风天气 API 密钥；未配置时返回演示数据"],
        ],
        widths=(4.4, 1.8, 3.4, 7.0),
        caption="后端环境变量",
        font=8.5,
        align_center=[1],
    )
    m.note("warn", "密码中的冒号　",
           "HTTP Basic Auth 以 `用户名:密码` 的形式编码凭据。若密码包含冒号，"
           "认证将永远失败且不会给出明确提示。请避免在密码中使用 `:`。")

    m.h2("6.3　前端构建变量")
    m.table(
        ["变量", "开发默认", "生产建议", "说明"],
        [
            ["`VITE_API_BASE_URL`", "`/api`", "`/api`（同域）",
             "接口基址；跨域时填完整 URL"],
            ["`VITE_UPLOADS_BASE_URL`", "空", "空（同域）",
             "媒体文件前缀；跨域时填 `https://api.example.com`"],
        ],
        widths=(5.0, 3.0, 3.6, 5.0),
        caption="前端构建变量",
        font=8.5,
    )
    m.p("这两个变量在构建时被替换为字面量，运行时无法再改。"
        "如果大屏上图片显示为破图、控制台报 404，优先检查 `VITE_UPLOADS_BASE_URL`。")

    m.h2("6.4　接入真实天气（QWeather）")
    m.p("系统默认的天气接口在未配置密钥时返回固定的演示数据（Partly Cloudy / 16°C），"
        "用于界面联调。接入真实数据只需四步：")
    m.steps([
        "注册和风天气开发者账号（console.qweather.com），创建项目与应用，获取 API KEY；",
        "确认订阅套餐的接口域名：免费订阅使用 `devapi.qweather.com`，"
        "商业订阅使用 `api.qweather.com`；",
        "在 `backend/.env` 中填入 `QWEATHER_KEY=<你的密钥>`，重启后端服务；",
        "访问 `https://screen.corp.local/api/data/weather` 验证返回 `\"code\":\"200\"`。",
    ])
    m.code("""QWEATHER_KEY=0123456789abcdef0123456789abcdef

# 重启服务生效
sudo systemctl restart smart-screen-api

# 验证（示例定位：巴黎，经度在前、纬度在后）
curl -s "http://127.0.0.1:3000/api/data/weather?location=2.35,48.85\"""",
           "配置并验证天气密钥")
    m.p("接口返回结构（节选）：")
    m.code("""{
  "code": "200",
  "updateTime": "2026-11-17T09:12+08:00",
  "now": {
    "temp": "16",
    "text": "Partly Cloudy",
    "humidity": "65",
    "windDir": "SW",
    "windScale": "3"
  }
}""", "天气接口返回示例")
    m.p("常见返回码与处理：")
    m.table(
        ["code", "含义", "处理建议"],
        [
            ["`200`", "成功", "正常展示"],
            ["`401`", "认证失败", "密钥错误或已删除，重新生成"],
            ["`402`", "超过访问次数", "套餐配额用尽，检查调用频率或升级套餐"],
            ["`403`", "无访问权限", "接口未订阅或域名不匹配（免费/商业域名不同）"],
            ["`404`", "查询不到数据", "`location` 参数格式错误"],
            ["`429`", "请求过于频繁", "降低刷新频率，避免前端高频轮询"],
        ],
        widths=(2.2, 4.6, 9.0),
        caption="QWeather 返回码说明",
        font=8.5,
        align_center=[0],
    )
    m.note("warn", "密钥安全　",
           "密钥只保存在服务器 `.env` 中，由后端调用第三方接口；**不要**把密钥写入前端变量、"
           "文档或截图。若密钥泄露，请立即在控制台重置，并检查调用量是否异常。")

    m.h2("6.5　地铁数据接入约定（预留）")
    m.p("当前 `/api/data/metro` 返回固定的演示数据，用于界面与进度条联调。"
        "接入真实数据时，**保持响应结构不变**即可实现零前端改动：")
    m.code("""{
  "station": "Paris Gare de Lyon",
  "lines": [
    { "line": "Line 1",  "next": "2m" },
    { "line": "Line 14", "next": "6m" },
    { "line": "RER A",   "next": "12m" }
  ]
}""", "地铁接口响应契约")
    m.table(
        ["字段", "类型", "说明"],
        [
            ["`station`", "string", "站点名称，用于卡片标题（当前界面未渲染，预留）"],
            ["`lines[].line`", "string", "线路名称，建议不超过 8 个字符"],
            ["`lines[].next`", "string", '到站倒计时，必须以数字开头并以 `m` 结尾，如 `"2m"`'],
        ],
        widths=(4.0, 2.6, 9.2),
        caption="地铁接口字段说明",
        font=9,
    )
    m.p("实现要点：")
    m.bullets([
        "在 `backend/routes/data.js` 中替换 `/metro` 处理逻辑，调用数据源并做字段映射；",
        "若数据源返回分钟数（number），请在**后端**统一转换为 `\"2m\"` 字符串，"
        "避免前端 `parseInt` 逻辑失效；",
        "建议在服务端缓存 30~60 秒，避免每次大屏刷新都请求第三方接口；",
        "数据源不可用时返回上一份缓存，并记录日志，不要让接口直接 5xx。",
    ])
    m.note("note", "进度条算法　",
           "前端把 `next` 解析为分钟数后映射到 1~15 分钟区间：越接近到站，进度条越满。"
           "若真实数据存在“已到站”“停运”等状态，需要同时调整展示文案与进度条逻辑，"
           "否则会出现 `NaN` 或异常宽度。")

    m.h2("6.6　展示参数调整")
    m.p("以下参数写在源码中，修改后需重新构建前端并替换 `dist/`。"
        "建议在变更记录中登记调整原因与值。")
    m.table(
        ["参数", "当前值", "代码位置", "调整建议"],
        [
            ["图片轮播间隔", "6000 ms", "`CultureScreen.vue` 的 `setInterval`",
             "信息量大可缩短至 5000，但不建议低于 4 s"],
            ["广告轮播间隔", "8000 ms", "`AdScreen.vue` 的 `setInterval`",
             "按广告合同约定，通常 8~15 s"],
            ["进度条区间", "1~15 分钟", "`ServiceScreen.vue` 的 `calculateProgress`",
             "按线路实际发车间隔调整"],
            ["时间格式", "`en-GB` 24 小时制", "`ServiceScreen.vue` 的 `toLocaleTimeString`",
             "改为 `zh-CN` 可显示中文日期"],
            ["上传大小上限", "10 MB", "`routes/content.js`、`routes/ad.js` 的 Multer 配置",
             "与 Nginx `client_max_body_size` 同步调整"],
        ],
        widths=(3.4, 3.4, 6.4, 5.0),
        caption="展示参数与代码位置",
        font=8.5,
    )

    m.h2("6.7　字幕与无障碍配置")
    m.p("视频素材可加载 WebVTT 字幕。当前系统在 `frontend/public/` 下内置了 "
        "`captions.vtt`（字幕）与 `descriptions.vtt`（画面描述），"
        "所有视频共用这两个文件。若需要为不同视频配置不同字幕，需按视频 ID 拆分轨道。")
    m.code("""WEBVTT

00:00:00.000 --> 00:00:05.000
Corporate culture promotional video""", "WebVTT 字幕文件示例")
    m.p("格式要求：UTF-8 编码、首行必须是 `WEBVTT`、时间轴使用 `时:分:秒.毫秒` 格式。"
        "文件保存后无需重启服务，浏览器刷新即可生效（可能需要强制刷新清除缓存）。")

    m.h2("6.8　配置变更管理")
    m.p("生产环境的配置变更应纳入变更管理：")
    m.bullets([
        "变更前备份 `.env`、Nginx 配置与 `database.sqlite`；",
        "变更单记录：变更内容、影响范围、回滚方式、验证人；",
        "高风险变更（端口、域名、证书、密码）安排在非营业时段；",
        "变更后 24 小时内复查日志与终端显示。",
    ])

    # ================================================================== 7
    m.h1("第 7 章　首次启动与验收")

    m.h2("7.1　启动顺序")
    m.p("生产环境按以下顺序启动，避免前端先于接口就绪导致的空白页：")
    m.steps([
        "启动数据库与文件存储（本系统为 SQLite 文件，随 Node 启动自动就绪）；",
        "启动 Node 后端服务（`systemctl start smart-screen-api`）；",
        "启动或重载 Nginx；",
        "打开管理端完成首次内容上传；",
        "打开展示端确认轮播与数据卡片。",
    ])

    m.h2("7.2　开发模式与生产模式")
    m.p("开发模式用于功能验证，生产模式用于正式交付。两者启动方式不同，"
        "**不要在生产环境使用 `npm run dev`**。")
    m.table(
        ["模式", "启动命令", "访问地址", "适用场景"],
        [
            ["开发（后端）", "`cd backend && npm start`",
             "`http://localhost:3000`", "接口调试"],
            ["开发（前端）", "`cd frontend && npm run dev`",
             "`http://localhost:5173`", "界面调试，自带热更新与代理"],
            ["生产", "`systemctl start smart-screen-api` + Nginx",
             "`https://screen.corp.local`", "正式运行"],
        ],
        widths=(3.0, 6.2, 4.4, 4.0),
        caption="运行模式对照",
        font=8.5,
    )

    m.h2("7.3　服务自检")
    m.p("部署完成后，在服务器上执行以下自检。全部通过才可移交给使用方。")
    m.table(
        ["序号", "检查项", "命令", "期望"],
        [
            ["1", "Node 版本", "`node -v`", "v22.x 或更高"],
            ["2", "后端进程", "`systemctl status smart-screen-api`", "active (running)"],
            ["3", "端口监听", "`ss -lntp | grep -E '3000|443'`", "3000 与 443 均在监听"],
            ["4", "接口存活", "`curl -s http://127.0.0.1:3000/api/content`", "返回 JSON"],
            ["5", "鉴权接口", "`curl -u admin:<密码> http://127.0.0.1:3000/api/auth-check`",
             '`{"success":true}`'],
            ["6", "HTTPS 站点", "浏览器打开 `/display`", "页面正常，无证书告警"],
            ["7", "管理登录", "浏览器打开 `/login` 并登录", "跳转到 `/admin`"],
            ["8", "磁盘空间", "`df -h /opt`", "可用空间 > 20%"],
            ["9", "数据库文件", "`ls -lh backend/database.sqlite`", "存在且可读写"],
        ],
        widths=(1.4, 3.4, 7.4, 3.4),
        caption="服务自检清单",
        font=8.5,
        align_center=[0],
    )

    m.h2("7.4　验收测试用例")
    m.p("验收由使用方与交付方共同执行，逐项记录结果并签字。"
        "下表覆盖主流程与关键异常分支。")
    m.table(
        ["编号", "场景", "操作步骤", "预期结果"],
        [
            ["AT-01", "登录成功", "输入正确账号密码登录",
             "跳转管理后台，显示内容与广告列表"],
            ["AT-02", "登录失败", "输入错误密码", "提示 Invalid username or password"],
            ["AT-03", "未登录访问", "直接访问 `/admin`", "重定向到 `/login`"],
            ["AT-04", "上传图片", "上传 1920×1080 JPG 并填写标题",
             "列表新增记录，展示端出现该图片"],
            ["AT-05", "上传视频", "上传 ≤10 MB MP4", "视频自动播放，播完切下一条"],
            ["AT-06", "格式校验", "上传 `.txt` 文件", "弹窗提示仅支持 JPG/PNG/GIF/MP4"],
            ["AT-07", "大小校验", "上传 >10 MB 文件", "弹窗提示超出 10 MB"],
            ["AT-08", "删除素材", "在列表中删除一条内容",
             "记录消失，`uploads/` 中对应文件被删除"],
            ["AT-09", "广告轮播", "上传 2 张广告图", "每 8 秒切换，带 Advertisement 标识"],
            ["AT-10", "时钟", "观察 1 分钟", "时间逐秒更新，格式为 HH:mm"],
            ["AT-11", "天气", "配置密钥后刷新展示端",
             "显示真实温度与天气描述；未配置时为演示数据"],
            ["AT-12", "地铁", "观察地铁卡片", "显示 3 条线路与进度条"],
            ["AT-13", "深链接刷新", "在 `/display` 按 F5", "页面正常，不出现 404"],
            ["AT-14", "断网恢复", "断开终端网络 1 分钟后恢复", "刷新后恢复正常显示"],
            ["AT-15", "重启自启", "重启服务器", "服务自动启动，无需人工干预"],
        ],
        widths=(1.8, 3.0, 6.4, 4.4),
        caption="验收测试用例",
        font=8.5,
        align_center=[0],
    )

    m.h2("7.5　交付物清单")
    m.table(
        ["交付物", "形式", "接收方"],
        [
            ["系统源码 / 部署包", "压缩包或 Git 仓库", "信息化部门"],
            ["使用手册（本文档）", "PDF + DOCX", "运维、行政、品牌"],
            ["环境变量模板（`.env.example`）", "文本文件", "运维"],
            ["Nginx 站点配置样例", "文本文件", "网络管理员"],
            ["验收单与测试记录", "签字扫描件", "项目经理"],
            ["账号与地址交接单", "加密文档 / 纸质", "系统管理员"],
        ],
        widths=(6.4, 5.0, 4.6),
        caption="交付物清单",
        font=9,
    )

    m.h2("7.6　首启常见问题")
    m.table(
        ["现象", "最可能原因", "快速处理"],
        [
            ["页面空白，控制台 404", "`dist/` 未发布或 Nginx root 指向错误",
             "检查 `root` 与 `index.html` 是否存在"],
            ["接口 502", "Node 未启动或端口不一致", "`systemctl status` 与 `proxy_pass`"],
            ["登录一直失败", "密码含冒号或 `.env` 未生效",
             "改密码后重启服务，用 `curl -u` 验证"],
            ["图片破图", "`VITE_UPLOADS_BASE_URL` 配置错误", "改为同域空字符串后重新构建"],
            ["上传 413", "Nginx `client_max_body_size` 过小",
             "改为 `12m` 并 reload"],
        ],
        widths=(4.4, 6.0, 5.2),
        caption="首次启动常见问题",
        font=8.5,
    )
