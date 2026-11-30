# -*- coding: utf-8 -*-
"""Generate the six figures used by the user manual."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib import (  # noqa: E402
    Canvas, NAVY, NAVY_2, BLUE, BLUE_D, SKY, LBLUE, LBLUE_2, GREY, GREY_L,
    LGREY, MGREY, WHITE, TEXT, TEXT_L, GREEN, AMBER, AMBER_L, RED,
    DARK_BG, CARD_BG, font, mono_font,
)

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets"))


def card(c, box, title, sub=None, fill=WHITE, border=MGREY, tcolor=NAVY,
         tsize=27, ssize=20, scolor=TEXT_L, align="center", pad=18,
         radius=12, shadow=True, title_bold=True):
    c.rrect(box, r=radius, fill=fill, outline=border, width=2, shadow=shadow)
    x1, y1, x2, y2 = box
    if align == "center":
        if sub:
            fs = c.fs
            th = tsize * fs * 1.3
            sh = ssize * fs * 1.3
            gap = 5 * fs
            total = th + sh + gap
            cy = (y1 + y2) / 2
            c.text(((x1 + x2) / 2, cy - total / 2 + th / 2), title,
                   size=tsize, color=tcolor, bold=title_bold, anchor="mm")
            c.text(((x1 + x2) / 2, cy + total / 2 - sh / 2), sub,
                   size=ssize, color=scolor, anchor="mm")
        else:
            c.text(((x1 + x2) / 2, (y1 + y2) / 2), title, size=tsize,
                   color=tcolor, bold=title_bold, anchor="mm")
    else:
        c.text((x1 + pad, y1 + pad + 2), title, size=tsize, color=tcolor,
               bold=title_bold)
        if sub:
            c.text((x1 + pad, y1 + pad + tsize + 14), sub, size=ssize,
                   color=scolor, spacing=1.55)


# ------------------------------------------------------------------ figure 1
def fig_architecture():
    c = Canvas(1800, 880, font_scale=1.2)
    rows = [
        ("用户层", "USERS", 60, 168),
        ("接入层", "ACCESS", 226, 334),
        ("应用层", "APPLICATION", 392, 632),
        ("数据层", "DATA", 690, 828),
    ]
    for zh, en, y1, y2 in rows:
        c.rrect([240, y1 - 10, 1500, y2 + 10], r=14, fill=(248, 250, 252),
                outline=(236, 241, 247), width=1)
        c.rrect([56, y1, 200, y2], r=10, fill=NAVY)
        c.text((128, y1 + (y2 - y1) / 2 - 12), zh, size=28, color=WHITE,
               bold=True, anchor="mm")
        c.text((128, y1 + (y2 - y1) / 2 + 18), en, size=15, color=(140, 165, 200),
               anchor="mm")

    # user layer
    card(c, [262, 78, 828, 150], "展示终端 · 大屏浏览器")
    card(c, [880, 78, 1478, 150], "管理终端 · 内容管理浏览器")

    # access layer
    c.rrect([262, 244, 1478, 316], r=12, fill=LBLUE, outline=BLUE, width=2,
            shadow=True)
    c.text((870, 262), "Nginx 反向代理 · HTTPS 443", size=26, color=BLUE_D,
           bold=True, anchor="mm")
    c.text((870, 299), "TLS 终止 ｜ 静态站点托管 ｜ /api 与 /uploads 反向代理",
           size=18, color=TEXT_L, anchor="mm")

    # application layer
    c.rrect([262, 410, 800, 614], r=12, fill=WHITE, outline=MGREY, width=2,
            shadow=True)
    c.text((531, 440), "Vue 3 单页应用", size=27, color=NAVY, bold=True,
           anchor="mm")
    c.text((531, 472), "构建产物 dist/（静态资源）", size=19, color=TEXT_L,
           anchor="mm")
    for i, s in enumerate(["展示端 /display", "登录页 /login", "管理端 /admin"]):
        c.rrect([286, 496 + i * 36, 776, 528 + i * 36], r=6, fill=LGREY)
        c.text((302, 512 + i * 36), s, size=18, color=TEXT, anchor="lm")

    c.rrect([840, 410, 1478, 614], r=12, fill=WHITE, outline=MGREY, width=2,
            shadow=True)
    c.text((1159, 442), "Express API 服务 · :3000", size=27, color=NAVY,
           bold=True, anchor="mm")
    c.text((1159, 474), "Node.js ≥ 22 运行时", size=19, color=TEXT_L,
           anchor="mm")
    c.rrect([866, 500, 1128, 592], r=8, fill=LBLUE_2, outline=(180, 205, 240))
    c.text((997, 524), "Basic Auth 中间件", size=19, color=BLUE_D, bold=True,
           anchor="mm")
    c.text((997, 552), "写接口鉴权", size=17, color=TEXT_L, anchor="mm")
    c.text((997, 574), "GET / POST / DELETE", size=16, color=TEXT_L, anchor="mm")
    c.rrect([1188, 500, 1450, 592], r=8, fill=(240, 253, 244),
            outline=(187, 227, 200))
    c.text((1319, 524), "Multer 上传处理", size=19, color=GREEN, bold=True,
           anchor="mm")
    c.text((1319, 552), "10 MB 上限", size=17, color=TEXT_L, anchor="mm")
    c.text((1319, 574), "持久化至 uploads/", size=16, color=TEXT_L, anchor="mm")

    # data layer
    card(c, [262, 708, 720, 810], "SQLite · database.sqlite",
         "content / ad 两张业务表", fill=WHITE)
    card(c, [780, 708, 1240, 810], "uploads/ 媒体文件库",
         "图片 / 视频原文件", fill=WHITE)

    # external services column
    c.text((1620, 386), "外部服务", size=20, color=GREY, bold=True, anchor="mm")
    c.rrect([1536, 404, 1770, 566], r=12, fill=(255, 251, 235),
            outline=AMBER, width=2, shadow=True)
    c.text((1653, 436), "QWeather API", size=20, color=AMBER, bold=True,
           anchor="mm")
    c.text((1653, 500), "HTTPS 443\n实时天气\n（需配置密钥）", size=17,
           color=TEXT_L, anchor="mm", align="center", spacing=1.55)

    c.rrect([1536, 596, 1770, 730], r=12, fill=(248, 250, 252),
            outline=GREY_L, width=2)
    c.text((1653, 628), "地铁数据源", size=20, color=GREY, bold=True,
           anchor="mm")
    c.text((1653, 682), "接口预留\n当前为演示数据", size=17, color=GREY,
           anchor="mm", align="center", spacing=1.6)

    # arrows
    for x in (545, 1180):
        c.arrow((x, 150), (x, 242), BLUE, 2.5, 12)
    for x in (531, 1159):
        c.arrow((x, 316), (x, 400), BLUE, 2.5, 12)
    c.arrow((500, 614), (470, 700), BLUE, 2.5, 12)
    c.arrow((1130, 614), (1040, 700), BLUE, 2.5, 12)
    c.arrow((1478, 500), (1538, 476), AMBER, 2, 10, dash=(7, 5))
    c.arrow((1478, 560), (1538, 640), GREY_L, 2, 10, dash=(7, 5))
    return c.save(os.path.join(OUT, "fig-2-1-architecture.png"))


# ------------------------------------------------------------------ figure 2
def fig_topology():
    c = Canvas(1800, 1000, font_scale=1.18)
    # internet
    c.rrect([640, 40, 1160, 146], r=16, fill=(248, 250, 252),
            outline=GREY_L, width=2, shadow=True)
    c.text((900, 74), "互联网 / Internet", size=26, color=NAVY, bold=True,
           anchor="mm")
    c.text((900, 106), "QWeather API · devapi.qweather.com:443", size=18,
           color=TEXT_L, anchor="mm")
    c.text((900, 130), "（仅服务器出站访问）", size=15, color=GREY, anchor="mm")

    c.arrow((900, 146), (900, 212), AMBER, 2.5, 11)
    c.text((912, 180), "HTTPS 443 出站", size=16, color=AMBER, anchor="lm")

    # firewall
    c.rrect([650, 212, 1150, 300], r=12, fill=(254, 242, 242),
            outline=RED, width=2, shadow=True)
    c.text((900, 240), "企业边界防火墙", size=25, color=RED, bold=True,
           anchor="mm")
    c.text((900, 272), "默认拒绝入站 · 仅放行 443 · 出站按需放行", size=17,
           color=TEXT_L, anchor="mm")

    c.arrow((900, 300), (900, 366), BLUE, 2.5, 11)

    # switch
    c.rrect([640, 366, 1160, 452], r=12, fill=LBLUE, outline=BLUE, width=2,
            shadow=True)
    c.text((900, 392), "核心交换机 · VLAN 10", size=25, color=BLUE_D,
           bold=True, anchor="mm")
    c.text((900, 424), "内网网段 192.168.10.0/24", size=18, color=TEXT_L,
           anchor="mm")

    # dns
    c.rrect([170, 366, 470, 452], r=12, fill=WHITE, outline=MGREY, width=2)
    c.text((320, 392), "内网 DNS", size=22, color=NAVY, bold=True, anchor="mm")
    c.text((320, 422), "192.168.10.5", size=18, color=TEXT_L, anchor="mm")
    c.line([(640, 409), (474, 409)], GREY, 2, dash=(6, 5))

    # server
    c.rrect([1268, 330, 1750, 600], r=14, fill=WHITE, outline=NAVY, width=2.5,
            shadow=True)
    c.text((1509, 358), "应用服务器 192.168.10.10", size=23, color=NAVY,
           bold=True, anchor="mm")
    c.rrect([1296, 382, 1722, 452], r=8, fill=LBLUE_2, outline=(180, 205, 240))
    c.text((1509, 402), "Nginx  :80 / :443", size=20, color=BLUE_D, bold=True,
           anchor="mm")
    c.text((1509, 432), "静态站点 + 反向代理", size=17, color=TEXT_L,
           anchor="mm")
    c.rrect([1296, 468, 1722, 538], r=8, fill=(240, 253, 244),
            outline=(187, 227, 200))
    c.text((1509, 488), "Node.js  :3000", size=20, color=GREEN, bold=True,
           anchor="mm")
    c.text((1509, 518), "仅监听 127.0.0.1", size=17, color=TEXT_L, anchor="mm")
    c.text((1509, 570), "SQLite  ·  uploads/", size=17, color=GREY, anchor="mm")

    c.line([(1160, 409), (1264, 409)], BLUE, 2.5)
    c.arrow((1160, 409), (1264, 409), BLUE, 2.5, 11)
    c.text((1212, 392), "443", size=15, color=BLUE_D, anchor="mm", bold=True)

    # clients
    clients = [
        ("管理终端", "192.168.10.50", 150),
        ("展示终端 A", "192.168.10.31", 530),
        ("展示终端 B", "192.168.10.32", 910),
        ("展示终端 C", "192.168.10.33", 1290),
    ]
    for name, ip, x in clients:
        c.rrect([x, 730, x + 340, 848], r=12, fill=WHITE, outline=MGREY,
                width=2, shadow=True)
        c.text((x + 170, 762), name, size=23, color=NAVY, bold=True,
               anchor="mm")
        c.text((x + 170, 792), ip, size=18, color=TEXT_L, anchor="mm")
        c.text((x + 170, 820), "浏览器 · HTTPS", size=16, color=GREY,
               anchor="mm")

    bus_y = 664
    c.line([(700, 452), (700, bus_y)], BLUE, 2.5)
    c.line([(320, bus_y), (1630, bus_y)], BLUE, 2.5)
    for name, ip, x in clients:
        c.arrow((x + 170, bus_y), (x + 170, 726), BLUE, 2.2, 10)
    c.text((880, bus_y - 18), "HTTPS 443", size=16, color=BLUE_D, anchor="mm")

    # legend
    c.rrect([80, 880, 760, 966], r=10, fill=(248, 250, 252), outline=MGREY)
    c.line([(104, 908), (150, 908)], BLUE, 2.5)
    c.text((162, 908), "已实现访问路径", size=17, color=TEXT, anchor="lm")
    c.line([(104, 940), (150, 940)], GREY, 2, dash=(6, 5))
    c.text((162, 940), "可选 / 规划中链路", size=17, color=TEXT, anchor="lm")
    c.text((800, 940), "所有终端仅需浏览器，无需安装 Node.js 环境", size=17,
           color=GREY, anchor="lm")
    return c.save(os.path.join(OUT, "fig-3-1-topology.png"))


# ------------------------------------------------------------------ figure 3
def fig_layout():
    c = Canvas(1600, 900, bg=(232, 236, 244))
    c.rrect([20, 20, 1580, 880], r=8, fill=DARK_BG, outline=(44, 54, 78),
            width=3)

    # top bar
    c.rrect([38, 38, 1562, 92], r=8, fill=(26, 31, 58))
    c.text((62, 65), "◈", size=26, color=SKY, anchor="lm")
    c.text((96, 65), "Smart Enterprise Portal", size=20, color=(226, 232, 240),
           bold=True, anchor="lm")
    c.dot((1330, 65), 5, (16, 185, 129))
    c.text((1348, 65), "System Online", size=15, color=(130, 145, 175),
           anchor="lm")

    # culture area
    c.rrect([38, 108, 1040, 862], r=10, fill=CARD_BG,
            outline=(40, 50, 76), width=2)
    c.rrect([50, 120, 1028, 850], r=6, fill=(11, 14, 20))
    c.text((539, 400), "企业文化媒体轮播区", size=30, color=(120, 140, 175),
           bold=True, anchor="mm")
    c.text((539, 444), "图片 6 秒切换 · 视频播放结束切换", size=19,
           color=(90, 105, 135), anchor="mm")
    c.text((539, 490), "16:9 或 4:3 素材以 contain 方式完整显示", size=17,
           color=(75, 88, 115), anchor="mm")
    # sample title overlay
    c.rrect([50, 760, 1028, 850], r=4, fill=(8, 10, 16))
    c.text((78, 792), "卓越品质 · 共创未来", size=26, color=(235, 240, 248),
           bold=True, anchor="lm")
    c.text((78, 826), "E X C E L L E N C E   I N   E V E R Y   D E T A I L",
           size=12, color=(140, 155, 185), anchor="lm")

    # service area
    c.rrect([1056, 108, 1562, 486], r=10, fill=(24, 30, 56),
            outline=(40, 50, 76), width=2)
    c.text((1540, 140), "14:32", size=46, color=SKY, bold=True, anchor="rm")
    c.text((1540, 176), "MONDAY, NOV 17", size=13, color=(130, 145, 175),
           anchor="rm")
    # weather box
    c.rrect([1076, 208, 1298, 466], r=10, fill=(12, 16, 28))
    c.text((1110, 230), "WEATHER", size=12, color=(130, 145, 175), anchor="lm")
    c.text((1106, 300), "16°", size=52, color=WHITE, bold=True, anchor="lm")
    c.text((1276, 262), "Partly", size=15, color=(226, 232, 240), anchor="rm")
    c.text((1276, 288), "Cloudy", size=15, color=(226, 232, 240), anchor="rm")
    c.text((1106, 356), "湿度 65%", size=13, color=(130, 145, 175), anchor="lm")
    # metro box
    c.rrect([1320, 208, 1542, 466], r=10, fill=(12, 16, 28))
    c.text((1354, 230), "METRO LIVE", size=12, color=(130, 145, 175),
           anchor="lm")
    lines = [("Line 1", 0.86, "2m"), ("Line 14", 0.66, "6m"),
             ("RER A", 0.30, "12m")]
    for i, (name, ratio, t) in enumerate(lines):
        y = 274 + i * 56
        c.text((1354, y), name, size=14, color=(226, 232, 240), anchor="lm")
        c.rrect([1354, y + 16, 1488, y + 22], r=3, fill=(45, 55, 80))
        c.rrect([1354, y + 16, 1354 + int(134 * ratio), y + 22], r=3, fill=SKY)
        c.text((1526, y + 8), t, size=14, color=SKY, bold=True, anchor="rm")

    # ad area
    c.rrect([1056, 508, 1562, 862], r=10, fill=(11, 14, 20),
            outline=(40, 50, 76), width=2)
    c.text((1309, 660), "广告位", size=24, color=(85, 95, 120), bold=True,
           anchor="mm")
    c.text((1309, 698), "Advertisement", size=14, color=(70, 80, 105),
           anchor="mm")
    c.rrect([1440, 524, 1542, 550], r=5, fill=(28, 34, 52))
    c.text((1491, 537), "ADVERTISEMENT", size=9, color=(140, 155, 180),
           anchor="mm")

    # numbered markers
    c.circle_num((60, 65), 1, r=15)
    c.circle_num((60, 143), 2, r=15)
    c.circle_num((1078, 143), 3, r=15)
    c.circle_num((1090, 238), 4, r=13)
    c.circle_num((1334, 238), 5, r=13)
    c.circle_num((1078, 543), 6, r=15)
    return c.save(os.path.join(OUT, "fig-2-2-layout.png"))


# ------------------------------------------------------------------ figure 4
def fig_deploy_flow():
    c = Canvas(1500, 780, font_scale=1.12)
    steps = [
        ("\u2460 \u73af\u5883\u68c0\u67e5", "Node \u2265 22\n\u7aef\u53e3\u53ef\u7528"),
        ("\u2461 \u83b7\u53d6\u4ee3\u7801", "\u89e3\u538b\u4ea4\u4ed8\u5305\n\u6216\u514b\u9686\u4ed3\u5e93"),
        ("\u2462 \u5b89\u88c5\u4f9d\u8d56", "npm ci\n\u524d\u540e\u7aef\u5404\u4e00\u6b21"),
        ("\u2463 \u914d\u7f6e\u53d8\u91cf", "backend/.env\nfrontend/.env"),
        ("\u2464 \u6784\u5efa\u524d\u7aef", "npm run build\n\u4ea7\u51fa dist/"),
        ("\u2465 \u914d\u7f6e\u4ee3\u7406", "Nginx 443\n\u53cd\u5411\u4ee3\u7406"),
        ("\u2466 \u6ce8\u518c\u670d\u52a1", "systemd / NSSM\n\u5f00\u673a\u81ea\u542f"),
        ("\u2467 \u9a8c\u6536\u6d4b\u8bd5", "\u6e05\u5355\u9010\u9879\n\u7b7e\u5b57\u786e\u8ba4"),
    ]
    margin, gap, cols = 30, 6, 4
    w = (1500 - margin * 2) / cols
    rows = [(60, 200), (320, 460)]
    notch = 24
    for i, (title, sub) in enumerate(steps):
        r, k = divmod(i, cols)
        y1, y2 = rows[r]
        x1 = margin + k * w
        x2 = x1 + w - gap
        pts = [(x1, y1), (x1 + notch, (y1 + y2) / 2), (x1, y2), (x2, y2)]
        if k < cols - 1:
            pts += [(x2 - notch, (y1 + y2) / 2), (x2, y1)]
        else:
            pts += [(x2, y1)]
        fill = BLUE if i < len(steps) - 1 else GREEN
        c.d.polygon([(x * 2, y * 2) for x, y in pts], fill=fill)
        cx = x1 + (w - gap) / 2
        c.text((cx, (y1 + y2) / 2), title, size=30, color=WHITE, bold=True,
               anchor="mm")
        c.text((cx, y2 + 46), sub, size=21, color=TEXT_L, anchor="ma",
               align="center", spacing=1.6)
    c.text((750, 640), "\u6bcf\u4e00\u6b65\u5b8c\u6210\u540e\u6267\u884c\u5bf9\u5e94\u9a8c\u8bc1\u547d\u4ee4\uff0c\u672a\u901a\u8fc7\u4e0d\u5f97\u8fdb\u5165\u4e0b\u4e00\u6b65",
           size=18, color=GREY, anchor="mm")
    c.rrect([300, 672, 1200, 736], r=30, fill=(248, 250, 252), outline=MGREY)
    c.text((750, 704), "\u56de\u6eda\u7b56\u7565\uff1a\u4fdd\u7559\u4e0a\u4e00\u7248\u672c dist/ \u4e0e\u6570\u636e\u5e93\u5907\u4efd\uff0c30 \u5206\u949f\u5185\u53ef\u6062\u590d",
           size=18, color=TEXT_L, anchor="mm")
    return c.save(os.path.join(OUT, "fig-5-1-deploy-flow.png"))


# ------------------------------------------------------------------ figure 5
def fig_deploy_struct():
    c = Canvas(1800, 980, font_scale=1.42)
    # server
    c.rrect([70, 70, 1180, 910], r=16, fill=WHITE, outline=NAVY, width=2.5,
            shadow=True)
    c.text((625, 108), "应用服务器 / 生产部署结构", size=26, color=NAVY,
           bold=True, anchor="mm")

    # nginx
    c.rrect([110, 150, 1140, 330], r=12, fill=LBLUE, outline=BLUE, width=2)
    c.text((136, 182), "Nginx", size=24, color=BLUE_D, bold=True, anchor="lm")
    c.text((1124, 182), ":80 / :443", size=19, color=BLUE_D, bold=True,
           anchor="rm")
    for i, segs in enumerate([
        [("TLS 终止（证书 + 私钥）", "cjk")],
        [("root  /opt/smart-screen/dist", "mono"), ("    前端静态资源", "cjk")],
        [("location /api      →  http://127.0.0.1:3000", "mono")],
        [("location /uploads  →  http://127.0.0.1:3000", "mono")],
    ]):
        c.mixed((140, 222 + i * 26), segs, size=16)

    # node
    c.rrect([110, 366, 1140, 570], r=12, fill=(240, 253, 244),
            outline=GREEN, width=2)
    c.text((136, 398), "Node.js 进程", size=24, color=GREEN, bold=True,
           anchor="lm")
    c.text((1124, 398), ":3000（仅本机）", size=19, color=GREEN, bold=True,
           anchor="rm")
    for i, segs in enumerate([
        [("app.js  ·  routes/content.js  ·  routes/ad.js  ·  routes/data.js",
          "mono")],
        [("middleware/auth.js", "mono"), ("（Basic Auth，写接口鉴权）", "cjk")],
        [("SQLite  database.sqlite   +   uploads/", "mono"),
         ("   媒体文件", "cjk")],
    ]):
        c.mixed((140, 436 + i * 32), segs, size=16)

    # file tree
    c.rrect([110, 606, 700, 870], r=12, fill=(248, 250, 252), outline=MGREY)
    c.text((132, 634), "目录约定", size=19, color=NAVY, bold=True, anchor="lm")
    tree = [
        ("/opt/smart-screen/", ""),
        ("├─ frontend/dist/", "构建产物（静态站点根目录）"),
        ("├─ backend/app.js", "API 服务入口"),
        ("├─ backend/uploads/", "上传媒体文件"),
        ("├─ backend/database.sqlite", "业务数据库"),
        ("└─ backend/.env", "运行配置（含密码）"),
    ]
    for i, (mono, zh) in enumerate(tree):
        c.text((136, 674 + i * 30), mono, size=15, color=TEXT, anchor="lm",
               font_obj=mono_font(15 * 2))
        if zh:
            c.text((430, 674 + i * 30), zh, size=15, color=TEXT_L, anchor="lm")

    # service manager
    c.rrect([740, 606, 1140, 870], r=12, fill=(255, 251, 235),
            outline=AMBER, width=2)
    c.text((764, 634), "进程守护", size=19, color=AMBER, bold=True, anchor="lm")
    for i, s in enumerate([
        "Linux：systemd unit",
        "Windows：NSSM 服务",
        "自动重启 · 开机自启",
        "日志：journald / 文件",
    ]):
        c.text((764, 676 + i * 34), s, size=17, color=TEXT, anchor="lm")

    # clients
    c.rrect([1290, 150, 1740, 330], r=14, fill=WHITE, outline=MGREY, width=2,
            shadow=True)
    c.text((1515, 186), "展示终端浏览器", size=22, color=NAVY, bold=True,
           anchor="mm")
    c.text((1515, 224), "https://screen.corp.local", size=16, color=BLUE_D,
           anchor="mm", font_obj=mono_font(16 * 2))
    c.text((1515, 258), "/display   ·   全屏 Kiosk", size=16, color=TEXT_L,
           anchor="mm")
    c.text((1515, 292), "仅需浏览器，免安装", size=15, color=GREY, anchor="mm")

    c.rrect([1290, 400, 1740, 580], r=14, fill=WHITE, outline=MGREY, width=2,
            shadow=True)
    c.text((1515, 436), "管理终端浏览器", size=22, color=NAVY, bold=True,
           anchor="mm")
    c.text((1515, 474), "https://screen.corp.local", size=16, color=BLUE_D,
           anchor="mm", font_obj=mono_font(16 * 2))
    c.text((1515, 508), "/login  →  /admin", size=16, color=TEXT_L,
           anchor="mm")
    c.text((1515, 542), "Basic Auth 凭据", size=15, color=GREY, anchor="mm")

    c.arrow((1290, 240), (1186, 240), BLUE, 2.5, 12)
    c.arrow((1290, 490), (1186, 490), BLUE, 2.5, 12)
    c.text((1238, 222), "HTTPS", size=14, color=BLUE_D, anchor="mm")

    c.arrow((625, 330), (625, 362), BLUE, 2.5, 11)
    c.arrow((625, 570), (625, 602), GREEN, 2.5, 11)
    c.text((700, 350), "反向代理", size=14, color=BLUE_D, anchor="lm")
    return c.save(os.path.join(OUT, "fig-5-2-deploy-structure.png"))


# ------------------------------------------------------------------ figure 6
def fig_publish_flow():
    c = Canvas(1800, 900, font_scale=1.28)
    lanes = [
        ("内容运营（管理员）", 90, 600, (240, 246, 255)),
        ("服务端（Express + SQLite）", 640, 1170, (246, 252, 248)),
        ("展示终端（浏览器）", 1210, 1720, (250, 250, 252)),
    ]
    for name, x1, x2, fill in lanes:
        c.rrect([x1, 60, x2, 840], r=14, fill=fill, outline=(224, 230, 240))
        c.text((x1 + 22, 88), name, size=20, color=NAVY, bold=True, anchor="lm")

    def box(x1, y1, x2, y2, title, sub=None, fill=WHITE, border=MGREY,
            tcolor=NAVY, tsize=18):
        c.rrect([x1, y1, x2, y2], r=10, fill=fill, outline=border, width=1.8,
                shadow=True)
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        if sub:
            fs = c.fs
            th = tsize * fs * 1.3
            sh = 14 * fs * 1.3
            total = th + sh + 4 * fs
            c.text((cx, cy - total / 2 + th / 2), title, size=tsize,
                   color=tcolor, bold=True, anchor="mm")
            c.text((cx, cy + total / 2 - sh / 2), sub, size=14, color=TEXT_L,
                   anchor="mm")
        else:
            c.text((cx, cy), title, size=tsize, color=tcolor, bold=True,
                   anchor="mm")

    # lane 1
    box(130, 140, 560, 204, "① 打开 /login 并登录")
    box(130, 238, 560, 302, "② 填写元数据", "标题 · 类型 · 目标屏幕")
    box(130, 336, 560, 400, "③ 选择素材文件", "JPG / PNG / GIF / MP4 ≤ 10 MB")
    box(130, 434, 560, 498, "④ 提交上传", "POST /api/content")
    c.rrect([150, 530, 540, 594], r=10, fill=AMBER_L, outline=AMBER, width=1.5)
    c.text((345, 548), "上传前校验拦截", size=15, color=AMBER, bold=True,
           anchor="mm")
    c.text((345, 574), "格式 / 大小不符 → 弹窗，不发送请求", size=13,
           color=TEXT_L, anchor="mm")
    c.rrect([210, 640, 480, 700], r=10, fill=(255, 255, 255),
            outline=(203, 213, 225))
    c.text((345, 670), "清理表单，重新选择", size=15, color=TEXT_L, anchor="mm")

    # lane 2
    box(680, 160, 1130, 224, "Basic Auth 鉴权", "失败返回 401", fill=LBLUE,
        border=(180, 205, 240), tcolor=BLUE_D)
    box(680, 258, 1130, 322, "Multer 写入 uploads/", "文件名 = 时间戳 + 原名")
    box(680, 356, 1130, 420, "INSERT content 表")
    box(680, 454, 1130, 518, "返回 { id }", "201 / 200 成功响应")

    # lane 3
    box(1250, 258, 1690, 322, "定时拉取内容列表",
        "GET /api/content/screen/:type")
    box(1250, 376, 1690, 440, "按类型渲染轮播")
    box(1250, 474, 1690, 538, "图片停留 6 s", "视频 @ended 后切换")
    box(1250, 572, 1690, 636, "广告位独立轮播 8 s", "GET /api/ad")

    # vertical arrows lane1
    for y1, y2 in [(204, 234), (302, 332), (400, 430)]:
        c.arrow((345, y1), (345, y2), BLUE, 2, 9)
    c.arrow((345, 498), (345, 526), AMBER, 2, 9, dash=(6, 4))
    c.arrow((345, 594), (345, 636), GREY, 2, 9, dash=(6, 4))

    # cross arrows
    c.line([(560, 466), (620, 466)], BLUE, 2)
    c.line([(620, 466), (620, 192)], BLUE, 2)
    c.arrow((620, 192), (676, 192), BLUE, 2, 10)

    # lane2 vertical
    for y1, y2 in [(224, 254), (322, 352), (420, 450)]:
        c.arrow((905, y1), (905, y2), BLUE, 2, 9)
    # lane2 -> lane3
    c.line([(1134, 486), (1190, 486)], BLUE, 2)
    c.line([(1190, 486), (1190, 290)], BLUE, 2)
    c.arrow((1190, 290), (1246, 290), BLUE, 2, 10)
    # lane3 vertical
    for y1, y2 in [(322, 372), (440, 470), (538, 568)]:
        c.arrow((1470, y1), (1470, y2), BLUE, 2, 9)

    c.text((900, 790), "新素材在展示端下一次轮询时生效，无需重启服务",
           size=16, color=GREY, anchor="mm")
    return c.save(os.path.join(OUT, "fig-8-1-publish-flow.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for fn in (fig_architecture, fig_topology, fig_layout, fig_deploy_flow,
               fig_deploy_struct, fig_publish_flow):
        print("wrote", fn())
