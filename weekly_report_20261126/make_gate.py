"""图 1：问题合法性门禁与五阶段短路（重排版）。"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

BASE = Path(__file__).resolve().parent
OUT = BASE / "images"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

INK = "#1F2937"
MUTED = "#64748B"
BLUE = "#1E3A8A"
ACCENT = "#2563EB"
GREEN = "#047857"
RED = "#B91C1C"
AMBER = "#B45309"
SOFT_BLUE = "#EFF4FD"
SOFT_RED = "#FEF2F2"
SOFT_AMBER = "#FFFBEB"
LINE = "#94A3B8"


def box(ax, x, y, w, h, title, sub="", face="#FFFFFF", edge=LINE, title_color=INK,
        sub_color=MUTED, title_size=10.4, sub_size=8.5, lw=1.2):
    ax.add_patch(FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.006,rounding_size=0.018",
        linewidth=lw, edgecolor=edge, facecolor=face, zorder=3,
    ))
    if sub:
        ax.text(x, y + h * 0.17, title, ha="center", va="center",
                fontsize=title_size, color=title_color, fontweight="bold", zorder=4)
        ax.text(x, y - h * 0.20, sub, ha="center", va="center",
                fontsize=sub_size, color=sub_color, zorder=4, linespacing=1.35)
    else:
        ax.text(x, y, title, ha="center", va="center",
                fontsize=title_size, color=title_color, fontweight="bold", zorder=4)


def arrow(ax, p1, p2, color=LINE, lw=1.4):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=11,
                                 linewidth=lw, color=color, zorder=2))


fig, ax = plt.subplots(figsize=(11.6, 4.3), dpi=200)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.axis("off")

# 主链
Y = 0.70
box(ax, 0.085, Y, 0.135, 0.145, "用户问题", "口语化输入", SOFT_BLUE, "#C7D7F2")
box(ax, 0.265, Y, 0.175, 0.20, "阶段① 合法性判定", "规则层 ∩ LLM 取更严格",
    "#FFFFFF", ACCENT, BLUE, lw=1.6)

stages = [("② 拆解", "子任务"), ("③ 规划", "路由 / 计划"),
          ("④ 执行", "工具调用"), ("⑤ 评估", "能力进化")]
xs = [0.455, 0.595, 0.735, 0.875]
for x, (t, s) in zip(xs, stages):
    box(ax, x, Y, 0.112, 0.155, t, s, SOFT_BLUE, "#C7D7F2", title_size=10)

arrow(ax, (0.153, Y), (0.176, Y), ACCENT)
arrow(ax, (0.353, Y), (0.398, Y), ACCENT)
for a, b in [(0.512, 0.538), (0.652, 0.678), (0.792, 0.818)]:
    arrow(ax, (a, Y), (b, Y), ACCENT)

ax.text(0.375, 0.815, "合法：进入五阶段", ha="center", va="bottom",
        fontsize=8.6, color=GREEN, fontweight="bold")

# 不合法分支
YB = 0.30
box(ax, 0.265, YB, 0.175, 0.18, "问题不合法", "domain = invalid",
    SOFT_RED, "#FCA5A5", RED, lw=1.5)
arrow(ax, (0.265, Y - 0.10), (0.265, YB + 0.09), RED, lw=1.6)
ax.text(0.274, 0.50, "命中拦截", ha="left", va="center", fontsize=8.6, color=RED)

box(ax, 0.505, YB, 0.20, 0.17, "中止本次执行", "不拆解 · 不规划 · 不查库",
    "#FFFFFF", "#FCA5A5", RED)
arrow(ax, (0.353, YB), (0.404, YB), RED)

box(ax, 0.775, YB, 0.29, 0.18, "五类槽位追问", "对象 / 范围 / 条件 / 指标 / 时间",
    SOFT_AMBER, "#FCD34D", AMBER)
arrow(ax, (0.605, YB), (0.629, YB), AMBER)

ax.text(0.775, 0.155, "用户补充信息后重新提交，从阶段① 重新判定（最多 3 轮）",
        ha="center", va="center", fontsize=8.6, color=GREEN, fontweight="bold")
ax.add_patch(FancyArrowPatch((0.775, YB - 0.09), (0.775, 0.185),
                             arrowstyle="-|>", mutation_scale=10,
                             linewidth=1.2, color=GREEN, zorder=2))

ax.text(0.5, 0.055,
        "规则层负责兜底（空泛、越权、注入、超长），LLM 负责细粒度槽位识别；两者取更严格结果，模型不可用时判定仍然生效。",
        ha="center", va="center", fontsize=8.4, color=MUTED)

fig.savefig(OUT / "fig1_security_gate.png", bbox_inches="tight", facecolor="white")
plt.close(fig)
print(OUT / "fig1_security_gate.png")
