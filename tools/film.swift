// Small helper for films: film grab <in.mov> <seconds> <out.jpg>
import AVFoundation
import AppKit
let a = CommandLine.arguments
if a.count >= 5 && a[1] == "grab" {
    let g = AVAssetImageGenerator(asset: AVURLAsset(url: URL(fileURLWithPath: a[2])))
    g.requestedTimeToleranceBefore = .zero; g.requestedTimeToleranceAfter = .zero
    let s = DispatchSemaphore(value: 0)
    g.generateCGImageAsynchronously(for: CMTime(seconds: Double(a[3])!, preferredTimescale: 60000)) { im, _, e in
        if let im { try? NSBitmapImageRep(cgImage: im).representation(using: .jpeg, properties: [.compressionFactor: 0.88])!.write(to: URL(fileURLWithPath: a[4])) } else { print("no picture", e as Any) }
        s.signal()
    }
    s.wait()
}
