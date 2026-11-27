#!/usr/bin/env python3
"""把图片型 PDF 批量转成可检索文本。

为什么需要它：
    很多课程讲义是 PPT → PDF 导出的，每页内容其实是一张图。
    直接抽文字只能拿到页眉页脚，正文一个字都没有。
    做法：用 pypdfium2 把每页渲染成 PNG → 交给 OCR（macOS Vision / tesseract）→ 拼成带页码的 txt。

依赖：
    pip install pypdfium2 pillow
    以及可执行文件 ocr（见 ocr.swift，macOS 内置 Vision）

用法：
    python run_ocr.py --src ./lecture_pdfs --out ./ocr_text --png /tmp/slides \
        --ocr-bin ./ocr --rotate 90

    --rotate 90 很常见：横版幻灯片塞进竖版 PDF，渲染出来是躺倒的，要先转正再识别。
"""

import argparse
import os
import subprocess
import sys

import pypdfium2 as pdfium


def render_pdf(pdf_path, png_root, scale=2.0, rotate=0):
    """把 PDF 每页渲染成 PNG，返回图片路径列表。"""
    name = os.path.splitext(os.path.basename(pdf_path))[0]
    safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)
    png_dir = os.path.join(png_root, safe)
    os.makedirs(png_dir, exist_ok=True)

    doc = pdfium.PdfDocument(pdf_path)
    paths = []
    for i in range(len(doc)):
        img = doc[i].render(scale=scale).to_pil()
        if rotate:
            img = img.rotate(rotate, expand=True)
        p = os.path.join(png_dir, f"p{i + 1:03d}.png")
        img.save(p)
        paths.append(p)
    return paths


def ocr_batch(ocr_bin, paths, batch=20):
    """分批调用 OCR 可执行文件，返回与 paths 等长的文本列表。"""
    texts = []
    for j in range(0, len(paths), batch):
        chunk = paths[j:j + batch]
        r = subprocess.run([ocr_bin] + chunk, capture_output=True, text=True)
        cur, buf = None, {}
        for line in r.stdout.split("\n"):
            if line.startswith("===FILE "):
                cur = line[len("===FILE "):].replace(" ===", "").strip()
                buf[cur] = []
            elif cur:
                buf[cur].append(line)
        texts.extend("\n".join(buf.get(p, [])) for p in chunk)
    return texts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="PDF 所在目录")
    ap.add_argument("--out", required=True, help="输出 txt 目录")
    ap.add_argument("--png", required=True, help="PNG 中间文件目录（可随时删除）")
    ap.add_argument("--ocr-bin", default="./ocr", help="OCR 可执行文件路径")
    ap.add_argument("--scale", type=float, default=2.0, help="渲染倍率，太小会认不出公式")
    ap.add_argument("--rotate", type=int, default=0, help="渲染后旋转角度（横版 PPT 常用 90）")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    pdfs = sorted(f for f in os.listdir(args.src) if f.lower().endswith(".pdf"))
    if not pdfs:
        sys.exit(f"没有在 {args.src} 找到 PDF")

    for pdf in pdfs:
        src = os.path.join(args.src, pdf)
        paths = render_pdf(src, args.png, args.scale, args.rotate)
        texts = ocr_batch(args.ocr_bin, paths)

        stem = os.path.splitext(pdf)[0]
        with open(os.path.join(args.out, stem + ".txt"), "w") as fh:
            fh.write(f"# {stem}\n# source: {src}\n# pages: {len(paths)}\n\n")
            for i, t in enumerate(texts):
                fh.write(f"\n--- p{i + 1} ---\n{t}\n")
        print(f"DONE {stem} ({len(paths)} pages)", flush=True)


if __name__ == "__main__":
    main()
