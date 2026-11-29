"""项目文档配图：总体模块、五阶段流水线、能力进化、数据文件、Web 模块、版本流程。"""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

OUT = Path(__file__).resolve().parent / "project_documentation_diagrams.pptx"

BG = RGBColor(0xF4, 0xF7, 0xFB)
INK = RGBColor(0x0F, 0x17, 0x2A)
INK2 = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
FAINT = RGBColor(0x94, 0xA3, 0xB8)
LINE = RGBColor(0xDC, 0xE4, 0xF0)
PANEL = RGBColor(0xFF, 0xFF, 0xFF)
PANEL2 = RGBColor(0xF8, 0xFA, 0xFD)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
WHITE_SOFT = RGBColor(0xEB, 0xF5, 0xFF)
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
PURPLE_SOFT = RGBColor(0xED, 0xE9, 0xFE)

FONT = "Microsoft YaHei"


def set_font(run, size=10, color=INK, bold=False):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rpr = run._r.get_or_add_rPr()
    ea = rpr.find(qn("a:ea"))
    if ea is None:
        ea = rpr.makeelement(qn("a:ea"), {})
        rpr.append(ea)
    ea.set("typeface", FONT)


def rect(s, x, y, w, h, fill=PANEL, line=None, radius=0.08, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    shp = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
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


def text(s, x, y, w, h, value, size=10, color=INK, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Pt(2)
    tf.margin_top = Pt(1)
    tf.margin_right = Pt(2)
    tf.margin_bottom = Pt(1)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = spacing
    run = p.add_run()
    run.text = value
    set_font(run, size, color, bold)
    return box


def rich_text(s, x, y, w, h, parts, size=10, align=PP_ALIGN.LEFT,
              anchor=MSO_ANCHOR.TOP, spacing=1.05):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Pt(2)
    tf.margin_top = Pt(1)
    tf.margin_right = Pt(2)
    tf.margin_bottom = Pt(1)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = spacing
    for value, color, bold in parts:
        run = p.add_run()
        run.text = value
        set_font(run, size, color, bold)
    return box


def chip(s, x, y, w, h, label, fill, color, size=8, bold=True):
    rect(s, x, y, w, h, fill, None, 0.20)
    text(s, x, y + 0.01, w, h - 0.01, label, size, color, bold, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)


def arrow(s, x, y, w=0.25, h=0.17, color=FAINT, direction="right"):
    shape = {
        "right": MSO_SHAPE.RIGHT_ARROW,
        "left": MSO_SHAPE.LEFT_ARROW,
        "down": MSO_SHAPE.DOWN_ARROW,
    }[direction]
    shp = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    return shp


def new_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG
    bar = s_rect(slide, 0, 0, 13.333, 0.06, BLUE)
    return slide


def s_rect(slide, x, y, w, h, color):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    return shp


def title(s, value, subtitle_parts):
    text(s, 0.55, 0.24, 11.7, 0.46, value, 25, INK, True)
    rich_text(s, 0.58, 0.73, 11.8, 0.30, subtitle_parts, 10.2)


def footer(s, value):
    text(s, 0.58, 6.98, 11.4, 0.22, value, 7.2, INK2)


def page_num(s, n):
    text(s, 12.35, 7.15, 0.55, 0.18, f"{n} / 7", 6.5, FAINT, False, PP_ALIGN.RIGHT)


# ---------------------------------------------------------------- slide 1
LAYERS = [
    ("接入层", "用户入口与命令", BLUE, [
        ("CLI", "main.py / 单次问答"),
        ("Web 控制台", "web/ / 页面与 API"),
        ("评测脚本", "scripts/ + benchmark/"),
    ]),
    ("编排层", "状态与流程", CYAN, [
        ("LangGraph 主图", "pipeline_graph.py"),
        ("共享状态", "PipelineState / SubTask"),
        ("五阶段", "understand → evaluate"),
        ("失败重规划", "replan ≤ 2"),
    ]),
    ("能力与知识层", "路由、记忆、经验、安全", GREEN, [
        ("智能体", "registry / store / router"),
        ("知识检索", "schema / skill / cosine"),
        ("专属记忆", "AgentMemory"),
        ("共享经验", "ExperiencePool"),
        ("安全闸门", "security/ 合法性 + 权限"),
    ]),
    ("执行与工具层", "模型、算子、图表", AMBER, [
        ("LLM 客户端", "llm_client.py"),
        ("工具注册", "tool_registry.py"),
        ("PostGIS 工具", "postgis_tools.py"),
        ("能力图", "capability_radar_chart.py"),
    ]),
    ("数据与配置层", "文件与持久化", PURPLE, [
        ("配置", "config/*.yaml / settings.py"),
        ("运行期数据", "data/*.json"),
        ("记忆目录", "memory/record + cache"),
        ("评测与演示", "reports/ / web/data/"),
    ]),
]


def slide_one(s):
    title(s, "GIS 多智能体任务架构 · 总体模块地图", [
        ("按职责分层", BLUE, True),
        ("   /   接入 → 编排 → 能力知识 → 执行工具 → 数据配置", MUTED, False),
    ])
    top, h, gap = 1.30, 1.02, 0.10
    x, w = 0.55, 12.23
    label_w = 1.55
    for idx, (name, sub, color, items) in enumerate(LAYERS):
        y = top + idx * (h + gap)
        rect(s, x, y, w, h, PANEL, LINE, 0.04)
        rect(s, x, y, label_w, h, color, None, 0.04)
        text(s, x + 0.13, y + 0.18, 1.25, 0.28, name, 11.2, WHITE, True)
        text(s, x + 0.13, y + 0.50, 1.25, 0.22, sub, 7.2, WHITE_SOFT, False)
        n = len(items)
        content_x = x + label_w + 0.22
        content_w = w - label_w - 0.44
        gapx = 0.16
        bw = (content_w - (n - 1) * gapx) / n
        by = y + 0.18
        soft = {BLUE: BLUE_SOFT, CYAN: CYAN_SOFT, GREEN: GREEN_SOFT, AMBER: AMBER_SOFT, PURPLE: PURPLE_SOFT}[color]
        for i, (t1, t2) in enumerate(items):
            bx = content_x + i * (bw + gapx)
            rect(s, bx, by, bw, 0.64, soft, None, 0.10)
            text(s, bx, by + 0.07, bw, 0.24, t1, 8.5, color, True, PP_ALIGN.CENTER)
            text(s, bx, by + 0.32, bw, 0.22, t2, 6.9, MUTED, False, PP_ALIGN.CENTER)
        if idx < len(LAYERS) - 1:
            arrow(s, x + w / 2 - 0.11, y + h + 0.005, 0.22, 0.09, FAINT, "down")
    footer(s, "模块边界按目录组织；纵向箭头表示上层依赖下层，真实链路与本地演示共用同一套能力/记忆语义。")
    page_num(s, 1)


# ---------------------------------------------------------------- slide 2
STAGES = [
    ("01", "Understand", "领域识别\n合法性判定 / 权限", "领域 / 合法性\n相关表结构 / skill", BLUE, BLUE_SOFT),
    ("02", "Decompose", "问题专业化\n拆分与路由", "子任务\n能力维度 / 智能体", CYAN, CYAN_SOFT),
    ("03", "Plan", "经验 + 记忆\n生成 DAG", "计划 nodes / edges\n短期缓存", GREEN, GREEN_SOFT),
    ("04", "Execute", "权限校验\nReAct 执行", "工具轨迹\n子任务结果", AMBER, AMBER_SOFT),
    ("05", "Evaluate", "判分 / 复盘\n能力进化", "能力事件\n经验 / 最终答案", PURPLE, PURPLE_SOFT),
]


def slide_two(s):
    title(s, "五阶段流水线 · 状态、产物与回溯", [
        ("一次任务", BLUE, True),
        ("   /   Understand → Decompose → Plan → Execute → Evaluate →（失败）Plan", MUTED, False),
    ])
    y = 1.42
    h = 1.60
    w = 2.25
    gap = 0.22
    x0 = 0.60
    for i, (num, name, action, output, color, soft) in enumerate(STAGES):
        x = x0 + i * (w + gap)
        rect(s, x, y, w, h, PANEL, LINE, 0.05)
        chip(s, x + 0.12, y + 0.12, 0.42, 0.24, num, color, WHITE, 7.5)
        text(s, x + 0.60, y + 0.11, w - 0.66, 0.26, name, 10.2, color, True)
        text(s, x + 0.14, y + 0.52, w - 0.26, 0.50, action, 8.0, INK2, True, spacing=1.1)
        rect(s, x + 0.12, y + 1.05, w - 0.24, 0.42, soft, None, 0.08)
        text(s, x + 0.16, y + 1.08, w - 0.32, 0.36, output, 6.6, MUTED, False, PP_ALIGN.CENTER, spacing=1.05)
        if i < len(STAGES) - 1:
            arrow(s, x + w + 0.06, y + 0.72, 0.14, 0.18, FAINT)
    # PipelineState
    rect(s, 0.60, 3.45, 12.20, 1.12, PANEL, LINE, 0.04)
    text(s, 0.78, 3.56, 2.2, 0.24, "PipelineState", 11, INK, True)
    text(s, 0.78, 3.82, 2.2, 0.20, "贯穿五阶段的共享状态", 7.0, MUTED)
    chips = [
        ("is_valid", "合法性"), ("domain / task_type", "分类"), ("user_role", "权限"),
        ("subtasks[]", "子任务"), ("evaluation", "判定"), ("capability_changes[]", "能力事件"),
    ]
    cx = 3.12
    for name, desc in chips:
        wd = 1.38
        chip(s, cx, 3.58, wd, 0.36, name, PANEL2, BLUE, 6.7)
        text(s, cx, 3.97, wd, 0.18, desc, 5.8, FAINT, False, PP_ALIGN.CENTER)
        cx += wd + 0.10
    # replan band
    rect(s, 0.60, 4.92, 12.20, 0.78, RED_SOFT, None, 0.12)
    text(s, 0.82, 5.04, 2.0, 0.24, "失败回溯", 10.5, RED, True)
    text(s, 2.10, 5.00, 7.8, 0.50,
         "阶段⑤判定失败 → 回到阶段③重新规划（最多 2 次）；每次尝试都会写一次能力进化事件。",
         8.6, INK2, False, spacing=1.15)
    text(s, 10.15, 5.04, 2.30, 0.24, "Evaluate → Plan", 8.8, RED, True, PP_ALIGN.RIGHT)
    # notes
    text(s, 0.60, 5.98, 5.8, 0.60,
         "阶段① 先用规则层 + LLM 判定问题是否合法；\n不合法 → 直接结束并追问补充，合法 → 继续拆解。",
         7.6, INK2, False, spacing=1.15)
    text(s, 6.65, 5.98, 6.1, 0.60,
         "阶段③④ 按角色权限组织 DAG 并校验工具调用；阶段⑤ 是能力进化与经验入库的唯一入口。",
         7.6, INK2, False, spacing=1.15)
    footer(s, "状态字段见 pipeline_state.py；节点函数返回字段更新字典，由图统一写回 PipelineState。")
    page_num(s, 2)


# ---------------------------------------------------------------- slide 3
def slide_three(s):
    title(s, "能力进化闭环 · 从 0.5 到能力分化", [
        ("初始均衡", BLUE, True),
        ("   /   路由 → 计划执行 → 评估 → 能力更新 → 下一轮路由", MUTED, False),
    ])
    nodes = [
        ("初始状态", "四维能力 = 0.5", BLUE, BLUE_SOFT),
        ("能力路由", "均值打分 / 容差内随机", CYAN, CYAN_SOFT),
        ("计划 + 执行", "DAG / 算子 / 工具偏好", GREEN, GREEN_SOFT),
        ("结果评估", "执行 + 判分 / 定位错误", AMBER, AMBER_SOFT),
        ("能力更新", "成功上调 / 失败回落", PURPLE, PURPLE_SOFT),
    ]
    y, h, w, gap, x0 = 1.48, 1.48, 2.25, 0.22, 0.60
    for i, (name, desc, color, soft) in enumerate(nodes):
        x = x0 + i * (w + gap)
        rect(s, x, y, w, h, PANEL, LINE, 0.05)
        rect(s, x, y, w, 0.10, color, None, 0.03)
        text(s, x + 0.14, y + 0.20, w - 0.28, 0.28, name, 11.0, color, True, PP_ALIGN.CENTER)
        text(s, x + 0.14, y + 0.57, w - 0.28, 0.62, desc, 7.8, INK2, False, PP_ALIGN.CENTER, spacing=1.15)
        if i < len(nodes) - 1:
            arrow(s, x + w + 0.05, y + 0.62, 0.14, 0.18, FAINT)
    # loop back
    arrow(s, 1.0, 3.38, 10.60, 0.30, BLUE_SOFT, "left")
    text(s, 4.70, 3.22, 3.8, 0.22, "下一轮任务重新参与路由", 8.0, BLUE, True, PP_ALIGN.CENTER)
    # cards
    cards = [
        ("成功", "v ← v + g_success × (v_max − v)", GREEN_SOFT, GREEN,
         "g_success=0.10，v_max=0.99"),
        ("失败", "v ← v − g_failure × (v − v_min)", RED_SOFT, RED,
         "g_failure=0.08，v_min=0.05"),
        ("经验来源", "共享经验池 + 专属记忆 + 工具偏好", AMBER_SOFT, AMBER,
         "同类经验更新，不重复新增"),
    ]
    cx = 0.60
    for name, formula, soft, color, note in cards:
        rect(s, cx, 4.48, 3.92, 1.12, soft, None, 0.08)
        text(s, cx + 0.16, 4.60, 1.0, 0.25, name, 9.2, color, True)
        text(s, cx + 0.16, 4.88, 3.60, 0.30, formula, 7.6, INK2, True)
        text(s, cx + 0.16, 5.22, 3.60, 0.22, note, 6.8, MUTED, False)
        cx += 4.14
    text(s, 0.60, 5.90, 12.0, 0.42,
         "能力只通过阶段⑤的成败经验变化；每次更新只作用于该子任务声明的能力维度，其余维度保持不变。",
         8.0, INK2, False)
    footer(s, "数据落点：data/agent_capabilities.json；历史帧会驱动 data/capability_vector_chart.html 回放。")
    page_num(s, 3)


# ---------------------------------------------------------------- slide 4
ROWS = [
    ("CapabilityStore", "data/agent_capabilities.json", "运行期写", "能力向量 / 统计 / 工具偏好 / 历史", "真实运行", BLUE, BLUE_SOFT),
    ("ExperiencePool", "data/experience.json", "阶段⑤写", "成功范例 / 失败教训 / hits", "真实运行", GREEN, GREEN_SOFT),
    ("AgentMemory", "data/memory/<agent>/record + cache", "任务结束写", "长期记录 / 短期步骤缓存", "真实 / 演示", CYAN, CYAN_SOFT),
    ("Benchmark", "reports/dev20/*.json", "评测产出", "逐题结果 / 汇总 / 能力快照", "评测", AMBER, AMBER_SOFT),
    ("Web data_source", "web/data/demo_state / runs / snapshot", "演示写", "演示能力 / 运行记录 / 静态快照", "仅 web/data", PURPLE, PURPLE_SOFT),
    ("Visualization", "data/capability_vector_chart.*", "图表产物", "HTML 回放 / PNG 快照", "生成物", RED, RED_SOFT),
]


def slide_four(s):
    title(s, "数据与文件地图 · 谁写、写到哪里、什么时候写", [
        ("真实数据与演示数据分离", GREEN, True),
        ("   /   业务模块只写自己的文件；Web 演示只写 web/data", MUTED, False),
    ])
    # headers
    for x, w, label, color in ((0.60, 3.05, "生产模块", BLUE), (4.00, 5.25, "文件 / 目录", CYAN), (9.60, 3.15, "生命周期与内容", AMBER)):
        rect(s, x, 1.28, w, 0.38, color, None, 0.06)
        text(s, x, 1.34, w, 0.26, label, 9.2, WHITE, True, PP_ALIGN.CENTER)
    y0, rh, gap = 1.80, 0.69, 0.10
    for i, (module, path, mode, desc, scope, color, soft) in enumerate(ROWS):
        y = y0 + i * (rh + gap)
        rect(s, 0.60, y, 3.05, rh, soft, None, 0.08)
        text(s, 0.75, y + 0.10, 2.75, 0.24, module, 8.8, color, True)
        text(s, 0.75, y + 0.37, 2.75, 0.20, "写 / 更新", 6.4, MUTED, False)
        arrow(s, 3.75, y + 0.24, 0.16, 0.17, FAINT)
        rect(s, 4.00, y, 5.25, rh, PANEL, LINE, 0.06)
        text(s, 4.16, y + 0.11, 4.95, 0.22, path, 7.6, INK2, True)
        text(s, 4.16, y + 0.38, 4.95, 0.19, desc, 6.4, MUTED, False)
        chip(s, 9.60, y + 0.17, 1.10, 0.30, mode, soft, color, 7.0)
        text(s, 10.82, y + 0.24, 1.95, 0.22, scope, 7.0, MUTED, False)
    text(s, 0.60, 6.72, 12.0, 0.30,
         "路径规范：真实运行写 data/；Web 演示写 web/data/；评测写 reports/dev20/；配置只读 config/。",
         7.8, INK2, False)
    footer(s, "新增模块时先确定文件归属和写入时机，再改 data_source / 文档中的文件地图。")
    page_num(s, 4)


# ---------------------------------------------------------------- slide 5
def slide_five(s):
    title(s, "Web 控制台模块图 · 页面、接口与数据", [
        ("零依赖单页应用", BLUE, True),
        ("   /   9 个页面 + 本地 REST API + 真实/演示记忆隔离 + 角色权限", MUTED, False),
    ])
    # pages layer
    rect(s, 0.55, 1.29, 12.23, 1.20, PANEL, LINE, 0.04)
    rect(s, 0.55, 1.29, 1.45, 1.20, BLUE, None, 0.04)
    text(s, 0.68, 1.46, 1.20, 0.28, "页面层", 12, WHITE, True)
    text(s, 0.68, 1.78, 1.20, 0.20, "9 个视图", 7.0, WHITE_SOFT)
    pages = ["总览", "任务台", "执行流", "能力进化", "技能库", "知识库", "记忆库", "评测报告", "系统管理"]
    px = 2.22
    for i, page in enumerate(pages):
        wd = 1.08
        chip(s, px, 1.53, wd, 0.30, page, BLUE_SOFT, BLUE, 6.7)
        px += wd + 0.09
    text(s, 2.22, 1.94, 9.8, 0.30, "hash 路由 / 统一 Sidebar + Topbar / 主区卡片 / Canvas 图表", 7.0, MUTED, False)
    # interaction
    rect(s, 0.55, 2.70, 12.23, 0.92, PANEL, LINE, 0.04)
    rect(s, 0.55, 2.70, 1.45, 0.92, CYAN, None, 0.04)
    text(s, 0.68, 2.82, 1.20, 0.26, "交互层", 12, WHITE, True)
    text(s, 0.68, 3.10, 1.20, 0.18, "状态 / API", 7.0, WHITE_SOFT)
    items = [
        ("GIS.state", "全局状态"), ("core.js", "API / Toast / Confirm"),
        ("charts.js / flow.js", "Canvas / 执行流"), ("主题 / 快照", "明暗主题 / 静态兜底"),
    ]
    ix = 2.22
    for i, (n, d) in enumerate(items):
        wd = 2.48
        rect(s, ix, 2.84, wd, 0.62, CYAN_SOFT, None, 0.08)
        text(s, ix, 2.90, wd, 0.22, n, 8.5, CYAN, True, PP_ALIGN.CENTER)
        text(s, ix, 3.13, wd, 0.18, d, 6.4, MUTED, False, PP_ALIGN.CENTER)
        ix += wd + 0.13
    # service
    rect(s, 0.55, 3.85, 12.23, 0.92, PANEL, LINE, 0.04)
    rect(s, 0.55, 3.85, 1.45, 0.92, AMBER, None, 0.04)
    text(s, 0.68, 3.97, 1.20, 0.26, "服务层", 12, WHITE, True)
    text(s, 0.68, 4.25, 1.20, 0.18, "本地 REST", 7.0, WHITE_SOFT)
    svc = [
        ("app.py", "/api/* / 静态资源"), ("data_source.py", "读写 / 校验 / 快照"),
        ("demo_engine.py", "五阶段演示"), ("yaml_lite.py", "零依赖 YAML 解析"),
    ]
    ix = 2.22
    for n, d in svc:
        wd = 2.48
        rect(s, ix, 3.99, wd, 0.62, AMBER_SOFT, None, 0.08)
        text(s, ix, 4.05, wd, 0.22, n, 8.5, AMBER, True, PP_ALIGN.CENTER)
        text(s, ix, 4.28, wd, 0.18, d, 6.4, MUTED, False, PP_ALIGN.CENTER)
        ix += wd + 0.13
    # data
    rect(s, 0.55, 5.00, 12.23, 1.03, PANEL, LINE, 0.04)
    rect(s, 0.55, 5.00, 1.45, 1.03, GREEN, None, 0.04)
    text(s, 0.68, 5.14, 1.20, 0.26, "数据层", 12, WHITE, True)
    text(s, 0.68, 5.44, 1.20, 0.18, "真实 / 演示", 7.0, WHITE_SOFT)
    data_items = [
        ("data/", "能力 / 真实记忆 / 经验 / 权限审计 / 报告", GREEN_SOFT, GREEN),
        ("web/data/", "demo_state / demo_runs / demo memory / snapshot", PURPLE_SOFT, PURPLE),
        ("config/", "领域与合法性规则 / user_permissions.yaml", AMBER_SOFT, AMBER),
    ]
    dx = 2.22
    for name, desc, soft, color in data_items:
        wd = 3.35
        rect(s, dx, 5.17, wd, 0.68, soft, None, 0.08)
        text(s, dx + 0.12, 5.23, wd - 0.24, 0.24, name, 9.0, color, True)
        text(s, dx + 0.12, 5.49, wd - 0.24, 0.20, desc, 6.3, MUTED, False)
        dx += wd + 0.14
    text(s, 0.60, 6.35, 12.0, 0.30,
         "边界：页面不直接拼文件路径；真实记忆 data/memory 与演示记忆 web/data/memory 目录隔离。",
         7.8, INK2, False)
    footer(s, "系统管理页直接操作真实能力/配置/记忆；演示页只写 web/data。")
    page_num(s, 5)


# ---------------------------------------------------------------- slide 6
def slide_six(s):
    title(s, "版本更新与文档维护 · 可重复执行的更新流程", [
        ("文档与代码同版本", BLUE, True),
        ("   /   变更 → 测试 → 图表 → 文档 → 版本记录 → 发布", MUTED, False),
    ])
    steps = [
        ("01", "变更识别", "需求 / 缺陷 / 重构", BLUE, BLUE_SOFT),
        ("02", "模块修改", "按目录定位影响面", CYAN, CYAN_SOFT),
        ("03", "回归测试", "pytest + 手动页面", GREEN, GREEN_SOFT),
        ("04", "图表更新", "重跑 PPT → PNG", AMBER, AMBER_SOFT),
        ("05", "文档更新", "模块表 / 接口 / 数据", PURPLE, PURPLE_SOFT),
        ("06", "版本记录", "version.json + 修订表", RED, RED_SOFT),
    ]
    w, gap, x0, y = 1.83, 0.25, 0.60, 1.55
    for i, (num, name, desc, color, soft) in enumerate(steps):
        x = x0 + i * (w + gap)
        rect(s, x, y, w, 1.15, PANEL, LINE, 0.05)
        chip(s, x + 0.12, y + 0.12, 0.40, 0.24, num, color, WHITE, 7.0)
        text(s, x + 0.13, y + 0.44, w - 0.26, 0.26, name, 8.8, color, True, PP_ALIGN.CENTER)
        text(s, x + 0.13, y + 0.74, w - 0.26, 0.30, desc, 6.4, MUTED, False, PP_ALIGN.CENTER, spacing=1.1)
        if i < len(steps) - 1:
            arrow(s, x + w + 0.04, y + 0.46, 0.15, 0.17, FAINT)
    # version card
    rect(s, 0.60, 3.15, 5.95, 2.10, PANEL, LINE, 0.05)
    text(s, 0.78, 3.28, 3.0, 0.26, "version.json 建议字段", 10.2, INK, True)
    fields = [
        ("doc_version", "v1.0"),
        ("code_snapshot", "2026-11-25"),
        ("updated_at", "2026-11-25"),
        ("change_summary", "本次变更摘要"),
        ("figures", "图号 / 文件 / 生成脚本"),
    ]
    fy = 3.65
    for key, val in fields:
        text(s, 0.80, fy, 1.45, 0.22, key, 7.0, BLUE, True)
        text(s, 2.22, fy, 4.10, 0.22, val, 7.0, MUTED, False)
        fy += 0.28
    # checklist
    rect(s, 6.78, 3.15, 5.95, 2.10, PANEL, LINE, 0.05)
    text(s, 6.96, 3.28, 3.2, 0.26, "每次发布前检查", 10.2, INK, True)
    checks = [
        ("功能", "新增/变更模块是否有入口、配置和错误处理"),
        ("数据", "真实 data/ 与演示 web/data/ 是否隔离"),
        ("文档", "模块表、接口表、数据地图是否同步"),
        ("图表", "PPT → PNG → Word 是否全部重生成"),
    ]
    cy = 3.64
    for tag, desc in checks:
        chip(s, 6.96, cy, 0.62, 0.24, tag, GREEN_SOFT, GREEN, 6.5)
        text(s, 7.68, cy - 0.01, 4.75, 0.30, desc, 7.0, INK2, False)
        cy += 0.36
    text(s, 0.60, 5.62, 12.0, 0.46,
         "原则：先改版本记录，再改代码和文档；图表、Word 均由脚本重生成，避免手工截图和版本错位。",
         8.2, INK2, False, spacing=1.15)
    footer(s, "配套文件：project_documentation/version.json、build_diagrams.py、build_document.py。")
    page_num(s, 6)


# ---------------------------------------------------------------- slide 7
def slide_seven(s):
    title(s, "安全闸门 · 问题不合法与用户权限表", [
        ("不合法即中止", RED, True),
        ("   /   越权即拦截   /   两道防线都不新增流水线阶段", MUTED, False),
    ])

    # ---------------- 左：问题合法性
    rect(s, 0.55, 1.28, 6.05, 5.30, PANEL, LINE, 0.04)
    text(s, 0.75, 1.40, 5.6, 0.26, "问题合法性门禁", 11.2, INK, True)
    text(s, 0.75, 1.66, 5.6, 0.20, "阶段① 内的判定，不新增节点", 7.0, MUTED)

    rect(s, 0.78, 2.00, 2.10, 0.62, BLUE_SOFT, None, 0.10)
    text(s, 0.78, 2.10, 2.10, 0.24, "用户问题", 8.6, BLUE, True, PP_ALIGN.CENTER)
    text(s, 0.78, 2.34, 2.10, 0.20, "口语化输入", 6.2, MUTED, False, PP_ALIGN.CENTER)

    arrow(s, 2.95, 2.24, 0.22, 0.16, FAINT)

    rect(s, 3.24, 1.92, 3.14, 0.78, GREEN_SOFT, None, 0.08)
    text(s, 3.34, 2.00, 2.94, 0.24, "① 合法性判定", 9.0, GREEN, True, PP_ALIGN.CENTER)
    text(s, 3.34, 2.24, 2.94, 0.20, "规则层 + LLM（同一次调用）", 6.6, INK2, False, PP_ALIGN.CENTER)
    text(s, 3.34, 2.44, 2.94, 0.20, "domain=invalid / is_valid=false", 6.2, MUTED, False, PP_ALIGN.CENTER)

    # 合法分支
    rect(s, 0.78, 3.02, 5.60, 0.50, BLUE_SOFT, None, 0.12)
    text(s, 0.94, 3.12, 5.30, 0.30, "合法 → 继续 ② 拆解 → ③ 规划 → ④ 执行 → ⑤ 评估",
         7.6, BLUE, True)
    arrow(s, 3.10, 2.74, 0.16, 0.22, BLUE, "down")

    # 不合法分支
    rect(s, 1.10, 3.74, 4.95, 0.60, RED_SOFT, None, 0.10)
    text(s, 1.24, 3.82, 4.70, 0.24, "不合法 → 立即结束本次执行", 8.8, RED, True)
    text(s, 1.24, 4.06, 4.70, 0.20, "不拆解 / 不规划 / 不执行 / 不写能力经验", 6.5, INK2, False)
    arrow(s, 3.34, 3.56, 0.16, 0.14, RED, "down")

    rect(s, 1.10, 4.58, 4.95, 0.58, AMBER_SOFT, None, 0.10)
    text(s, 1.24, 4.66, 4.70, 0.22, "返回追问：分析对象 / 空间范围 / 筛选条件 / 输出指标 / 时间口径",
         7.2, AMBER, True)
    text(s, 1.24, 4.88, 4.70, 0.18, "附原问题、不合法原因与补充方式", 6.2, MUTED, False)
    arrow(s, 1.24, 5.20, 0.18, 0.32, FAINT, "down")

    rect(s, 1.10, 5.54, 3.10, 0.44, PANEL2, None, 0.12)
    text(s, 1.10, 5.61, 3.10, 0.28, "用户补充信息 → 重新提交", 7.2, INK2, True, PP_ALIGN.CENTER)
    arrow(s, 4.42, 5.61, 0.60, 0.18, FAINT, "left")
    text(s, 4.30, 5.86, 2.10, 0.20, "回到阶段① 重跑", 6.4, MUTED, False, PP_ALIGN.CENTER)

    # ---------------- 右：用户权限表
    rect(s, 6.72, 1.28, 6.06, 5.30, PANEL, LINE, 0.04)
    text(s, 6.92, 1.40, 5.6, 0.26, "用户权限表", 11.2, INK, True)
    text(s, 6.92, 1.66, 5.6, 0.20, "config/user_permissions.yaml · 未登记的表 fail-closed", 6.8, MUTED)

    cols = [("数据表", 1.62, INK), ("管理员", 0.86, BLUE), ("分析员", 0.86, CYAN),
            ("运维", 0.86, GREEN), ("访客", 0.86, AMBER)]
    x = 6.92
    for label, width, color in cols:
        rect(s, x, 1.98, width - 0.04, 0.34, PANEL2, None, 0.06)
        text(s, x, 2.04, width - 0.04, 0.22, label, 7.4, color, True, PP_ALIGN.CENTER)
        x += width

    rows = [
        ("construction_areas 施工区", ["查增改删", "查增改", "查", "查"]),
        ("gas_devices 燃气设备", ["查增改删", "查增改", "查改", "查"]),
        ("gas_pipelines 燃气管线", ["查增改删", "查增改", "查改", "查"]),
        ("import_batches 导入批次", ["查增改删", "查", "查", "—"]),
    ]
    role_colors = [BLUE, CYAN, GREEN, AMBER]
    for row_index, (name, cells) in enumerate(rows):
        y = 2.40 + row_index * 0.44
        if row_index % 2 == 1:
            rect(s, 6.92, y, 5.72, 0.40, PANEL2, None, 0.04)
        text(s, 7.00, y + 0.09, 1.55, 0.24, name, 6.6, INK2, True)
        for col_index, value in enumerate(cells):
            color = role_colors[col_index] if value != "—" else FAINT
            text(s, 8.52 + col_index * 0.86, y + 0.08, 0.82, 0.24, value, 6.8, color, True, PP_ALIGN.CENTER)

    text(s, 7.00, 4.24, 5.5, 0.20, "查=SELECT  增=INSERT  改=UPDATE  删=DELETE", 6.2, MUTED)

    # 三道防线
    text(s, 6.92, 4.62, 5.4, 0.22, "三道防线", 8.4, INK, True)
    defenses = [
        ("① 表结构注入", "只注入有查询权限的表", BLUE, BLUE_SOFT),
        ("② 工具执行前", "按 layer_name 校验", GREEN, GREEN_SOFT),
        ("③ Web 演示", "同规则过滤与拦截", AMBER, AMBER_SOFT),
    ]
    dx = 6.92
    for name, desc, color, soft in defenses:
        rect(s, dx, 4.92, 1.80, 0.72, soft, None, 0.08)
        text(s, dx, 4.99, 1.80, 0.22, name, 7.2, color, True, PP_ALIGN.CENTER)
        text(s, dx, 5.23, 1.80, 0.32, desc, 5.8, MUTED, False, PP_ALIGN.CENTER, spacing=1.1)
        dx += 1.90

    rect(s, 6.92, 5.78, 5.72, 0.56, RED_SOFT, None, 0.10)
    text(s, 7.06, 5.85, 5.44, 0.22, "越权不执行 SQL：回填错误 + 写审计", 7.2, RED, True)
    text(s, 7.06, 6.06, 5.44, 0.18, "data/permission_audit.jsonl（拒绝事件优先保留，默认 500 条）",
         5.9, INK2, False)

    footer(s, "实现：security/question_guard.py、security/permissions.py；配置：domains_taxonomy.yaml、user_permissions.yaml。")
    page_num(s, 7)


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    for fn in (slide_one, slide_two, slide_three, slide_four, slide_five, slide_six, slide_seven):
        fn(new_slide(prs))
    prs.save(str(OUT))
    print(str(OUT))


if __name__ == "__main__":
    main()
