"""生成周报配图：前端整体框架图 + 系统管理页结构图。"""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

OUT = Path(__file__).resolve().parent / "weekly_report_20261121_ppt.pptx"

# ---------- 配色 ----------
BG = RGBColor(0xF4, 0xF7, 0xFB)
INK = RGBColor(0x0F, 0x17, 0x2A)
INK2 = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
FAINT = RGBColor(0x94, 0xA3, 0xB8)
LINE = RGBColor(0xDC, 0xE4, 0xF0)
PANEL = RGBColor(0xFF, 0xFF, 0xFF)
PANEL2 = RGBColor(0xF8, 0xFA, 0xFD)
NAVY = RGBColor(0x0B, 0x12, 0x20)
BLUE = RGBColor(0x25, 0x63, 0xEB)
BLUE_SOFT = RGBColor(0xDB, 0xEA, 0xFE)
CYAN = RGBColor(0x08, 0x91, 0xB2)
CYAN_SOFT = RGBColor(0xCF, 0xFA, 0xFE)
GREEN = RGBColor(0x05, 0x96, 0x69)
GREEN_SOFT = RGBColor(0xD1, 0xFA, 0xE5)
AMBER = RGBColor(0xD9, 0x77, 0x06)
AMBER_SOFT = RGBColor(0xFE, 0xF3, 0xC7)
RED = RGBColor(0xDC, 0x26, 0x26)
RED_SOFT = RGBColor(0xFE, 0xE2, 0xE2)
PURPLE = RGBColor(0x7C, 0x3A, 0xED)

FONT = "Microsoft YaHei"


def set_font(run, size=11, color=INK, bold=False, font=FONT):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rpr = run._r.get_or_add_rPr()
    ea = rpr.find(qn("a:ea"))
    if ea is None:
        ea = rpr.makeelement(qn("a:ea"), {})
        rpr.append(ea)
    ea.set("typeface", font)


def rect(slide, x, y, w, h, fill=PANEL, line=None, radius=0.10, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(1)
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            shp.adjustments[0] = radius
        except Exception:
            pass
    return shp


def text(slide, x, y, w, h, value, size=11, color=INK, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0, margins=(2, 2, 2, 2)):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Pt(margins[0])
    tf.margin_top = Pt(margins[1])
    tf.margin_right = Pt(margins[2])
    tf.margin_bottom = Pt(margins[3])
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = spacing
    run = p.add_run()
    run.text = value
    set_font(run, size, color, bold)
    return box


def rich_text(slide, x, y, w, h, parts, size=10, align=PP_ALIGN.LEFT,
              anchor=MSO_ANCHOR.TOP, spacing=1.05, margins=(1, 1, 1, 1)):
    """parts: [(text, color, bold), ...]"""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Pt(margins[0])
    tf.margin_top = Pt(margins[1])
    tf.margin_right = Pt(margins[2])
    tf.margin_bottom = Pt(margins[3])
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = spacing
    for value, color, bold in parts:
        run = p.add_run()
        run.text = value
        set_font(run, size, color, bold)
    return box


def arrow(slide, x, y, w=0.26, h=0.18, color=FAINT):
    shp = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    return shp


def dot(slide, x, y, d=0.10, color=BLUE):
    shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    return shp


def chip(slide, x, y, w, h, label, fill, color, size=8.5, bold=True):
    rect(slide, x, y, w, h, fill, None, radius=0.22)
    text(slide, x, y + 0.005, w, h, label, size, color, bold, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)


def new_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG
    # 顶部细色带
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.06))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()
    return slide


def slide_one(prs):
    s = new_slide(prs)
    text(s, 0.55, 0.28, 9.8, 0.46, "GIS 多智能体控制台 · 前端界面框架", 26, INK, True)
    rich_text(s, 0.58, 0.78, 10.8, 0.32, [
        ("零依赖单页应用", BLUE, True), ("  /  hash 路由  /  视图与数据分离  /  本地服务 + 静态快照双模式", MUTED, False),
    ], 10.5)

    # ---------------- 左侧导航 ----------------
    rect(s, 0.55, 1.35, 2.25, 5.55, NAVY, None, 0.06)
    dot(s, 0.75, 1.56, 0.30, BLUE)
    text(s, 0.75, 1.57, 0.30, 0.26, "G", 8.5, RGBColor(0xFF, 0xFF, 0xFF), True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    text(s, 1.13, 1.52, 1.5, 0.28, "GIS Agent", 12, RGBColor(0xFF, 0xFF, 0xFF), True)
    text(s, 1.13, 1.78, 1.5, 0.22, "能力进化控制台", 7.8, FAINT)
    nav = [
        ("工作台", None), ("总览", "grid"), ("任务台", "play"), ("执行流", "flow"),
        ("知识资产", None), ("能力进化", "radar"), ("技能库", "tools"), ("知识库", "db"), ("记忆库", "memory"),
        ("质量", None), ("评测报告", "check"),
        ("系统", None), ("系统管理", "shield"),
    ]
    y = 2.14
    for label, key in nav:
        if key is None:
            text(s, 0.78, y + 0.03, 1.8, 0.18, label, 6.8, RGBColor(0x64, 0x74, 0x8B), False)
            y += 0.22
            continue
        active = label == "系统管理"
        if active:
            rect(s, 0.70, y - 0.02, 1.95, 0.31, RGBColor(0x1E, 0x3A, 0x8A), None, 0.20)
        dot(s, 0.82, y + 0.10, 0.075, CYAN if active else RGBColor(0x47, 0x55, 0x69))
        text(s, 0.97, y + 0.01, 1.45, 0.25, label, 8.3, RGBColor(0xFF, 0xFF, 0xFF) if active else RGBColor(0xCB, 0xD5, 0xE1), active)
        y += 0.29

    # ---------------- 顶栏 ----------------
    rect(s, 3.05, 1.35, 9.72, 0.78, PANEL, LINE, 0.06)
    text(s, 3.24, 1.47, 4.4, 0.27, "系统管理", 14, INK, True)
    text(s, 3.25, 1.76, 5.2, 0.20, "能力向量 · 路由容差 · 记忆空间", 7.8, MUTED)
    rect(s, 8.85, 1.53, 2.85, 0.38, PANEL2, LINE, 0.18)
    text(s, 9.00, 1.60, 2.55, 0.22, "检索 skill / 表 / 记忆…", 7.6, FAINT)
    for cx, icon in ((11.88, "☀"), (12.28, "↻")):
        rect(s, cx, 1.53, 0.38, 0.38, PANEL2, LINE, 0.5, MSO_SHAPE.OVAL)
        text(s, cx, 1.565, 0.38, 0.25, icon, 10, MUTED, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)

    # ---------------- 三张卡片 ----------------
    card_y, card_h = 2.38, 3.18
    # 卡1 能力向量
    rect(s, 3.05, card_y, 3.08, card_h, PANEL, LINE, 0.05)
    text(s, 3.22, card_y + 0.13, 2.6, 0.26, "01  能力向量表", 11.5, INK, True)
    text(s, 3.22, card_y + 0.40, 2.70, 0.19, "data/agent_capabilities.json", 6.8, MUTED)
    # 小表格
    table_x, table_y = 3.22, card_y + 0.72
    col_w = [0.72, 0.56, 0.56, 0.56, 0.56]
    heads = ["智能体", "空间", "属性", "统计", "制图"]
    x = table_x
    for i, h in enumerate(heads):
        rect(s, x, table_y, col_w[i], 0.24, PANEL2, LINE, 0.04)
        text(s, x, table_y + 0.015, col_w[i], 0.20, h, 6.5, MUTED, False, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        x += col_w[i]
    rows = [
        ("01", "0.50", "0.50", "0.50", "0.50", False),
        ("02", "0.80", "0.77", "0.73", "0.50", True),
        ("03", "0.50", "0.50", "0.50", "0.50", False),
        ("04", "0.50", "0.50", "0.50", "0.50", False),
    ]
    ry = table_y + 0.26
    for rid, a, b, c, d, hot in rows:
        vals = [rid, a, b, c, d]
        x = table_x
        for i, v in enumerate(vals):
            bg = RED_SOFT if hot and i > 0 else PANEL
            rect(s, x, ry, col_w[i], 0.225, bg, LINE, 0.02)
            text(s, x, ry + 0.008, col_w[i], 0.20, v, 6.6, RED if hot and i > 0 else INK2, hot and i > 0, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
            x += col_w[i]
        ry += 0.235
    text(s, 3.22, card_y + 2.15, 2.70, 0.38, "初始 0.500 · 进化值与历史同步清空", 7.2, MUTED, False, spacing=1.15)
    rect(s, 3.22, card_y + 2.57, 2.72, 0.36, RED_SOFT, RGBColor(0xF3, 0xB4, 0xB4), 0.16)
    text(s, 3.22, card_y + 2.61, 2.72, 0.28, "重置全部能力为 0.500", 7.6, RED, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)

    # 卡2 路由
    rect(s, 6.28, card_y, 3.08, card_h, PANEL, LINE, 0.05)
    text(s, 6.45, card_y + 0.13, 2.6, 0.26, "02  路由平局容差", 11.5, INK, True)
    text(s, 6.45, card_y + 0.40, 2.70, 0.19, "config/agents_capability.yaml", 6.8, MUTED)
    text(s, 6.45, card_y + 0.73, 1.55, 0.22, "tie_epsilon", 8.4, MUTED, True)
    text(s, 6.45, card_y + 0.98, 2.2, 0.62, "0.10", 30, BLUE, True)
    rect(s, 6.45, card_y + 1.68, 2.55, 0.13, PANEL2, LINE, 0.5)
    rect(s, 6.45, card_y + 1.68, 1.38, 0.13, BLUE, None, 0.5)
    dot(s, 7.77, card_y + 1.62, 0.24, BLUE)
    text(s, 6.45, card_y + 1.91, 2.55, 0.38, "0 —— 判定为并列的得分差 —— 1", 6.6, FAINT, False, PP_ALIGN.CENTER)
    text(s, 6.45, card_y + 2.28, 2.55, 0.42, "保存时写回 YAML，保留注释与换行", 7.2, MUTED, False, spacing=1.15)
    rect(s, 6.45, card_y + 2.67, 1.18, 0.32, BLUE_SOFT, None, 0.16)
    text(s, 6.45, card_y + 2.70, 1.18, 0.25, "保存参数", 7.4, BLUE, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    rect(s, 7.72, card_y + 2.67, 1.18, 0.32, PANEL2, LINE, 0.16)
    text(s, 7.72, card_y + 2.70, 1.18, 0.25, "恢复 0.10", 7.4, MUTED, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)

    # 卡3 记忆
    rect(s, 9.51, card_y, 3.26, card_h, PANEL, LINE, 0.05)
    text(s, 9.68, card_y + 0.13, 2.8, 0.26, "03  智能体记忆空间", 11.5, INK, True)
    text(s, 9.68, card_y + 0.40, 2.85, 0.19, "data/memory/<agent>", 6.8, MUTED)
    mem_rows = [
        ("01", "0", "0"), ("02", "17", "10"), ("03", "0", "0"), ("04", "0", "0"),
    ]
    my = card_y + 0.70
    for aid, rec, cache in mem_rows:
        rect(s, 9.68, my, 2.88, 0.39, PANEL2, LINE, 0.08)
        dot(s, 9.80, my + 0.15, 0.09, BLUE if aid != "02" else RGBColor(0xE1, 0x1D, 0x48))
        text(s, 9.95, my + 0.07, 0.55, 0.24, "智能体 " + aid, 7.6, INK2, True)
        chip(s, 10.92, my + 0.09, 0.72, 0.21, "记录 " + rec, BLUE_SOFT if rec != "0" else PANEL2, BLUE if rec != "0" else FAINT, 6.2)
        chip(s, 11.68, my + 0.09, 0.72, 0.21, "缓存 " + cache, CYAN_SOFT if cache != "0" else PANEL2, CYAN if cache != "0" else FAINT, 6.2)
        my += 0.46
    text(s, 9.68, card_y + 2.55, 2.85, 0.22, "清空保留容器 · 删除移除文件 · 单条删除", 6.9, MUTED, False, PP_ALIGN.CENTER)
    rect(s, 9.68, card_y + 2.79, 2.85, 0.29, RED_SOFT, None, 0.16)
    text(s, 9.68, card_y + 2.82, 2.85, 0.23, "读取 → 确认 → 写入 → 刷新", 6.9, RED, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)

    # ---------------- 数据流 ----------------
    flow_y = 5.82
    text(s, 3.05, flow_y, 9.7, 0.22, "从界面到文件的调用链", 8.6, MUTED, True)
    boxes = [
        ("views/*.js", "页面视图", BLUE_SOFT, BLUE),
        ("core.js", "路由 / API / 弹窗", BLUE_SOFT, BLUE),
        ("app.py", "REST /api/*", CYAN_SOFT, CYAN),
        ("data_source.py", "文件读写 / 校验", GREEN_SOFT, GREEN),
        ("JSON · YAML · memory", "落盘数据", AMBER_SOFT, AMBER),
    ]
    bx = 3.05
    by = flow_y + 0.27
    widths = [1.55, 1.70, 1.50, 1.72, 1.90]
    for i, (top, bottom, fill, color) in enumerate(boxes):
        w = widths[i]
        rect(s, bx, by, w, 0.58, fill, None, 0.10)
        text(s, bx, by + 0.07, w, 0.21, top, 7.8, color, True, PP_ALIGN.CENTER)
        text(s, bx, by + 0.29, w, 0.18, bottom, 6.2, MUTED, False, PP_ALIGN.CENTER)
        bx += w
        if i < len(boxes) - 1:
            arrow(s, bx + 0.05, by + 0.20, 0.18, 0.16, FAINT)
            bx += 0.30
    text(s, 3.05, 6.78, 9.7, 0.22, "前端不直接拼文件路径：统一经 /api/* 进入数据层，危险操作二次确认后回读刷新。", 7.2, INK2, False)
    text(s, 12.35, 7.15, 0.55, 0.18, "1 / 2", 6.5, FAINT, False, PP_ALIGN.RIGHT)


def slide_two(prs):
    s = new_slide(prs)
    text(s, 0.55, 0.28, 10.2, 0.46, "系统管理页 · 信息架构与操作闭环", 26, INK, True)
    rich_text(s, 0.58, 0.78, 11.6, 0.32, [
        ("一个入口", BLUE, True), (" 管理项目真实文件：", MUTED, False),
        ("能力向量", INK2, True), (" / ", FAINT, False), ("路由容差", INK2, True), (" / ", FAINT, False),
        ("长期记录", INK2, True), (" / ", FAINT, False), ("短期缓存", INK2, True),
    ], 10.5)

    cy, ch = 1.35, 4.55
    # 卡1
    rect(s, 0.55, cy, 3.95, ch, PANEL, LINE, 0.04)
    chip(s, 0.75, cy + 0.18, 0.55, 0.25, "01", BLUE, RGBColor(0xFF, 0xFF, 0xFF), 8.5)
    text(s, 1.40, cy + 0.16, 2.8, 0.28, "能力向量表", 13, INK, True)
    text(s, 0.75, cy + 0.54, 3.45, 0.22, "data/agent_capabilities.json", 7.4, MUTED)
    # 表格
    tx, ty = 0.75, cy + 0.91
    widths = [0.82, 0.62, 0.62, 0.62, 0.62]
    heads = ["智能体", "空间", "属性", "统计", "制图"]
    x = tx
    for i, h in enumerate(heads):
        rect(s, x, ty, widths[i], 0.27, PANEL2, LINE, 0.03)
        text(s, x, ty + 0.015, widths[i], 0.23, h, 6.6, MUTED, False, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        x += widths[i]
    data = [
        ("01", "0.50", "0.50", "0.50", "0.50", False),
        ("02", "0.80", "0.77", "0.73", "0.50", True),
        ("03", "0.50", "0.50", "0.50", "0.50", False),
        ("04", "0.50", "0.50", "0.50", "0.50", False),
    ]
    ry = ty + 0.29
    for row in data:
        x = tx
        for i, v in enumerate(row[:5]):
            hot = row[5] and i > 0
            rect(s, x, ry, widths[i], 0.27, RED_SOFT if hot else PANEL, LINE, 0.02)
            text(s, x, ry + 0.015, widths[i], 0.23, v, 6.7, RED if hot else INK2, hot, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
            x += widths[i]
        ry += 0.29
    text(s, 0.75, cy + 2.55, 3.45, 0.50, "当前值高于初始值时标红；重置会同步清空历史、统计和工具偏好。", 7.4, MUTED, False, spacing=1.18)
    rect(s, 0.75, cy + 3.18, 3.45, 0.40, RED_SOFT, RGBColor(0xF3, 0xB4, 0xB4), 0.16)
    text(s, 0.75, cy + 3.23, 3.45, 0.30, "重置全部能力为 0.500", 8.6, RED, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    text(s, 0.75, cy + 3.72, 3.45, 0.55, "危险操作：确认后直接写入项目真实文件", 7.2, AMBER, True, spacing=1.15)

    # 卡2
    rect(s, 4.68, cy, 3.95, ch, PANEL, LINE, 0.04)
    chip(s, 4.88, cy + 0.18, 0.55, 0.25, "02", CYAN, RGBColor(0xFF, 0xFF, 0xFF), 8.5)
    text(s, 5.53, cy + 0.16, 2.8, 0.28, "路由平局容差", 13, INK, True)
    text(s, 4.88, cy + 0.54, 3.45, 0.22, "config/agents_capability.yaml", 7.4, MUTED)
    text(s, 4.88, cy + 0.98, 2.2, 0.22, "routing.tie_epsilon", 8.4, MUTED, True)
    text(s, 4.88, cy + 1.25, 2.5, 0.72, "0.10", 34, CYAN, True)
    rect(s, 4.88, cy + 2.02, 3.20, 0.14, PANEL2, LINE, 0.5)
    rect(s, 4.88, cy + 2.02, 1.60, 0.14, CYAN, None, 0.5)
    dot(s, 6.32, cy + 1.95, 0.27, CYAN)
    text(s, 4.88, cy + 2.28, 3.20, 0.24, "0  —  得分差  —  1", 7.0, FAINT, False, PP_ALIGN.CENTER)
    text(s, 4.88, cy + 2.68, 3.20, 0.62, "保存后服务端立即重载 YAML，后续路由按新容差判定并列。", 7.4, MUTED, False, spacing=1.18)
    rect(s, 4.88, cy + 3.36, 1.45, 0.38, CYAN_SOFT, None, 0.16)
    text(s, 4.88, cy + 3.41, 1.45, 0.28, "保存参数", 8.2, CYAN, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    rect(s, 6.43, cy + 3.36, 1.45, 0.38, PANEL2, LINE, 0.16)
    text(s, 6.43, cy + 3.41, 1.45, 0.28, "恢复 0.10", 8.2, MUTED, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    text(s, 4.88, cy + 3.96, 3.20, 0.34, "写入时保留注释与 CRLF", 7.2, GREEN, True, PP_ALIGN.CENTER)

    # 卡3
    rect(s, 8.81, cy, 3.95, ch, PANEL, LINE, 0.04)
    chip(s, 9.01, cy + 0.18, 0.55, 0.25, "03", PURPLE, RGBColor(0xFF, 0xFF, 0xFF), 8.5)
    text(s, 9.66, cy + 0.16, 2.8, 0.28, "智能体记忆空间", 13, INK, True)
    text(s, 9.01, cy + 0.54, 3.45, 0.22, "data/memory/<agent>/record + cache", 7.4, MUTED)
    mem = [("01", "0", "0"), ("02", "17", "10"), ("03", "0", "0"), ("04", "0", "0")]
    my = cy + 0.92
    for aid, rec, cache in mem:
        rect(s, 9.01, my, 3.52, 0.52, PANEL2, LINE, 0.08)
        dot(s, 9.15, my + 0.21, 0.11, BLUE)
        text(s, 9.33, my + 0.08, 0.72, 0.24, "智能体 " + aid, 7.9, INK2, True)
        chip(s, 10.15, my + 0.14, 0.92, 0.24, "记录 " + rec, BLUE_SOFT if rec != "0" else PANEL2, BLUE if rec != "0" else FAINT, 6.5)
        chip(s, 11.13, my + 0.14, 0.92, 0.24, "缓存 " + cache, CYAN_SOFT if cache != "0" else PANEL2, CYAN if cache != "0" else FAINT, 6.5)
        text(s, 12.10, my + 0.17, 0.34, 0.20, "›", 10, FAINT, True, PP_ALIGN.CENTER)
        my += 0.59
    text(s, 9.01, cy + 3.46, 3.52, 0.38, "整类：清空 / 删除     单条：逐条删除", 7.4, MUTED, True, PP_ALIGN.CENTER)
    chip(s, 9.01, cy + 3.90, 1.05, 0.27, "长期记录", BLUE_SOFT, BLUE, 6.8)
    chip(s, 10.14, cy + 3.90, 1.05, 0.27, "短期缓存", CYAN_SOFT, CYAN, 6.8)
    chip(s, 11.27, cy + 3.90, 1.26, 0.27, "目录/文件", AMBER_SOFT, AMBER, 6.8)

    # 底部闭环
    fy = 6.18
    text(s, 0.55, fy - 0.03, 3.2, 0.24, "一次管理操作的生命周期", 8.8, MUTED, True)
    steps = [
        ("读取", "加载真实文件", BLUE_SOFT, BLUE),
        ("确认", "展示影响范围", AMBER_SOFT, AMBER),
        ("写入", "原子替换落盘", GREEN_SOFT, GREEN),
        ("回读", "刷新页面状态", CYAN_SOFT, CYAN),
        ("回归", "结果与文件一致", RED_SOFT, RED),
    ]
    bx = 0.55
    for i, (top, bottom, fill, color) in enumerate(steps):
        rect(s, bx, fy + 0.28, 2.10, 0.62, fill, None, 0.10)
        text(s, bx, fy + 0.34, 2.10, 0.23, top, 8.6, color, True, PP_ALIGN.CENTER)
        text(s, bx, fy + 0.57, 2.10, 0.18, bottom, 6.4, MUTED, False, PP_ALIGN.CENTER)
        bx += 2.10
        if i < len(steps) - 1:
            arrow(s, bx + 0.06, fy + 0.50, 0.22, 0.16, FAINT)
            bx += 0.34
    text(s, 12.35, 7.15, 0.55, 0.18, "2 / 2", 6.5, FAINT, False, PP_ALIGN.RIGHT)


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide_one(prs)
    slide_two(prs)
    prs.save(str(OUT))
    print(str(OUT))


if __name__ == "__main__":
    main()
