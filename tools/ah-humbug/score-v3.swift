import Foundation
import AVFoundation
struct Note: Decodable { let t:Double; let d:Double; let p:Int; let n:Int; let v:Int }
let args=CommandLine.arguments
let notes=try JSONDecoder().decode([Note].self,from:Data(contentsOf:URL(fileURLWithPath:args[1])))
let engine=AVAudioEngine()
let format=AVAudioFormat(standardFormatWithSampleRate:48000,channels:2)!
var instruments:[Int:AVAudioUnitSampler]=[:]
for p in Set(notes.map{$0.p}) {
 let s=AVAudioUnitSampler();engine.attach(s);engine.connect(s,to:engine.mainMixerNode,format:format)
 try s.loadSoundBankInstrument(at:URL(fileURLWithPath:"/System/Library/Components/CoreAudio.component/Contents/Resources/gs_instruments.dls"),program:UInt8(p),bankMSB:UInt8(kAUSampler_DefaultMelodicBankMSB),bankLSB:0)
 instruments[p]=s
}
try engine.enableManualRenderingMode(.offline,format:format,maximumFrameCount:512)
try engine.start()
struct Event { let frame:Int; let p:Int; let n:Int; let v:Int }
var events:[Event]=[]
for n in notes {events.append(Event(frame:Int(n.t*48000),p:n.p,n:n.n,v:n.v));events.append(Event(frame:Int((n.t+n.d)*48000),p:n.p,n:n.n,v:0))}
events.sort{$0.frame == $1.frame ? $0.v < $1.v : $0.frame < $1.frame}
let file=try AVAudioFile(forWriting:URL(fileURLWithPath:args[2]),settings:format.settings)
let buffer=AVAudioPCMBuffer(pcmFormat:format,frameCapacity:512)!
var frame=0;var index=0
let end=Int(31.75*48000)
while frame<end {
 while index<events.count && events[index].frame<=frame {let e=events[index]; if e.v==0 {instruments[e.p]!.stopNote(UInt8(e.n),onChannel:0)} else {instruments[e.p]!.startNote(UInt8(e.n),withVelocity:UInt8(e.v),onChannel:0)};index+=1}
 let next=index<events.count ? events[index].frame:end
 let count=min(512,min(end-frame,max(1,next-frame)))
 let status=try engine.renderOffline(AVAudioFrameCount(count),to:buffer)
 if status == .success {try file.write(from:buffer);frame+=count}
 else if status == .error {fatalError("Offline rendering failed")}
}
engine.stop()
