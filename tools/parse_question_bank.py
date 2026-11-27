#!/usr/bin/env python3
"""把 Markdown 题库解析成 JSON，喂给 templates/drill.html（刷题页）。

解决的问题：手抄 40 多道选择题到网页里，一定会抄错答案。
脚本解析比手抄可靠，而且能立刻校验（答案是否在选项里、单选是否只有一个答案）。

输入的 Markdown 约定（很宽松，按这个写就行）：

    ## 第2章 电解质溶液

    **Q1（单选）** 0.10 mol/L HAc 的 pH 约为（　）
    A. 2.88　B. 4.76　C. 1.00　D. 7.00

    > 解：先查条件 c/Ka≥500，再用 [H⁺]=√(Ka·c)。**A**

    **Q2（多选）** 下列说法正确的有（　）
    A. ……　B. ……　C. ……

    > 解：……。**A、C**

要点：
  * 题干行以 `**Q<数字>（单选|多选）**` 开头，括号里可以带分值（"单选 2 分"）；
  * 选项用中文全角空格 `　` 或换行分隔，形如 `A. xxx`；
  * 答案写在解析里的 `**A**` 或 `**A、C**`，或 `→ A`。

用法：
    python parse_question_bank.py 押题库.md -o questions.json
    python parse_question_bank.py 押题库.md --check      # 只做校验，不输出文件
"""

import argparse
import json
import re
import sys


def parse(md_text):
    questions = []
    # 按 "## 章节" 切块（前面补一个换行，否则文件开头就是标题时会漏掉第一段）
    for section in re.split(r"\n## ", "\n" + md_text)[1:]:
        head, _, body = section.partition("\n")
        chapter = head.strip().split(" ")[0]        # "第2章 电解质溶液" -> "第2章"
        if not chapter.startswith("第"):
            continue
        # 按 "**Q<num>" 切题
        for chunk in re.split(r"\n\*\*Q", "\n" + body)[1:]:
            m = re.match(r"(\d+)（(单选|多选)[^）]*）\*\*\s*(.*)", chunk, re.S)
            if not m:
                continue
            num, kind, rest = int(m.group(1)), m.group(2), m.group(3)
            lines = [l.strip() for l in rest.split("\n") if l.strip()]
            if not lines:
                continue
            stem = lines[0]

            opts = []
            for line in lines[1:]:
                for part in re.split(r"　+", line):
                    part = part.strip()
                    if re.match(r"^[A-E][．.、]", part):
                        opts.append(part)

            exp = " ".join(l.lstrip("> ").strip() for l in lines if l.startswith(">"))

            answers = re.findall(r"\*\*([A-E](?:、[A-E])*)\*\*", exp) or \
                      re.findall(r"→\s*([A-E](?:、[A-E])*)", exp)

            if len(opts) < 2 or not answers:
                # 排序题、案例题没有 ABC 选项，正常跳过
                continue

            questions.append({
                "no": num,
                "ch": chapter,
                "kind": kind,
                "stem": stem,
                "opts": opts,
                "ans": list(answers[-1].replace("、", "")),
                "exp": exp,
            })
    return questions


def check(questions):
    """答案必须落在选项里；单选一个答案、多选至少两个。"""
    problems = []
    for q in questions:
        letters = [o[0] for o in q["opts"]]
        if any(a not in letters for a in q["ans"]):
            problems.append(f"Q{q['no']} 答案不在选项里：{q['ans']} vs {letters}")
        if q["kind"] == "单选" and len(q["ans"]) != 1:
            problems.append(f"Q{q['no']} 是单选却有 {len(q['ans'])} 个答案")
        if q["kind"] == "多选" and len(q["ans"]) < 2:
            problems.append(f"Q{q['no']} 是多选却只有 1 个答案")
        if not q["exp"]:
            problems.append(f"Q{q['no']} 缺解析")
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("markdown", help="题库 Markdown 文件")
    ap.add_argument("-o", "--out", help="输出的 JSON 路径")
    ap.add_argument("--check", action="store_true", help="只校验并打印统计")
    args = ap.parse_args()

    with open(args.markdown, encoding="utf-8") as fh:
        questions = parse(fh.read())

    if not questions:
        sys.exit("没有解析到题目，检查格式是否符合文件头的约定")

    problems = check(questions)
    single = sum(1 for q in questions if q["kind"] == "单选")
    multi = len(questions) - single
    print(f"解析到 {len(questions)} 题（单选 {single} / 多选 {multi}）")
    if problems:
        print(f"发现 {len(problems)} 个问题：")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("校验通过：答案都在选项内，单选/多选数量正确，每题都有解析")

    if not args.check:
        if not args.out:
            sys.exit("请用 -o 指定输出文件，或加 --check 只校验")
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(questions, fh, ensure_ascii=False, indent=1)
        print(f"已写入 {args.out}")


if __name__ == "__main__":
    main()
