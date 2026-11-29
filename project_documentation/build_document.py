"""生成《GIS 多智能体任务架构项目文档》DOCX。"""
from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = Path(__file__).resolve().parent
OUT = BASE / "project_documentation.docx"
META = json.loads((BASE / "version.json").read_text(encoding="utf-8"))
IMG = BASE / "images"

INK = RGBColor(0x1F, 0x29, 0x37)
INK2 = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
FAINT = RGBColor(0x94, 0xA3, 0xB8)
BLUE = RGBColor(0x1E, 0x3A, 0x8A)
ACCENT = RGBColor(0x25, 0x63, 0xEB)
GREEN = RGBColor(0x05, 0x96, 0x69)


def set_run(run, name="宋体", size=10.2, bold=False, color=INK):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def body(text="", *, size=10.2, color=INK, bold=False, name="宋体",
         before=0, after=4, line=1.34, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    p.alignment = align
    if indent:
        pf.first_line_indent = Pt(20.4)
    if text:
        run = p.add_run(text)
        set_run(run, name, size, bold, color)
    return p


def rich(parts, *, before=0, after=4, line=1.34, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    p.alignment = align
    if indent:
        pf.first_line_indent = Pt(20.4)
    for value, bold, color, size in parts:
        run = p.add_run(value)
        set_run(run, "宋体", size, bold, color)
    return p


def heading1(text, num=None):
    global _PENDING_PAGE_BREAK
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(12)
    pf.space_after = Pt(5)
    pf.keep_with_next = True
    if _PENDING_PAGE_BREAK:
        pf.page_break_before = True
        _PENDING_PAGE_BREAK = False
    if num:
        r = p.add_run(num)
        set_run(r, "微软雅黑", 15, True, ACCENT)
    r = p.add_run(text)
    set_run(r, "微软雅黑", 15, True, BLUE)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:space"), "3")
    bottom.set(qn("w:color"), "B9CAE6")
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p


def heading2(text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(9)
    pf.space_after = Pt(3)
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run(r, "微软雅黑", 11.8, True, INK)
    return p


def bullet(lead, text="", *, size=10.0, after=2):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Pt(18)
    pf.first_line_indent = Pt(-9)
    pf.space_before = Pt(0)
    pf.space_after = Pt(after)
    pf.line_spacing = 1.32
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run("· ")
    set_run(r, "宋体", size, True, ACCENT)
    if lead:
        r = p.add_run(lead)
        set_run(r, "宋体", size, True, INK)
    if text:
        r = p.add_run(text)
        set_run(r, "宋体", size, False, INK)
    return p


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(9)
    r = p.add_run(text)
    set_run(r, "宋体", 8.4, False, MUTED)


def figure(path, width_cm, cap):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    caption(cap)


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def cell_border(cell, color="D9E2F0", sz="4"):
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


def cell_margins(cell, top=50, bottom=50, left=60, right=60):
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for side, value in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(value))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tcPr.append(mar)


def table(headers, rows, widths, *, font_size=8.6, header_fill="1E3A8A", first_col_bold=False):
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.allow_autofit = False
    for i, w in enumerate(widths):
        tbl.columns[i].width = Cm(w)
    hdr = tbl.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.width = Cm(widths[i])
        shade(cell, header_fill)
        cell_border(cell, "1E3A8A")
        cell_margins(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        set_run(r, "微软雅黑", font_size, True, RGBColor(0xFF, 0xFF, 0xFF))
    for ridx, row in enumerate(rows):
        cells = tbl.add_row().cells
        tbl.rows[-1]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for i, val in enumerate(row):
            cell = cells[i]
            cell.width = Cm(widths[i])
            cell_border(cell)
            cell_margins(cell)
            if ridx % 2 == 1:
                shade(cell, "F8FAFD")
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(str(val))
            set_run(r, "宋体", font_size, first_col_bold and i == 0, INK)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    return tbl


def code(lines):
    for line in lines:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.05
        pf.left_indent = Pt(8)
        pPr = p._p.get_or_add_pPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "F1F5F9")
        pPr.append(shd)
        r = p.add_run(line)
        set_run(r, "Consolas", 8.2, False, RGBColor(0x33, 0x41, 0x55))
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)


_PENDING_PAGE_BREAK = False

def page_break():
    """标记下一次一级标题另起一页，避免空段落产生空白页。"""
    global _PENDING_PAGE_BREAK
    _PENDING_PAGE_BREAK = True


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    fld = OxmlElement("w:fldChar")
    fld.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld)
    run._r.append(instr)
    run._r.append(fld2)
    set_run(run, "宋体", 8.2, False, MUTED)


doc = Document()
section = doc.sections[0]
section.page_width = Cm(21.0)
section.page_height = Cm(29.7)
section.top_margin = Cm(1.8)
section.bottom_margin = Cm(1.55)
section.left_margin = Cm(2.0)
section.right_margin = Cm(2.0)
section.header_distance = Cm(0.8)
section.footer_distance = Cm(0.7)

normal = doc.styles["Normal"]
normal.font.name = "宋体"
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
normal.font.size = Pt(10.2)
normal.paragraph_format.line_spacing = 1.34

header = section.header
hp = header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = hp.add_run("GIS 多智能体任务架构  ·  项目文档")
set_run(r, "微软雅黑", 8, False, MUTED)

footer = section.footer
add_page_number(footer.paragraphs[0])

# ============================================================ 封面
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(82)
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("GIS 多智能体任务架构")
set_run(r, "微软雅黑", 27, True, INK)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(4)
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("项目技术文档  ·  分模块说明")
set_run(r, "微软雅黑", 15, False, BLUE)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(12)
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("五阶段流水线 / 能力进化 / 共享经验 / 专属记忆 / 安全闸门 / Web 控制台")
set_run(r, "宋体", 10, False, MUTED)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(120)
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("文档版本  " + META["doc_version"] + "        代码快照  " + META["code_snapshot"])
set_run(r, "微软雅黑", 9.2, False, INK2)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("生成日期  " + META["updated_at"])
set_run(r, "微软雅黑", 9.2, False, MUTED)

page_break()

# ============================================================ 文档信息 / 目录
heading1("文档信息", "0.")
table(
    ["项目", "内容"],
    [
        ("文档名称", "GIS 多智能体任务架构项目文档"),
        ("文档版本", META["doc_version"]),
        ("代码快照", META["code_snapshot"]),
        ("更新日期", META["updated_at"]),
        ("维护方式", "代码、配图 PPT、Word 文档同版本维护；脚本可重复生成"),
        ("适用范围", "项目开发、交接、部署、版本更新与模块扩展"),
    ],
    [3.2, 13.2],
    font_size=9.0,
    first_col_bold=True,
)

heading2("修订记录")
rows = [(c["version"], c["date"], c["summary"]) for c in META["changelog"]]
table(["版本", "日期", "变更摘要"], rows, [2.4, 3.2, 10.8], font_size=7.9)

heading2("阅读说明")
body("本文按“总体架构 → 模块详解 → 数据接口 → 运行部署 → 版本维护”的顺序组织。每个模块先说明职责和关键文件，再说明输入输出、关键实现和扩展点；最后给出可执行的更新流程。", after=3)
body("文中路径均相对项目根目录。图中“真实数据”指 data/ 下由真实流水线生成的数据，“演示数据”指 web/data/ 下由本地演示引擎生成的数据，两者在 Web 端通过 source 参数区分。", after=1)

heading2("目录")
toc = [
    ("1", "项目概览"), ("2", "总体架构"), ("3", "模块详解"),
    ("4", "数据、状态与接口"), ("5", "运行与部署"), ("6", "开发与版本维护"), ("7", "附录"),
]
for i in range(0, len(toc), 2):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.left_indent = Pt(4)
    pf.tab_stops.add_tab_stop(Cm(7.6))
    for j, (num, name) in enumerate(toc[i:i + 2]):
        text = f"{num}  {name}" + ("\t" if j == 0 else "")
        r = p.add_run(text)
        set_run(r, "宋体", 9.2, False, INK2)

page_break()

# ============================================================ 1 项目概览
heading1("项目概览", "1.")
heading2("1.1 项目定位")
body("这是一个面向公用事业 GIS 的多智能体任务求解架构。用户用自然语言提出问题，系统依次完成任务理解、专业精炼、任务拆分、能力路由、DAG 规划、工具执行和结果评估；执行成败会回写为智能体的能力经验，影响下一轮路由。", after=4)
body("智能体初始没有预设专长：四个智能体的四个能力维度都是 0.5，谁被选中由代码按能力向量计算，能力接近时随机抽取。专长来自“执行 → 成功/失败 → 能力更新”的累积，而不是配置里预先写好的描述。", after=4)
body("系统还内置两道安全闸门，且都不新增流水线阶段：阶段① 与领域识别同一次调用判定“问题是否合法”，不合法立即中止并追问补充信息；用户权限表按用户类别约束每张数据表的增删改查，表结构注入与工具执行都要先过权限校验。", after=4)

heading2("1.2 核心设计原则")
bullet("能力均衡起点：", "初始 C_i = [0.5, 0.5, 0.5, 0.5]，避免编号靠前就长期占据任务。")
bullet("代码路由、模型不选人：", "LLM 只负责精炼问题、拆分和标注所需能力；选哪个智能体由 capability_router 计算。")
bullet("成败驱动进化：", "只有阶段⑤的判定会改变能力值；成功向 1 增长，失败向 0 回落。")
bullet("共享经验 + 个体记忆：", "经验池跨智能体共享；AgentMemory 按智能体隔离，保留长期任务与短期步骤。")
bullet("不合法即中止：", "“问题不合法”由规则层与 LLM 共同判定，命中即不拆解、不执行、不写经验，只返回追问。")
bullet("最小权限：", "权限表逐表授权，未登记的表默认拒绝；检索、规划、执行、Web 演示四处按角色过滤。")
bullet("可回读、可演示：", "真实链路依赖 LLM / PostGIS；Web 控制台提供确定性演示引擎和静态快照，便于展示与交接。")

heading2("1.3 三种运行形态")
table(
    ["形态", "入口", "依赖", "写入范围", "适用场景"],
    [
        ("真实流水线", "python main.py \"问题\"", "LLM、LangGraph、PostGIS、内置工具集", "data/、reports/", "实际任务求解与评测"),
        ("Web 演示", "python web/server/app.py", "仅 Python 标准库；检索走真实 TF-IDF", "web/data/，可选写 data/memory", "页面演示、交互讲解"),
        ("静态快照", "直接打开 web/index.html", "无后端；读取 snapshot.js", "只读", "无服务环境浏览"),
    ],
    [2.4, 3.8, 4.4, 3.4, 2.6],
    font_size=8.2,
    first_col_bold=True,
)

heading2("1.4 技术栈")
table(
    ["层次", "技术 / 依赖", "用途"],
    [
        ("编排", "LangGraph、langchain-core", "五阶段状态图、节点编排、失败回溯"),
        ("模型", "langchain-deepseek", "领域识别、拆解、规划、执行、判分与经验压缩"),
        ("数据", "PostGIS、psycopg", "空间表结构、样例值、空间 SQL 计算"),
        ("配置", "PyYAML、python-dotenv", "YAML 配置、.env 环境变量"),
        ("可视化", "HTML/CSS/Canvas、matplotlib（可选）", "能力向量图、页面图表"),
        ("Web", "Python 标准库 http.server", "零依赖本地控制台"),
    ],
    [2.5, 6.6, 7.3],
    font_size=8.6,
)

figure(IMG / "fig1_module_map.png", 15.0, "图 1  总体模块地图：接入、编排、能力知识、执行工具、数据配置五层")

# ============================================================ 2 总体架构
heading1("总体架构", "2.")
heading2("2.1 分层职责")
body("项目按目录和职责分成五层：接入层负责命令和页面入口；编排层负责状态与流程；能力与知识层负责路由、记忆、经验、检索；执行与工具层负责模型、算子和图表；数据与配置层负责文件持久化。调用方向自上而下，数据写入则回到各自归属的文件。", after=4)

heading2("2.2 五阶段流水线")
body("pipeline_graph.py 用 StateGraph 串起五个节点。每个节点接收 PipelineState，原地加工后由 _as_updates 转成字段更新字典；阶段⑤失败且 replans <= MAX_REPLANS 时回到 plan，最多重规划 2 次。阶段① 之后还有一条条件边：is_valid=False 时直接到 END，不进入阶段②。", after=3)
table(
    ["阶段", "文件", "核心动作", "主要产物"],
    [
        ("① Understand", "stage1_understand.py", "规则+LLM 合法性判定；领域/任务类型识别；权限注入；表结构上下文；skill 检索", "is_valid、domain、task_type、permission_context、injected_context、loaded_knowledge"),
        ("② Decompose", "stage2_decompose.py", "问题专业化；拆分；标注能力维度；代码路由", "refined_question、subtasks[]、routing"),
        ("③ Plan", "stage3_plan.py", "检索共享经验与专属记忆；生成 DAG", "plan.nodes / plan.edges、短期缓存"),
        ("④ Execute", "stage4_execute.py", "权限校验；绑定工具；ReAct 多轮调用；$ref 解析", "trace、tools_used、result、status、permission_denials"),
        ("⑤ Evaluate", "stage5_evaluate.py", "执行判分；能力进化；经验入库；汇总答案", "evaluation、capability_changes、final_answer"),
    ],
    [2.6, 3.6, 6.2, 4.0],
    font_size=8.2,
    first_col_bold=True,
)
figure(IMG / "fig2_pipeline.png", 15.0, "图 2  五阶段流水线：状态、产物、合法性短路与失败回溯")

heading2("2.3 能力进化闭环")
body("能力值只在阶段⑤变化。成功时 v ← v + g_success × (v_max − v)，失败时 v ← v − g_failure × (v − v_min)，并裁剪到 [0.05, 0.99]。每次只更新该子任务声明的能力维度，其他维度保持不变；更新后立即落盘并重绘能力图。", after=3)
figure(IMG / "fig3_capability_loop.png", 15.0, "图 3  能力进化闭环：路由、执行、评估、更新与下一轮路由")

heading2("2.4 关键设计取舍")
table(
    ["设计", "原因", "代价 / 注意点"],
    [
        ("路由由代码完成", "避免模型凭编号或描述产生偏好，保证可复现", "LLM 只标注能力维度，路由逻辑要单独测试"),
        ("共享经验与专属记忆分离", "跨智能体复用共性经验，又保留个体差异", "两套检索与容量策略，需要分别维护"),
        ("状态用 dataclass", "字段明确，便于 LangGraph 更新与序列化", "新增字段要同步 _coerce_state 与文档"),
        ("真实链路 + 演示引擎并存", "没有 LLM/数据库时页面仍可演示", "两套执行结果不能混用；页面需标注来源"),
        ("合法性放在阶段①", "复用同一次领域识别调用，不增加节点与延迟", "规则层与提示词必须同源，否则口径漂移"),
        ("权限校验逐表显式授权", "未登记即拒绝，避免默认放开", "新增表要同步 user_permissions.yaml，否则查不到"),
    ],
    [4.0, 7.3, 5.2],
    font_size=8.4,
)

# ============================================================ 3 模块详解
heading1("模块详解", "3.")
body("本章按目录逐个说明模块职责、关键文件、对外接口和扩展点。模块之间的依赖关系见图 1；数据落点见图 4。", after=4)

heading2("3.1 config：配置与领域分类")
table(
    ["文件", "作用", "关键内容"],
    [
        ("config/settings.py", "全局路径、数据库、检索、记忆、评测参数", "BASE_DIR/DATA_DIR 相对解析、POSTGIS_TOOLKIT_ROOT、BENCHMARK_DIR、AGENT_MEMORY_*、RETRIEVAL_*"),
        ("config/agents_capability.yaml", "智能体初始能力、进化公式、路由容差、记忆目录", "initial_capability、routing.tie_epsilon、evolution"),
        ("config/domains_taxonomy.yaml", "领域、任务类型、合法性判定规则、任务类型→能力维度回退", "gas/water/power/general + invalid；空间计算/属性查询/统计分析/制图可视化/综合；invalid_question"),
        ("config/user_permissions.yaml", "用户权限表：角色 × 数据表 × 增删改查", "roles、principals、tables.roles、tool_actions、audit"),
    ],
    [4.5, 6.0, 5.8],
    font_size=8.4,
    first_col_bold=True,
)
body("配置读取分为两条线：真实流水线通过 config.settings、agents.agent_registry、security.permissions 读取；Web 端由 web/server/data_source.py 用 yaml_lite 解析同一批 YAML，并把 user_permissions.yaml 交给同一个 PermissionTable 校验，保证页面展示与项目配置同源。", after=3)

heading2("3.2 agents：能力向量、进化与路由")
body("agents/agent_registry.py 负责读取 YAML、给出维度、标签、初始值和进化参数；capability_store.py 负责运行期状态与落盘；capability_router.py 负责按能力向量打分和并列随机。", after=3)
table(
    ["文件", "核心接口 / 类", "职责"],
    [
        ("agent_registry.py", "agents_config / dimensions / initial_vectors / routing_cfg", "YAML 只读入口；提供维度、标签、初始能力与路由参数"),
        ("capability_store.py", "CapabilityStore.apply / reset / snapshot / refresh_chart", "能力向量、统计、工具偏好、历史事件；原子写盘并重绘能力图"),
        ("capability_router.py", "route / score_agent / RoutingDecision", "按所需维度求均值；tie_epsilon 内并列随机抽取；记录决策过程"),
    ],
    [3.5, 6.2, 7.0],
    font_size=8.4,
    first_col_bold=True,
)
body("路由公式：score(agent) = mean(capability[d] for d in required_dims)；best = max(scores)；tied = {agent | best − score <= tie_epsilon}；tied 多于 1 个时随机抽取。", after=3)

heading2("3.3 pipeline：状态、图与五个阶段")
body("pipeline_state.py 定义 SubTask 和 PipelineState。SubTask 承载子问题、能力维度、路由结果、计划、执行结果、轨迹、状态和本轮能力更新；PipelineState 承载全局问题、上下文、子任务、评估、经验与重规划次数。", after=3)
table(
    ["结构", "关键字段", "说明"],
    [
        ("PipelineState", "raw_question、domain、task_type、is_valid、user_role、refined_question、subtasks、evaluation、capability_changes、replans", "贯穿五阶段；节点函数返回字段更新字典"),
        ("合法性字段", "is_valid、invalid_reasons、missing_info、clarification、validity_source", "阶段①写入；不合法时 final_answer 即追问文本"),
        ("权限字段", "user_id、user_role、permission_context、permission_denials", "阶段①注入说明，阶段④记录越权拦截"),
        ("SubTask", "subtask_id、question、required_capabilities、assigned_agent、plan、result、trace、status、outcome", "阶段②生成，③④⑤以它为单位执行"),
        ("llm_client.py", "get_model / chat / chat_json / bind_tools / chat_with_tools", "延迟创建模型；JSON 容错解析；算子绑定"),
        ("pipeline_graph.py", "build_graph / ask / MAX_REPLANS / _after_understand", "StateGraph 编排；不合法短路到 END；失败回溯到 plan"),
    ],
    [3.4, 8.2, 5.0],
    font_size=8.1,
    first_col_bold=True,
)
body("阶段③/④ 的短期缓存统一走 memory/agent_memory.py 的 cache_step：追加一条并在加入时自动检测容量、满则弹出最旧；读取时直接使用 cache 列表。长期记录统一走 record_task，写入后立即完成容量淘汰。", after=3)

heading2("3.4 retrieval：统一 TF-IDF 余弦检索")
body("retrieval/cosine_similarity.py 是项目唯一的相似度实现。中文按“单字 + 相邻二字”切分，英文/数字按词切分，去停用字；计算 TF-IDF 后做 L2 归一化，检索时用点积得到余弦相似度。", after=3)
table(
    ["接口", "输入", "输出", "使用方"],
    [
        ("tokenize", "文本", "词项列表", "TfidfIndex"),
        ("TfidfIndex.search", "查询文本、top_k、min_score", "[(score, doc_pos)]", "表结构、skill、经验、记忆"),
        ("cut_relative", "命中列表、比例", "按最高分相对截断后的命中", "四个检索点统一过滤"),
    ],
    [3.8, 4.6, 4.2, 4.0],
    font_size=8.4,
    first_col_bold=True,
)
body("扩展方式：若后续接入真实 embedding，只需替换本模块的向量化与查询实现，表结构、skill、经验和记忆四个调用点保持不变。", after=3)

heading2("3.5 knowledge：表结构与任务级 skill")
table(
    ["文件", "职责", "关键实现"],
    [
        ("db_schema_retriever.py", "从 PostGIS 或 demo schema 读取表/字段/样例值；按问题检索相关表", "SCHEMA_SOURCE=postgis 时读 information_schema；失败回退 DEMO_SCHEMA；_SAMPLE_COLUMNS 采样"),
        ("task_skill_library.py", "领域知识 + 12 个任务级 skill；按余弦检索 top-k", "SKILL_LIBRARY 包含 id、name、operators、steps、scenes；DOMAIN_KNOWLEDGE 提供业务语义"),
    ],
    [4.0, 6.6, 5.8],
    font_size=8.2,
    first_col_bold=True,
)
body("skill 不是算子参数手册，而是“这类小任务通常怎么做、按什么顺序做”。规划阶段按检索到的 skill 组织 DAG；算子参数由 function-calling schema 提供。", after=3)

heading2("3.6 memory：智能体专属记忆")
body("memory/agent_memory.py 为每个智能体维护独立目录：record/ 存长期任务记录，cache.json 存短期步骤缓存。长期记录只收结果明确（success/failed）或显式确认的案例；缓存只存步骤级碎片，按容量 FIFO 淘汰。短期缓存只保留一个入口 cache_step，长期记录只保留 record_task，两者都在写入时完成容量检测与淘汰。", after=3)
table(
    ["方法", "作用", "容量 / 策略"],
    [
        ("record_task", "写入长期记录，返回记录 id；无效 outcome 抛 ValueError", "record_max 默认 10；写入后立即按 mtime 从旧到新淘汰"),
        ("find_tasks", "按问题特征做 TF-IDF 检索", "top_k 默认 2；可过滤 outcome"),
        ("cache_step", "写入短期步骤缓存（唯一缓存入口），返回写入的条目", "cache_max 默认 5；加入时检测容量并弹出最旧；读取直接用 cache 列表（默认最近 3 条）"),
        ("render_memory", "渲染为 prompt 文本", "短期缓存 + 相似成功案例优先"),
    ],
    [3.8, 6.7, 5.8],
    font_size=8.4,
    first_col_bold=True,
)
body("Web 端在 data_source.py 中增加了 real / demo 两种记忆来源：real 指向 data/memory，demo 指向 web/data/memory；系统管理页可对两类记忆分别清空、删除或单条删除。", after=3)

heading2("3.7 experience：共享经验池")
body("experience/experience_pool.py 负责经验的写入、检索、同类更新和容量淘汰。写入时先用 task_signature 找相似任务，相似度超过 0.85 只更新原条目；否则新增。超过 100 条时淘汰 hits 最低且最久未更新的条目。", after=3)
table(
    ["接口", "行为"],
    [
        ("retrieve", "按签名 + 问题特征 + 失败教训做 TF-IDF 检索，top_k 默认 3"),
        ("write", "同类更新或新增；自动生成 id、hits、updated_at"),
        ("find_similar", "按 task_signature 找相似条目，阈值 0.85"),
        ("_prune", "超过容量上限时淘汰 hits 最低、updated_at 最早的经验"),
    ],
    [4.2, 12.0],
    font_size=8.4,
    first_col_bold=True,
)

heading2("3.8 tools：工具注册与 PostGIS 算子")
body("tools/tool_registry.py 维护算子注册表，并把函数签名/显式 schema 转成 OpenAI function-calling 描述；tools/postgis_tools.py 按 settings.POSTGIS_TOOLKIT_ROOT（默认相对项目根的 tools/）加载 app_development/tool.py，路径下找不到时回退到本文件同级的 app_development/，把 10 个 PostGIS 算子注册进来；tools/permission_guard.py 在每次调用前按角色校验参数里的表名。执行器通过 $ref 传递中间要素集，避免把完整几何塞进上下文。", after=3)
table(
    ["类别", "算子 / 文件"],
    [
        ("单几何", "buffer_geometry、intersection_geometry、measure_geometry"),
        ("要素集", "query_features、buffer_features、union_features、clip_features、measure_features、summarize_features、calculate_ratio"),
        ("调用校验", "permission_guard.guard_call(role, tool, args)：按 tool_actions 映射操作，按 layer_name 定位表，越权抛 PermissionDenied"),
    ],
    [3.8, 12.4],
    font_size=8.4,
    first_col_bold=True,
)
body("扩展方式：新增算子时在 tool_registry 注册函数或新增一个像 postgis_tools 的适配模块；tool_schemas 会自动生成并绑定到模型，提示词不需要改。", after=3)

heading2("3.9 visualization：能力向量图")
body("visualization/capability_radar_chart.py 生成两份产物：自包含 HTML（雷达图 + 时间轴回放）和可选 PNG（matplotlib 当前快照）。HTML 不依赖 CDN，双击即可打开；每次能力更新后由 CapabilityStore.refresh_chart 触发。", after=3)

heading2("3.10 benchmark：dev20 评测")
body("benchmark/dev20.py 按 settings.BENCHMARK_DIR（默认相对项目根的 data/benchmarks，缺失时回退项目内 data/benchmarks）加载 dev20 题集与标准答案，生成输出契约骨架，提取模型最终 JSON 并做数值/结构对比；benchmark/report.py 汇总准确率、分级成绩、平均耗时、工具调用与能力快照，输出 Markdown/Word 报告。", after=3)
table(
    ["文件", "职责"],
    [
        ("dev20.py", "加载 20 题、提取 JSON、数值/结构判分、生成输出契约"),
        ("report.py", "汇总 accuracy、by_level、elapsed、tool_calls、agents、errors；渲染 Markdown"),
        ("scripts/run_dev20_benchmark.py", "批量运行、写 reports/dev20/dev20_run_*.json 与 latest"),
    ],
    [5.2, 11.0],
    font_size=8.4,
    first_col_bold=True,
)
body("历史结果：2026-11-06 的 dev20 实测评分为 18/20（90%），L1 4/4、L2 8/9、L3 6/7。该数字是历史快照，当前代码修改后应重新跑评测再引用。", after=3)

heading2("3.11 web：零依赖控制台")
body("Web 端分成服务端和前端两部分。服务端只用 Python 标准库：app.py 负责 HTTP 路由和静态资源，data_source.py 负责把项目数据整理成页面 JSON，demo_engine.py 负责确定性演示流水线，yaml_lite.py 负责零依赖 YAML 解析。前端是 hash 路由的单页应用，页面按导航分组，统一通过 core.js 的 API 层访问 /api/*。", after=3)
table(
    ["页面", "作用", "关键交互"],
    [
        ("总览", "能力、运行、评测一屏总览", "雷达、KPI、最近运行"),
        ("任务台", "输入问题并演示五阶段执行", "运行、用户类别、单步、导出"),
        ("执行流", "保存并回放每次运行", "搜索、详情、清空、不合法澄清回放"),
        ("能力进化", "回放能力向量变化", "时间轴、维度趋势、能力矩阵"),
        ("技能库 / 知识库", "skill、算子、表结构与领域知识", "分组、搜索、检索演示"),
        ("记忆库", "真实/演示记忆、长期记录、短期缓存", "切换、检索、单条删除"),
        ("评测报告", "dev20 结果与逐题详情", "报告切换、结果筛选"),
        ("系统管理", "真实能力/路由/权限/记忆管理", "重置、参数写入、权限矩阵、审计"),
    ],
    [3.4, 7.4, 5.6],
    font_size=8.2,
    first_col_bold=True,
)
figure(IMG / "fig5_web_console.png", 15.0, "图 5  Web 控制台模块图：页面层、交互层、服务层与真实/演示数据")

heading2("3.12 scripts 与 tests")
table(
    ["目录 / 文件", "用途"],
    [
        ("scripts/run_dev20_benchmark.py", "批量跑 dev20，写运行 JSON 与报告"),
        ("scripts/show_capability_table.py", "查看能力表、演示随机路由分布"),
        ("scripts/demo_capability_evolution.py", "离线演示能力进化，不调用 LLM"),
        ("scripts/reset_agent_state.py", "复位能力、经验池、记忆"),
        ("tests/test_capability_evolution.py", "能力/路由/进化/记忆/检索/工具 schema/判分/报告/端到端"),
        ("tests/test_security_and_validity.py", "问题合法性规则与 LLM 合并、权限表 CRUD、角色解析、审计、检索过滤、越权拦截、不合法短路"),
        ("tests/test_agent_memory.py", "cache_step 写入/FIFO/持久化、record_task 容量淘汰与 outcome 校验、旧接口已删除"),
    ],
    [7.2, 9.0],
    font_size=8.4,
    first_col_bold=True,
)
body("回归方式：python -m pytest tests -q（沙箱内需指定 --basetemp=.tmp_pytest）。当前共 65 项通过、0 项跳过；真实库相关用例在有 PostGIS 时覆盖更完整。", after=3)

heading2("3.13 security：问题合法性与用户权限")
body("security/ 是本次新增的安全层，只放判定与校验逻辑，不依赖流水线，因此真实链路、Web 演示和单元测试可以共用同一份实现。", after=3)
table(
    ["文件", "职责", "关键接口"],
    [
        ("security/question_guard.py", "“问题不合法”规则层、缺失信息清单、澄清文本、阶段①提示词片段", "load_rules / rule_check / missing_slots / evaluate / render_criteria"),
        ("security/permissions.py", "权限表加载、角色解析、表级 CRUD 校验、工具调用校验、审计与矩阵渲染", "PermissionTable.check / require / allowed_tables / check_tool / audit / matrix"),
        ("config/domains_taxonomy.yaml", "invalid 领域与 invalid_question 规则（长度、拦截模式、必需槽位、模板）", "domains.invalid、invalid_question.*"),
        ("config/user_permissions.yaml", "角色、用户映射、表级权限、工具→操作映射、审计配置", "roles / principals / tables / tool_actions / audit"),
        ("tools/permission_guard.py", "执行器调用算子前的统一校验入口", "guard_call(role, tool, args)"),
    ],
    [4.2, 7.6, 6.0],
    font_size=8.0,
    first_col_bold=True,
)
body("判定顺序：规则层先跑（空问题、过短/过长、纯空泛动词、越权/破坏性/提示词注入、无 GIS 业务锚点），命中则连 LLM 都不调用；否则同一次 LLM 调用返回 is_valid/invalid_reasons/missing_slots/clarification_question。两层合并时“谁更严格听谁的”，规则层不会因为模型说合法而放行。", after=3)
body("权限校验采用最小权限与 fail-closed：未在权限表登记的表任何角色都不可访问；表结构检索只注入当前角色可查询的表；工具执行前按 layer_name 校验，越权不执行 SQL，只把原因回填给模型；拒绝与写操作写入 data/permission_audit.jsonl。", after=3)

# ============================================================ 4 数据/接口
page_break()
heading1("数据、状态与接口", "4.")
heading2("4.1 数据与文件地图")
body("真实运行、Web 演示和评测各自有明确写入范围：真实运行写 data/，Web 演示写 web/data/，评测写 reports/dev20/，配置目录只读。新增模块时先确定文件归属和写入时机，再改 data_source 与本文档的文件地图。", after=3)
figure(IMG / "fig4_data_map.png", 15.0, "图 4  数据与文件地图：生产模块、文件目录与生命周期")

heading2("4.2 关键数据结构")
table(
    ["结构", "位置", "关键字段", "用途"],
    [
        ("PipelineState", "pipeline/pipeline_state.py", "raw_question、domain、task_type、is_valid、user_role、refined_question、subtasks、evaluation、capability_changes、replans", "五阶段共享状态"),
        ("合法性结论", "pipeline/pipeline_state.py", "is_valid、invalid_reasons、missing_info、clarification、validity_source", "不合法时直接结束并追问"),
        ("权限上下文", "pipeline/pipeline_state.py", "user_id、user_role、permission_context、permission_denials", "阶段① 注入、阶段④ 记录拦截"),
        ("权限表", "config/user_permissions.yaml", "roles、principals、tables.roles、tool_actions、audit", "角色 × 表 × 增删改查"),
        ("审计日志", "data/permission_audit.jsonl", "ts、role、table、action、allowed、tool、detail", "越权与写操作留痕"),
        ("SubTask", "pipeline/pipeline_state.py", "subtask_id、required_capabilities、assigned_agent、plan、result、trace、status、outcome", "子任务执行单元"),
        ("能力状态", "data/agent_capabilities.json", "initial_capability、dimensions、agents.capabilities、history", "运行期能力与进化历史"),
        ("长期记录", "data/memory/<agent>/record/*.json", "id、question_feat、plan、result_summary、outcome、error、ts", "智能体自己的完整案例"),
        ("短期缓存", "data/memory/<agent>/cache.json", "step_question、step_alias、params、note、lesson、ts（+ extra）", "步骤级上下文，cache_step 自动 FIFO"),
        ("经验条目", "data/experience.json", "task_signature、question_feat、plan、trace、outcome、error_lesson、hits", "跨智能体共享经验"),
        ("评测报告", "reports/dev20/*.json", "meta、summary、results", "逐题结果与汇总"),
    ],
    [2.8, 4.6, 6.8, 2.4],
    font_size=7.9,
    first_col_bold=True,
)

heading2("4.3 Web API")
table(
    ["方法", "路径", "参数 / 说明"],
    [
        ("GET", "/api/health", "服务、数据库端口、LLM 配置状态"),
        ("GET", "/api/bootstrap", "能力、skill、知识、记忆、报告、运行等引导数据"),
        ("GET", "/api/capability?source=demo|real", "能力快照与历史"),
        ("GET", "/api/runs", "运行列表（精简字段）"),
        ("GET", "/api/runs/<id>", "单次运行完整轨迹"),
        ("GET", "/api/memory?source=real|demo", "记忆、经验与智能体信息"),
        ("GET", "/api/admin", "系统管理页数据：真实能力、tie_epsilon、记忆、权限表"),
        ("GET", "/api/permissions?role=viewer", "用户权限表：角色、操作、表级矩阵、最近审计"),
        ("POST", "/api/validate", "{question}，只跑合法性规则层，返回 is_valid/reasons/missing_info"),
        ("GET", "/api/skills", "skill 与算子目录"),
        ("GET", "/api/reports", "评测报告索引"),
        ("GET", "/api/reports/<name>", "单份报告完整结果"),
        ("GET", "/api/export/snapshot", "生成 web/data/snapshot.js"),
        ("POST", "/api/run", "{question, truth, verdict, memory_target, role, user}，运行演示流水线（含合法性短路与权限拦截）"),
        ("POST", "/api/admin/capability/reset", "{confirm:true}，真实能力重置为 0.5"),
        ("POST", "/api/admin/routing", "{confirm:true, tie_epsilon}，写回 YAML"),
        ("POST", "/api/admin/memory", "{confirm:true, agent_id, scope, mode, source}"),
        ("POST", "/api/admin/memory/record", "{confirm:true, agent_id, record_id, source}"),
        ("POST", "/api/admin/memory/cache", "{confirm:true, agent_id, index, source}"),
        ("POST", "/api/retrieve", "{query, kind, agent, source}"),
        ("POST", "/api/capability/reset", "{confirm:true, seed, clear_runs}，演示能力重置/同步"),
    ],
    [1.6, 7.0, 7.4],
    font_size=7.8,
    first_col_bold=True,
)
body("危险操作统一要求 confirm=true；服务端只接受 JSON 对象，请求体上限 512 KB。前端在系统管理页对 reset / delete 操作统一弹出确认框，成功后回读 bootstrap 或 /api/admin 刷新页面。", after=3)

heading2("4.4 真实数据与演示数据")
table(
    ["范围", "目录", "写入方", "说明"],
    [
        ("真实能力", "data/agent_capabilities.json", "CapabilityStore / 系统管理页", "真实运行与能力图的数据源"),
        ("真实记忆", "data/memory/<agent>/", "AgentMemory / 系统管理页", "长期 record/ + 短期 cache.json"),
        ("演示能力", "web/data/demo_state.json", "demo_engine / 能力进化页", "首次从真实快照初始化，之后独立演化"),
        ("演示运行", "web/data/demo_runs.json", "demo_engine", "最多 40 条"),
        ("静态快照", "web/data/snapshot.js", "data_source.write_snapshot", "服务启动时自动生成"),
        ("评测报告", "reports/dev20/*.json", "run_dev20_benchmark", "逐题结果、汇总与能力快照"),
    ],
    [3.0, 5.4, 4.4, 3.6],
    font_size=8.2,
    first_col_bold=True,
)

heading2("4.5 安全判定与权限矩阵")
body("两道安全闸门都在数据层落地：合法性结论进入 PipelineState，权限结论同时作用于注入上下文、工具调用和 Web 演示。图 7 给出判定分支与权限矩阵的整体关系。", after=3)
figure(IMG / "fig7_security_gate.png", 15.0, "图 7  问题合法性门禁与用户权限表：不合法即中止，越权即拦截")

table(
    ["角色", "用户类别", "可查询", "可新增 / 修改", "可删除"],
    [
        ("admin", "系统管理员", "全部登记表", "全部登记表", "全部登记表"),
        ("analyst", "业务分析员", "业务表 + 内部表", "业务表", "—"),
        ("operator", "运维操作员", "业务表 + 内部表", "设备 / 管线 / 施工区等业务表", "—"),
        ("viewer", "访客（只读）", "公开业务表", "—", "—"),
    ],
    [2.2, 3.2, 4.0, 4.8, 2.4],
    font_size=8.4,
    first_col_bold=True,
)
body("更细的逐表授权以 config/user_permissions.yaml 为准；表中未登记的表对任何角色都不可访问。敏感表（import_batches、invalid_geometry_cases、srid_input_examples）默认只给管理员查询。", after=3)
body("审计：真实流水线中，拒绝事件总是记录，写操作成功也记录；data/permission_audit.jsonl 默认保留最近 500 条，且拒绝事件优先保留。Web 演示会话遵守数据隔离，只在本次运行记录里保留 permission_denials，不写项目审计文件。", after=3)

# ============================================================ 5 运行部署
page_break()
heading1("运行与部署", "5.")
heading2("5.1 环境要求")
bullet("Python：", "3.11+；真实流水线需要 requirements.txt 中的 LangGraph / LangChain / psycopg / PyYAML / dotenv。")
bullet("数据库：", "PostGIS（推荐 Docker postgis/postgis:16-3.4-alpine），默认端口 5433，schema gis_lab。")
bullet("工具集：", "默认内置 tools/app_development；POSTGIS_TOOLKIT_ROOT 可用相对项目根的路径指向其他副本。")
bullet("Web 控制台：", "只依赖 Python 标准库；无数据库、无 API Key 也可启动演示。")

heading2("5.2 环境变量")
code([
    "DATABASE_URL=postgresql://gis_user:123456@localhost:5433/gis_agent",
    "APP_SCHEMA=gis_lab",
    "SCHEMA_SOURCE=postgis          # 无库时可用 demo",
    "DEEPSEEK_API_KEY=sk-xxx       # 必填，ChatDeepSeek 读取该环境变量",
    "LLM_MODEL=deepseek-v4-flash",
    "LLM_TEMPERATURE=0.1",
    "POSTGIS_TOOLKIT_ROOT=tools        # 相对项目根目录",
    "BENCHMARK_DIR=data/benchmarks    # dev20 题集位置",
])

heading2("5.3 常用命令")
table(
    ["场景", "命令"],
    [
        ("单次任务", "python main.py \"统计严格位于 A001 内、状态正常的燃气设备数量\""),
        ("指定用户类别", "python main.py \"问题\" --role viewer"),
        ("按用户标识解析角色", "python main.py \"问题\" --user guest"),
        ("带参考答案", "python main.py \"问题\" --truth \"参考答案\""),
        ("问题不合法（只追问）", "python main.py \"帮我看看\" --no-clarify"),
        ("复位能力", "python main.py --reset"),
        ("启动 Web", "python web/server/app.py --open"),
        ("dev20 全量", "python scripts/run_dev20_benchmark.py"),
        ("单题评测", "python scripts/run_dev20_benchmark.py --case D09"),
        ("查看能力表", "python scripts/show_capability_table.py --times 100"),
        ("复位全部状态", "python scripts/reset_agent_state.py --yes"),
        ("测试", "python -m pytest tests -q"),
    ],
    [4.2, 12.0],
    font_size=8.4,
    first_col_bold=True,
)

heading2("5.4 真实 / 演示 / 静态三种模式")
body("真实模式需要 .env、数据库和内置工具集；执行结果会写 data/ 与 reports/。演示模式由 demo_engine 生成确定性轨迹，默认只写 web/data/，页面会标注“本地演示引擎”。静态模式直接打开 web/index.html，读取 snapshot.js，只读展示，不提供运行、检索或管理写入。", after=3)

heading2("5.5 部署自检清单")
table(
    ["步骤", "检查方式", "通过标准"],
    [
        ("依赖", "pip install -r requirements.txt", "langgraph / langchain-deepseek / psycopg / pyyaml / dotenv 均可导入"),
        ("环境变量", "项目根 .env（可参考 .env.example）", "DEEPSEEK_API_KEY 必填；DATABASE_URL / APP_SCHEMA / SCHEMA_SOURCE / POSTGIS_TOOLKIT_ROOT / BENCHMARK_DIR 可选"),
        ("数据库", "psql -f sql/001_extensions_and_schema.sql、002_seed_mock_data.sql", "PostGIS 扩展可用，gis_lab schema 与样例图层就绪"),
        ("工具集", "python -c \"from tools import postgis_tools; print(postgis_tools.tool_names())\"", "返回 10 个算子；路径缺失时自动回退 tools/app_development"),
        ("题集", "python -c \"from benchmark import dev20; print(len(dev20.load_cases()))\"", "输出 20；目录缺失时回退 data/benchmarks"),
        ("冒烟", "python main.py \"统计严格位于 A001 内、状态正常的燃气设备数量\"", "五阶段走完并输出结果与能力更新"),
        ("回归", "python -m pytest tests -q --basetemp=.tmp_pytest", "65 passed"),
        ("Web", "python web/server/app.py --open", "127.0.0.1:8765 可打开 9 个页面"),
    ],
    [2.0, 8.6, 5.4],
    font_size=8.0,
    first_col_bold=True,
)

# ============================================================ 6 开发维护
page_break()
heading1("开发与版本维护", "6.")
heading2("6.1 版本更新流程")
body("文档、配图和代码使用同一套版本号。每次变更先改 version.json，再改代码与配置；回归通过后重跑 build_diagrams.py 生成 PPT，用 LibreOffice Kit 导出 PNG，最后重跑 build_document.py 生成 DOCX。这样图表、正文和版本记录不会错位。", after=3)
figure(IMG / "fig6_version_flow.png", 15.0, "图 6  版本更新与文档维护流程：变更、测试、图表、文档、版本记录")

heading2("6.2 常见扩展点")
table(
    ["扩展目标", "修改位置", "同步动作"],
    [
        ("新增流水线阶段", "pipeline/ 新阶段文件、pipeline_graph.py、pipeline_state.py", "补节点/边、状态字段、阶段表与图 2"),
        ("新增工具算子", "tools/tool_registry.py 或 postgis_tools.py", "确认 schema 自动生成；补工具表"),
        ("新增 skill", "knowledge/task_skill_library.py 的 SKILL_LIBRARY", "更新 skill 数量、技能库页面与文档"),
        ("新增 Web 页面", "web/assets/js/views/、app.js KNOWN、index.html 导航", "补路由、API、页面表与图 5"),
        ("新增管理操作", "web/server/app.py、data_source.py、admin.js", "补 confirm、回读、API 表与更新检查清单"),
        ("新增评测题", "dev20.json / dev20_expected.json、benchmark/", "跑评测、更新报告与历史结果引用"),
        ("新增数据表", "config/user_permissions.yaml 的 tables + knowledge 的表说明", "补角色授权，否则该表对所有角色都不可见（fail-closed）"),
        ("新增合法性规则", "config/domains_taxonomy.yaml 的 invalid_question、security/question_guard.py", "保持 YAML 与 DEFAULT_RULES 同源，补测试并更新图 7"),
    ],
    [4.0, 7.8, 4.4],
    font_size=8.1,
    first_col_bold=True,
)

heading2("6.3 版本记录规范")
body("version.json 至少包含：doc_version、code_snapshot、updated_at、change_summary、figures、changelog。文档版本建议按“主版本.次版本.修订号”递增：只改文字修修订号；新增模块、接口或图表升次版本；架构或数据模型不兼容升主版本。", after=3)
body("每次发布前检查：新增/变更模块是否有入口、配置和错误处理；真实 data/ 与演示 web/data/ 是否隔离；模块表、接口表、数据地图是否同步；PPT → PNG → Word 是否全部重生成。", after=3)

heading2("6.4 已知问题与技术债")
bullet("真实链路依赖重：", "LLM、PostGIS 任一缺失都会使真实任务不可用；工具集已内置，不再依赖外部仓库。Web 演示不能替代真实结果。")
bullet("本地服务无鉴权：", "Web 控制台默认 127.0.0.1，系统管理页可直接改真实文件；任务台的用户类别只是演示身份，生产环境必须接入统一身份认证后再信任角色。")
bullet("演示/真实数据边界：", "演示写 web/data，真实写 data；系统管理页的记忆 source 参数必须显式传递。")
bullet("权限表需随库演进：", "新增业务表若未登记到 user_permissions.yaml，会被 fail-closed 拒绝检索；上线新表时要同步权限表。")
bullet("合法性规则是启发式：", "规则层只覆盖明显问题，细粒度判定依赖 LLM；两者都可能误判，追问文本需人工复核后再执行。")

heading2("6.5 回归测试清单")
table(
    ["类别", "检查项"],
    [
        ("能力", "初始四维 0.5；路由平局随机；成功/失败公式与边界；reset 后历史清空"),
        ("流水线", "五阶段状态字段可回填；失败重规划次数；阶段⑤唯一进化入口；不合法短路不产生子任务"),
        ("检索", "表结构 / skill / 经验 / 记忆四类检索均走 TF-IDF；相对截断生效；按角色过滤"),
        ("工具", "10 个算子 schema 可生成；$ref 解析；工具异常回填模型；越权调用不执行"),
        ("安全", "问题不合法规则命中/放行；LLM 不合法合并；权限 CRUD、未登记表拒绝、审计落盘"),
        ("Web", "9 个页面可加载；真实/演示能力切换；系统管理重置/写入/删除；权限矩阵与角色过滤；静态快照兜底"),
        ("评测", "dev20 逐题 JSON 提取、数值/结构比较、报告汇总与能力快照"),
    ],
    [3.2, 12.8],
    font_size=8.4,
    first_col_bold=True,
)

# ============================================================ 7 附录
page_break()
heading1("附录", "7.")
heading2("7.1 目录结构")
code([
    "V1/",
    "├─ main.py                     # 真实流水线入口（--role / --user / --no-clarify）",
    "├─ config/                     # settings.py / agents_capability.yaml / domains_taxonomy.yaml / user_permissions.yaml",
    "├─ security/                   # question_guard.py / permissions.py",
    "├─ agents/                     # registry / capability_store / capability_router",
    "├─ pipeline/                   # state / graph / llm_client / stage1..5",
    "├─ retrieval/                  # cosine_similarity.py（全项目统一检索）",
    "├─ knowledge/                  # db_schema_retriever / task_skill_library",
    "├─ memory/                     # agent_memory.py（record/ + cache.json）",
    "├─ experience/                 # experience_pool / experience_retriever",
    "├─ tools/                      # tool_registry / postgis_tools / permission_guard / app_development（内置工具集）",
    "├─ visualization/              # capability_radar_chart.py",
    "├─ benchmark/                  # dev20 / report",
    "├─ scripts/                    # 评测、复位、能力表演示",
    "├─ tests/                      # 能力/路由/记忆/工具 + 合法性/权限测试（65 passed）",
    "├─ data/                       # 能力、经验、记忆、图表、benchmarks/（dev20 题集）",
    "├─ sql/                        # 建表与样例数据脚本",
    "├─ reports/                    # dev20 运行结果与报告",
    "└─ web/                        # 零依赖 Web 控制台（server + assets + data）",
])

heading2("7.2 命令速查")
table(
    ["目的", "命令"],
    [
        ("安装依赖", "pip install -r requirements.txt"),
        ("单次任务", "python main.py \"问题\""),
        ("能力复位", "python main.py --reset"),
        ("Web 启动", "python web/server/app.py --open"),
        ("dev20 全量", "python scripts/run_dev20_benchmark.py"),
        ("能力表演示", "python scripts/show_capability_table.py --times 100"),
        ("全量复位", "python scripts/reset_agent_state.py --yes"),
        ("测试", "python -m pytest tests -q"),
    ],
    [4.0, 12.2],
    font_size=8.4,
    first_col_bold=True,
)

heading2("7.3 术语表")
table(
    ["术语", "含义"],
    [
        ("能力向量", "每个智能体在 spatial_compute / attribute_query / statistics / mapping 四个维度上的经验值，范围 [0,1]"),
        ("tie_epsilon", "路由时判定“能力并列”的得分差容差；并列组内随机抽取"),
        ("子任务 SubTask", "阶段②拆分出的执行单元，携带所需能力、路由、计划、结果和轨迹"),
        ("共享经验池", "跨智能体共享的 success/error 经验，同类任务只更新不新增"),
        ("专属记忆", "单个智能体的长期任务记录与短期步骤缓存"),
        ("技能 skill", "任务级套路：这类问题通常用哪些算子、按什么顺序做"),
        ("DAG", "有向无环图，节点是工具/步骤，边是依赖"),
        ("$ref", "执行器中的中间结果引用，避免完整要素集进入上下文"),
        ("问题不合法", "阶段① 判定的特殊领域 domain=invalid：缺要素、越权或与 GIS 无关，命中即中止并追问"),
        ("缺失信息槽位", "object/extent/condition/metric/time，五类可执行要素；缺哪类就追问哪类"),
        ("用户权限表", "config/user_permissions.yaml：角色 × 数据表 × 查询/新增/修改/删除的显式授权"),
        ("fail-closed", "未登记的表默认拒绝访问，而不是默认放开"),
        ("权限审计", "data/permission_audit.jsonl：记录越权拒绝与写操作，供追溯"),
        ("dev20", "20 题 GIS 基准题集，分 L1/L2/L3 三级"),
    ],
    [4.0, 12.2],
    font_size=8.4,
    first_col_bold=True,
)

doc.core_properties.title = "GIS 多智能体任务架构项目文档"
doc.core_properties.subject = "项目技术文档 / 分模块说明"
doc.core_properties.author = "项目文档维护"
doc.core_properties.comments = "由 project_documentation/build_document.py 生成"
doc.save(str(OUT))
print(str(OUT))
