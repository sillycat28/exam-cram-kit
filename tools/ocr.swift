// macOS Vision 批量 OCR：把图片转成中文文本（离线、免费、无需 API key）
//
// 编译：
//   swiftc -O -module-cache-path /tmp/mcache ocr.swift -o ocr
//   （macOS 沙箱下必须显式指定 -module-cache-path，否则写不进系统缓存目录）
//
// 用法：
//   ./ocr page1.png page2.png ...        # 每张图输出 "===FILE <路径> ===" 加识别文本
//
// 适用场景：雨课堂 / PPT 导出的 PDF 每页其实是图片，pdftotext 只能拿到页眉页脚。
// 先用 run_ocr.py 把 PDF 渲染成 PNG，再用本程序识别。

import Foundation
import Vision
import AppKit

let args = CommandLine.arguments
guard args.count > 1 else {
    FileHandle.standardError.write("usage: ocr <image> [<image> ...]\n".data(using: .utf8)!)
    exit(2)
}

for path in args.dropFirst() {
    guard let img = NSImage(contentsOfFile: path),
          let tiff = img.tiffRepresentation,
          let bmp = NSBitmapImageRep(data: tiff),
          let cg = bmp.cgImage else {
        FileHandle.standardError.write("FAIL \(path)\n".data(using: .utf8)!)
        continue
    }

    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.recognitionLanguages = ["zh-Hans", "en-US"]
    req.usesLanguageCorrection = false   // 公式和化学式不要被"纠错"成别的词

    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    do { try handler.perform([req]) } catch { continue }

    var lines: [String] = []
    if let obs = req.results {
        for o in obs {
            if let c = o.topCandidates(1).first { lines.append(c.string) }
        }
    }
    print("===FILE \(path) ===")
    print(lines.joined(separator: "\n"))
}
