# 表格、公式、参考文献与 docx 排版

## 一、三线表

- 顶线 1.5 pt、表头下线 0.75 pt、底线 1.5 pt；无竖线、无阴影、无内部横线。
- 固定列宽（`w:tblLayout type="fixed"`），否则 Word 会把文字挤成三行。
- 文字列左对齐，数字列居中；表头居中。
- 表题在表上方：`表 N　题目`，9—10 pt，居中。
- 表注在表下：说明模型、样本量、缩写、单位。

python-docx 关键写法：

```python
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

t.autofit = False
lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed")
t._tbl.tblPr.append(lay)
for j, w in enumerate(widths_cm):
    t.columns[j].width = Cm(w)

# 单元格边框：表头顶线、首数据行顶线、末行底线
# 注意：不要给无边框的单元格写空的 tcBorders，会覆盖相邻单元的边框
```

## 二、公式

- 不用位图公式。用文字排版：变量斜体、下标真下标。
- 公式居中，编号右对齐，用制表位实现：中心 8 cm、右 16 cm。
- 简单分式写成 `(1/N) Σ(...)`，避免堆叠分式把行高撑大。
- 公式后紧接“式中 … 为 …”，符号与正文一致。

```python
p.paragraph_format.tab_stops.add_tab_stop(Cm(8.0), WD_TAB_ALIGNMENT.CENTER)
p.paragraph_format.tab_stops.add_tab_stop(Cm(16.0), WD_TAB_ALIGNMENT.RIGHT)
p.add_run("\t"); p.add_run("E = 0.55"); ...
```

若期刊要求可编辑公式，再用 Word 公式编辑器重排；交付前在说明里注明。

## 三、参考文献

- 按正文首次出现顺序编号，方括号上标或行内 `[1]`。
- 连续三条以上用 `[1–3]`，两条用 `[1,2]`。
- 列表按编号排列，悬挂缩进 18 pt，字号 9 pt，行距 1.25。
- 近 5—8 年为主；方法学引用给原始文献；不用低质量或过时文献凑数。
- 英文文献作者姓在前、名缩写；期刊名缩写；给 DOI。

## 四、docx 页面与字体

| 项 | 设置 |
|---|---|
| 页面 | A4，上下 2.4 cm，左右 2.5 cm |
| 正文 | 宋体 / Times New Roman，10.5 pt（五号），行距 1.5，首行缩进 2 字符 |
| 一级标题 | 黑体 12 pt 加粗，段前 12 pt |
| 二级标题 | 黑体 10.5 pt 加粗，段前 8 pt |
| 图注/表注 | 9 pt，行距 1.2 |
| 参考文献 | 9 pt，悬挂 18 pt |

- 首行缩进用 `w:firstLineChars="200"`，不要只给 twips，否则 Word 偶发错位。
- 图段设 `keep_with_next`，图与图注不分离。
- 表格前后各留 6 pt，表后空段行距 1.0。

## 五、编号与交叉引用

- 图、表、公式各自连续编号；正文首次引用必须早于图出现的位置。
- 图注格式：`图 N　总名。(a) …；(b) …`。
- 表注格式：`表 N　题目`。
- 公式编号：`(1)` 右对齐；正文用“式（1）”。

## 六、交付检查

- 三线表是否只有三条线，表头有无阴影。
- 列宽是否固定，文字列是否左对齐。
- 公式是否同一字号、编号是否右对齐。
- 参考文献编号是否连续、是否有未引用条目。
- 图注是否分述 a/b/c，图内是否残留标题。
