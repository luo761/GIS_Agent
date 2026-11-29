"""生成 2026.11.23—11.26 周报（DOCX）。"""
import os
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = Path(__file__).resolve().parent
OUT = Path(os.getenv("WEEKLY_OUT", str(BASE / "weekly_report_20261126.docx")))
FIG1 = BASE / "images" / "fig1_security_gate.png"
FIG2 = BASE / "images" / "fig2_permission_matrix.png"
FIG3 = BASE / "images" / "fig3_security_module.png"

INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x64, 0x74, 0x8B)
BLUE = RGBColor(0x1E, 0x3A, 0x8A)
ACCENT = RGBColor(0x25, 0x63, 0xEB)

doc = Document()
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


def set_run(run, name="宋体", size=10.5, bold=False, color=INK):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def para(text="", *, size=10.5, color=INK, bold=False, name="宋体",
         before=0, after=3, line=1.32, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    p.alignment = align
    if indent:
        pf.first_line_indent = Pt(21)
    if text:
        set_run(p.add_run(text), name, size, bold, color)
    return p


def rich_para(parts, *, before=0, after=3, line=1.32, indent=True):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent:
        pf.first_line_indent = Pt(21)
    for value, bold, color, size in parts:
        set_run(p.add_run(value), "宋体", size, bold, color)
    return p


def heading(text, num=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(9)
    pf.space_after = Pt(4)
    pf.keep_with_next = True
    if num:
        set_run(p.add_run(num), "微软雅黑", 12, True, ACCENT)
    set_run(p.add_run(text), "微软雅黑", 12, True, BLUE)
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
    set_run(p.add_run(text), "宋体", 8.5, False, MUTED)


def figure(path, width_cm, cap):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_together = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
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
    set_run(p.add_run("· "), "宋体", 10.5, True, ACCENT)
    set_run(p.add_run(lead), "宋体", 10.5, True, INK)
    set_run(p.add_run(text), "宋体", 10.5, False, INK)
    return p


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    fld = OxmlElement("w:fldChar")
    fld.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(fld)
    run._r.append(instr)
    run._r.append(end)
    set_run(run, "宋体", 8.5, False, MUTED)


# ---------- 页眉 ----------
hp = section.header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
set_run(hp.add_run("GIS 多智能体任务架构  ·  周报"), "微软雅黑", 8, False, MUTED)

# ---------- 标题 ----------
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(1)
set_run(p.add_run("问题合法性门禁与用户权限体系"), "微软雅黑", 19, True, INK)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(6)
set_run(p.add_run("周报  /  2026.11.23 — 2026.11.26"), "微软雅黑", 9, False, ACCENT)

meta = doc.add_paragraph()
meta.paragraph_format.space_before = Pt(0)
meta.paragraph_format.space_after = Pt(8)
set_run(meta.add_run("项目：GIS 多智能体任务架构        本周重点：问题不合法门禁 / 用户权限 / 记忆精简 / 项目自包含"),
        "宋体", 8.8, False, MUTED)
pBdr = OxmlElement("w:pBdr")
bottom = OxmlElement("w:bottom")
bottom.set(qn("w:val"), "single")
bottom.set(qn("w:sz"), "8")
bottom.set(qn("w:space"), "5")
bottom.set(qn("w:color"), "C9D6EC")
pBdr.append(bottom)
meta._p.get_or_add_pPr().append(pBdr)

# ---------- 导语 ----------
rich_para([
    ("上周把控制台从“看数据”做成了“管数据”，这周补的是它背后的", False, INK, 10.5),
    ("安全边界", True, INK, 10.5),
    ("：问题不合法时不再硬跑五个阶段，而是中止并追问缺失信息；每个角色能看哪些表、能做哪些操作，从散落在代码里的判断收成一张可配置的权限表，并在检索、执行、Web 三处强制生效。同时把记忆接口收敛到两个入口，项目做成自带工具集与题集的自包含形态。", False, INK, 10.5),
], after=6)

# ---------- 一、本周完成 ----------
heading("本周完成", "一、")
rich_para([
    ("1. 问题合法性门禁。", True, INK, 10.5),
    ("阶段① 增加“问题不合法”领域（domain=invalid），规则层与 LLM 取更严格者：空泛、越权、提示注入、超长直接拦下，细粒度缺口由模型识别。命中即中止——不产生子任务、不规划、不查库，只按对象 / 范围 / 条件 / 指标 / 时间五类槽位生成追问，最多 3 轮，补充后从阶段① 重新开始。Web 任务台同步做了「补充信息后重跑」卡片：五个槽位各一个输入框，缺失项标红，填写后一键把补充说明追加到原问题并重跑。",
     False, INK, 10.5),
], after=3)
rich_para([
    ("2. 用户权限体系。", True, INK, 10.5),
    ("config/user_permissions.yaml 定义 4 个角色（管理员 / 分析员 / 运维员 / 访客）× 18 张表 × 4 种操作（查询 / 新增 / 修改 / 删除），未登记的表默认拒绝；工具调用按 tool_actions 映射操作、按参数定位表；检索注入表结构前先按角色过滤；越权事件写入 data/permission_audit.jsonl，只追加、拒绝事件不参与裁剪。",
     False, INK, 10.5),
], after=3)
rich_para([
    ("3. 记忆模块精简。", True, INK, 10.5),
    ("短期缓存只保留 cache_step（纯写入、加入即 FIFO、返回条目），长期记录只保留 record_task（内联容量淘汰、校验 outcome 取值），删掉 push_step / push_cache / recent / _evict_records 等兼容层，390 行改动净减 66 行；阶段③④ 的调用同步改完，行为不变但入口唯一。",
     False, INK, 10.5),
], after=3)
rich_para([
    ("4. 项目自包含与相对路径。", True, INK, 10.5),
    ("PostGIS 工具集内置到 tools/app_development，dev20 题集移入 data/benchmarks，建表脚本归到 sql/，新增 .env.example；settings 里 POSTGIS_TOOLKIT_ROOT 与 BENCHMARK_DIR 改为相对项目根解析，并在加载处加兜底，项目整体拷贝到别处也能直接跑。",
     False, INK, 10.5),
], after=3)
rich_para([
    ("5. 文档与回归。", True, INK, 10.5),
    ("项目文档升到 v1.1.3，补安全章节、部署自检清单（8 项检查）与修订记录，修掉整页空白和目录断行；pytest 65 项全部通过，工具集 10 个算子、dev20 20 道题加载正常。",
     False, INK, 10.5),
], after=4)

# ---------- 二、安全门禁 ----------
heading("安全门禁链路", "二、")
para("判定放在阶段①，不新增流水线阶段。规则层先行，负责兜底；LLM 在同一次调用里做领域识别和槽位识别。两者取更严格的结果，所以模型不可用时安全判定依然生效。判定不合法时链路在① 处短路，后面的拆解、规划、执行都不会发生。", after=2)
figure(FIG1, 14.8, "图 1  问题合法性门禁与五阶段短路")
para("安全模块其实是两组并行门禁：上面是问题不合法的五类判定（空、过泛、越权、注入、模型细粒度），命中即中止；下面是权限两道防线（表注入过滤、算子调用前审计），拒绝即留痕。", after=2)
figure(FIG3, 13.0, "图 2  安全模块结构：五类判定条件与两道权限防线")

# ---------- 三、权限矩阵 ----------
heading("权限矩阵", "三、")
para("权限按“角色 × 表 × 操作”显式授权，不写继承、不写通配。下图是各角色在 18 张表上拿到的授权数量：管理员全量；分析员可查全部、可新增修改但不可删除；运维员只做查询和设备 / 管线状态修改；访客只能查公开业务表，内部表（导入批次、测试样例）一条都不给。", after=2)
figure(FIG2, 9.8, "图 3  角色 × 操作授权矩阵（未列出即拒绝）")
rich_para([
    ("三处强制点。", True, INK, 10.5),
    ("表结构注入前按角色过滤，模型看不到无权表；工具执行前按算子映射操作、按参数取表名校验，越权直接抛 PermissionDenied 且不执行；Web 演示端复用同一张权限表，页面上的权限矩阵与实际判定同源。",
     False, INK, 10.5),
], after=4)

# ---------- 四、问题与处理 ----------
heading("问题与处理", "四、")
para("这周踩的坑大多来自“路径和配置漂移”，逐个收口：", after=2)
bullet("工具集路径失效：", "旧的 GIS_Agent 外部目录删掉后，导入即报 FileNotFoundError。改为相对 BASE_DIR 的 tools/app_development，并在加载函数里加同目录兜底。")
bullet("API Key 缺失：", "ChatDeepSeek 初始化就要求 DEEPSEEK_API_KEY，项目里只有 .env.example。补 .env 并写进文档的环境变量示例，避免下次换机器再踩。")
bullet("配置名拼写：", "AGENT_MEMORY_CACEH_TOP_K 把 CACHE 拼错，render_memory 抛 AttributeError。统一改名，全项目检索确认只此一处。")
bullet("题集路径同类问题：", "BENCHMARK_DIR 仍指向已删除的外部目录，dev20 加载失败。改指 data/benchmarks 并加兜底，20 题可正常加载。")
bullet("文档排版：", "add_page_break 在页尾多出一个空段落，产生整页空白。改为标题 page_break_before，目录改双列，21 页无空白页。")

# ---------- 五、下周计划 ----------
heading("下周计划", "五、")
bullet("写入侧权限：", "把 insert / update / delete 类工具接入真实写库，审计日志支持回放与按角色导出。")
bullet("澄清会话化：", "把单次补全升级为多轮会话上下文，记住已确认的槽位，只追问仍然缺失的部分。")
bullet("回归验证：", "权限过滤后重跑 dev20 20 题，对比准确率与拦截率，确认安全策略没有误伤正常问题。")
bullet("文档自动化：", "把图表与文档生成收成一条命令，避免版本号和正文再次漂移。")

# ---------- 六、小结 ----------
heading("小结", "六、")
para("这周系统从“能跑完”变成“知道什么时候不该跑”。门禁只在阶段① 一处判定，权限只有一张表可配，记忆只有两个入口可用；边界清楚之后，后面接真实写库和多人使用才有基础。", after=8)

add_page_number(section.footer.paragraphs[0])
doc.core_properties.title = "周报 2026.11.23—2026.11.26"
doc.save(str(OUT))
print(str(OUT))
