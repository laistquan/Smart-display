# -*- coding: utf-8 -*-
"""Concept diagram: how the smart-screen system runs on the ISEP campus."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib import (  # noqa: E402
    Canvas, NAVY, BLUE, BLUE_D, SKY, LBLUE, LBLUE_2, GREY, GREY_L,
    MGREY, WHITE, TEXT_L, GREEN, AMBER, AMBER_L,
)

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets"))
W, H = 2048, 1140


def monitor(c, x, y, w=54, h=34, accent=SKY):
    c.rrect([x, y, x + w, y + h], r=4, fill=(20, 30, 50),
            outline=(58, 78, 108), width=1)
    c.rrect([x + 3, y + 4, x + w - 3, y + h - 4], r=2, fill=(32, 47, 74))
    c.rrect([x + 5, y + 6, x + w - 5, y + 12], r=1, fill=accent)
    c.rrect([x + w / 2 - 7, y + h, x + w / 2 + 7, y + h + 3], r=1,
            fill=(120, 136, 160))
    c.rrect([x + w / 2 - 17, y + h + 3, x + w / 2 + 17, y + h + 6], r=2,
            fill=(150, 164, 186))


def section(c, x, y, text, en=""):
    c.text((x, y), text, size=21, color=GREY, bold=True)
    if en:
        c.text((x + c.text_w(text, 21, True) + 12, y), en, size=14,
               color=GREY_L)


def build():
    c = Canvas(W, H)

    # ------------------------------------------------------------- header
    c.rrect([64, 52, 76, 118], r=4, fill=BLUE)
    c.text((96, 48), "ISEP 校园数字标牌系统", size=44, color=NAVY, bold=True)
    c.text((98, 112), "概念图：一台服务器集中部署，全校屏幕通过校园网访问同一个网址",
           size=25, color=GREY)
    c.rrect([1712, 62, 1984, 108], r=22, fill=LBLUE, outline=(190, 214, 245),
            width=1)
    c.text((1848, 85), "Smart Enterprise Display · v1.3", size=15,
           color=BLUE_D, anchor="mm")
    c.line([(64, 166), (1984, 166)], MGREY, 2)

    # ------------------------------------------------------------ internet
    section(c, 140, 196, "互联网", "INTERNET")
    c.rrect([140, 232, 540, 356], r=18, fill=(248, 250, 252),
            outline=GREY_L, width=2, shadow=True)
    c.text((166, 256), "QWeather 天气接口", size=22, color=NAVY, bold=True)
    c.text((166, 292), "devapi.qweather.com:443", size=17, color=TEXT_L)
    c.text((166, 324), "服务器出站访问，屏幕无需外网", size=15, color=GREY)

    # -------------------------------------------------------------- admin
    section(c, 140, 392, "内容运营 / 管理员", "ADMIN")
    c.rrect([170, 428, 470, 556], r=8, fill=NAVY, outline=NAVY, width=2,
            shadow=True)
    c.text((320, 464), "管理端  /login", size=22, color=WHITE, bold=True,
           anchor="mm")
    c.text((320, 498), "上传 · 删除 · 查看列表", size=15, color=(157, 180, 214),
           anchor="mm")
    c.d.polygon([(150 * 2, 562 * 2), (490 * 2, 562 * 2), (466 * 2, 584 * 2),
                 (174 * 2, 584 * 2)], fill=(196, 208, 224))
    c.text((320, 618), "管理员电脑 · 浏览器", size=17, color=GREY, anchor="mm")

    # ------------------------------------------------------------- server
    section(c, 700, 196, "机房 · 应用服务器", "SERVER")
    c.rrect([700, 232, 1200, 664], r=16, fill=WHITE, outline=NAVY, width=2.5,
            shadow=True)
    c.rrect([702, 234, 1198, 302], r=14, fill=NAVY)
    c.rrect([702, 280, 1198, 302], r=0, fill=NAVY)
    c.text((724, 252), "应用服务器  10.20.30.10", size=22, color=WHITE,
           bold=True)
    c.text((1176, 256), "ISEP-DC", size=15, color=(150, 172, 205), anchor="rm")

    def chip(box, title, sub, fill, line, tcolor):
        c.rrect(box, r=10, fill=fill, outline=line, width=1.5)
        c.text((box[0] + 18, box[1] + 16), title, size=21, color=tcolor,
               bold=True)
        c.text((box[2] - 16, box[1] + 20), sub, size=14, color=TEXT_L,
               anchor="ra")

    chip([722, 320, 1178, 376], "Nginx · HTTPS 443", "反向代理 + 静态站点",
         LBLUE, BLUE, BLUE_D)
    chip([722, 388, 1178, 444], "Node.js 接口 :3000", "内容 / 广告 / 天气",
         (236, 253, 245), (110, 200, 160), GREEN)
    chip([722, 456, 1178, 524], "SQLite + uploads/", "素材元数据 + 图片视频",
         (248, 250, 252), MGREY, NAVY)

    c.text((724, 548), "内容池", size=17, color=GREY, bold=True)
    pools = [
        ("企业文化", 724, 150, LBLUE_2, BLUE_D),
        ("服务信息", 886, 150, (236, 253, 245), GREEN),
        ("广告位", 1048, 150, AMBER_L, AMBER),
    ]
    for name, x, w, fill, color in pools:
        c.rrect([x, 574, x + w, 624], r=8, fill=fill, outline=color, width=1)
        c.text((x + w / 2, 599), name, size=17, color=color, bold=True,
               anchor="mm")
    c.text((724, 640), "所有屏幕读取同一份内容（当前版本）", size=14, color=GREY)

    # ------------------------------------------------------------ campus
    section(c, 1330, 196, "校园内 · 展示终端", "SCREENS")
    for seg in (((1330, 232), (2000, 232)), ((1330, 232), (1330, 830)),
                ((2000, 232), (2000, 830)), ((1330, 830), (2000, 830))):
        c.line(list(seg), GREY_L, 1.5, dash=(8, 6))
    c.rrect([1344, 244, 1580, 278], r=17, fill=WHITE, outline=GREY_L, width=1)
    c.text((1462, 261), "校园内 20 块展示终端", size=15, color=GREY,
           anchor="mm")

    buildings = [
        ("教学楼 A", 8, 1350, 296),
        ("图书馆", 4, 1682, 296),
        ("食堂", 3, 1350, 470),
        ("行政楼", 5, 1682, 470),
    ]
    for name, n, x, y in buildings:
        c.rrect([x, y, x + 308, y + 150], r=12, fill=WHITE, outline=MGREY,
                width=1.5, shadow=True)
        c.text((x + 18, y + 16), name, size=21, color=NAVY, bold=True)
        c.text((x + 288, y + 20), f"{n} 块屏", size=16, color=BLUE_D, bold=True,
               anchor="ra")
        for i in range(3):
            monitor(c, x + 20 + i * 62, y + 62)
        if n > 3:
            c.text((x + 206, y + 74), f"+{n - 3}", size=18, color=GREY)
        c.text((x + 20, y + 118), "浏览器 · 全屏 Kiosk", size=14, color=GREY)

    c.rrect([1350, 640, 1990, 700], r=10, fill=(248, 250, 252),
            outline=(224, 230, 240), width=1)
    c.text((1366, 658), "新屏接入：插电 → 开机自启浏览器 → 打开网址，无需安装任何软件",
           size=15, color=TEXT_L)
    c.rrect([1350, 716, 1720, 758], r=21, fill=AMBER_L, outline=(240, 200, 140),
            width=1)
    c.text((1535, 737), "当前版本：内容全校一致", size=15, color=AMBER,
           bold=True, anchor="mm")
    c.rrect([1740, 716, 1990, 758], r=21, fill=WHITE, outline=GREY_L, width=1)
    c.text((1865, 737), "分屏：v1.5 规划", size=15, color=GREY, anchor="mm")

    # ------------------------------------------------------------- arrows
    c.arrow((696, 268), (546, 268), AMBER, 2.5, 12, dash=(7, 5))
    c.text((621, 240), "HTTPS 443 出站", size=15, color=AMBER, anchor="mm")

    c.arrow((470, 470), (696, 470), BLUE, 3, 13)
    c.text((583, 442), "HTTPS 443", size=17, color=BLUE_D, bold=True,
           anchor="mm")
    c.text((583, 500), "上传素材", size=15, color=GREY, anchor="mm")

    c.arrow((1200, 480), (1326, 480), BLUE, 3, 13)
    c.arrow((1326, 480), (1200, 480), BLUE_D, 2.5, 12)
    c.text((1263, 448), "HTTPS 443", size=15, color=BLUE_D, bold=True,
           anchor="mm")
    c.text((1263, 512), "屏幕按需拉取", size=14, color=GREY, anchor="mm")

    # ----------------------------------------------------- data-flow strip
    c.rrect([120, 686, 1240, 862], r=14, fill=(250, 251, 253),
            outline=(232, 238, 246), width=1.5)
    c.text((142, 700), "数据流 · 一次上传，全校生效", size=16, color=GREY,
           bold=True)

    steps = [
        ("上传", "管理端选择素材", "POST /api/content（鉴权）", BLUE),
        ("存储", "写入 uploads/ 与数据库", "返回内容 ID", BLUE),
        ("拉取", "屏幕请求内容列表", "GET /api/content/screen/…", BLUE),
        ("渲染", "图片 6 s · 视频播完切换", "广告位独立 8 s 轮播", GREEN),
    ]
    for i, (title, line1, line2, color) in enumerate(steps):
        x = 150 + i * 270
        c.rrect([x, 726, x + 230, 832], r=10, fill=WHITE, outline=MGREY,
                width=1.2)
        c.d.ellipse([(x + 12) * 2, (738) * 2, (x + 48) * 2, (774) * 2],
                    fill=color)
        c.text((x + 30, 756), str(i + 1), size=17, color=WHITE, bold=True,
               anchor="mm")
        c.text((x + 60, 744), title, size=19, color=NAVY, bold=True)
        c.text((x + 60, 776), line1, size=13, color=TEXT_L)
        c.text((x + 16, 800), line2, size=13, color=GREY)
        if i < 3:
            c.arrow((x + 232, 779), (x + 266, 779), BLUE, 2, 9)

    # ------------------------------------------------------- bottom cards
    cards = [
        ("集中部署", "机房一台服务器承载前端、接口与数据库，\n屏幕零安装，升级只在服务器侧完成。", BLUE),
        ("一个网址", "屏幕仅需浏览器打开\nhttps://ecran.isep.fr/display\n开机自启、全屏 Kiosk。", BLUE),
        ("上传即生效", "管理端上传后，各屏下一轮轮播自动更新，\n无需重启服务，也不用逐台设备操作。", GREEN),
        ("只开放 443", "3000 端口仅本机可访问；\n服务器单独出网取天气，屏幕不直接上外网。", AMBER),
    ]
    for i, (title, body, color) in enumerate(cards):
        x = 64 + i * 488
        c.rrect([x, 900, x + 456, 1064], r=14, fill=WHITE, outline=MGREY,
                width=1.5, shadow=True)
        c.rrect([x, 900, x + 456, 906], r=3, fill=color)
        c.text((x + 28, 928), title, size=24, color=NAVY, bold=True)
        c.text((x + 28, 976), body, size=15, color=TEXT_L, spacing=1.75)

    c.text((64, 1100), "ISEP 校园数字标牌 · 概念示意", size=14, color=GREY_L)
    c.text((1984, 1100), "v1.3.0 · 2026-11", size=14, color=GREY_L, anchor="ra")

    return c.save(os.path.join(OUT, "concept-isep-campus.png"))


if __name__ == "__main__":
    print("wrote", build())
