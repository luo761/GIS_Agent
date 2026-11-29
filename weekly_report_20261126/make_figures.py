"""生成本周周报配图：图 1 安全门禁链路，图 2 角色 × 操作权限矩阵。"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

BASE = Path(__file__).resolve().parent
OUT = BASE / "images"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

INK = "#1F2937"
INK2 = "#334155"
MUTED = "#64748B"
BLUE = "#1E3A8A"
ACCENT = "#2563EB"
GREEN = "#059669"
RED = "#B91C1C"
AMBER = "#B45309"
SOFT_BLUE = "#EFF4FD"
SOFT_GREEN = "#ECFDF5"
SOFT_RED = "#FEF2F2"
SOFT_AMBER = "#FFFBEB"
LINE = "#94A3B8"


def box(ax, x, y, w, h, title, sub="", face="#FFFFFF", edge=LINE, title_color=INK,
        sub_color=MUTED, title_size=10.5, sub_size=8.6, lw=1.2, radius=0.02):
    patch = FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle=f"round,pad=0.008,rounding_size={radius}",
        linewidth=lw, edgecolor=edge, facecolor=face, zorder=3,
    )
    ax.add_patch(patch)
    if sub:
        ax.text(x, y + h * 0.16, title, ha="center", va="center",
                fontsize=title_size, color=title_color, fontweight="bold", zorder=4)
        ax.text(x, y - h * 0.19, sub, ha="center", va="center",
                fontsize=sub_size, color=sub_color, zorder=4, linespacing=1.35)
    else:
        ax.text(x, y, title, ha="center", va="center",
                fontsize=title_size, color=title_color, fontweight="bold", zorder=4)


def arrow(ax, p1, p2, color=LINE, lw=1.3, style="-|>", rad=0.0, ls="-"):
    ax.add_patch(FancyArrowPatch(
        p1, p2, arrowstyle=style, mutation_scale=11, linewidth=lw,
        color=color, connectionstyle=f"arc3,rad={rad}", zorder=2, linestyle=ls,
    ))


def fig_matrix():
    cfg = yaml.safe_load((BASE.parent / "config" / "user_permissions.yaml").read_text(encoding="utf-8"))
    tables = cfg["tables"]
    roles = list(cfg["roles"])
    actions = list(cfg["actions"])
    total = len(tables)

    data = []
    for role in roles:
        row = []
        for action in actions:
            row.append(sum(1 for t in tables.values() if action in ((t.get("roles") or {}).get(role) or [])))
        data.append(row)

    names = {r: cfg["roles"][r]["name"] for r in roles}
    act_names = {a: cfg["actions"][a]["name"] for a in actions}

    fig, ax = plt.subplots(figsize=(6.4, 3.5), dpi=200)
    im = ax.imshow(data, cmap="Blues", vmin=0, vmax=total, aspect="auto")
    ax.set_xticks(range(len(actions)))
    ax.set_xticklabels([f"{act_names[a]}\n{a}" for a in actions], fontsize=8.4, color=INK2)
    ax.set_yticks(range(len(roles)))
    ax.set_yticklabels([f"{names[r]}  {r}" for r in roles], fontsize=8.4, color=INK2)
    ax.set_title(f"角色 × 操作授权表数（共 {total} 张表，未列出即拒绝）",
                 fontsize=9.4, color=INK, pad=9)

    for i, row in enumerate(data):
        for j, value in enumerate(row):
            color = "white" if value > total * 0.55 else INK
            ax.text(j, i, str(value), ha="center", va="center", fontsize=9.2,
                    color=color, fontweight="bold" if value else "normal")

    ax.set_xticks([x - 0.5 for x in range(1, len(actions))], minor=True)
    ax.set_yticks([y - 0.5 for y in range(1, len(roles))], minor=True)
    ax.grid(which="minor", color="white", linewidth=1.6)
    ax.tick_params(which="both", length=0)
    for spine in ax.spines.values():
        spine.set_color("#CBD5E1")

    fig.tight_layout()
    fig.savefig(OUT / "fig2_permission_matrix.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


fig_matrix()
print(OUT / "fig2_permission_matrix.png")
