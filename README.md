# fwx-paper

> 中文林学 / 遥感论文的写作与改稿工作流，打包为一个 WorkBuddy skill。
> A WorkBuddy skill for writing and revising Chinese forestry / remote-sensing manuscripts.

## 这是什么

不是通用写作课，而是一套固定的改稿顺序：**先定结构，再写中心句，最后才动字词；图要能脱离正文看懂；数字和措辞留有余地。**

规则来自三处：多轮审稿意见（44 条）、一篇同刊样文的版式拆解、若干次实际返工的记录。适合方法类中文论文（遥感估测、森林参数反演、无人机观测）。

## 内容

```
fwx-paper/
├── SKILL.md                      # 六步工作流 + 15 问自检
├── references/
│   ├── writing-preferences.md    # 语体、段落、摘要、数字、术语、禁用词
│   ├── section-playbook.md       # 逐节模板与正反例
│   ├── figure-recipes.md         # 六类图的尺寸、字号、版式、配色
│   ├── table-formula-refs.md     # 三线表、文字公式、参考文献、docx 排版
│   └── revision-rules.md         # 44 条修改规则（按四类归并）
├── scripts/
│   ├── audit_manuscript.py       # 文稿机械自检
│   └── check_figures.py          # 图件字号 / DPI / 画布检查
└── assets/
    └── manuscript-skeleton.md    # 中文论文骨架
```

## 安装

WorkBuddy 用户级 skill 目录：

```bash
git clone https://github.com/fwx0721/fwx-paper-repo.git ~/.workbuddy/skills/fwx-paper
```

Windows 默认路径为 `C:\Users\<user>\.workbuddy\skills\fwx-paper`。也可直接解压 zip 到该目录。

安装后在对话里说“用 fwx-paper 改这篇”“按审稿意见改稿”“投稿前检查”即可触发。

## 脚本

```bash
# 文稿自检：摘要长度、关键词、绝对化表述、小数位、千分位、图表编号、参考文献、声明段落
python scripts/audit_manuscript.py 稿件.docx

# 图件检查：PDF 最小字号、画布宽度；PNG 分辨率
python scripts/check_figures.py figures/
```

两个脚本只报可疑项，不替代人工判断。`check_figures.py` 需要 `pymupdf`（PDF）与 `Pillow`（PNG），缺失时自动跳过对应检查。

## 核心规则速览

| 项 | 规则 |
|---|---|
| 结构 | 方法章只保留 2.1 研究区、2.2 数据、2.3 方法；结果三节；讨论三节 |
| 段落 | 总分总；段长 150—300 字；同节段落长度差 ≤1.5 倍 |
| 摘要 | 250—350 字；首句大背景、末句大意义；方法只留流程链 |
| 数字 | 千分位用空格；R² 三位；RMSE 三位；百分比一位 |
| 图表 | 图随文排、先表后图；四边框、刻度朝内、字号 ≥7 pt |
| 语言 | 不用“只有……才……”“填补空白”；无检验不写“显著优于” |

## 许可

MIT。规则可自由复用与修改，转载注明来源即可。

## 说明

仓库为公开版：审稿意见只保留规则，不逐字引用；示例中的具体结果以占位符代替。
