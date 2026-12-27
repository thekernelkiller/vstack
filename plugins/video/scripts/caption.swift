// Renders a caption PNG with CoreText (correct shaping for every script).
// usage: caption OUT.png WIDTH "TEXT" [FONT] [SIZE] [HEXCOLOR] [STYLE: pill|stroke|plain]
import AppKit
let a = CommandLine.arguments
let out = a[1], width = CGFloat(Double(a[2])!), text = a[3]
let fontName = a.count > 4 ? a[4] : "HelveticaNeue-Bold"
let size = CGFloat(a.count > 5 ? Double(a[5])! : 40)
let hex = a.count > 6 ? a[6] : "FFFFFF"
let style = a.count > 7 ? a[7] : "stroke"
func color(_ h: String) -> NSColor {
    var v: UInt64 = 0; Scanner(string: h).scanHexInt64(&v)
    return NSColor(srgbRed: CGFloat((v >> 16) & 255) / 255, green: CGFloat((v >> 8) & 255) / 255, blue: CGFloat(v & 255) / 255, alpha: 1)
}
let font = NSFont(name: fontName, size: size) ?? NSFont.boldSystemFont(ofSize: size)
let para = NSMutableParagraphStyle(); para.alignment = .center; para.lineHeightMultiple = 1.05
let pad: CGFloat = style == "pill" ? size * 0.45 : size * 0.25
let maxW = width - 2 * pad - 20
func attrs(_ stroke: Bool) -> [NSAttributedString.Key: Any] {
    var d: [NSAttributedString.Key: Any] = [.font: font, .paragraphStyle: para, .foregroundColor: color(hex)]
    if stroke { d[.strokeColor] = NSColor.black; d[.strokeWidth] = 9.0; d[.foregroundColor] = NSColor.black }
    return d
}
let s = NSAttributedString(string: text, attributes: attrs(false))
let bound = s.boundingRect(with: NSSize(width: maxW, height: 2000), options: [.usesLineFragmentOrigin, .usesFontLeading])
let h = ceil(bound.height) + 2 * pad
let w = style == "pill" ? min(width, ceil(bound.width) + 2 * pad + 8) : width
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(w), pixelsHigh: Int(h), bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
let rect = NSRect(x: (w - maxW) / 2, y: pad - (style == "pill" ? 0 : 0), width: maxW, height: ceil(bound.height))
if style == "pill" {
    let bg = NSBezierPath(roundedRect: NSRect(x: 0, y: 0, width: w, height: h), xRadius: size * 0.35, yRadius: size * 0.35)
    NSColor(white: 0, alpha: 0.72).setFill(); bg.fill()
} else if style == "plain" {
    let sh = NSShadow(); sh.shadowColor = NSColor(white: 0, alpha: 0.45); sh.shadowBlurRadius = size * 0.22; sh.shadowOffset = .zero; sh.set()
} else {
    let sh = NSShadow(); sh.shadowColor = NSColor(white: 0, alpha: 0.8); sh.shadowBlurRadius = size * 0.3; sh.shadowOffset = .zero; sh.set()
    NSAttributedString(string: text, attributes: attrs(true)).draw(with: rect, options: [.usesLineFragmentOrigin])
    NSShadow().set()
}
s.draw(with: rect, options: [.usesLineFragmentOrigin])
NSGraphicsContext.restoreGraphicsState()
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: out))
