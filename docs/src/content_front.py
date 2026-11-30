# -*- coding: utf-8 -*-
"""Cover page, document control and reading guide."""
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

from docx_helpers import (
    BLUE, NAVY, Manual, _set_run_fonts, cell_margins, cell_shading,
    page_break, paragraph_border, table_no_borders,
)


def _run(p, text, size, color, bold=False, font=None, spacing=None):
    r = p.add_run(text if spacing is None else " ".join(text.upper()))
    _set_run_fonts(r, font or "微软雅黑", "微软雅黑")
    r.font.size = Pt(size)
    r.bold = bold
    r.font.color.rgb = RGBColor.from_string(color)
    return r


def cover(m: Manual):
    d = m.doc

    # ---------------------------------------------------------- navy band
    band = d.add_table(rows=1, cols=1)
    band.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_no_borders(band)
    band.autofit = False
    band.columns[0].width = Cm(16.0)
    cell = band.cell(0, 0)
    cell.width = Cm(16.0)
    cell_shading(cell, NAVY)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    cell_margins(band, 420, 420, 480, 480)
    row = band.rows[0]
    from docx.enum.table import WD_ROW_HEIGHT_RULE
    row.height = Cm(6.0)
    row.height_rule = WD_ROW_HEIGHT_RULE.EXACTLY

    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(10)
    _run(p, "SMART ENTERPRISE DIGITAL SIGNAGE", 8.5, "8FB3E0", True,
         "Segoe UI", spacing=True)

    p = cell.add_paragraph()
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.1
    _run(p, "智慧企业信息展示系统", 27, "FFFFFF", True)

    p = cell.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    _run(p, "Smart Enterprise Information Display", 10, "9DB4D6",
         font="Segoe UI")

    m.gap(1.5)

    # ------------------------------------------------------------- titles
    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.05
    _run(p, "使用手册", 40, NAVY, True)

    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    _run(p, "从网络设定、系统部署到日常运营的完整操作指南", 12, "44506B")

    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    _run(p, "USER & OPERATIONS MANUAL", 9, "8A94A6", True, "Segoe UI",
         spacing=True)

    # accent rule
    rule = d.add_table(rows=1, cols=1)
    table_no_borders(rule)
    rule.autofit = False
    rule.columns[0].width = Cm(3.4)
    c = rule.cell(0, 0)
    c.width = Cm(3.4)
    cell_shading(c, BLUE)
    rrow = rule.rows[0]
    rrow.height = Cm(0.14)
    rrow.height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
    c.paragraphs[0].paragraph_format.space_after = Pt(0)

    m.gap(0.9)

    # ---------------------------------------------------------- meta table
    meta = [
        ("文档编号", "SSE-MAN-001"),
        ("文档版本", "V1.0（首版）"),
        ("适用软件版本", "v1.3.0"),
        ("发布日期", "2026 年 11 月 17 日"),
        ("文档密级", "内部（Internal Use Only）"),
        ("文档状态", "正式发布"),
    ]
    t = d.add_table(rows=0, cols=2)
    table_no_borders(t)
    t.autofit = False
    t.columns[0].width = Cm(3.4)
    t.columns[1].width = Cm(12.2)
    for k, v in meta:
        row = t.add_row()
        c0, c1 = row.cells
        c0.width = Cm(3.4)
        c1.width = Cm(12.2)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(6)
        _run(p0, k, 9, "8A94A6")
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(6)
        _run(p1, v, 9.5, "1F2937")

    m.gap(2.6)

    # --------------------------------------------------------------- bottom
    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    paragraph_border(p, "top", 4, "D8E1EC", 8)
    _run(p, "编制单位：项目交付组　　　适用范围：企业内网数字标牌部署与运营",
         8.5, "6B7280")

    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    _run(p, "© 2026 Smart Enterprise Information Display. "
            "本手册仅供授权用户内部使用，未经许可不得复制或外传。",
         8, "9AA4B2")


def front_matter(m: Manual):
    # ================================================== 文档控制
    m.front_title("文档控制")

    m.kv_table([
        ("文档名称", "智慧企业信息展示系统 使用手册"),
        ("文档编号", "SSE-MAN-001"),
        ("当前版本", "V1.0"),
        ("适用软件版本", "v1.3.0（交付基线）"),
        ("文档密级", "内部（Internal Use Only）"),
        ("编制 / 审核 / 批准", "项目交付组 / 技术负责人 / 项目经理"),
        ("发布范围", "客户信息化部门、行政管理部门、运维值班人员"),
        ("生效日期", "2026-11-17"),
    ], widths=(4.0, 11.6))

    p = m.doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("修订记录")
    _set_run_fonts(r)
    r.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = RGBColor.from_string(NAVY)

    m.table(
        ["版本", "日期", "修订人", "修订说明"],
        [
            ["V0.9", "2026-11-10", "交付组", "初稿，覆盖部署与操作主线。"],
            ["V1.0", "2026-11-17", "交付组",
             "完整版：补充网络设定、安全合规、故障排查、功能状态与演进路线；"
             "统一图表与编号。"],
        ],
        widths=(2.0, 3.0, 3.0, 7.6),
        caption="文档修订记录",
        numbered=False,
        font=9,
        align_center=[0, 1, 2],
    )

    p = m.doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("分发范围")
    _set_run_fonts(r)
    r.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = RGBColor.from_string(NAVY)

    m.table(
        ["角色", "所属部门", "份数", "形式"],
        [
            ["系统管理员", "信息化 / IT 运维", "1", "PDF + 纸质"],
            ["网络管理员", "网络与基础设施", "1", "PDF"],
            ["内容运营", "行政 / 品牌", "2", "PDF"],
            ["项目经理", "项目交付", "1", "PDF + 源文件"],
        ],
        widths=(4.2, 6.0, 2.2, 3.2),
        caption="文档分发范围",
        numbered=False,
        font=9,
        align_center=[2, 3],
    )

    p = m.doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("相关文档")
    _set_run_fonts(r)
    r.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = RGBColor.from_string(NAVY)

    m.table(
        ["文档名称", "编号", "说明"],
        [
            ["项目交付报告", "—", "功能范围、迭代记录与验收结论"],
            ["系统验收单", "SSE-ACC-001", "逐项验收测试与签字页"],
            ["运维交接清单", "SSE-OPS-001", "账号、地址、备份策略交接"],
        ],
        widths=(5.0, 4.0, 6.6),
        caption="相关文档",
        numbered=False,
        font=9,
    )

    m.note("warn", "使用前必读　",
           "本手册以 **v1.3.0 交付基线** 为准。系统仍处于持续建设阶段，天气与地铁数据、"
           "分屏展示、摄像头互动等功能的状态与边界见 **第 13 章**。若手册描述与实际界面不一致，"
           "以实际部署版本为准，并请反馈至交付联系人。")

    # ================================================== 阅读指南
    m.front_title("阅读指南")

    m.p("本手册面向企业数字标牌项目的建设、运维与使用角色，按照"
        "“先规划、再部署、后运营”的顺序组织：第 2~3 章建立系统与网络认知，"
        "第 4~7 章完成网络与系统落地，第 8~9 章面向日常使用，"
        "第 10~12 章覆盖运维、排障与安全，第 13 章说明当前功能边界与演进方向。")

    m.table(
        ["读者角色", "建议阅读章节", "关注重点"],
        [
            ["网络管理员", "第 3、4 章，附录 C", "IP 与端口规划、防火墙、DNS、HTTPS"],
            ["系统管理员 / IT 运维", "第 5、6、7、10、11 章",
             "安装部署、配置项、备份恢复、故障处置"],
            ["内容运营（行政 / 品牌）", "第 8、9 章",
             "素材规格、上传流程、轮播规则"],
            ["展示终端维护人员", "第 9、11 章", "全屏 Kiosk、开机自启、显示异常"],
            ["安全与合规负责人", "第 12、13 章", "鉴权边界、上传安全、隐私合规"],
        ],
        widths=(4.4, 6.0, 5.2),
        caption="按角色推荐阅读路径",
        numbered=False,
        font=9,
    )

    p = m.doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("排版与提示约定")
    _set_run_fonts(r)
    r.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = RGBColor.from_string(NAVY)

    m.table(
        ["标识", "含义", "使用场景"],
        [
            ["提示", "优化建议或提高效率的做法", "推荐配置、操作技巧"],
            ["注意", "可能影响结果但不造成损坏的情形", "前置条件、兼容性差异"],
            ["警告", "可能造成业务中断、数据丢失或安全风险",
             "密码、删除、端口暴露、升级"],
            ["命令", "等宽字体表示命令、路径、配置项",
             "命令行、文件路径、环境变量"],
        ],
        widths=(2.4, 8.4, 4.8),
        caption="提示标识与排版约定",
        numbered=False,
        font=9,
        align_center=[0],
    )

    m.p("命令与占位符约定：")
    m.bullets([
        "命令以 **PowerShell**（Windows）或 **Bash**（Linux）形式给出，行首 `#` 为注释。",
        "尖括号 `<...>` 表示需要替换的占位符，例如 `<服务器IP>`、`<域名>`。",
        "路径示例采用 Linux 生产约定 `/opt/smart-screen`；Windows 部署请替换为实际盘符路径。",
        "示例中的域名 `screen.corp.local`、网段 `192.168.10.0/24` 均为示意，请以企业实际规划为准。",
    ])

    m.note("info", "关于图示　",
           "手册中的架构图、拓扑图与界面布局图为按真实代码结构绘制的示意图，"
           "用于说明组件关系与区域划分；实际界面以部署版本为准。")

    p = m.doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("文档维护与更新")
    _set_run_fonts(r)
    r.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = RGBColor.from_string(NAVY)

    m.table(
        ["项目", "说明"],
        [
            ["维护责任人", "项目交付组（移交后由客户系统管理员接续维护）"],
            ["更新触发条件", "系统版本升级、功能范围变化、网络或域名调整、验收反馈"],
            ["更新流程", "修订记录登记 → 版本号递增 → 复核 → 重新分发"],
            ["分发渠道", "企业知识库 / 项目文档库，保留历史版本以便追溯"],
        ],
        widths=(3.8, 11.8),
        caption="文档维护责任",
        font=9,
        numbered=False,
    )

    m.p("建议在每次系统升级后 5 个工作日内完成手册同步更新；"
        "若手册与系统不一致且影响操作，应以系统实际行为为准，并立即反馈修订。")

    # ================================================== 目录
    page_break(m.doc)
    m.front_title("目　录")
    m.toc()




