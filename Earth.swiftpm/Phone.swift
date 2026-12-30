import SwiftUI
import Photos
import WebKit
@main struct Yearbook:App {
 var body:some Scene{WindowGroup{LibraryView()}}
}
struct Playback:UIViewRepresentable{
 let url:URL
 let lang:String
 func makeUIView(context:Context)->WKWebView{
 let config=WKWebViewConfiguration()
 if !lang.isEmpty{
 let script=WKUserScript(source:"try { localStorage.setItem('earth-language','\(lang)') }catch{}",injectionTime:.atDocumentStart,forMainFrameOnly:true)
 config.userContentController.addUserScript(script)
 }
 let v=WKWebView(frame:.zero,configuration:config)
 v.loadFileURL(url,allowingReadAccessTo:url)
 return v
 }
 func updateUIView(_ view:WKWebView,context:Context){}
}
struct LibraryView:View{
 @AppStorage("lang") var lang=""
 @State var year=Calendar(identifier:.gregorian).component(.year,from:Date())
 @State var busy=false
 @State var message=""
 @State var replay:URL?
 var zh:Bool{lang=="zh" || (lang=="" && (Locale.preferredLanguages.first ?? "").hasPrefix("zh"))}
 var body:some View{
 ZStack{
 LinearGradient(colors:[.indigo,.blue.opacity(0.65),.orange.opacity(0.45)],startPoint:.top,endPoint:.bottom).ignoresSafeArea()
 VStack(spacing:26){
 if let url=replay {
 Button(zh ? "返回":"Back"){replay=nil}
 Playback(url:url,lang:zh ? "zh":"en")
 }else{
 Picker(zh ? "语言":"Language",selection:$lang){Text(zh ? "跟随系统":"System").tag("");Text(zh ? "中文":"Chinese").tag("zh");Text(zh ? "英文":"English").tag("en")}.pickerStyle(.segmented).onChange(of:lang){_,_ in message=""}
 Spacer()
 Text(zh ? "我在地球上的日子":"My Life on Earth").font(.system(size:38,design:.serif).italic())
 Text(zh ? "1 月 1 日  —  12 月 31 日":"January 1 — December 31")
 Picker(zh ? "年份":"Year",selection:$year){ForEach((1900...Calendar(identifier:.gregorian).component(.year,from:Date())).reversed(),id:\.self){Text(String($0)).tag($0)}}.pickerStyle(.wheel).frame(height:130)
 Button(zh ? "连接照片图库并生成":"Create from Photos"){start()}.buttonStyle(.borderedProminent)
 if busy{ProgressView()}
 Text(message).font(.callout)
 Spacer()
 }
 }.padding().disabled(busy)
 }.preferredColorScheme(.dark)
 }
 func start(){
 busy=true
 let chosen=year,cn=zh
 Task{
 let access=await PHPhotoLibrary.requestAuthorization(for:.readWrite)
 defer{busy=false}
 guard access == .authorized || access == .limited else{message=cn ? "请在设置中允许照片访问":"Allow Photos access in Settings.";return}
 do{
 replay=try await Task.detached {try generate(chosen){s in
 DispatchQueue.main.async{message=cn ? s : "Creating replay · "+(s.components(separatedBy:"·").last ?? "")}
 }}.value
 message=""
 }catch{message=cn ? "请检查所选年份是否有可读取的定位照片。":"Check for geotagged photos in this year."}
 }
 }
}
