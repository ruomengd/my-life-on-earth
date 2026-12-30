import AppKit
import WebKit
import Foundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

let args=CommandLine.arguments
let root=URL(fileURLWithPath:args[1])
let app=NSApplication.shared
app.setActivationPolicy(.prohibited)
final class Render:NSObject,WKScriptMessageHandler,WKNavigationDelegate {
 var view:WKWebView!
 var start=Date()
 var count=0
 func begin(){
  let config=WKWebViewConfiguration()
  config.websiteDataStore = .nonPersistent()
  config.userContentController.add(self,name:"movie")
  view=WKWebView(frame:CGRect(x:0,y:0,width:1280,height:720),configuration:config)
  view.navigationDelegate=self
  view.loadFileURL(root,allowingReadAccessTo:root)
 }
 func webViewWebContentProcessDidTerminate(_ webView:WKWebView){fputs("WebKit terminated\n",stderr);exit(2)}
 func webView(_ webView:WKWebView,didFail navigation:WKNavigation!,withError error:Error){fputs(error.localizedDescription,stderr);exit(3)}
 func userContentController(_ c:WKUserContentController,didReceive m:WKScriptMessage){
   guard let reps=m.body as? Int else {fputs("\(m.body)\n",stderr);return}
   if reps<0 {exit(reps == -1 ? 0 : 1)}
   let cfg=WKSnapshotConfiguration();cfg.snapshotWidth=NSNumber(value:1280/(NSScreen.main?.backingScaleFactor ?? 2));cfg.afterScreenUpdates=false
   view.takeSnapshot(with:cfg){img,err in
    guard let im=img?.cgImage(forProposedRect:nil,context:nil,hints:nil) else {fputs("no frame\n",stderr);exit(4)}
    let data=NSMutableData()
    let target=CGImageDestinationCreateWithData(data,UTType.jpeg.identifier as CFString,1,nil)!
    CGImageDestinationAddImage(target,im,[kCGImageDestinationLossyCompressionQuality:0.87] as CFDictionary)
    CGImageDestinationFinalize(target)
    for _ in 0..<reps{ FileHandle.standardOutput.write(data as Data) }
    self.count+=1
    if self.count%50==0 || self.count==1 {fputs("frames \(self.count) elapsed \(Date().timeIntervalSince(self.start))\n",stderr)}
    self.view.evaluateJavaScript("void nextMovieFrame()"){_,error in if let e=error{fputs(e.localizedDescription,stderr);exit(5)}}
   }
 }
}
let render=Render()
render.begin()
app.run()
