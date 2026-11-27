# exam-cram-kit

把一学期的课程讲义，在 24–48 小时内变成 **可检索全文 + 分章公式表 + 可刷题库 + 考场一页纸** 的工具箱与方法论。

> 面向的场景：课程讲义只有 PPT/PDF、全是图片抽不出文字、考试就在两天后、真正能坐下来学的时间只剩几个小时。

## 这套东西解决什么问题

临考前最浪费时间的四件事：

1. **讲义是图片**——`Ctrl+F` 搜不到任何概念，翻 70 页找一个公式。
2. **不知道考什么**——按目录从头看，把"老师明确说不学"的章节也读了。
3. **只看不做**——把公式抄了一遍，考场上仍然用错条件。
4. **资料越攒越多**——做了 20 页笔记，考前 20 分钟不知道该看哪一页。

这个仓库给出的答案是四个可落地的动作：**OCR 全文 → 从讲义里挖出考试边界 → 把题变成能自动判定的练习 → 压缩成考前 20 分钟能过完的纸**。

## 目录

```
exam-cram-kit/
├── docs/
│   ├── method.md           # 六步法：从一堆 PDF 到进考场
│   ├── ocr-pipeline.md     # 图片型 PDF 怎么变成可检索文本（macOS 免费方案）
│   └── lessons-learned.md  # 踩坑清单：真实用过之后才知道的 8 件事
├── tools/
│   ├── ocr.swift           # macOS Vision 批量 OCR（离线、无需 API key）
│   ├── run_ocr.py          # PDF → PNG → 文本（带页码定位）
│   └── parse_question_bank.py  # Markdown 题库 → JSON（自动校验答案）
└── templates/
    ├── sprint-plan.md      # 倒计时冲刺单（逐格勾选 + 砍课顺序）
    ├── one-pager.md        # 考前 20 分钟看的一页纸
    ├── error-log.md        # 错题清单（按错因分类）
    └── drill.html          # 刷题页：填进题库就能用，自动判定 + 解析
```

## 快速开始

```bash
# 1. 讲义数字化（图片型 PDF 必需；本来就是文字型的可跳过）
cd tools
swiftc -O -module-cache-path /tmp/mcache ocr.swift -o ocr
pip install pypdfium2 pillow
python run_ocr.py --src ../讲义 --out ../讲义文本 --png /tmp/slides --ocr-bin ./ocr --rotate 90

# 2. 题库变成可刷的页面
python parse_question_bank.py 押题库.md -o questions.json --check
# 把 questions.json 的内容贴进 templates/drill.html 的 QUESTIONS / MCQ 数组

# 3. 倒计时安排
cp templates/sprint-plan.md 我的冲刺单.md，按剩下的小时数填时间格
```

## 方法论一句话

> **不要先学，先确认边界；不要整理资料，直接产出考场能用的纸。**

- 边界来自讲义本身：目录页、"（不学）"标注、以及老师给的 **掌握 / 熟悉 / 了解** 三档要求
- 公式必须带**适用条件**（例如 `[H⁺]=√(Ka·c)` 要求 `cKa≥20Kw` 且 `c/Ka≥500`）
- 每一种"会做但拿不全分"的题型，都要有一份**满分答卷格式**示例
- 最后 12 小时只做三件事：刷题 → 记录错因 → 背一页纸

细节见 [`docs/method.md`](docs/method.md)。

## 一次真实使用的记录（脱敏）

| 项 | 情况 |
|---|---|
| 课程 | 某医学院校基础课，7 章 |
| 资料 | 10 份雨课堂导出 PDF，共 508 页，全部为图片，pdftotext 只能得到页眉页脚 |
| 距离考试 | 约 42 小时，扣掉上课与睡觉后真实可用约 6 小时 |
| 产出 | 508 页 OCR 全文、7 章公式表、45 道原题 + 解析、17 道变式题、3 张考场纸、一个双模式刷题页 |
| 事后复盘 | 题库与自测跑通（第 1 章 5/5 正确），但后 6 章的讲授因时间耗尽未完成 —— 这正是 [`docs/lessons-learned.md`](docs/lessons-learned.md) 里第 8 条的来源：**资料生产不等于学习发生** |

## 不包含什么

- **不包含任何课程讲义原文或题目原文**（版权原因，且每门课都不同）
- 不承诺押中题。这套东西提高的是"已会内容的得分率"，不是"不会内容的命中率"

## License

MIT
