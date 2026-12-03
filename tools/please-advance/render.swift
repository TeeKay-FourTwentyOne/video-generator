// A deliberately small DrawingML consumer for this film's explicit geometry.
// Reads the authored XML. It never rebuilds the picture from the animation plan.
import AppKit
import Foundation

func child(_ e: XMLElement, _ name: String) -> XMLElement? {
    return e.children?.compactMap { $0 as? XMLElement }.first { $0.localName == name }
}
func kids(_ e: XMLElement, _ name: String) -> [XMLElement] {
    return e.children?.compactMap { $0 as? XMLElement }.filter { $0.localName == name } ?? []
}
func attr(_ e: XMLElement, _ key: String, _ fallback: String = "") -> String {
    return e.attribute(forName: key)?.stringValue ?? fallback
}
func num(_ e: XMLElement, _ key: String, _ fallback: Double = 0) -> Double {
    return Double(attr(e,key)) ?? fallback
}
func color(_ e: XMLElement?) -> NSColor? {
    guard let e=e, let sf=child(e,"solidFill"), let rgb=child(sf,"srgbClr"),
          let n=UInt32(attr(rgb,"val"),radix:16) else { return nil }
    return NSColor(srgbRed:Double((n>>16)&255)/255,green:Double((n>>8)&255)/255,blue:Double(n&255)/255,alpha:1)
}
func point(_ e: XMLElement, _ sx: Double, _ sy: Double) -> NSPoint {
    return NSPoint(x:num(e,"x")*sx,y:num(e,"y")*sy)
}
func render(_ source: URL, _ output: URL, _ width: Int, _ height: Int) throws {
    let document=try XMLDocument(contentsOf:source,options:[])
    guard let root=document.rootElement(), let cs=child(root,"cSld"),let tree=child(cs,"spTree") else { throw NSError(domain:"Missing slide",code:1) }
    let space=CGColorSpace(name:CGColorSpace.sRGB)!
    let ctx=CGContext(data:nil,width:width,height:height,bitsPerComponent:8,bytesPerRow:width*4,space:space,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.setFillColor(NSColor.white.cgColor);ctx.fill(CGRect(x:0,y:0,width:width,height:height))
    ctx.translateBy(x:0,y:Double(height));ctx.scaleBy(x:Double(width)/1280,y:-Double(height)/720)
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current=NSGraphicsContext(cgContext:ctx,flipped:true)
    ctx.setShouldAntialias(true)
    for sp in kids(tree,"sp") {
        guard let props=child(sp,"spPr"),let transform=child(props,"xfrm"),let off=child(transform,"off"),let ext=child(transform,"ext") else { throw NSError(domain:"Missing transform",code:2) }
        let x=num(off,"x")/9525,y=num(off,"y")/9525,w=num(ext,"cx")/9525,h=num(ext,"cy")/9525
        let rect=NSRect(x:x,y:y,width:w,height:h)
        let path=NSBezierPath()
        if let geom=child(props,"prstGeom") {
            let preset=attr(geom,"prst")
            if preset=="rect" { path.appendRect(rect) }
            else if preset=="ellipse" { path.appendOval(in:rect) }
            else { throw NSError(domain:"Unsupported preset: "+preset,code:3) }
        } else if let geom=child(props,"custGeom"),let list=child(geom,"pathLst") {
            for p in kids(list,"path") {
                let sx=w/num(p,"w"),sy=h/num(p,"h")
                for cmd in p.children?.compactMap({$0 as? XMLElement}) ?? [] {
                    switch cmd.localName {
                    case "moveTo":
                        let pt=point(child(cmd,"pt")!,sx,sy);path.move(to:NSPoint(x:pt.x+x,y:pt.y+y))
                    case "lnTo":
                        let pt=point(child(cmd,"pt")!,sx,sy);path.line(to:NSPoint(x:pt.x+x,y:pt.y+y))
                    case "close":path.close()
                    default:throw NSError(domain:"Unsupported path command",code:4)
                    }
                }
            }
        } else { throw NSError(domain:"Missing geometry",code:5) }
        if let c=color(props) { c.setFill();path.fill() }
        if let ln=child(props,"ln"),let c=color(ln) {
            path.lineWidth=num(ln,"w",9525)/9525;path.lineCapStyle = .butt;path.lineJoinStyle = .round
            c.setStroke();path.stroke()
        }
        if let tx=child(sp,"txBody") {
            let ps=kids(tx,"p")
            let text=NSMutableAttributedString(string:"")
            for (i,p) in ps.enumerated() {
                let style=NSMutableParagraphStyle()
                let alignment=child(p,"pPr").map {attr($0,"algn")} ?? "l"
                style.alignment=alignment=="ctr" ? .center : alignment=="r" ? .right : .left
                style.lineBreakMode = .byClipping
                for r in kids(p,"r") {
                    let rp=child(r,"rPr")!
                    let family=child(rp,"latin").map {attr($0,"typeface")} ?? "Arial"
                    let size=num(rp,"sz",1800)/75
                    let font=NSFont(name:family,size:size) ?? NSFont.systemFont(ofSize:size)
                    let chosen=attr(rp,"b")=="1" ? NSFontManager.shared.convert(font,toHaveTrait:.boldFontMask) : font
                    let value=child(r,"t")?.stringValue ?? ""
                    text.append(NSAttributedString(string:value,attributes:[.font:chosen,.foregroundColor:color(rp) ?? NSColor.black,.paragraphStyle:style]))
                }
                if i<ps.count-1 { text.append(NSAttributedString(string:"\n",attributes:text.attributes(at:max(0,text.length-1),effectiveRange:nil))) }
            }
            let bounds=text.boundingRect(with:NSSize(width:w,height:10000),options:[.usesLineFragmentOrigin,.usesFontLeading])
            let textY=y+max(0,(h-bounds.height)/2)
            text.draw(with:NSRect(x:x,y:textY,width:w,height:max(h,bounds.height)),options:[.usesLineFragmentOrigin,.usesFontLeading])
        }
    }
    NSGraphicsContext.restoreGraphicsState()
    let rep=NSBitmapImageRep(cgImage:ctx.makeImage()!)
    try rep.representation(using:.png,properties:[:])!.write(to:output)
}

let argv=CommandLine.arguments
guard argv.count==5 else { fatalError("Usage: render XML_DIRECTORY OUTPUT_DIRECTORY WIDTH HEIGHT") }
let input=URL(fileURLWithPath:argv[1]),out=URL(fileURLWithPath:argv[2])
try FileManager.default.createDirectory(at:out,withIntermediateDirectories:true)
let files=try FileManager.default.contentsOfDirectory(at:input,includingPropertiesForKeys:nil).filter{$0.pathExtension=="xml"}.sorted{$0.lastPathComponent<$1.lastPathComponent}
for (i,file) in files.enumerated() {
    try autoreleasepool { try render(file,out.appendingPathComponent(file.deletingPathExtension().lastPathComponent+".png"),Int(argv[3])!,Int(argv[4])!) }
    if (i+1)%20==0 || i==files.count-1 { print("Rendered \(i+1)/\(files.count)");fflush(stdout) }
}
