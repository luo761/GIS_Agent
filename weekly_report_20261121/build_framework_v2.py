"""周报图 1：四层、自顶向下的前端层次框架图（大字号版）。"""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches

from build_weekly_ppt import (
    AMBER, AMBER_SOFT, BLUE, BLUE_SOFT, CYAN, CYAN_SOFT, FAINT, GREEN,
    GREEN_SOFT, INK, INK2, LINE, MUTED, PANEL, PANEL2, PURPLE, RED, RED_SOFT,
    new_slide, rect, rich_text, slide_two, text,
)

OUT = Path(__file__).resolve().parent / "weekly_report_20261121_ppt.pptx"
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
WHITE_SOFT = RGBColor(0xEB, 0xF5, 0xFF)
SOFT = {BLUE: BLUE_SOFT, CYAN: CYAN_SOFT, GREEN: GREEN_SOFT, AMBER: AMBER_SOFT, PURPLE: BLUE_SOFT}

LAYERS = [
    {
        "tag": "L1", "name": "入口层", "sub": "用户与场景", "color": BLUE,
        "items": [
            ("总览 / 任务台", "入口与执行"),
            ("执行流 / 能力进化", "过程与能力"),
            ("技能库 / 知识库", "知识资产"),
            ("记忆库", "长期 / 短期"),
            ("评测报告 / 系统管理", "质量与管理"),
        ],
    },
    {
        "tag": "L2", "name": "交互层", "sub": "页面与状态", "color": CYAN,
        "items": [
            ("hash 路由", "页面切换"),
            ("页面视图", "views/*.js"),
            ("全局状态 / API", "GIS.state / core.js"),
            ("图表与反馈", "Canvas / Toast / Confirm"),
        ],
    },
    {
        "tag": "L3", "name": "服务层", "sub": "本地服务", "color": AMBER,
        "items": [
            ("REST API", "app.py  /api/*"),
            ("静态资源", "HTML / JS / CSS"),
            ("演示引擎", "demo_engine.py"),
        ],
    },
    {
        "tag": "L4", "name": "数据层", "sub": "文件与落盘", "color": GREEN,
        "items": [
            ("能力向量", "agent_capabilities.json"),
            ("路由配置", "agents_capability.yaml"),
            ("记忆文件", "record/ + cache.json"),
            ("经验与报告", "experience / reports"),
        ],
    },
]


def down_arrow(s, x, y, w=0.22, h=0.16):
    shp = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = FAINT
    shp.line.fill.background()


def draw(s):
    text(s, 0.55, 0.24, 10.8, 0.46, "GIS 多智能体控制台 · 前端层次框架", 27, INK, True)
    rich_text(s, 0.58, 0.74, 11.7, 0.30, [
        ("自顶向下", BLUE, True),
        ("   /   入口层  →  交互层  →  服务层  →  数据层", MUTED, False),
    ], 11)
    text(s, 10.85, 0.75, 1.95, 0.26, "上层调用下层，不跨层读写文件", 8.4, FAINT, False, PP_ALIGN.RIGHT)

    top, h, gap = 1.34, 1.13, 0.20
    x, w = 0.55, 12.23
    label_w = 1.70
    for idx, layer in enumerate(LAYERS):
        y = top + idx * (h + gap)
        rect(s, x, y, w, h, PANEL, LINE, 0.045)
        rect(s, x, y, label_w, h, layer["color"], None, 0.045)
        text(s, x + 0.14, y + 0.12, 0.55, 0.22, layer["tag"], 9, WHITE, True)
        text(s, x + 0.14, y + 0.36, 1.30, 0.30, layer["name"], 15, WHITE, True)
        text(s, x + 0.14, y + 0.71, 1.30, 0.22, layer["sub"], 8.5, WHITE_SOFT)

        items = layer["items"]
        n = len(items)
        content_x = x + label_w + 0.26
        content_w = w - label_w - 0.52
        gapx = 0.18
        bw = (content_w - (n - 1) * gapx) / n
        by = y + 0.20
        for i, (title, sub) in enumerate(items):
            bx = content_x + i * (bw + gapx)
            rect(s, bx, by, bw, 0.70, SOFT[layer["color"]], None, 0.10)
            text(s, bx, by + 0.10, bw, 0.25, title, 10.5, layer["color"], True, PP_ALIGN.CENTER)
            text(s, bx, by + 0.41, bw, 0.20, sub, 8.3, MUTED, False, PP_ALIGN.CENTER)

        if idx < len(LAYERS) - 1:
            down_arrow(s, x + w / 2 - 0.11, y + h + 0.015)

    text(s, 0.58, 6.82, 11.7, 0.24,
         "入口层只负责发起操作，交互层统一发请求，服务层校验并落盘，数据层保存可回读的状态。",
         8.2, INK2)
    text(s, 12.35, 7.15, 0.55, 0.18, "1 / 2", 6.5, FAINT, False, PP_ALIGN.RIGHT)


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    s1 = new_slide(prs)
    draw(s1)
    slide_two(prs)
    prs.save(str(OUT))
    print(str(OUT))


if __name__ == "__main__":
    main()
