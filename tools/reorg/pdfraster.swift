// Rasterize every page of a Keynote-exported PDF with Quartz, the renderer that drew it.
// usage: pdfraster IN.pdf OUT_DIR PREFIX WIDTH HEIGHT [SUPERSAMPLE] [FIRST_NUMBER]
import AppKit
import Foundation

let a = CommandLine.arguments
guard a.count >= 6, let doc = CGPDFDocument(URL(fileURLWithPath: a[1]) as CFURL) else { fatalError("usage: pdfraster IN.pdf OUT_DIR PREFIX WIDTH HEIGHT [SS] [FIRST]") }
let out = URL(fileURLWithPath: a[2]), prefix = a[3], w = Int(a[4])!, h = Int(a[5])!
let ss = a.count > 6 ? Int(a[6])! : 1, first = a.count > 7 ? Int(a[7])! : 1
try FileManager.default.createDirectory(at: out, withIntermediateDirectories: true)
let space = CGColorSpace(name: CGColorSpace.sRGB)!
let n = doc.numberOfPages
DispatchQueue.concurrentPerform(iterations: n) { i in
    autoreleasepool {
        guard let page = doc.page(at: i + 1) else { return }
        let box = page.getBoxRect(.mediaBox)
        let big = CGContext(data: nil, width: w * ss, height: h * ss, bitsPerComponent: 8, bytesPerRow: 0, space: space, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
        big.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1)); big.fill(CGRect(x: 0, y: 0, width: w * ss, height: h * ss))
        big.interpolationQuality = .high
        big.scaleBy(x: CGFloat(w * ss) / box.width, y: CGFloat(h * ss) / box.height)
        big.translateBy(x: -box.minX, y: -box.minY)
        big.drawPDFPage(page)
        var img = big.makeImage()!
        if ss > 1 {
            let small = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0, space: space, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
            small.interpolationQuality = .high
            small.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
            img = small.makeImage()!
        }
        let rep = NSBitmapImageRep(cgImage: img)
        let name = String(format: "%@-%04d.png", prefix, first + i)
        try! rep.representation(using: .png, properties: [:])!.write(to: out.appendingPathComponent(name))
    }
}
print("{\"pages\": \(n)}")
