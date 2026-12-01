# -*- coding: utf-8 -*-
"""中文论文机械自检：摘要、关键词、绝对化、小数位、千分位、图表编号与图注、参考文献、声明段落。

用法：
    python audit_manuscript.py 稿件.docx
    python audit_manuscript.py 稿件.md

只报可疑项，不替代人工判断。
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

ABS_PATTERNS = [
    (r"只有.{0,12}才", "只有……才……"),
    (r"填补.{0,8}空白", "填补……空白"),
    (r"首次", "首次"),
    (r"首创", "首创"),
    (r"国际领先", "国际领先"),
    (r"完全解决", "完全解决"),
    (r"必然", "必然"),
    (r"毋庸置疑", "毋庸置疑"),
    (r"显著优于", "显著优于（无检验时）"),
    (r"明显优于", "明显优于（无检验时）"),
    (r"无可比拟", "无可比拟"),
]


def read_docx(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", "ignore")
    xml = re.sub(r"<w:tbl>.*?</w:tbl>", "", xml, flags=re.S)  # 正文检查排除表格
    paras = []
    for p in re.findall(r"<w:p[ >].*?</w:p>", xml, flags=re.S):
        texts = re.findall(r"<w:t(?:\s[^>]*)?>(.*?)</w:t>", p, flags=re.S)
        t = "".join(texts)
        t = t.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
        if t.strip():
            paras.append(t.strip())
    return paras


def read_md(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    paras, buf = [], []
    for l in text.split("\n"):
        s = l.strip()
        if not s:
            if buf:
                paras.append("".join(buf)); buf = []
        elif s.startswith("#") or s.startswith("|") or s.startswith("!["):
            if buf:
                paras.append("".join(buf)); buf = []
        else:
            buf.append(s)
    if buf:
        paras.append("".join(buf))
    return paras


def audit(paras: list[str], name: str) -> str:
    body = "\n".join(paras)
    ref_pos = body.find("参考文献")
    main = body[:ref_pos] if ref_pos > 0 else body
    out = [f"# 稿件自检报告：{name}", ""]

    # 1 摘要
    abstract = ""
    for i, p in enumerate(paras):
        if p.startswith("摘要"):
            buf = []
            for q in paras[i + 1:]:
                if q.startswith("关键词"):
                    break
                buf.append(q)
            abstract = "".join(buf)
            break
    if abstract:
        n = len(re.sub(r"\s", "", abstract))
        flag = "偏长" if n > 400 else ("偏短" if n < 200 else "合适")
        out += ["## 1 摘要", f"- 字数：{n}（建议 250—350，{flag}）", ""]
    else:
        out += ["## 1 摘要", "- 未识别到摘要段", ""]

    # 2 关键词
    kw = next((p for p in paras if p.startswith("关键词")), "")
    if kw:
        items = [x for x in re.split(r"[；;]", re.sub(r"^关键词[：:]\s*", "", kw)) if x.strip()]
        out += ["## 2 关键词", f"- 数量：{len(items)}（上限 5）", f"- 内容：{'；'.join(items)}", ""]
    else:
        out += ["## 2 关键词", "- 未识别到关键词", ""]

    # 3 绝对化
    hits = []
    for pat, label in ABS_PATTERNS:
        for m in re.finditer(pat, main):
            s = max(0, m.start() - 12)
            hits.append(f"“{label}”：…{main[s:m.end() + 12]}…")
    out += ["## 3 绝对化表述", f"- 命中 {len(hits)} 处"]
    out += [f"  - {h}" for h in hits[:10]] + [""]

    # 4 小数位
    dec4 = re.findall(r"\d+\.\d{4,}", main)
    dec3 = re.findall(r"\d+\.\d{3}(?!\d)", main)
    out += ["## 4 小数位", f"- 四位及以上 {len(dec4)} 处（明显超精度）"]
    out += [f"  - {v}" for v in sorted(set(dec4))[:6]]
    out += [f"- 三位小数 {len(dec3)} 处（R²/RMSE 可三位，均值建议 1—2 位）", ""]

    # 5 千分位
    bad_sep = []
    for m in re.finditer(r"(?<![\d.\w])(\d{4})(?![\d.])", main):
        v = m.group(1)
        if 1900 <= int(v) <= 2099:                      # 年份
            continue
        s = max(0, m.start() - 6)
        bad_sep.append(f"…{main[s:m.end() + 4]}…")
    out += ["## 5 千分位", f"- 四位以上整数未用空格分隔：{len(bad_sep)} 处（应为 12 345 形式）"]
    out += [f"  - {h}" for h in bad_sep[:8]] + [""]

    # 6 图表编号与图注
    for kind, cap_pat in (("图", r"^图\s*(\d+)"), ("表", r"^表\s*(\d+)")):
        caps = {}
        for i, p in enumerate(paras):
            m = re.match(cap_pat, p)
            if m:
                caps[int(m.group(1))] = (i, p)
        seq, first_mention = [], {}
        for i, p in enumerate(paras):
            for m in re.finditer(kind + r"\s*(\d+)", p):
                v = int(m.group(1))
                if v not in first_mention:
                    first_mention[v] = i
                if v not in seq:
                    seq.append(v)
        ok_order = seq == sorted(seq) and (not seq or seq[0] == 1)
        missing_cap = [v for v in seq if v not in caps]
        late = [v for v in seq if v in caps and first_mention.get(v, 10**9) > caps[v][0]]
        sub = [v for v, (i, p) in caps.items() if kind == "图" and not re.search(r"[（(]a[）)]", p)]
        out += [f"## 6.{kind} 编号与注",
                f"- 首次出现顺序：{seq}（{'递增' if ok_order else '非递增或未从 1 开始'}）",
                f"- 缺图注/表题的编号：{missing_cap if missing_cap else '无'}",
                f"- 引用晚于图注位置的编号：{late if late else '无'}"]
        if kind == "图":
            out += [f"- 图注未分述 a/b/c 的：{sub if sub else '无'}（单幅图可忽略）"]
        out += [""]

    # 7 参考文献
    refs = []
    if "参考文献" in paras:
        for p in paras[paras.index("参考文献") + 1:]:
            m = re.match(r"^(\d+)[.、]\s*", p)
            if m:
                refs.append(int(m.group(1)))
    if refs:
        expect = list(range(1, len(refs) + 1))
        out += ["## 7 参考文献", f"- 条目数：{len(refs)}",
                f"- 编号连续：{'是' if refs == expect else '否，检查缺失或重复'}", ""]
    else:
        out += ["## 7 参考文献", "- 未识别到编号条目", ""]

    # 8 声明
    need = ["作者贡献", "基金", "数据可用性", "利益冲突"]
    missing = [k for k in need if k not in body]
    out += ["## 8 声明段落", f"- 缺失：{'、'.join(missing) if missing else '无'}", ""]

    # 9 其他
    long_paras = [p for p in paras if len(p) > 600 and "参考文献" not in p]
    out += ["## 9 其他",
            f"- 英文直引号：{main.count(chr(34))} 处（中文正文应为 0）",
            f"- 超长段落（>600 字）：{len(long_paras)} 段"]
    for p in long_paras[:4]:
        out.append(f"  - {p[:36]}…（{len(p)} 字）")
    out.append("")
    return "\n".join(out)


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    path = Path(sys.argv[1])
    if not path.exists():
        print(f"文件不存在：{path}")
        sys.exit(1)
    paras = read_docx(path) if path.suffix.lower() == ".docx" else read_md(path)
    print(audit(paras, path.name))


if __name__ == "__main__":
    main()
