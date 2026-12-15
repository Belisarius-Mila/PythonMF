// Local Vision classification and OCR. No network, Photos access or face identification.
import Foundation
import Vision
import ImageIO

struct Sample: Codable {
    let labels: [String]
    let text: String
}

let input = FileHandle.standardInput.readDataToEndOfFile()
guard input.count <= 4 * 1024 * 1024,
      let images = try? JSONDecoder().decode([Data].self, from: input),
      !images.isEmpty, images.count <= 8 else { exit(2) }
var samples: [Sample] = []
for jpeg in images {
    guard jpeg.count <= 512 * 1024,
          let src = CGImageSourceCreateWithData(jpeg as CFData, nil),
          let image = CGImageSourceCreateImageAtIndex(src, 0, nil) else { exit(3) }
    let scene = VNClassifyImageRequest()
    let ocr = VNRecognizeTextRequest()
    ocr.recognitionLevel = .accurate
    ocr.usesLanguageCorrection = false
    let supported = try ocr.supportedRecognitionLanguages()
    let languages = ["cs-CZ","en-US","de-DE"].filter { supported.contains($0) }
    if !languages.isEmpty { ocr.recognitionLanguages = languages }
    let handler = VNImageRequestHandler(cgImage: image, options: [:])
    try handler.perform([scene, ocr])
    let labels = (scene.results ?? []).filter { $0.confidence >= 0.25 }.prefix(7)
        .map { $0.identifier.replacingOccurrences(of: "_", with: " ") }
    let lines = (ocr.results ?? []).prefix(40).compactMap { $0.topCandidates(1).first }
        .filter { $0.confidence >= 0.45 }.map { $0.string }
    samples.append(Sample(labels: labels, text: String(lines.joined(separator: " ").prefix(1000))))
}
FileHandle.standardOutput.write(try JSONEncoder().encode(samples))
