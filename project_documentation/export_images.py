"""把 build_diagrams.py 生成的配图 PPT 导出为 images/ 下的 PNG。

流程（与原手工流程一致，只是自动化）：

1. LibreOffice 无头模式把 `project_documentation_diagrams.pptx` 转成 PDF；
2. 用 PyMuPDF 把 PDF 每一页按 144 DPI 渲染为 PNG（1920×1081，与历史配图一致）；
3. 按 `version.json` 的 figures 顺序写回 `images/figN_*.png`。

依赖：LibreOffice（`SOFFICE_PATH` 可显式指定 soffice.exe）、PyMuPDF。

用法：
    python export_images.py
    python export_images.py --dpi 144
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
PPTX = BASE / "project_documentation_diagrams.pptx"
IMAGES = BASE / "images"

SOFFICE_CANDIDATES = [
    os.getenv("SOFFICE_PATH", ""),
    r"C:\Program Files\LibreOffice\program\soffice.exe",
    r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    "/Applications/LibreOffice.app/Contents/MacOS/soffice",
    "/usr/bin/soffice",
    "/usr/local/bin/soffice",
    "/usr/bin/libreoffice",
]


def find_soffice() -> str:
    for candidate in SOFFICE_CANDIDATES:
        if candidate and Path(candidate).exists():
            return candidate
    found = shutil.which("soffice") or shutil.which("libreoffice")
    if found:
        return found
    raise SystemExit(
        "未找到 LibreOffice。请安装后重试，或用 SOFFICE_PATH 指定 soffice 可执行文件。"
    )


def pptx_to_pdf(soffice: str, workdir: Path) -> Path:
    profile = workdir / "lo-profile"
    cmd = [
        soffice,
        "--headless",
        "--norestore",
        "--nolockcheck",
        f"-env:UserInstallation={profile.as_uri()}",
        "--convert-to",
        "pdf",
        "--outdir",
        str(workdir),
        str(PPTX),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    pdf = workdir / (PPTX.stem + ".pdf")
    if result.returncode != 0 or not pdf.exists():
        raise SystemExit(
            "PPT → PDF 失败：\n"
            + (result.stdout or "")
            + (result.stderr or "")
        )
    return pdf


def render_pngs(pdf: Path, dpi: int) -> list[Path]:
    try:
        import pymupdf  # type: ignore
    except ImportError:  # 兼容旧版导入名
        import fitz as pymupdf  # type: ignore

    outputs: list[Path] = []
    zoom = dpi / 72.0
    matrix = pymupdf.Matrix(zoom, zoom)
    doc = pymupdf.open(str(pdf))
    try:
        for index, page in enumerate(doc):
            pix = page.get_pixmap(matrix=matrix, alpha=False)
            out = pdf.parent / f"slide_{index + 1}.png"
            pix.save(str(out))
            outputs.append(out)
    finally:
        doc.close()
    return outputs


def figure_targets() -> list[Path]:
    meta = json.loads((BASE / "version.json").read_text(encoding="utf-8"))
    return [BASE / figure["file"] for figure in meta["figures"]]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="PPT 配图导出为 PNG")
    parser.add_argument("--dpi", type=int, default=144, help="渲染分辨率，默认 144 DPI（1920×1081）")
    args = parser.parse_args(argv)

    if not PPTX.exists():
        raise SystemExit(f"找不到配图 PPT：{PPTX}，请先运行 build_diagrams.py")

    soffice = find_soffice()
    targets = figure_targets()
    IMAGES.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="gis-doc-") as tmp:
        workdir = Path(tmp)
        pdf = pptx_to_pdf(soffice, workdir)
        pages = render_pngs(pdf, args.dpi)
        if len(pages) != len(targets):
            raise SystemExit(
                f"页数与 version.json 的 figures 不一致：PDF {len(pages)} 页，figures {len(targets)} 项"
            )
        for page, target in zip(pages, targets):
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(page, target)
            print(f"{target.relative_to(BASE)}  <-  {page.name}")

    print(f"已导出 {len(targets)} 张配图到 {IMAGES}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
