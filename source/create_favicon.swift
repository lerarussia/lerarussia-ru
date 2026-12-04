import Foundation
import CoreText
import CoreGraphics
import ImageIO

let root = URL(fileURLWithPath: CommandLine.arguments.count > 1 ? CommandLine.arguments.last! : "valeria-site/prototype", isDirectory: true)
let font = CTFontCreateWithName("Georgia-Bold" as CFString, 100, nil)
let characters: [UniChar] = Array("ВТ".utf16)
var glyphs = [CGGlyph](repeating: 0, count: characters.count)
guard CTFontGetGlyphsForCharacters(font, characters, &glyphs, characters.count) else { fatalError("Missing Cyrillic glyphs") }
var advances = [CGSize](repeating: .zero, count: glyphs.count)
CTFontGetAdvancesForGlyphs(font, .horizontal, glyphs, &advances, glyphs.count)
var paths = [CGPath]()
var offset: CGFloat = 0
for (index, glyph) in glyphs.enumerated() {
    var translation = CGAffineTransform(translationX: offset, y: 0)
    guard let path = CTFontCreatePathForGlyph(font, glyph, nil)?.copy(using: &translation) else { fatalError("Missing outline") }
    paths.append(path)
    offset += advances[index].width - 1.5
}
let bounds = paths.reduce(CGRect.null) { $0.union($1.boundingBoxOfPath) }
let scale: CGFloat = 51 / bounds.width
let tx: CGFloat = (64 - bounds.width * scale) / 2 - bounds.minX * scale
let ty: CGFloat = (64 - bounds.height * scale) / 2 - bounds.minY * scale
let colorSpace = CGColorSpace(name: CGColorSpace.sRGB)!
let background = CGColor(colorSpace: colorSpace, components: [CGFloat(34)/255,CGFloat(28)/255,CGFloat(38)/255,1])!
let colors = [CGColor(colorSpace: colorSpace, components: [CGFloat(210)/255,CGFloat(146)/255,CGFloat(193)/255,1])!, CGColor(colorSpace: colorSpace, components: [CGFloat(185)/255,CGFloat(196)/255,CGFloat(103)/255,1])!]
let hex = ["#d292c1", "#b9c467"]
func number(_ value: CGFloat) -> String { String(format: "%.4f", Double(value)) }
func point(_ p: CGPoint) -> String { number(p.x) + " " + number(p.y) }
func svgPath(_ path: CGPath) -> String {
    var result = ""
    path.applyWithBlock { pointer in
        let e = pointer.pointee
        switch e.type {
        case .moveToPoint: result += "M" + point(e.points[0])
        case .addLineToPoint: result += "L" + point(e.points[0])
        case .addQuadCurveToPoint: result += "Q" + point(e.points[0]) + " " + point(e.points[1])
        case .addCurveToPoint: result += "C" + point(e.points[0]) + " " + point(e.points[1]) + " " + point(e.points[2])
        case .closeSubpath: result += "Z"
        @unknown default: fatalError("Unknown path element")
        }
    }
    return result
}
let svgShapes = paths.enumerated().map { "<path fill=\"\(hex[$0.offset])\" d=\"\(svgPath($0.element))\"/>" }.joined()
let svg = "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 64 64\"><title>Валерия Титова</title><rect width=\"64\" height=\"64\" rx=\"12\" fill=\"#221c26\"/><g transform=\"translate(\(number(tx)) \(number(64-ty))) scale(\(number(scale)) -\(number(scale)))\">\(svgShapes)</g></svg>"
try svg.write(to: root.appendingPathComponent("favicon.svg"), atomically: true, encoding: .utf8)
for (size, filename) in [(1024,"favicon-master.png"),(180,"apple-touch-icon.png"),(96,"favicon-96x96.png")] {
    guard let context = CGContext(data: nil, width: size, height: size, bitsPerComponent: 8, bytesPerRow: size*4, space: colorSpace, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { fatalError("Cannot render") }
    context.scaleBy(x: CGFloat(size)/64, y: CGFloat(size)/64)
    context.setFillColor(background)
    context.addPath(CGPath(roundedRect: CGRect(x: 0,y: 0,width: 64,height: 64),cornerWidth: 12,cornerHeight: 12,transform: nil))
    context.fillPath()
    context.translateBy(x: tx, y: ty)
    context.scaleBy(x: scale, y: scale)
    for (i,path) in paths.enumerated() { context.setFillColor(colors[i]);context.addPath(path);context.fillPath() }
    guard let image = context.makeImage(), let destination = CGImageDestinationCreateWithURL(root.appendingPathComponent(filename) as CFURL,"public.png" as CFString,1,nil) else { fatalError("Cannot write PNG") }
    CGImageDestinationAddImage(destination,image,nil)
    guard CGImageDestinationFinalize(destination) else { fatalError("Cannot finish PNG") }
}
print("Created SVG outlines and matching PNGs in \(root.path)")
