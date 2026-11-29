# 项目文档维护说明

本目录保存《GIS 多智能体任务架构项目文档》的源文件、配图和生成脚本。

## 文件

| 文件 | 用途 |
| --- | --- |
| `project_documentation_diagrams.pptx` | 文档配图源文件，共 7 页 |
| `images/fig1_module_map.png` … `fig7_security_gate.png` | PPT 导出的文档配图 |
| `project_documentation.docx` | 最终项目文档 |
| `build_diagrams.py` | 重新生成 7 页配图 PPT |
| `export_images.py` | LibreOffice 转 PDF + PyMuPDF 渲染 7 张 PNG |
| `build_document.py` | 读取 `version.json` 并重新生成 DOCX |
| `version.json` | 文档版本、代码快照、图表清单、变更记录 |

## 更新流程

1. 修改 `version.json`：`doc_version`、`code_snapshot`、`updated_at`、`changelog`、`figures`。
2. 修改代码或配置，执行回归测试。
3. 重新生成配图：

   ```powershell
   python build_diagrams.py      # PPT（7 页）
   python export_images.py       # PPT → PDF → images/fig*.png（默认 144 DPI）
   ```

   若 LibreOffice 不在默认路径，用 `SOFFICE_PATH` 指定 `soffice.exe`；
   只需调整解析度时用 `python export_images.py --dpi 192`。
4. 重新生成 Word：

   ```powershell
   python build_document.py
   ```

5. 检查文档页数、图表编号、模块表和 API 表是否同步。

> 依赖：`python-pptx`、`python-docx`、`PyMuPDF`、LibreOffice（仅导出 PNG 时需要）。

## 版本规则

- 文档版本与代码快照绑定，推荐 `主版本.次版本.修订号`。
- 只改文字：修订号 +1。
- 增加模块、接口或图表：次版本 +1。
- 架构调整、数据模型不兼容：主版本 +1。
