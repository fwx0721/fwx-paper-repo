# -*- coding: utf-8 -*-
"""图件检查：PDF 最小字号与画布尺寸、PNG 分辨率与尺寸。

用法：
    python check_figures.py figures/
    python check_figures.py Fig1.pdf Fig2.png

判据（按最终印刷宽度 16—17 cm）：
    PDF 最小字号 ≥ 7 pt
    PNG ≥ 300 dpi（投稿建议 600）
    画布宽度 8 cm（单栏）或 16—17 cm（通栏）
"""
from __future__ import annotations

import sys
from pathlib import Path

try:
    import pymupdf
except Exception:  # pragma: no cover
    pymupdf = None

try:
    from PIL import Image
except Exception:  # pragma: no cover
    Image = None


def check_pdf(path: Path) -> list[str]:
    lines = []
    if pymupdf is None:
        return [f"{path.name}: 未安装 pymupdf，跳过字号检查"]
    doc = pymupdf.open(path)
    sizes, widths = [], []
    for page in doc:
        r = page.rect
        widths.append(r.width / 72 * 2.54)
        for b in page.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l.get("spans", []):
                    if s.get("size"):
                        sizes.append(round(float(s["size"]), 2))
    doc.close()
    w = max(widths) if widths else 0
    mn = min(sizes) if sizes else None
    lines.append(f"{path.name}: 画布 {w:.1f} cm；最小字号 {mn if mn else '无文本'} pt")
    if mn is not None and mn < 7:
        lines.append(f"  ! 最小字号 {mn} pt < 7 pt，印刷后可能看不清")
    if w and not (7.5 <= w <= 8.5 or 15.5 <= w <= 17.5):
        lines.append(f"  ! 画布宽度 {w:.1f} cm 不在单栏 8 cm / 通栏 16—17 cm 范围")
    return lines


def check_png(path: Path) -> list[str]:
    if Image is None:
        return [f"{path.name}: 未安装 Pillow，跳过"]
    im = Image.open(path)
    dpi = im.info.get("dpi", (0, 0))[0]
    w_cm = im.size[0] / dpi * 2.54 if dpi else 0
    lines = [f"{path.name}: {im.size[0]}×{im.size[1]} px，{dpi:.0f} dpi，约 {w_cm:.1f} cm 宽"]
    if dpi and dpi < 300:
        lines.append(f"  ! {dpi:.0f} dpi < 300 dpi")
    return lines


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    targets: list[Path] = []
    for arg in sys.argv[1:]:
        p = Path(arg)
        if p.is_dir():
            targets += sorted([x for x in p.iterdir() if x.suffix.lower() in (".pdf", ".png")])
        elif p.exists():
            targets.append(p)
    if not targets:
        print("未找到 pdf/png 文件")
        sys.exit(1)
    for p in targets:
        for line in (check_pdf(p) if p.suffix.lower() == ".pdf" else check_png(p)):
            print(line)


if __name__ == "__main__":
    main()
