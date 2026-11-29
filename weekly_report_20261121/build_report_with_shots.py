"""生成带功能截图和层次框架图的周报。"""
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = Path(__file__).resolve().parent
OUT = BASE / "weekly_report_20261121_功能截图版.docx"
FIG1 = BASE / "images" / "fig1_frontend_framework.png"
SHOTS = BASE / "shots_norm"

INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x64, 0x74, 0x8B)
BLUE = RGBColor(0x1E, 0x3A, 0x8A)
ACCENT = RGBColor(0x25, 0x63, 0xEB)
FAINT = RGBColor(0x94, 0xA3, 0xB8)


def set_run(run, name="宋体", size=10.5, bold=False, color=INK):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def para(text="", *, size=10.4, color=INK, bold=False, name="宋体",
         before=0, after=3, line=1.30, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    p.alignment = align
    if indent:
        pf.first_line_indent = Pt(20.8)
    if text:
        run = p.add_run(text)
        set_run(run, name, size, bold, color)
    return p


def rich_para(parts, *, before=0, after=4, line=1.32, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    p.alignment = align
    if indent:
        pf.first_line_indent = Pt(20.8)
    for value, bold, color, size in parts:
        run = p.add_run(value)
        set_run(run, "宋体", size, bold, color)
    return p


def heading(text, num=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(8)
    pf.space_after = Pt(3)
    pf.keep_with_next = True
    if num:
        run = p.add_run(num)
        set_run(run, "微软雅黑", 11.8, True, ACCENT)
    run = p.add_run(text)
    set_run(run, "微软雅黑", 11.8, True, BLUE)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "2")
    bottom.set(qn("w:color"), "B9CAE6")
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(text)
    set_run(run, "宋体", 8.4, False, MUTED)


def figure(path, width_cm, cap):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    caption(cap)


def set_cell_border(cell, color="D9E2F0", sz="6"):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tcPr.append(borders)


def set_cell_margins(cell, top=60, bottom=60, left=50, right=50):
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for side, value in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(value))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tcPr.append(mar)


def screenshot_grid(items, image_width_cm=7.0):
    import math

    cols = 2
    rows = math.ceil(len(items) / cols)
    table = doc.add_table(rows=rows, cols=cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.allow_autofit = False
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr.append(cant)
    for col in range(cols):
        table.columns[col].width = Cm(8.25)
    for i, (name, title, desc) in enumerate(items):
        cell = table.cell(i // cols, i % cols)
        cell.width = Cm(8.25)
        set_cell_border(cell)
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(2)
        p.add_run().add_picture(str(SHOTS / f"{name}.png"), width=Cm(image_width_cm))
        cap = cell.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_before = Pt(1)
        cap.paragraph_format.space_after = Pt(1)
        r1 = cap.add_run(title)
        set_run(r1, "微软雅黑", 8.8, True, INK)
        r2 = cap.add_run("  " + desc)
        set_run(r2, "宋体", 7.8, False, MUTED)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    fldChar = OxmlElement("w:fldChar")
    fldChar.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar)
    run._r.append(instr)
    run._r.append(fldChar2)
    set_run(run, "宋体", 8.4, False, MUTED)


doc = Document()
section = doc.sections[0]
section.page_width = Cm(21.0)
section.page_height = Cm(29.7)
section.top_margin = Cm(1.65)
section.bottom_margin = Cm(1.45)
section.left_margin = Cm(2.15)
section.right_margin = Cm(2.15)
section.header_distance = Cm(0.8)
section.footer_distance = Cm(0.7)

normal = doc.styles["Normal"]
normal.font.name = "宋体"
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
normal.font.size = Pt(10.4)
normal.paragraph_format.line_spacing = 1.30

header = section.header
hp = header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = hp.add_run("GIS 多智能体任务架构  ·  周报")
set_run(r, "微软雅黑", 8, False, MUTED)

# ---------------- 标题 ----------------
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(0)
r = p.add_run("前端控制台与系统管理页开发")
set_run(r, "微软雅黑", 18.5, True, INK)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(5)
r = p.add_run("周报  /  2026.11.16 — 2026.11.21")
set_run(r, "微软雅黑", 9, False, ACCENT)

meta = doc.add_paragraph()
meta.paragraph_format.space_before = Pt(0)
meta.paragraph_format.space_after = Pt(7)
r = meta.add_run("项目：GIS 多智能体任务架构        本周重点：Web 控制台前端 / 系统管理功能")
set_run(r, "宋体", 8.6, False, MUTED)
pPr = meta._p.get_or_add_pPr()
pBdr = OxmlElement("w:pBdr")
bottom = OxmlElement("w:bottom")
bottom.set(qn("w:val"), "single")
bottom.set(qn("w:sz"), "8")
bottom.set(qn("w:space"), "5")
bottom.set(qn("w:color"), "C9D6EC")
pBdr.append(bottom)
pPr.append(pBdr)

rich_para([
    ("本周主要在做 Web 控制台的前端页面，重点是把能力向量、路由参数和智能体记忆从“只能看文件”变成“可以在页面上操作”。", False, INK, 10.4),
    ("页面已经能正常启动、操作和刷新。", False, INK, 10.4),
], after=5)

# ---------------- 一、本周完成 ----------------
heading("本周完成", "一、")
rich_para([
    ("1. 前端框架。", True, INK, 10.4),
    ("零依赖单页结构，hash 路由组织页面，左侧分组导航、顶部统一工具栏、主区卡片化展示；补上系统管理入口。", False, INK, 10.4),
], after=2)
rich_para([
    ("2. 系统管理页。", True, INK, 10.4),
    ("能力向量一键恢复 0.500；tie_epsilon 支持 0–1 编辑并写回 YAML；记忆空间按智能体管理长期记录和短期缓存，支持整类清空、删除和单条删除。", False, INK, 10.4),
], after=2)
rich_para([
    ("3. 联调收尾。", True, INK, 10.4),
    ("统一长期记录目录为 record/，迁移已有记录；修复缓存分组渲染；处理 start.bat 中文编码导致命令错位。", False, INK, 10.4),
], after=4)

# ---------------- 二、界面框架 ----------------
heading("界面框架", "二、")
para("整体按自顶向下分成四层：入口层负责发起操作，交互层负责页面和请求，服务层处理路由与文件读写，数据层保存能力、配置和记忆。层与层之间只通过约定接口传递数据，前端不直接拼接文件路径。", after=2)
figure(FIG1, 14.8, "图 1  前端四层框架与数据调用关系")

# ---------------- 三、功能页面 ----------------
heading("功能页面", "三、")
para("先看任务链路：总览给出整体状态，任务台负责输入和五阶段执行，执行流保留每次运行，能力进化把执行结果沉淀为能力向量。四个页面连起来，覆盖一次任务从发起到复盘的过程。", after=3)
screenshot_grid([
    ("overview", "总览", "能力、运行、评测一屏总览"),
    ("workbench", "任务台", "输入问题，按五阶段执行"),
    ("history", "执行流", "保存并回放每次运行"),
    ("capability", "能力进化", "看能力向量变化与历史"),
])
caption("图 2  任务执行与能力进化相关页面")

para("再看知识资产：技能库提供任务级 skill，知识库提供表结构和领域知识，记忆库保存智能体自己的长期记录与短期缓存，评测报告用固定题集检验效果。", before=5, after=3)
screenshot_grid([
    ("skills", "技能库", "任务级 skill 与算子检索"),
    ("knowledge", "知识库", "表结构、字段与领域知识"),
    ("memory_real", "记忆库", "长期记录、短期缓存与检索"),
    ("benchmark", "评测报告", "dev20 结果与逐题详情"),
])
caption("图 3  知识资产与质量相关页面")

# ---------------- 四、系统管理 ----------------
heading("系统管理", "四、")
para("系统管理页把本次开发的管理能力集中起来：能力向量整体复位、路由容差调整、记忆空间清理。危险操作统一二次确认，写入后回读刷新，页面显示以服务端结果为准。", after=3)
screenshot_grid([
    ("admin", "能力与路由", "重置能力向量、调整 tie_epsilon"),
    ("admin_memory", "记忆空间", "按智能体清空、删除或单条删除"),
], image_width_cm=7.2)
caption("图 4  系统管理页：能力/路由与记忆操作")

# ---------------- 五、问题与下一步 ----------------
heading("问题与下一步", "五、")
para("这周遇到的问题主要有三个：长期记录目录命名不统一，已统一为 record/；缓存分组生成后未参与渲染，已改为按分组渲染；start.bat 混用中文和 chcp 导致命令错位，已改为纯 ASCII 并验证启动。", after=2)
rich_para([
    ("下一步：", True, INK, 10.4),
    ("补操作日志和异常提示；把能力重置、参数修改、记忆清理接入真实运行流程，验证下一轮任务是否按预期生效。", False, INK, 10.4),
], after=4)

# ---------------- 六、小结 ----------------
heading("小结", "六、")
para("这周前端从“看数据”走到了“管数据”。页面结构、接口边界和文件落点已经稳定，后续不再扩页面，重点补留痕、异常和真实链路验证。", after=8)

footer = section.footer
fp = footer.paragraphs[0]
add_page_number(fp)

doc.save(str(OUT))
print(str(OUT))
