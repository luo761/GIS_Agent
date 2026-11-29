"""生成一页半左右的图文周报。"""
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = Path(__file__).resolve().parent
OUT = BASE / "weekly_report_20261121_层次框架版.docx"
FIG1 = BASE / "images" / "fig1_frontend_framework.png"
FIG2 = BASE / "images" / "fig2_admin_page_structure.png"

INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x64, 0x74, 0x8B)
BLUE = RGBColor(0x1E, 0x3A, 0x8A)
ACCENT = RGBColor(0x25, 0x63, 0xEB)
GREEN = RGBColor(0x05, 0x96, 0x69)


def set_run(run, name="宋体", size=10.5, bold=False, color=INK):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def para(text="", *, style=None, size=10.5, color=INK, bold=False, name="宋体",
         before=0, after=3, line=1.32, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    p.alignment = align
    if indent:
        pf.first_line_indent = Pt(21)
    if text:
        run = p.add_run(text)
        set_run(run, name, size, bold, color)
    return p


def rich_para(parts, *, before=0, after=4, line=1.34, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    p.alignment = align
    if indent:
        pf.first_line_indent = Pt(21)
    for value, bold, color, size in parts:
        run = p.add_run(value)
        set_run(run, "宋体", size, bold, color)
    return p


def heading(text, num=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(9)
    pf.space_after = Pt(4)
    pf.keep_with_next = True
    if num:
        run = p.add_run(num)
        set_run(run, "微软雅黑", 12, True, ACCENT)
    run = p.add_run(text)
    set_run(run, "微软雅黑", 12, True, BLUE)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "7")
    bottom.set(qn("w:space"), "2")
    bottom.set(qn("w:color"), "B9CAE6")
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(9)
    run = p.add_run(text)
    set_run(run, "宋体", 8.5, False, MUTED)


def figure(path, width_cm, cap):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run()
    run.add_picture(str(path), width=Cm(width_cm))
    caption(cap)


def bullet(lead, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Pt(21)
    pf.first_line_indent = Pt(-10.5)
    pf.space_before = Pt(0)
    pf.space_after = Pt(3)
    pf.line_spacing = 1.32
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r1 = p.add_run("· ")
    set_run(r1, "宋体", 10.5, True, ACCENT)
    r2 = p.add_run(lead)
    set_run(r2, "宋体", 10.5, True, INK)
    r3 = p.add_run(text)
    set_run(r3, "宋体", 10.5, False, INK)
    return p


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
    set_run(run, "宋体", 8.5, False, MUTED)


doc = Document()

# ---------- 页面与默认样式 ----------
section = doc.sections[0]
section.page_width = Cm(21.0)
section.page_height = Cm(29.7)
section.top_margin = Cm(1.55)
section.bottom_margin = Cm(1.45)
section.left_margin = Cm(2.15)
section.right_margin = Cm(2.15)
section.header_distance = Cm(0.8)
section.footer_distance = Cm(0.7)

normal = doc.styles["Normal"]
normal.font.name = "宋体"
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
normal.font.size = Pt(10.5)
normal.paragraph_format.line_spacing = 1.32

# ---------- 页眉 ----------
header = section.header
hp = header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = hp.add_run("GIS 多智能体任务架构  ·  周报")
set_run(r, "微软雅黑", 8, False, MUTED)

# ---------- 标题 ----------
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(1)
r = p.add_run("前端控制台与系统管理页开发")
set_run(r, "微软雅黑", 19, True, INK)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(6)
r = p.add_run("周报  /  2026.11.16 — 2026.11.21")
set_run(r, "微软雅黑", 9, False, ACCENT)

meta = doc.add_paragraph()
meta.paragraph_format.space_before = Pt(0)
meta.paragraph_format.space_after = Pt(8)
r = meta.add_run("项目：GIS 多智能体任务架构        本周重点：Web 控制台前端 / 管理功能联调")
set_run(r, "宋体", 8.8, False, MUTED)
# 细分隔线
pPr = meta._p.get_or_add_pPr()
pBdr = OxmlElement("w:pBdr")
bottom = OxmlElement("w:bottom")
bottom.set(qn("w:val"), "single")
bottom.set(qn("w:sz"), "8")
bottom.set(qn("w:space"), "5")
bottom.set(qn("w:color"), "C9D6EC")
pBdr.append(bottom)
pPr.append(pBdr)

# ---------- 导语 ----------
rich_para([
    ("本周主要在做 Web 控制台的前端页面，重点是把能力向量、路由参数和智能体记忆从“只能看文件”变成“可以在页面上操作”。", False, INK, 10.5),
    ("页面已经能正常启动、操作和刷新，本地服务下可以直接管理项目真实数据。", False, INK, 10.5),
], after=6)

# ---------- 一、本周完成 ----------
heading("本周完成", "一、")
rich_para([
    ("1. 把前端框架搭稳。", True, INK, 10.5),
    ("继续用现有的零依赖单页结构，以 hash 路由组织页面，左侧分组导航、顶部统一工具栏、主区卡片化展示；补上系统管理入口，和总览、任务台、记忆库保持一致的交互方式。", False, INK, 10.5),
], after=3)
rich_para([
    ("2. 把管理页做出来。", True, INK, 10.5),
    ("三类常用操作收在一个页面：能力向量表支持一键恢复 0.500；路由容差 tie_epsilon 支持 0–1 范围编辑并写回 YAML；记忆空间按智能体拆分长期记录和短期缓存，支持整类清空/删除，也支持逐条删除指定记录或缓存步骤。", False, INK, 10.5),
], after=3)
rich_para([
    ("3. 联调和收尾。", True, INK, 10.5),
    ("统一长期记录目录为 record/，迁移已有 17 条记录；修正缓存分组渲染导致步骤和删除按钮不显示的问题；处理 start.bat 中文编码导致的命令解析错位。", False, INK, 10.5),
], after=4)

# ---------- 二、界面框架 ----------
heading("界面框架", "二、")
para("整体按自顶向下分成五层：最上面是使用场景，往下依次是页面视图、交互与状态、接口服务、数据文件。页面视图负责布局和渲染，交互层统一维护全局状态并发送 /api/* 请求，服务层处理路由与文件读写，数据层落 JSON、YAML 和 memory。前端不直接拼接文件路径，层与层之间只通过约定接口传递数据。", after=2)
figure(FIG1, 14.2, "图 1  前端层次框架与数据调用关系")

# ---------- 三、系统管理页结构 ----------
heading("系统管理页结构", "三、")
para("系统管理页把操作分成三块：能力向量表负责整体复位，路由容差负责参数管理，记忆空间负责个体数据清理。三块都遵循“读取—确认—写入—回读”的流程，结果以服务端回读为准。", after=2)
figure(FIG2, 11.4, "图 2  系统管理页信息架构与操作闭环")

# ---------- 四、问题与处理 ----------
heading("问题与处理", "四、")
para("这周遇到的问题主要有三个：长期记录目录命名不统一，已统一为 record/ 并迁移数据；缓存分组生成后未参与渲染，已改为按分组渲染；start.bat 混用中文和 chcp 导致命令错位，已改为纯 ASCII 并验证启动。", after=4)

# ---------- 五、下周计划 ----------
heading("下周计划", "五、")
bullet("操作留痕：", "给能力重置、参数修改和记忆删除补充操作日志，能追溯时间、对象和结果。")
bullet("异常与验证：", "补齐写入失败、文件缺失等提示，并把管理操作接入真实运行流程验证。")

# ---------- 六、小结 ----------
heading("小结", "六、")
para("这周前端从“看数据”走到了“管数据”。下一步不再扩页面，重点补操作留痕、异常处理和真实链路验证。", after=10)

# ---------- 页脚 ----------
footer = section.footer
fp = footer.paragraphs[0]
add_page_number(fp)

doc.save(str(OUT))
print(str(OUT))
