# -*- coding: utf-8 -*-
"""Build the V2.0 operator manual in Chinese and English."""
from __future__ import annotations

import sys
from pathlib import Path

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "docs" / "src"))

from docx_helpers import (  # noqa: E402
    Manual,
    NAVY,
    BLUE,
    GREY,
    BORDER,
    cell_shading,
    paragraph_border,
    set_col_widths,
    style_font,
    table_no_borders,
)

ASSETS = ROOT / "docs" / "assets"
OUT = ROOT / "docs" / "build"
CORAL = "E85D3F"
SAND = "FFF3E8"


def cover(m: Manual, lang: str) -> None:
    doc = m.doc
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(34)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("SMART SCREEN  /  " + ("操作手册" if lang == "zh" else "OPERATOR MANUAL"))
    r.bold = True
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor.from_string(CORAL)
    r.font.name = "Segoe UI"

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("智慧企业信息展示系统" if lang == "zh" else "Smart Screen")
    r.bold = True
    r.font.size = Pt(30)
    r.font.color.rgb = RGBColor.from_string(NAVY)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("操作手册  V2.0" if lang == "zh" else "Operator Manual  V2.0")
    r.bold = True
    r.font.size = Pt(22)
    r.font.color.rgb = RGBColor.from_string(CORAL)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(26)
    r = p.add_run(
        "面向内容编辑、办公空间管理员与 IT 运维的完整操作指南"
        if lang == "zh"
        else "A practical guide for content editors, workplace managers and IT operations"
    )
    r.font.size = Pt(10.5)
    r.font.color.rgb = RGBColor.from_string(GREY)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(14)
    paragraph_border(p, "bottom", 12, CORAL, 8)

    m.kv_table(
        [
            ("Document" if lang == "en" else "文档版本", "V2.0"),
            ("Applies to" if lang == "en" else "适用版本", "Smart Screen 1.9.0"),
            ("Audience" if lang == "en" else "读者对象", "Content editors · Workplace managers · IT" if lang == "en" else "内容编辑 · 办公空间管理员 · IT 运维"),
            ("Classification" if lang == "en" else "资料级别", "Internal use only" if lang == "en" else "内部资料 · 请勿外传"),
            ("Last updated" if lang == "en" else "更新日期", "December 2026" if lang == "en" else "2026 年 12 月"),
        ],
        widths=(3.8, 11.8),
        font=9.5,
    )

    doc.add_paragraph().paragraph_format.space_after = Pt(6)
    band = doc.add_table(rows=1, cols=3)
    table_no_borders(band)
    set_col_widths(band, [5.2, 5.2, 5.2])
    for index, (title, subtitle, fill) in enumerate(
        [
            ("CULTURE", "Stories that connect" if lang == "en" else "连接彼此的故事", "F07A5A"),
            ("LIVE CITY", "Weather & transit" if lang == "en" else "天气与交通", "63C9B4"),
            ("PEOPLE", "News & moments" if lang == "en" else "新闻与时刻", "7FB9F2"),
        ]
    ):
        cell = band.cell(0, index)
        cell_shading(cell, fill)
        cp = cell.paragraphs[0]
        cp.paragraph_format.space_before = Pt(12)
        cp.paragraph_format.space_after = Pt(2)
        cr = cp.add_run(title)
        cr.bold = True
        cr.font.size = Pt(8)
        cr.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        cp2 = cell.add_paragraph()
        cp2.paragraph_format.space_before = Pt(0)
        cp2.paragraph_format.space_after = Pt(12)
        cr2 = cp2.add_run(subtitle)
        cr2.font.size = Pt(8)
        cr2.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(11)
    r = p.add_run("V2.0  ·  " + ("December 2026" if lang == "en" else "2026 年 12 月"))
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor.from_string(GREY)


def front_matter(m: Manual, lang: str) -> None:
    m.new_section("lowerRoman", 1)

    p = m.doc.add_paragraph("Document control" if lang == "en" else "文档控制", style="Heading 1")
    p.paragraph_format.page_break_before = False
    m.p(
        "This manual describes the installed product, not a future roadmap. Platform behaviour is "
        "defined by the release named below; future work is tracked separately in the backlog."
        if lang == "en"
        else "本手册描述已交付的产品行为，而不是未来规划。平台行为以所列版本为准；后续工作单独记录在待开发清单中。"
    )
    m.kv_table(
        [
            ("Product" if lang == "en" else "产品", "Smart Screen"),
            ("Release" if lang == "en" else "版本", "1.9.0"),
            ("Manual version" if lang == "en" else "手册版本", "V2.0"),
            ("Supersedes" if lang == "en" else "替代版本", "V1.0 (legacy manual)"),
            ("Owner" if lang == "en" else "维护者", "Project delivery team"),
        ],
        widths=(3.8, 11.8),
    )

    p = m.doc.add_paragraph("Contents" if lang == "en" else "目录", style="Heading 1")
    p.paragraph_format.page_break_before = True
    m.toc()
    m.note(
        "info",
        "How to read this manual" if lang == "en" else "阅读方式",
        "Chapters 1–3 explain the product and the player. Chapters 4–7 cover everyday editing. "
        "Chapters 8–9 cover data and localisation. Chapters 10–11 cover operations and security."
        if lang == "en"
        else "第 1–3 章介绍产品与展示端，第 4–7 章覆盖日常编辑，第 8–9 章说明数据与本地化，第 10–11 章覆盖运维与安全。",
    )


def chapter_overview(m: Manual, lang: str) -> None:
    m.h1("1  System overview" if lang == "en" else "1  系统概览")
    m.p(
        "Smart Screen is a self-hosted digital-signage platform for lobbies and shared spaces. "
        "It renders company stories, live workplace services, advertising and employee announcements "
        "on one screen. Each customer runs an independent instance with its own SQLite database and "
        "upload directory."
        if lang == "en"
        else "Smart Screen 是一套自托管的数字标牌平台，面向企业大堂和共享空间。它在一块屏幕上呈现公司故事、"
        "实时职场服务、广告和员工公告。每个客户独立部署，拥有自己的 SQLite 数据库和上传目录。"
    )
    m.h2("1.1  Who uses it" if lang == "en" else "1.1  使用角色")
    m.table(
        ["Role" if lang == "en" else "角色", "Typical work" if lang == "en" else "典型工作"],
        [
            ("Content editor" if lang == "en" else "内容编辑", "Upload media, write announcements, order playlists" if lang == "en" else "上传媒体、编写公告、调整播放顺序"),
            ("Workplace manager" if lang == "en" else "空间管理员", "Choose layouts, create displays, set locations and languages" if lang == "en" else "选择版式、创建设备、设置位置和语言"),
            ("IT operations" if lang == "en" else "IT 运维", "Install, back up, upgrade, monitor and troubleshoot" if lang == "en" else "安装、备份、升级、监控和排障"),
        ],
        widths=(3.6, 12.0),
        caption="Roles and responsibilities" if lang == "en" else "角色与职责",
    )
    m.h2("1.2  Architecture" if lang == "en" else "1.2  架构")
    m.p(
        "The browser player calls the API for its device configuration. Nginx serves the built frontend "
        "and proxies `/api` and `/uploads` to a single Node process. Media files live on disk and are "
        "referenced from SQLite."
        if lang == "en"
        else "浏览器播放器调用 API 获取设备配置。Nginx 提供构建后的前端，并把 `/api` 和 `/uploads` "
        "代理到单个 Node 进程。媒体文件存放在磁盘上，由 SQLite 记录引用。"
    )
    m.figure("fig-2-1-architecture.png", "Runtime architecture" if lang == "en" else "运行时架构")
    m.h2("1.3  What is new in 2.0" if lang == "en" else "1.3  2.0 的新增能力")
    m.bullets(
        [
            "Bright studio UI across player, admin and login." if lang == "en" else "展示端、管理端和登录页统一为明亮工作室主题。",
            "Per-device weather location, metro station, line selection, time zone and locale." if lang == "en" else "每台设备可独立设置天气位置、地铁站、线路、时区和语言。",
            "Employee announcement ticker with priority and active windows." if lang == "en" else "员工公告 ticker，支持优先级和生效时间窗。",
            "Five display languages and an offline configuration cache." if lang == "en" else "五种展示语言和离线配置缓存。",
        ]
    )


def chapter_quickstart(m: Manual, lang: str) -> None:
    m.h1("2  Quick start" if lang == "en" else "2  快速开始")
    m.p(
        "A first working screen needs a backend, the frontend, one admin login and one display record. "
        "The commands below use PowerShell on Windows; on Linux use the equivalent shell commands."
        if lang == "en"
        else "让第一块屏幕跑起来，需要后端、前端、一个管理员账号和一条设备记录。以下命令使用 Windows PowerShell；"
        "Linux 下使用等价命令。"
    )
    m.h2("2.1  Start the services" if lang == "en" else "2.1  启动服务")
    m.code(
        "cd backend\nnpm install\nCopy-Item .env.example .env   # set ADMIN_PASSWORD\nnpm start\n\n"
        "# second terminal\ncd frontend\nnpm install\nnpm run dev",
        caption="Development startup" if lang == "en" else "开发环境启动",
    )
    m.p(
        "The API listens on port 3000 and the Vite dev server on 5173. The admin page is "
        "`http://localhost:5173/login`; the default player is `http://localhost:5173/display`."
        if lang == "en"
        else "API 监听 3000 端口，Vite 开发服务器监听 5173。管理端为 `http://localhost:5173/login`，"
        "默认播放器为 `http://localhost:5173/display`。"
    )
    m.figure("screen-login.png", "Admin sign-in" if lang == "en" else "管理端登录页", width_cm=15.6)
    m.h2("2.2  Create the first screen" if lang == "en" else "2.2  创建第一块屏幕")
    m.steps(
        [
            "Sign in and open **Layouts**. Keep a built-in preset or duplicate one and add zones." if lang == "en" else "登录后打开 **Layouts**，保留内置版式，或复制一个并添加分区。",
            "Open **Displays**, enter a key such as `lobby-main`, a name and a location, then choose a layout." if lang == "en" else "打开 **Displays**，输入 `lobby-main` 这样的 key、名称和位置，然后选择版式。",
            "Open the player URL shown in the table on the physical screen." if lang == "en" else "在物理大屏上打开表格中的播放器 URL。",
            "Select the display, configure **Service settings** and save." if lang == "en" else "选中设备，配置 **Service settings** 并保存。",
            "Add media to each media zone and click **Save zone**." if lang == "en" else "在每个媒体分区添加内容，然后点击 **Save zone**。",
        ]
    )
    m.note(
        "tip",
        "Sixty-second rule" if lang == "en" else "60 秒规则",
        "The player polls every 60 seconds. A manual browser refresh is only needed while debugging." if lang == "en" else "播放器每 60 秒轮询一次。只有排障时才需要手动刷新浏览器。",
    )
    m.h2("2.3  Before you publish" if lang == "en" else "2.3  发布前准备")
    m.bullets(
        [
            "A real admin password, stored outside the repository." if lang == "en" else "一个真实的管理员口令，且不存放在版本库中。",
            "At least one image or video, with the company's permission to display it." if lang == "en" else "至少一张图片或一段视频，并已获得公司展示授权。",
            "A confirmed screen location and the device key that will appear in its URL." if lang == "en" else "确认屏幕位置，以及将出现在 URL 中的设备 key。",
            "The desired language and time zone for that location." if lang == "en" else "该位置希望使用的语言和时区。",
        ]
    )


def chapter_player(m: Manual, lang: str) -> None:
    m.h1("3  The display screen" if lang == "en" else "3  展示端")
    m.p(
        "The player fills the viewport and hides normal browser chrome in kiosk mode. Its layout comes "
        "from the assigned device, not from the URL alone: `?device=KEY` selects a registered device."
        if lang == "en"
        else "播放器填满视口，在 kiosk 模式下隐藏浏览器边框。布局来自所绑定的设备，而不是只由 URL 决定："
        "`?device=KEY` 选择一台已注册设备。"
    )
    m.figure("screen-display.png", "The player in a lobby" if lang == "en" else "大堂中的展示端")
    m.h2("3.1  Anatomy" if lang == "en" else "3.1  界面构成")
    m.table(
        ["Area" if lang == "en" else "区域", "Behaviour" if lang == "en" else "行为"],
        [
            ("Brand header" if lang == "en" else "品牌栏", "Product mark, device name and live connection status" if lang == "en" else "产品标识、设备名称和实时连接状态"),
            ("Media zones" if lang == "en" else "媒体分区", "Image or video playlist; image duration is per item" if lang == "en" else "图片或视频播放列表；图片时长逐条设置"),
            ("Service zone" if lang == "en" else "服务分区", "Clock, current weather and next metro/RER departures" if lang == "en" else "时钟、当前天气和下一班地铁/RER"),
            ("Announcement ticker" if lang == "en" else "公告 ticker", "Active announcements rotate every 8 seconds" if lang == "en" else "生效公告每 8 秒轮换"),
        ],
        widths=(3.8, 11.8),
        caption="Player regions" if lang == "en" else "展示端区域",
    )
    m.h2("3.2  Offline and failure behaviour" if lang == "en" else "3.2  离线与异常行为")
    m.bullets(
        [
            "The last valid configuration is stored in `localStorage` and restored before the first request." if lang == "en" else "最近一次有效配置保存在 `localStorage`，在首次请求前恢复。",
            "A failed refresh keeps the current screen; a small offline status is shown in the header." if lang == "en" else "刷新失败时保留当前画面，品牌栏显示离线状态。",
            "A missing media file shows a neutral placeholder and the rotation advances." if lang == "en" else "媒体文件缺失时显示中性占位，轮播继续。",
            "The service worker caches uploaded media and built assets after they have been requested once." if lang == "en" else "Service Worker 会在资源首次请求后缓存上传媒体和构建资源。",
        ]
    )
    m.h2("3.3  URLs and multiple screens" if lang == "en" else "3.3  URL 与多屏")
    m.table(
        ["URL" if lang == "en" else "URL", "Result" if lang == "en" else "结果"],
        [
            ("/display", "Default device, normally `lobby-main`" if lang == "en" else "默认设备，通常是 `lobby-main`"),
            ("/display?device=lobby-main", "The same default device, explicitly" if lang == "en" else "显式指定默认设备"),
            ("/display?device=branch-paris", "A named device with its own layout and settings" if lang == "en" else "一台独立版式和设置的命名设备"),
        ],
        widths=(7.4, 8.2),
        caption="Player URLs" if lang == "en" else "播放器 URL",
    )
    m.p(
        "The query string only selects an existing device. To create a new screen, use **Displays** first. "
        "If the query changes while the page is open, the player reloads its configuration automatically."
        if lang == "en"
        else "查询参数只选择已存在的设备。要创建新屏幕，请先在 **Displays** 中创建。如果页面打开期间查询参数变化，"
        "播放器会自动重新加载配置。"
    )
    m.note(
        "note",
        "Kiosk mode" if lang == "en" else "Kiosk 模式",
        "Use Edge or Chrome in kiosk mode, disable sleep and set the player URL as the home page. "
        "See the deployment guide for the exact command." if lang == "en" else "使用 Edge 或 Chrome 的 kiosk 模式，关闭休眠，并把播放器 URL 设为首页。具体命令见部署指南。",
    )


def chapter_content(m: Manual, lang: str) -> None:
    m.h1("4  Content and advertising" if lang == "en" else "4  内容与广告")
    m.p(
        "Content Library stores company culture media. Ad Library stores advertising images. Both are "
        "assigned to media zones through playlists; uploading a file does not put it on screen by itself."
        if lang == "en"
        else "内容库保存公司文化媒体，广告库保存广告图片。两者都通过播放列表分配到媒体分区；仅上传文件不会自动上屏。"
    )
    m.figure("screen-admin-content.png", "Content Library" if lang == "en" else "内容库", width_cm=15.6)
    m.h2("4.1  Accepted files" if lang == "en" else "4.1  文件要求")
    m.table(
        ["Library" if lang == "en" else "资源库", "Formats" if lang == "en" else "格式", "Limit" if lang == "en" else "上限"],
        [
            ("Content" if lang == "en" else "内容", "JPG, PNG, GIF, MP4", "10 MB per file" if lang == "en" else "单文件 10 MB"),
            ("Advertising" if lang == "en" else "广告", "JPG, PNG, GIF", "10 MB per file" if lang == "en" else "单文件 10 MB"),
        ],
        widths=(4.0, 7.0, 4.6),
        caption="Upload rules" if lang == "en" else "上传规则",
    )
    m.p(
        "The server checks the extension, the declared MIME type and the file signature. Files are "
        "stored with UUID names, so a Chinese or accented original filename is preserved as metadata "
        "without breaking the URL."
        if lang == "en"
        else "服务端会校验扩展名、声明的 MIME 类型和文件签名。文件以 UUID 命名，因此中文或带重音符号的原始文件名"
        "会作为元数据保留，而不会破坏 URL。")
    m.h2("4.2  Playlist rules" if lang == "en" else "4.2  播放列表规则")
    m.bullets(
        [
            "Images use the duration set on the playlist item, from 3 to 300 seconds; the default is 6 seconds." if lang == "en" else "图片使用播放列表项上的时长，3–300 秒，默认 6 秒。",
            "Videos ignore the duration and advance when playback ends." if lang == "en" else "视频忽略时长，播放结束后切换。",
            "Advertising images default to 8 seconds." if lang == "en" else "广告图片默认 8 秒。",
            "Use the arrows in **Displays** to reorder items, then click **Save zone**." if lang == "en" else "在 **Displays** 中用箭头调整顺序，然后点击 **Save zone**。",
        ]
    )
    m.h2("4.3  Media recommendations" if lang == "en" else "4.3  媒体建议")
    m.bullets(
        [
            "Use 16:9 landscape images at 1920 × 1080 or larger; the player preserves the whole image and blurs the surrounding space." if lang == "en" else "使用 16:9 横图，建议 1920 × 1080 或更高；播放器会完整显示图片，并模糊填充周围空间。",
            "Keep important text inside the central 80% so it stays legible on different screens." if lang == "en" else "把重要文字放在画面中央 80% 区域内，保证不同屏幕上都清晰。",
            "Use MP4 (H.264/AAC) for video, and test the first and last frame for accidental black frames." if lang == "en" else "视频使用 MP4（H.264/AAC），并检查首尾帧是否有多余黑帧。",
            "Name files meaningfully before upload; the original name is kept as metadata." if lang == "en" else "上传前给文件起有意义的名称；原始文件名会作为元数据保留。",
        ]
    )


def chapter_announcements(m: Manual, lang: str) -> None:
    m.h1("5  Employee announcements" if lang == "en" else "5  员工公告")
    m.p(
        "The announcement ticker is shared by every display in the deployment. It is intended for short "
        "messages: a welcome, a birthday, an internal event or an operational notice."
        if lang == "en"
        else "公告 ticker 由该部署中的所有大屏共享，适合短消息：欢迎、生日、内部活动或运营通知。"
    )
    m.h2("5.1  Create an announcement" if lang == "en" else "5.1  创建公告")
    m.steps(
        [
            "Open **Announcements** and click **New announcement**." if lang == "en" else "打开 **Announcements**，点击 **New announcement**。",
            "Choose a type: notice, birthday, event or welcome." if lang == "en" else "选择类型：notice、birthday、event 或 welcome。",
            "Write a title (maximum 120 characters) and an optional message (maximum 500 characters)." if lang == "en" else "填写标题（最多 120 字符）和可选正文（最多 500 字符）。",
            "Set a priority from -10 to 10. Higher priority appears first." if lang == "en" else "设置 -10 到 10 的优先级，数值越高越靠前。",
            "Optionally set a start and end time, then publish." if lang == "en" else "可选设置开始和结束时间，然后发布。",
        ]
    )
    m.h2("5.2  Visibility rules" if lang == "en" else "5.2  显示规则")
    m.table(
        ["Rule" if lang == "en" else "规则", "Result" if lang == "en" else "结果"],
        [
            ("Active" if lang == "en" else "启用", "Only active announcements can appear" if lang == "en" else "只有启用的公告会显示"),
            ("Start time" if lang == "en" else "开始时间", "Hidden before this instant" if lang == "en" else "早于该时刻不显示"),
            ("End time" if lang == "en" else "结束时间", "Hidden after this instant" if lang == "en" else "晚于该时刻不显示"),
            ("Priority" if lang == "en" else "优先级", "Higher priority first, then newest" if lang == "en" else "优先级高者在前，其次按最新"),
            ("Limit" if lang == "en" else "数量", "At most 20 active messages are sent to a player" if lang == "en" else "每台播放器最多接收 20 条生效公告"),
        ],
        widths=(4.0, 11.6),
        caption="Announcement visibility" if lang == "en" else "公告显示规则",
    )
    m.note(
        "tip",
        "Keep it short" if lang == "en" else "保持简短",
        "The ticker is a glanceable strip. Put the key fact in the title; use the body only for context." if lang == "en" else "ticker 是一条快速浏览的横条。把关键信息放在标题里，正文只补充背景。",
    )


def chapter_layouts(m: Manual, lang: str) -> None:
    m.h1("6  Layouts and zones" if lang == "en" else "6  版式与分区")
    m.p(
        "A layout defines a CSS grid and the zones placed on it. Zones are either `media` (a playlist) "
        "or `service` (clock, weather and metro). Every device points to exactly one layout."
        if lang == "en"
        else "版式定义一个 CSS 网格及其上的分区。分区分为 `media`（播放列表）或 `service`（时钟、天气、地铁）。"
        "每台设备只绑定一个版式。"
    )
    m.figure("screen-admin-layouts.png", "Layout editor and preview" if lang == "en" else "版式编辑器与预览", width_cm=15.6)
    m.h2("6.1  Built-in presets" if lang == "en" else "6.1  内置版式")
    m.table(
        ["Preset" if lang == "en" else "版式", "Grid" if lang == "en" else "网格", "Best for" if lang == "en" else "适用场景"],
        [
            ("classic", "3 × 2", "Lobby with a large culture wall, services and ads" if lang == "en" else "大堂：大文化墙、服务区和广告"),
            ("split-2", "2 × 1", "Two equal messages or two teams" if lang == "en" else "两个等宽信息或两个团队"),
            ("grid-4", "2 × 2", "Four stories, four screens or a photo wall" if lang == "en" else "四个故事、四块内容或照片墙"),
            ("triple-column", "3 × 1", "Three columns of equal importance" if lang == "en" else "三列同等重要的内容"),
            ("media-service", "2 × 1", "One large media area beside one service column" if lang == "en" else "一个媒体大区加一个服务列"),
        ],
        widths=(3.7, 3.0, 8.9),
        caption="Built-in layouts" if lang == "en" else "内置版式",
    )
    m.h2("6.2  Custom layout rules" if lang == "en" else "6.2  自定义版式规则")
    m.bullets(
        [
            "Grids support 1 to 6 columns and 1 to 6 rows; a layout can hold at most 12 zones." if lang == "en" else "网格支持 1–6 列、1–6 行；每个版式最多 12 个分区。",
            "Zone coordinates use CSS grid lines: a 3-column layout has vertical lines 1 to 4." if lang == "en" else "分区坐标使用 CSS 网格线：3 列版式的垂直网格线为 1–4。",
            "The editor rejects a zone outside the grid, with `start` greater than or equal to `end`, or overlapping another zone." if lang == "en" else "编辑器会拒绝越界、`start` 大于等于 `end`，或与其它分区重叠的 zone。",
            "Built-in presets are read-only. Use **Duplicate** to create an editable copy." if lang == "en" else "内置版式只读。使用 **Duplicate** 创建可编辑副本。",
            "A layout used by a display cannot be deleted; move the display first." if lang == "en" else "仍被设备使用的版式不能删除；先迁移设备。",
        ]
    )


def chapter_displays(m: Manual, lang: str) -> None:
    m.h1("7  Displays and playlists" if lang == "en" else "7  显示设备与播放列表")
    m.p(
        "A display record binds a URL key to a layout and to per-device service settings. The same "
        "deployment can drive a lobby screen, a cafeteria screen and a branch screen with different content."
        if lang == "en"
        else "设备记录把 URL key 绑定到版式和设备级服务设置。同一个部署可以驱动大堂、食堂和分公司三块不同内容的屏幕。"
    )
    m.figure("screen-admin-displays.png", "Displays tab" if lang == "en" else "Displays 标签页", width_cm=15.6)
    m.h2("7.1  Create and point a display" if lang == "en" else "7.1  创建并指向设备")
    m.steps(
        [
            "Enter a key. It must be lowercase letters, digits and hyphens, 2–64 characters." if lang == "en" else "输入 key：小写字母、数字和连字符，2–64 个字符。",
            "Give the screen a name and a location. Choose a layout." if lang == "en" else "填写屏幕名称和位置，选择版式。",
            "Open the player URL from the table on the physical screen." if lang == "en" else "在物理大屏上打开表格中的播放器 URL。",
            "The default device `lobby-main` cannot be deleted or have its key changed." if lang == "en" else "默认设备 `lobby-main` 不能删除，也不能修改 key。",
        ]
    )
    m.h2("7.2  Service settings and metro lines" if lang == "en" else "7.2  服务设置与地铁线路")
    m.p(
        "Each device can override the global weather location, metro station, time zone and display "
        "language. Click **Load lines** to ask PRIM which lines serve the station, tick the ones to show, "
        "then save. Ticking nothing means all lines, up to the configured maximum."
        if lang == "en"
        else "每台设备都可以覆盖全局天气位置、地铁站、时区和展示语言。点击 **Load lines** 让 PRIM 返回该站点的线路，"
        "勾选要显示的线路并保存。不勾选表示显示全部线路，直到配置的最大数量。"
    )
    m.table(
        ["Field" if lang == "en" else "字段", "Notes" if lang == "en" else "说明"],
        [
            ("Weather label" if lang == "en" else "天气地点", "Text shown on the player, e.g. Paris, France" if lang == "en" else "展示端文案，例如 Paris, France"),
            ("Latitude / Longitude" if lang == "en" else "纬度 / 经度", "Must be supplied together and stay within valid ranges" if lang == "en" else "必须成对提供，且在有效范围内"),
            ("Metro station" if lang == "en" else "地铁站", "Station name or `stop_area:IDFM:<id>`" if lang == "en" else "站名或 `stop_area:IDFM:<id>`"),
            ("Time zone" if lang == "en" else "时区", "IANA name such as Europe/Paris" if lang == "en" else "IANA 名称，例如 Europe/Paris"),
            ("Display language" if lang == "en" else "展示语言", "en-GB, fr-FR, zh-CN, de-DE or es-ES" if lang == "en" else "en-GB、fr-FR、zh-CN、de-DE 或 es-ES"),
        ],
        widths=(4.4, 11.2),
        caption="Per-device service settings" if lang == "en" else "设备级服务设置",
    )
    m.h2("7.3  Playlist editing" if lang == "en" else "7.3  播放列表编辑")
    m.p(
        "Select a display, then work through each media zone. Add content or an advertisement, move items "
        "up or down, set image durations, remove items, and click **Save zone**. The player picks up the "
        "new list within 60 seconds."
        if lang == "en"
        else "选中设备后，逐个编辑媒体分区：添加内容或广告、上下移动、设置图片时长、删除项目，然后点击 **Save zone**。"
        "播放器会在 60 秒内获取新列表。"
    )


def chapter_data(m: Manual, lang: str) -> None:
    m.h1("8  Live data" if lang == "en" else "8  实时数据")
    m.p(
        "The service zone has two independent feeds: weather and transit. Both have a provider setting, "
        "a short cache and a demo fallback so a screen never goes blank because an upstream service is down."
        if lang == "en"
        else "服务区有两个独立数据源：天气和交通。两者都有 provider 设置、短缓存和演示回退，因此上游故障不会让屏幕空白。"
    )
    m.h2("8.1  Weather" if lang == "en" else "8.1  天气")
    m.table(
        ["Provider" if lang == "en" else "提供方", "Key" if lang == "en" else "密钥", "Use" if lang == "en" else "用途"],
        [
            ("Open-Meteo" if lang == "en" else "Open-Meteo", "None" if lang == "en" else "不需要", "Default; current conditions for any coordinate" if lang == "en" else "默认；任意坐标的当前天气"),
            ("QWeather" if lang == "en" else "和风天气", "QWEATHER_KEY", "Optional alternative" if lang == "en" else "可选替代"),
            ("Demo" if lang == "en" else "演示", "None" if lang == "en" else "不需要", "Fixed values for training and offline demos" if lang == "en" else "培训和离线演示的固定值"),
        ],
        widths=(4.2, 4.0, 7.4),
        caption="Weather providers" if lang == "en" else "天气提供方",
    )
    m.h2("8.2  Paris metro and RER" if lang == "en" else "8.2  巴黎地铁与 RER")
    m.p(
        "Transit uses the official PRIM Navitia API from Île-de-France Mobilités. Create a free account, "
        "subscribe an application to Navitia, and copy the API key to `PRIM_API_KEY`. The request header is "
        "`apikey`, not a Bearer token. Configure a station with `TRANSIT_STOP_AREA` or per device in the admin page."
        if lang == "en"
        else "交通数据使用 Île-de-France Mobilités 官方的 PRIM Navitia API。注册免费账号，为应用订阅 Navitia，"
        "把 API key 写入 `PRIM_API_KEY`。请求头是 `apikey`，不是 Bearer token。可通过 `TRANSIT_STOP_AREA` 或管理端为设备设置站点。"
    )
    m.bullets(
        [
            "Default quota is about 5 requests per second and 1,000 per day." if lang == "en" else "默认配额约为每秒 5 次、每天 1,000 次。",
            "Departures are cached for 4 minutes; weather for 10 minutes." if lang == "en" else "班次缓存 4 分钟，天气缓存 10 分钟。",
            "Without a key, the player shows demo departures with a `DEMO` badge." if lang == "en" else "没有 key 时，播放器显示带 `DEMO` 标记的演示班次。",
            "Upstream errors fall back to demo values and keep the last usable screen." if lang == "en" else "上游错误时回退到演示值，并保留最近一次可用画面。",
        ]
    )
    m.note(
        "warn",
        "Coverage is not universal" if lang == "en" else "覆盖范围有限",
        "Not every stop has real-time coverage; an empty departure list is a valid result. Use a nearby major station "
        "or SIRI stop monitoring if a site needs deeper coverage." if lang == "en" else "并非所有站点都有实时覆盖；空班次列表是正常结果。需要更完整覆盖时，可改用附近主要车站或 SIRI stop monitoring。",
    )


def chapter_language(m: Manual, lang: str) -> None:
    m.h1("9  Language and time zone" if lang == "en" else "9  语言与时区")
    m.p(
        "The player language and time zone are per device. This lets a French office show French copy and "
        "Paris time while a Shanghai office shows Chinese copy and Shanghai time from the same deployment."
        if lang == "en"
        else "播放器语言和时区按设备设置。这样同一个部署可以让法国办公室显示法语和巴黎时间，让上海办公室显示中文和上海时间。"
    )
    m.table(
        ["Locale" if lang == "en" else "语言", "Label" if lang == "en" else "名称", "Example" if lang == "en" else "示例"],
        [
            ("en-GB", "English", "Weather / Next departures" if lang == "en" else "Weather / Next departures"),
            ("fr-FR", "Français", "Météo / Prochains départs"),
            ("zh-CN", "中文", "天气 / 下一班"),
            ("de-DE", "Deutsch", "Wetter / Nächste Abfahrten"),
            ("es-ES", "Español", "Tiempo / Próximas salidas"),
        ],
        widths=(3.2, 4.0, 8.4),
        caption="Display locales" if lang == "en" else "展示语言",
    )
    m.p(
        "Unknown or missing values fall back to `en-GB` and `Europe/Paris`. Change both per device under "
        "**Displays → Service settings**; no rebuild is required."
        if lang == "en"
        else "未知或缺失的值会回退到 `en-GB` 和 `Europe/Paris`。在 **Displays → Service settings** 中按设备修改，无需重新构建。"
    )


def chapter_operations(m: Manual, lang: str) -> None:
    m.h1("10  Operations and troubleshooting" if lang == "en" else "10  运维与故障排查")
    m.h2("10.1  Backup and restore" if lang == "en" else "10.1  备份与恢复")
    m.p(
        "Back up the SQLite database and the upload directory together. A database without its media "
        "references files that no longer exist; media without the database has no playlists or devices."
        if lang == "en"
        else "SQLite 数据库和上传目录必须一起备份。只有数据库会导致媒体引用失效；只有媒体则没有播放列表和设备记录。"
    )
    m.code(
        "# stop the service, then copy both\nCopy-Item backend\\database.sqlite D:\\backup\\\n"
        "Copy-Item backend\\uploads D:\\backup\\uploads -Recurse",
        caption="Backup" if lang == "en" else "备份",
    )
    m.h2("10.2  Upgrade" if lang == "en" else "10.2  升级")
    m.steps(
        [
            "Back up the database and uploads." if lang == "en" else "备份数据库和上传目录。",
            "Pull the new release and run `npm install` in both projects." if lang == "en" else "拉取新版本，并在两个项目中运行 `npm install`。",
            "Run `npm test` in the backend." if lang == "en" else "在后端运行 `npm test`。",
            "Build the frontend and replace `frontend/dist`." if lang == "en" else "构建前端并替换 `frontend/dist`。",
            "Restart the backend; migrations run automatically." if lang == "en" else "重启后端；迁移会自动执行。",
        ]
    )
    m.h2("10.3  Health and logs" if lang == "en" else "10.3  健康检查与日志")
    m.p(
        "`GET /api/health` returns the database status, release version, uptime, server time and the active "
        "weather/transit providers. The player uses it for the online indicator."
        if lang == "en"
        else "`GET /api/health` 返回数据库状态、版本、运行时长、服务器时间和当前天气/交通提供方。播放器用它显示在线状态。"
    )
    m.h2("10.4  Common issues" if lang == "en" else "10.4  常见问题")
    m.table(
        ["Symptom" if lang == "en" else "现象", "Check" if lang == "en" else "检查"],
        [
            ("Player says offline" if lang == "en" else "播放器显示离线", "Backend running, `/api/health`, network and CORS" if lang == "en" else "后端是否运行、`/api/health`、网络与 CORS"),
            ("Media unavailable" if lang == "en" else "媒体不可用", "File exists under `uploads/`, URL in playlist is current" if lang == "en" else "`uploads/` 中文件是否存在、播放列表 URL 是否正确"),
            ("Metro shows DEMO" if lang == "en" else "地铁显示 DEMO", "`PRIM_API_KEY` set, station resolves, quota not exhausted" if lang == "en" else "`PRIM_API_KEY`、站点能否解析、配额是否耗尽"),
            ("Login loops" if lang == "en" else "登录反复跳转", "Backend reachable, password matches `.env`, same browser tab" if lang == "en" else "后端可达、密码与 `.env` 一致、同一浏览器标签页"),
            ("Changes not visible" if lang == "en" else "修改未生效", "Wait 60 s, hard-refresh once, check Save zone succeeded" if lang == "en" else "等待 60 秒、强制刷新一次、确认 Save zone 成功"),
        ],
        widths=(6.6, 9.0),
        caption="Troubleshooting" if lang == "en" else "故障速查",
    )


def chapter_security(m: Manual, lang: str) -> None:
    m.h1("11  Security and boundaries" if lang == "en" else "11  安全与边界")
    m.p(
        "The current release is designed for a trusted internal network. Treat it as an internal tool, "
        "not an internet-facing multi-tenant service."
        if lang == "en"
        else "当前版本面向可信内部网络，应作为内部工具使用，而不是面向公网的多租户服务。"
    )
    m.bullets(
        [
            "One admin account, protected by Basic Auth. There is no role separation or audit log." if lang == "en" else "只有一个管理员账号，使用 Basic Auth。没有角色分离和审计日志。",
            "Use a unique password per customer; never commit `backend/.env`." if lang == "en" else "每个客户使用独立口令；不要提交 `backend/.env`。",
            "Terminate HTTPS at Nginx when the instance leaves the LAN." if lang == "en" else "实例离开局域网时，在 Nginx 终止 HTTPS。",
            "Uploads are checked by extension, declared MIME and signature; names are UUIDs." if lang == "en" else "上传文件校验扩展名、声明 MIME 和文件签名；文件名使用 UUID。",
            "Announcements are deployment-wide. Do not put confidential information in the ticker." if lang == "en" else "公告对整个部署生效。不要在 ticker 中放置机密信息。",
        ]
    )
    m.note(
        "warn",
        "Before exposing to the internet" if lang == "en" else "公网暴露前",
        "Add HTTPS, rate limiting, security headers, per-device enrolment and an audit log. These are "
        "tracked in the backlog, not in this release." if lang == "en" else "需要补充 HTTPS、限流、安全响应头、设备注册令牌和审计日志。这些在待开发清单中，不属于当前版本。",
    )


def appendix_api(m: Manual, lang: str) -> None:
    m.appendix("Appendix A  API summary" if lang == "en" else "附录 A  接口摘要", "A")
    m.p(
        "All admin endpoints require Basic Auth. Player and data endpoints are public on the internal network."
        if lang == "en"
        else "所有管理端接口需要 Basic Auth。播放器和数据接口在内部网络中公开。"
    )
    m.table(
        ["Method and path" if lang == "en" else "方法与路径", "Purpose" if lang == "en" else "用途"],
        [
            ("GET /api/display/:deviceKey", "Player configuration and active announcements" if lang == "en" else "播放器配置与生效公告"),
            ("GET /api/content", "Content library" if lang == "en" else "内容库"),
            ("GET /api/ad", "Advertising library" if lang == "en" else "广告库"),
            ("GET /api/announcements", "All announcements (admin)" if lang == "en" else "全部公告（管理端）"),
            ("GET /api/announcements/active", "Active announcements" if lang == "en" else "生效公告"),
            ("GET /api/devices", "Devices (admin)" if lang == "en" else "设备列表（管理端）"),
            ("GET /api/layouts", "Layouts with zones and playlists (admin)" if lang == "en" else "版式、分区和播放列表（管理端）"),
            ("PUT /api/zones/:id/playlist", "Replace a media zone playlist (admin)" if lang == "en" else "替换媒体分区播放列表（管理端）"),
            ("GET /api/data/weather", "Current weather" if lang == "en" else "当前天气"),
            ("GET /api/data/metro/lines", "Lines serving a station" if lang == "en" else "站点线路发现"),
            ("GET /api/data/metro", "Next departures" if lang == "en" else "下一班"),
            ("GET /api/health", "Health and active providers" if lang == "en" else "健康状态与提供方"),
        ],
        widths=(7.2, 8.4),
        caption="Main API endpoints" if lang == "en" else "主要 API 端点",
        font=8.5,
    )
    m.p(
        "Full request and response examples: `docs/data-apis.md`."
        if lang == "en"
        else "完整请求和响应示例见 `docs/data-apis.md`。"
    )


def appendix_config(m: Manual, lang: str) -> None:
    m.appendix("Appendix B  Configuration checklist" if lang == "en" else "附录 B  配置清单", "B")
    m.kv_table(
        [
            ("ADMIN_PASSWORD" if lang == "en" else "ADMIN_PASSWORD", "Set a unique password and store it safely" if lang == "en" else "设置独立口令并安全保存"),
            ("WEATHER_PROVIDER" if lang == "en" else "WEATHER_PROVIDER", "open-meteo by default" if lang == "en" else "默认 open-meteo"),
            ("PRIM_API_KEY" if lang == "en" else "PRIM_API_KEY", "Set for live metro; empty for demo" if lang == "en" else "真实地铁需设置；为空则演示"),
            ("TRANSIT_STOP_AREA" if lang == "en" else "TRANSIT_STOP_AREA", "Station name or stop_area id" if lang == "en" else "站名或 stop_area id"),
            ("DB_PATH / UPLOAD_DIR" if lang == "en" else "DB_PATH / UPLOAD_DIR", "Set explicit paths when using volumes" if lang == "en" else "使用挂载卷时设置明确路径"),
            ("CORS_ORIGIN" if lang == "en" else "CORS_ORIGIN", "Restrict to the customer domain in production" if lang == "en" else "生产环境限制为客户域名"),
        ],
        widths=(5.2, 10.4),
    )
    m.note(
        "tip",
        "Final check" if lang == "en" else "最终检查",
        "Open the player, confirm the status is online, check weather and metro, then change one playlist "
        "item and wait 60 seconds to prove the refresh path." if lang == "en" else "打开播放器，确认在线状态，检查天气和地铁，然后修改一条播放列表并等待 60 秒，验证刷新链路。",
    )


def polish_english_fonts(doc) -> None:
    """Use Segoe UI for body copy while preserving Consolas code runs."""
    from docx.oxml.ns import qn

    def fix_run(run) -> None:
        r_pr = run._element.get_or_add_rPr()
        r_fonts = r_pr.find(qn("w:rFonts"))
        if r_fonts is not None and (r_fonts.get(qn("w:ascii")) or "") == "Consolas":
            return
        if r_fonts is None:
            run.font.name = "Segoe UI"
            r_fonts = r_pr.find(qn("w:rFonts"))
        for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            r_fonts.set(qn(attr), "Segoe UI")

    def fix_story(story) -> None:
        for paragraph in story.paragraphs:
            for run in paragraph.runs:
                fix_run(run)
        for table in story.tables:
            for row in table.rows:
                for cell in row.cells:
                    fix_story(cell)

    fix_story(doc)
    for section in doc.sections:
        fix_story(section.header)
        fix_story(section.footer)
    for style in doc.styles:
        try:
            if style.type == 1:
                style.font.name = "Segoe UI"
        except Exception:
            pass


def build(lang: str) -> Path:
    m = Manual(str(ASSETS))
    if lang == "en":
        m.header_title = "Smart Screen · Operator Manual"
        m.header_version = "V2.0"
        m.footer_text = "Internal use only"
        m.page_prefix = "Page "
        m.page_mid = " of "
        m.page_suffix = ""
        m.table_label = "Table"
        m.figure_label = "Figure"
        m.code_label = "Listing"
    else:
        m.header_title = "智慧企业信息展示系统 · 操作手册"
        m.header_version = "V2.0"
        m.footer_text = "内部资料 · 请勿外传"
        m.page_prefix = "第 "
        m.page_mid = " 页 / 共 "
        m.page_suffix = " 页"

    m.doc.core_properties.title = "Smart Screen Operator Manual" if lang == "en" else "智慧企业信息展示系统 操作手册"
    m.doc.core_properties.subject = "Digital signage operations" if lang == "en" else "数字标牌系统操作与运维"
    m.doc.core_properties.author = "Project delivery team"
    m.doc.core_properties.language = "en-GB" if lang == "en" else "zh-CN"

    cover(m, lang)
    front_matter(m, lang)
    m.new_section("decimal", 1)
    m.chapter = 0
    chapter_overview(m, lang)
    chapter_quickstart(m, lang)
    chapter_player(m, lang)
    chapter_content(m, lang)
    chapter_announcements(m, lang)
    chapter_layouts(m, lang)
    chapter_displays(m, lang)
    chapter_data(m, lang)
    chapter_language(m, lang)
    chapter_operations(m, lang)
    chapter_security(m, lang)
    appendix_api(m, lang)
    appendix_config(m, lang)

    if lang == "en":
        polish_english_fonts(m.doc)

    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / ("manual-zh-raw.docx" if lang == "zh" else "manual-en-raw.docx")
    m.save(target)
    print(target)
    return target


if __name__ == "__main__":
    build("zh")
    build("en")
