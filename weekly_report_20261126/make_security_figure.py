"""周报配图：安全模块结构（问题不合法判定 + 用户权限双防线）。

纯结构图，无标题/页脚/装饰，供 DOCX 插入使用。
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = Path(__file__).resolve().parent / "images"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

INK = "#1F2937"
MUTED = "#64748B"
BLUE = "#1E3A8A"
ACCENT = "#2563EB"
GREEN = "#047857"
RED = "#B91C1C"
SOFT_BLUE = "#F5F8FE"
SOFT_RED = "#FEF2F2"
LINE = "#94A3B8"
EDGE_BLUE = "#C7D7F2"
EDGE_RED = "#FCA5A5"


def box(ax, x, y, w, h, title, sub="", face="#FFFFFF", edge=EDGE_BLUE,
        title_color=INK, sub_color=MUTED, title_size=9.4, sub_size=8.0, lw=1.1):
    ax.add_patch(FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.004,rounding_size=0.012",
        linewidth=lw, edgecolor=edge, facecolor=face, zorder=3,
    ))
    if sub:
        ax.text(x, y + h * 0.19, title, ha="center", va="center",
                fontsize=title_size, color=title_color, zorder=4)
        ax.text(x, y - h * 0.22, sub, ha="center", va="center",
                fontsize=sub_size, color=sub_color, zorder=4)
    else:
        ax.text(x, y, title, ha="center", va="center",
                fontsize=title_size, color=title_color, zorder=4, linespacing=1.35)


def arrow(ax, p1, p2, color=ACCENT, lw=1.2):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=9,
                                 linewidth=lw, color=color, zorder=2))


fig, ax = plt.subplots(figsize=(11.4, 5.3), dpi=220)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.axis("off")

# ============ 上：问题不合法 ============
ax.text(0.012, 0.965, "① 问题不合法", fontsize=9.8, color=BLUE, fontweight="bold")
ax.text(0.148, 0.965, "domain = invalid", fontsize=8.2, color=RED, family="Consolas")

Y_TOP = 0.80
W, GAP = 0.166, 0.022
conditions = [
    ("空 / 过短 / 过长", ""),
    ("过泛 · 无业务锚点", ""),
    ("超越用户权限", "（增 / 删 / 改 / 查）"),
    ("提示词注入风险", ""),
    ("LLM 细粒度缺口识别", ""),
]
xs = [0.028 + W / 2 + i * (W + GAP) for i in range(len(conditions))]
for idx, (x, (title, sub)) in enumerate(zip(xs, conditions)):
    size = 8.5 if idx == 4 else 9.4
    box(ax, x, Y_TOP, W, 0.15, title, sub, SOFT_BLUE, EDGE_BLUE, title_size=size)

# 汇流
bus_y = 0.685
for x in xs:
    ax.plot([x, x], [Y_TOP - 0.075, bus_y], color=LINE, lw=0.9, zorder=1)
ax.plot([xs[0], xs[-1]], [bus_y, bus_y], color=LINE, lw=0.9, zorder=1)
mid = (xs[0] + xs[-1]) / 2
arrow(ax, (mid, bus_y), (mid, bus_y - 0.055), RED, lw=1.3)

box(ax, mid, 0.565, 0.32, 0.078, "中止执行 · 不产生子任务", "", "#FFFFFF", EDGE_RED, RED, lw=1.3)
ax.text(mid, 0.475, "追问窗口 ≤ 3 轮，补充信息后回到阶段① 重新判定",
        ha="center", va="center", fontsize=8.2, color=RED)

# ============ 下：用户权限双防线 ============
ax.text(0.012, 0.395, "② 用户权限双防线", fontsize=9.8, color=BLUE, fontweight="bold")
ax.text(0.172, 0.395, "config/user_permissions.yaml", fontsize=8.2, color=MUTED, family="Consolas")

Y_BOT = 0.245
LW_, RW_ = 0.44, 0.44
lx, rx = 0.028 + LW_ / 2, 0.972 - RW_ / 2
box(ax, lx, Y_BOT, LW_, 0.17, "防线 ① 表注入阶段",
    "只注入当前角色有权限的表，无权表不进上下文", "#FFFFFF", EDGE_BLUE, title_size=9.2, sub_size=7.8)
box(ax, rx, Y_BOT, RW_, 0.17, "防线 ② 算子调用前审计",
    "按操作类型（增 / 删 / 改 / 查）校验，拒绝即回填原因", "#FFFFFF", EDGE_BLUE, title_size=9.2, sub_size=7.8)

bus2 = 0.132
for x in (lx, rx):
    ax.plot([x, x], [Y_BOT - 0.085, bus2], color=LINE, lw=0.9, zorder=1)
ax.plot([lx, rx], [bus2, bus2], color=LINE, lw=0.9, zorder=1)
mid2 = (lx + rx) / 2
arrow(ax, (mid2, bus2), (mid2, bus2 - 0.05), RED, lw=1.3)

ax.text(mid2, 0.038, "越权请求拦截 · 写入审计日志", ha="center", va="center",
        fontsize=8.6, color=RED, fontweight="bold")

fig.savefig(OUT / "fig3_security_module.png", bbox_inches="tight",
            facecolor="white", pad_inches=0.16)
plt.close(fig)
print(OUT / "fig3_security_module.png")
