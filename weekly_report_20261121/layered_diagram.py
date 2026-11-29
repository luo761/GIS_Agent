"""重绘周报图 1：自顶向下的前端层次框架图。"""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches

from build_weekly_ppt import (
    AMBER, AMBER_SOFT, BG, BLUE, BLUE_SOFT, CYAN, CYAN_SOFT, FAINT, GREEN,
    GREEN_SOFT, INK, INK2, LINE, MUTED, PANEL, PANEL2, PURPLE, RED, RED_SOFT,
    chip, new_slide, rect, rich_text, slide_two, text,
)

OUT = Path(__file__).resolve().parent / "weekly_report_20261121_ppt.pptx"
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
WHITE_SOFT = RGBColor(0xEB, 0xF5, 0xFF)

LAYERS = [
    {
        "tag": "L1",
        "name": "表现层",
        "sub": "使用场景",
        "color": BLUE,
        "items": [
            ("总览", "能力全景"), ("任务台", "提问与运行"), ("执行流", "过程回放"),
            ("能力进化", "向量变化"), ("技能库", "skill / 算子"), ("知识库", "表结构与领域"),
            ("记忆库", "记录 / 缓存"), ("评测报告", "dev20"), ("系统管理", "真实文件操作"),
        ],
    },
    {
        "tag": "L2",
        "name": "视图层",
        "sub": "页面与路由",
        "color": CYAN,
        "items": [
            ("app.js", "hash 路由 / 导航"),
            ("views/*.js", "页面视图"),
            ("Sidebar + Topbar", "统一布局"),
            ("charts.js / flow.js", "Canvas 图表"),
        ],
    },
    {
        "tag": "L3",
        "name": "交互层",
        "sub": "状态与 API",
        "color": GREEN,
        "items": [
            ("GIS.state", "全局状态"),
            ("core.js", "API 请求封装"),
            ("Toast / Confirm / Drawer", "交互反馈"),
            ("主题 / 静态快照", "显示兜底"),
        ],
    },
    {
        "tag": "L4",
        "name": "服务层",
        "sub": "REST / 静态资源",
        "color": AMBER,
        "items": [
            ("app.py", "REST /api/*"),
            ("静态资源服务", "HTML / JS / CSS"),
            ("demo_engine.py", "本地演示引擎"),
            ("127.0.0.1", "本地端口"),
        ],
    },
    {
        "tag": "L5",
        "name": "数据层",
        "sub": "文件与落盘",
        "color": PURPLE,
        "items": [
            ("data_source.py", "读写 / 校验"),
            ("agent_capabilities.json", "能力向量"),
            ("agents_capability.yaml", "路由参数"),
            ("memory/record + cache", "长期 / 短期"),
            ("experience / reports", "经验 / 评测"),
        ],
    },
]


def down_arrow(s, x, y, w=0.18, h=0.12):
    shp = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = FAINT
    shp.line.fill.background()
    return shp


def draw_layered(s):
    text(s, 0.55, 0.24, 10.8, 0.46, "GIS 多智能体控制台 · 前端层次框架", 26, INK, True)
    rich_text(s, 0.58, 0.73, 11.8, 0.30, [
        ("自顶向下", BLUE, True),
        ("   /   表现层  →  视图层  →  交互层  →  服务层  →  数据层", MUTED, False),
    ], 10.5)
    text(s, 10.95, 0.73, 1.85, 0.26, "界面不直接操作磁盘", 8.2, FAINT, False, PP_ALIGN.RIGHT)

    top, height, gap = 1.28, 0.95, 0.15
    x, width = 0.55, 12.23
    label_w = 1.45
    for idx, layer in enumerate(LAYERS):
        y = top + idx * (height + gap)
        rect(s, x, y, width, height, PANEL, LINE, 0.045)
        # 左侧层标签
        rect(s, x, y, label_w, height, layer["color"], None, 0.045)
        text(s, x + 0.13, y + 0.12, 0.50, 0.22, layer["tag"], 7.6, WHITE, True)
        text(s, x + 0.13, y + 0.34, 1.15, 0.26, layer["name"], 11.5, WHITE, True)
        text(s, x + 0.13, y + 0.62, 1.15, 0.20, layer["sub"], 6.8, WHITE_SOFT, False)

        items = layer["items"]
        content_x = x + label_w + 0.22
        content_w = width - label_w - 0.44
        n = len(items)
        if n == 9:
            bw, bh = 1.06, 0.48
            gapx = (content_w - n * bw) / (n - 1)
            by = y + 0.24
            for i, (title, sub) in enumerate(items):
                bx = content_x + i * (bw + gapx)
                fill = BLUE_SOFT if i < 8 else RED_SOFT
                color = BLUE if i < 8 else RED
                rect(s, bx, by, bw, bh, fill, None, 0.12)
                text(s, bx, by + 0.06, bw, 0.20, title, 7.1, color, True, PP_ALIGN.CENTER)
                text(s, bx, by + 0.26, bw, 0.16, sub, 5.8, MUTED, False, PP_ALIGN.CENTER)
        else:
            gapx = 0.15
            bw = (content_w - (n - 1) * gapx) / n
            by = y + 0.20
            for i, (title, sub) in enumerate(items):
                bx = content_x + i * (bw + gapx)
                soft = {
                    BLUE: BLUE_SOFT, CYAN: CYAN_SOFT, GREEN: GREEN_SOFT,
                    AMBER: AMBER_SOFT, PURPLE: BLUE_SOFT,
                }[layer["color"]]
                rect(s, bx, by, bw, 0.55, soft, None, 0.10)
                text(s, bx, by + 0.08, bw, 0.20, title, 7.4, layer["color"], True, PP_ALIGN.CENTER)
                text(s, bx, by + 0.30, bw, 0.17, sub, 6.0, MUTED, False, PP_ALIGN.CENTER)

        if idx < len(LAYERS) - 1:
            down_arrow(s, x + width / 2 - 0.09, y + height + 0.018)

    text(s, 0.58, 6.77, 11.6, 0.24,
         "层次之间只通过约定接口传递数据：视图层负责渲染，交互层统一发请求，服务层校验并落盘。",
         7.4, INK2)
    text(s, 12.35, 7.15, 0.55, 0.18, "1 / 2", 6.5, FAINT, False, PP_ALIGN.RIGHT)


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    s1 = new_slide(prs)
    draw_layered(s1)
    slide_two(prs)
    prs.save(str(OUT))
    print(str(OUT))


if __name__ == "__main__":
    main()
