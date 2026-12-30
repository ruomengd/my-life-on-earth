import AppKit
import Photos
import Network
import CoreImage.CIFilterBuiltins
import Darwin
func wifi()->String?{
 var list:UnsafeMutablePointer<ifaddrs>?
 guard getifaddrs(&list)==0,let first=list else{return nil}
 defer{freeifaddrs(first)}
 var node:UnsafeMutablePointer<ifaddrs>?=first
 while let n=node {
 let a=n.pointee;node=a.ifa_next
 guard String(cString:a.ifa_name).hasPrefix("en"),let p=a.ifa_addr,p.pointee.sa_family==AF_INET else{continue}
 var buf=[CChar](repeating:0,count:128)
 getnameinfo(p,socklen_t(p.pointee.sa_len),&buf,128,nil,0,NI_NUMERICHOST)
 let ip=String(cString:buf)
 if ip.hasPrefix("192.168.") || ip.hasPrefix("10.") || (ip.hasPrefix("172.") && (16...31).contains(Int(ip.split(separator:".")[1]) ?? 0)){return ip}
 }
 return nil
}
class Controller:NSObject,NSApplicationDelegate{
 let win=NSWindow(contentRect:NSRect(x:0,y:0,width:540,height:575),styleMask:[.titled,.closable,.miniaturizable],backing:.buffered,defer:false)
 let language=NSPopUpButton(),sub=NSTextField(labelWithString:"")
 var zh:Bool {language.indexOfSelectedItem==1 || (language.indexOfSelectedItem==0 && (Locale.preferredLanguages.first ?? "").hasPrefix("zh"))}
 let title=NSTextField(labelWithString:"My Life on Earth")
 let year=NSPopUpButton(),info=NSTextField(wrappingLabelWithString:""),qr=NSImageView(),stack=NSStackView()
 var server:NWListener?,timer:Timer?
 var selected:Int{Int(year.titleOfSelectedItem!)!}
 var output:URL{root.appendingPathComponent("My Life on Earth \(selected).html")}
 lazy var make=NSButton(title:"连接照片图库并生成",target:self,action:#selector(begin))
 lazy var view=NSButton(title:"打开回放",target:self,action:#selector(show))
 lazy var share=NSButton(title:"手机扫码看",target:self,action:#selector(toggle))
 func applicationShouldTerminateAfterLastWindowClosed(_ sender:NSApplication)->Bool{true}
 func applicationDidFinishLaunching(_ note:Notification){
 if let idx=CommandLine.arguments.firstIndex(of:"--yearbook"){
  let args=Array(CommandLine.arguments.dropFirst(idx+1))
  guard args.count==2,let y=Int(args[0]),(1900...Calendar(identifier:.gregorian).component(.year,from:Date())).contains(y),let run=UUID(uuidString:args[1]) else{NSApp.terminate(nil);return}
  let dir=root.appendingPathComponent("Runs").appendingPathComponent(run.uuidString)
  guard FileManager.default.fileExists(atPath:dir.appendingPathComponent("pending").path) else{NSApp.terminate(nil);return}
  func report(_ outcome:String){
   try? outcome.write(to:dir.appendingPathComponent("status"),atomically:true,encoding:.utf8)
   DispatchQueue.main.async{NSApp.terminate(nil)}
  }
  PHPhotoLibrary.requestAuthorization(for:.readWrite){ status in
   guard status == .authorized || status == .limited else{report("denied");return}
   DispatchQueue.global(qos:.userInitiated).async{
    do{
     _=try generate(y,outputDirectory:dir){msg in
      try? msg.write(to:dir.appendingPathComponent("progress"),atomically:true,encoding:.utf8)
     }
     report(status == .limited ? "limited":"complete")
    }catch Failure.empty{report("empty")}catch{report("failed")}
   }
  }
  return
 }
 win.title="My Life on Earth";win.isReleasedWhenClosed=false;win.center()
 stack.orientation = .vertical;stack.alignment = .centerX;stack.spacing=15
 stack.frame=NSRect(x:20,y:10,width:500,height:545)
 title.font=NSFont(name:"Baskerville-Italic",size:42)
 language.addItems(withTitles:["System / 系统","中文","English"])
 language.selectItem(at:UserDefaults.standard.integer(forKey:"language"))
 language.target=self;language.action=#selector(refresh)
 year.addItems(withTitles:(1...Calendar.current.component(.year,from:Date())).reversed().prefix(130).map{String($0)})
 year.target=self;year.action=#selector(refresh)
 let buttons=NSStackView(views:[view,share]);buttons.spacing=10
 make.controlSize = .large;make.bezelStyle = .rounded;make.keyEquivalent="\r"
 info.alignment = .center;info.widthAnchor.constraint(equalToConstant:455).isActive=true
 qr.widthAnchor.constraint(equalToConstant:180).isActive=true;qr.heightAnchor.constraint(equalToConstant:180).isActive=true
 qr.imageScaling = .scaleProportionallyUpOrDown
 for v in [title,sub,NSStackView(views:[year,language]),make,buttons,info,qr] as [NSView]{stack.addArrangedSubview(v)}
 win.contentView!.addSubview(stack)
 refresh();win.makeKeyAndOrderFront(nil);NSApp.activate(ignoringOtherApps:true)
 if CommandLine.arguments.contains("--generate"){begin()}
 }
 @objc func refresh(){
 stop()
 UserDefaults.standard.set(language.indexOfSelectedItem,forKey:"language")
 title.stringValue=zh ? "我在地球上的日子" : "My Life on Earth"
 win.title=title.stringValue
 title.font=NSFont(name:zh ? "Songti SC" : "Baskerville-Italic",size:38) ?? .systemFont(ofSize:36)
 for (i,item) in language.itemArray.enumerated(){item.title=(zh ? ["跟随系统","中文","英文"] : ["System","Chinese","English"])[i]}
 sub.stringValue=zh ? "选择年份     ·     1 月 1 日  —  12 月 31 日" : "Choose a year   ·   January 1 — December 31"
 view.title=zh ? "打开回放" : "Open replay"
 share.title=zh ? "手机扫码看" : "Watch on iPhone"
 let ready=FileManager.default.fileExists(atPath:output.path)
 view.isEnabled=ready;share.isEnabled=ready
 make.title=PHPhotoLibrary.authorizationStatus(for:.readWrite) == .authorized ? "生成 \(selected) 年回放" : "授权访问照片并生成"
 info.stringValue="只读取带定位的照片，在本机上选片和配文。\n"+(ready ? "已生成的回放可直接打开。":"生成后可用同一无线网络的手机扫码观看。")
 if !zh {
 make.title=PHPhotoLibrary.authorizationStatus(for:.readWrite) == .authorized ? "Create \(selected) replay" : "Allow Photos and create replay"
 info.stringValue="Photos are selected and captioned on this Mac.\nWatch on your iPhone over the same Wi-Fi."
 }
 }
 @objc func begin(){
 stop();let y=selected
 language.isEnabled=false;year.isEnabled=false;make.isEnabled=false;view.isEnabled=false;share.isEnabled=false
 info.stringValue=zh ? "正在连接照片图库…" : "Connecting to Photos…"
 PHPhotoLibrary.requestAuthorization(for:.readWrite){ status in
 guard status == .authorized || status == .limited else{
 DispatchQueue.main.async{self.finish("请在系统设置 → 隐私与安全性 → 照片中允许访问。")};return}
 DispatchQueue.global(qos:.userInitiated).async{
 do{
 _=try generate(y){msg in DispatchQueue.main.async{self.info.stringValue=self.zh ? msg : msg.replacingOccurrences(of:"正在选片",with:"Choosing photos").replacingOccurrences(of:"整理画面与配文",with:"Writing captions")}}
 DispatchQueue.main.async{self.finish(status == .limited ? "仅使用了获准访问的照片。":"回放已保存在本机上。");self.show()}
 }catch Failure.empty{DispatchQueue.main.async{self.finish("这一年没有可访问的定位照片。请检查权限或换个年份。")}}
 catch {DispatchQueue.main.async{self.finish(error.localizedDescription)}}
 }
 }
 }
 func finish(_ s:String){language.isEnabled=true;year.isEnabled=true;make.isEnabled=true;refresh();info.stringValue=zh ? s : (s.contains("保存在") ? "Replay saved on this Mac." : s.contains("权限") || s.contains("设置") ? "Check Photos access or choose another year." : s.contains("仅使用") ? "Only permitted photos were used." : s)}
 @objc func show(){var c=URLComponents(url:output,resolvingAgainstBaseURL:false)!;c.fragment=zh ? "lang=zh" : "lang=en";NSWorkspace.shared.open(c.url!)}
 func stop(){server?.cancel();server=nil;timer?.invalidate();qr.image=nil;share.title="手机扫码看"}
 @objc func toggle(){
 if server != nil {refresh();return}
 guard let host=wifi() else{info.stringValue=zh ? "请连接与手机相同的家庭无线网络。" : "Connect both devices to the same private Wi-Fi.";return}
 do{
 let bytes=try Data(contentsOf:output),token=UUID().uuidString
 let listener=try NWListener(using:.tcp)
 server=listener
 listener.newConnectionHandler={c in
 c.start(queue:.global())
 c.receive(minimumIncompleteLength:1,maximumLength:8192){data,_,_,_ in
 guard let data=data,String(decoding:data,as:UTF8.self).hasPrefix("GET /\(token) HTTP/") else{c.cancel();return}
 let header="HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: \(bytes.count)\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n"
 c.send(content:Data(header.utf8)+bytes,completion:.contentProcessed{_ in c.cancel()})
 }
 }
 listener.stateUpdateHandler={[weak listener] state in
 guard let l=listener,self.server===l else{return}
 if case .failed = state {self.stop();self.info.stringValue=self.zh ? "无法开启局域网预览，请检查本地网络权限。" : "Check local network permissions."}
 if case .ready=state,let port=l.port{
 let q=CIFilter.qrCodeGenerator();q.message=Data("http://\(host):\(port)/\(token)#lang=\(self.zh ? "zh" : "en")".utf8)
 let ci=q.outputImage!.transformed(by:CGAffineTransform(scaleX:6,y:6))
 let image=NSImage(size:NSSize(width:180,height:180))
 image.lockFocus();NSColor.white.setFill();NSRect(x:0,y:0,width:180,height:180).fill()
 NSImage(cgImage:CIContext().createCGImage(ci,from:ci.extent)!,size:ci.extent.size).draw(in:NSRect(x:12,y:12,width:156,height:156))
 image.unlockFocus();self.qr.image=image
 self.info.stringValue="用手机相机扫描 · 10 分钟后关闭\n仅在可信无线网络使用，持链接者可查看这一年的照片和位置。"
 if !self.zh {self.info.stringValue="Scan with Camera on trusted Wi-Fi. The link expires in 10 minutes. Anyone with it can view these photos and locations."};self.share.title=self.zh ? "停止分享" : "Stop sharing"
 self.timer=Timer.scheduledTimer(withTimeInterval:600,repeats:false){_ in self.refresh()}
 }
 }
 listener.start(queue:.main)
 }catch{stop();info.stringValue=error.localizedDescription}
 }
}
let app=NSApplication.shared
let delegate=Controller()
app.delegate=delegate;app.setActivationPolicy(.regular);app.run()
