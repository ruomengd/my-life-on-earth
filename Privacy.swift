import Vision
import Foundation
func sensitive(_ value:String)->Bool{
 let words=value.folding(options:[.widthInsensitive,.caseInsensitive],locale:Locale(identifier:"en_US_POSIX")).lowercased()
 let flat=words.components(separatedBy:.whitespacesAndNewlines).joined()
 let terms=["身份证","身份證","居民身","证件","證件","公民身","签发机关","出生日期","有效期限","护照","護照","驾驶证","駕駛","驾照","工作证","学生证","学生卡","居留","社会保障","持卡人","银行卡","登机牌","passport","licence","license","identity","identification","idcard","studentid","employeeid","birthdate","dateofbirth","socialsecurity","expires","issuingauthority","nationality","greencard","residencepermit","boardingpass","cardholder","validthru","姓 名".replacingOccurrences(of:" ",with:""),"住址","出生年月","国籍","有效期","<<"]
 if terms.contains(where:{flat.contains($0)}){return true}
 return words.range(of:#"(?i)\b(id|dob|ssn|dl|cid|pid|visa|d\.o\.b|exp|dmv)\b|(?:\d[\s.\-/]*){6,}|[a-z]\d{4,}|\d{3}[- ]?\d{2}[- ]?\d{4}"#,options:.regularExpression) != nil
}
func safePhoto(_ data:Data)->Bool {
 let o=VNRecognizeTextRequest(),codes=VNDetectBarcodesRequest(),cls=VNClassifyImageRequest(),faces=VNDetectFaceRectanglesRequest(),rects=VNDetectRectanglesRequest()
 codes.revision=VNDetectBarcodesRequestRevision1
 o.recognitionLevel = .fast
 o.recognitionLanguages=["en-US","zh-Hans","zh-Hant"]
 o.usesLanguageCorrection=false
 rects.minimumSize=0.105;rects.minimumAspectRatio=0.38;rects.minimumConfidence=0.35;rects.quadratureTolerance=32;rects.maximumObservations=8
 do{let handler=VNImageRequestHandler(data:data); for req: VNRequest in [codes,cls,faces,rects,o] {req.usesCPUOnly=true;try handler.perform([req])}}catch{return false}
 guard let labels=cls.results,let lines=o.results,let shapes=rects.results,let portraits=faces.results,let barcodes=codes.results else{return false}
 // Independent safety screen. No score or favourite flag overrides these decisions.
 if !barcodes.isEmpty {return false}
 let risk:Set<String>=["document","printed_page","receipt","card","credit_card","business_card","identification_card","passport","badge","barcode","qr_code","ticket","screenshot"]
 if labels.contains(where:{$0.confidence>0.035 && risk.contains($0.identifier)}) {return false}
 let words=lines.flatMap{$0.topCandidates(2).map{$0.string}}
 if sensitive(words.joined(separator:"\n")) {return false}
 if lines.count>=10 || lines.reduce(0.0,{$0+Double($1.boundingBox.width*$1.boundingBox.height)})>0.18{return false}
 let regions=VNDetectTextRectanglesRequest()
 regions.reportCharacterBoxes=false
 regions.usesCPUOnly=true
 do{try VNImageRequestHandler(data:data).perform([regions])}catch{return false}
 guard let candidates=regions.results else{return false}
 // Card-like layout requires coincident evidence, not a face or rectangle by itself.
 let boxes=lines.map{$0.boundingBox},hints=candidates.map{$0.boundingBox}
 for shape in shapes {
 let b=shape.boundingBox
 let faceInside=portraits.contains{b.contains($0.boundingBox) && $0.boundingBox.width < b.width*0.65}
 let n=boxes.filter{b.contains(CGPoint(x:$0.midX,y:$0.midY))}.count
 let m=hints.filter{b.contains(CGPoint(x:$0.midX,y:$0.midY))}.count
 if n>=4 || m>=7 || (faceInside && (n>0 || m>1)) {return false}
 }
 if !portraits.isEmpty && lines.count>=4 && hints.count>=4 {return false}
 return true
}

// Optional private reference folder stays outside the app, repository and replay.
private let privateExamples:[VNFeaturePrintObservation] = {
 let folder=FileManager.default.urls(for:.applicationSupportDirectory,in:.userDomainMask)[0].appendingPathComponent("My Life on Earth/Local exclusions")
 let files=(try? FileManager.default.contentsOfDirectory(at:folder,includingPropertiesForKeys:nil)) ?? []
 return files.compactMap{url in
 let req=VNGenerateImageFeaturePrintRequest()
 req.revision=VNGenerateImageFeaturePrintRequestRevision2
 try? VNImageRequestHandler(url:url).perform([req])
 return req.results?.first as? VNFeaturePrintObservation
 }
}()
func isPrivateException(_ data:Data)->Bool{
 guard !privateExamples.isEmpty else{return false}
 let req=VNGenerateImageFeaturePrintRequest()
 req.revision=VNGenerateImageFeaturePrintRequestRevision2
 do{try VNImageRequestHandler(data:data).perform([req])}catch{return true}
 guard let feature=req.results?.first as? VNFeaturePrintObservation else{return true}
 return privateExamples.contains{ref in
 var dist:Float=2
 try? ref.computeDistance(&dist,to:feature)
 return dist<0.25
 }
}
