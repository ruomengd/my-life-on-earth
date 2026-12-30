import Vision
import Photos
#if os(iOS)
import UIKit
#else
import AppKit
#endif
import Foundation
let root=FileManager.default.urls(for:.applicationSupportDirectory,in:.userDomainMask)[0].appendingPathComponent("My Life on Earth")
let resources=Bundle.main.resourceURL!
struct Place {
 let lat,lon:Double
 let name,cn,country:String
 let zone:TimeZone
 let feature,province,county:String
 let population,id:Int
 var district:Bool {["PPLX","PPLL","PPLH","PPLQ","PPLW"].contains(feature)}
 var regional:Bool {feature=="PPLA" || feature=="PPLC"}
}
private struct Area {
 let lat,lon:Double
 let name,cn,province,county:String
}
private struct Gazetteer {
 var areas=[String:[Area]]()
 var places=[Place]()
 var airports=[(Double,Double,Place,Double)]()
 init(){
 let source=try! String(contentsOf:resources.appendingPathComponent("places.tsv"),encoding:.utf8)
 var ids=[Int:Place]()
 for line in source.split(separator:"\n"){
 let r=line.split(separator:"\t",omittingEmptySubsequences:false)
 if r.count==8,r[0]=="AREA",let a=Double(r[1]),let b=Double(r[2]) {
 areas[String(r[5]),default:[]].append(Area(lat:a,lon:b,name:String(r[3]),cn:String(r[4]),province:String(r[6]),county:String(r[7])))
 continue
 }
 guard r.count>=4,let a=Double(r[0]),let b=Double(r[1]) else{continue}
 if r.count==4,let id=Int(r[2]),let city=ids[id],let radius=Double(r[3]){
 airports.append((a,b,city,radius));continue
 }
 guard r.count==11,let tz=TimeZone(identifier:String(r[3])),let id=Int(r[10]) else{continue}
 let country=String(r[5])
 let cn=r[4]=="-" ? (Locale(identifier:"zh_Hans").localizedString(forRegionCode:country) ?? "旅途") : String(r[4])
 let p=Place(lat:a,lon:b,name:String(r[2]),cn:cn,country:country,zone:tz,feature:String(r[6]),province:String(r[7]),county:String(r[8]),population:Int(r[9]) ?? 0,id:id)
 places.append(p);ids[id]=p
 }
 precondition(!places.isEmpty)
 }
}
private let gazetteer=Gazetteer()
func nearest(_ a:Double,_ b:Double)->Place {
 let c=cos(a*Double.pi/180)
 func distance(_ lat:Double,_ lon:Double)->Double {
 let x=abs(b-lon)
 return 111.195*hypot(a-lat,min(x,360-x)*c)
 }
 var airport:Place?,bestDistance=Double.infinity
 for (lat,lon,p,radius) in gazetteer.airports where abs(lat-a)<0.04 {
 let d=distance(lat,lon)
 if d<=radius && d<bestDistance {airport=p;bestDistance=d}
 }
 if let airport=airport{return airport}
 var nearby=[(Place,Double)]()
 var anchor=gazetteer.places[0]
 for p in gazetteer.places where abs(p.lat-a)<max(1,bestDistance/111) {
 let d=distance(p.lat,p.lon)
 if d<bestDistance {bestDistance=d;anchor=p}
 if d<=100 {nearby.append((p,d))}
 }
 // The closest settlement anchors the jurisdiction, even when it is a district.
 let local=nearby.filter{!$0.0.district && $0.0.country==anchor.country}
 let region=local.filter{$0.0.province==anchor.province}
 if anchor.country=="CN" {
 let seats=region.filter{$0.0.regional || $0.0.feature=="PPLA2"}
 if let parent=seats.filter({$0.0.county==anchor.county && anchor.county != "-"}).min(by:{$0.1<$1.1}) {return parent.0}
 if let city=seats.min(by:{$0.1<$1.1}){return city.0}
 }
 if ["HK","MO","SG"].contains(anchor.country),let city=local.first(where:{$0.0.feature=="PPLC"}){return city.0}
 // Limit the influence of a major city to its urban core. Preserve nearby independent towns.
 let candidates=region.isEmpty ? local:region
 var best=Double.infinity,chosen:Place?
 for (p,d) in candidates {
 var cost=d
 if p.population>=300000 && d<25 {
 let radius=min(16.0,4.5*sqrt(Double(p.population)/500000))
 cost-=max(0,radius-d*0.25)
 }
 if p.regional && d<15 {cost-=2}
 if cost<best {best=cost;chosen=p}
 }
 return chosen ?? (gazetteer.places.filter{!$0.district && $0.country==anchor.country}.min{distance($0.lat,$0.lon)<distance($1.lat,$1.lon)} ?? anchor)
}
func stopCity(_ rows:[[Double]])->Place {
 // Temporal sampling gives the stop a vote across the visit, not just the arrival point.
 let n=min(rows.count,11)
 var votes=[Int:Int](),samples=[Place]()
 for i in 0..<n {
 let row=rows[(2*i+1)*rows.count/(2*n)]
 let p=nearest(row[1],row[2])
 votes[p.id,default:0]+=1
 samples.append(p)
 }
 var winner=samples[n/2]
 for p in samples where votes[p.id]!>votes[winner.id]! {winner=p}
 return winner
}
// Daily label only. A location outside the radius casts a blank vote.
func areaLabel(_ rows:[[Double]],city:Place)->[String] {
 let n=min(rows.count,21)
 guard n>0 else{return ["",""]}
 var votes=[[String]:Int]()
 let areas=gazetteer.areas[city.country] ?? []
 for i in 0..<n {
 let point=rows[(2*i+1)*rows.count/(2*n)]
 let a=point[1],b=point[2],c=cos(a*Double.pi/180)
 func distance(_ lat:Double,_ lon:Double)->Double{
 let dx=abs(b-lon)
 return 111.195*hypot(a-lat,min(dx,360-dx)*c)
 }
 if gazetteer.airports.contains(where:{$0.2.id==city.id && distance($0.0,$0.1)<=$0.3}){
 votes[["Airport","机场"],default:0]+=1; continue
 }
 guard distance(city.lat,city.lon)<45 else{continue}
 var best:Area?,radius=1.8
 for area in areas where abs(area.lat-a)<0.017 && area.province==city.province {
 if city.country=="CN" && city.county != "-" && area.county != "-" && city.county != area.county {continue}
 let d=distance(area.lat,area.lon)
 if d<radius {radius=d;best=area}
 }
 if let area=best,area.name != city.name,area.cn != city.cn {
 votes[[area.name,area.cn=="-" ? "" : area.cn],default:0]+=1
 }
 }
 return votes.first(where:{$0.value*2>n})?.key ?? ["",""]
}
func generate(_ year:Int,outputDirectory:URL=root,_ progress:(String)->Void) throws -> URL {
 let dir=FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
 defer {try? FileManager.default.removeItem(at:dir)}
 var cal=Calendar(identifier:.gregorian)
 cal.timeZone=TimeZone(secondsFromGMT:0)!
 let o = PHFetchOptions()
 o.sortDescriptors = [NSSortDescriptor(key:"creationDate",ascending:true)]
 let y = cal.date(from: DateComponents(year:year))!
 o.predicate = NSPredicate(format:"mediaType == %d AND creationDate >= %@ AND creationDate < %@",1,y.addingTimeInterval(-86400) as NSDate,cal.date(byAdding:.year,value:1,to:y)!.addingTimeInterval(86400) as NSDate)
 let photos=PHAsset.fetchAssets(with:o)
 var assets=[PHAsset]()
 var data=[[Double]]()
 photos.enumerateObjects { a,_,_ in
 if let l=a.location, let t=a.creationDate,l.horizontalAccuracy >= 0 {
 if t<y.addingTimeInterval(86400) || t>=cal.date(byAdding:.year,value:1,to:y)!.addingTimeInterval(-86400){
 var local=cal
 local.timeZone=nearest(l.coordinate.latitude,l.coordinate.longitude).zone
 if local.component(.year,from:t) != year {return}
 }
 assets.append(a)
 data.append([t.timeIntervalSince1970, l.coordinate.latitude,l.coordinate.longitude])
 }
 }
 let order=assets.indices.sorted{a,b in data[a][0]==data[b][0] ? assets[a].localIdentifier<assets[b].localIdentifier : data[a][0]<data[b][0]}
 assets=order.map{assets[$0]};data=order.map{data[$0]}
 if assets.isEmpty {throw Failure.empty}
 let folder=dir.appendingPathComponent("daily")
 try FileManager.default.createDirectory(at:folder,withIntermediateDirectories:true)
 let opts=PHImageRequestOptions()
 opts.isSynchronous=true
 opts.deliveryMode = .highQualityFormat
 opts.resizeMode = .fast
 opts.isNetworkAccessAllowed=false
 var groups=[[Int]]()
 for (i,row) in data.enumerated(){
 let ref = data[groups.last?.first ?? i]; if groups.isEmpty || hypot(row[1]-ref[1],0.8*(row[2]-ref[2])) > 0.75 {groups.append([])}
 groups[groups.count-1].append(i)
 }

 let log=dir.appendingPathComponent("daily.log")
 var lines=[String]()
 for (j,g) in groups.enumerated(){
 progress("正在选片  ·  \(j+1) / \(groups.count)")
 let zone=stopCity(g.map{data[$0]}).zone
 let fmt=DateFormatter()
 fmt.locale=Locale(identifier:"en_US_POSIX");fmt.dateFormat="yyyyMMdd"
 fmt.calendar=cal;fmt.timeZone=zone
 let days=Dictionary(grouping:g){fmt.string(from:assets[$0].creationDate!)}
 var keys=days.keys.sorted()
 if keys.count>7 {
 let all=keys
 keys=(0..<7).map{section in
 let lo=section*all.count/7
 let hi=(section+1)*all.count/7
 return all[lo..<hi].max(by:{days[$0]!.count < days[$1]!.count})!
 }
 }
 var recent=[VNFeaturePrintObservation]()
 for day in keys {
 let subset=days[day]!
 var list=[(Int,Float,[UInt8],Data)]()
 var categories=[Int:String]()
 let pool=subset.filter{ !assets[$0].mediaSubtypes.contains(.photoScreenshot) }
 let count=min(20,pool.count)
 for k in 0..<count {
 let i=pool[(2*k+1)*pool.count/(2*count)]
 opts.isNetworkAccessAllowed = true
 let a=assets[i]
 if min(a.pixelWidth,a.pixelHeight)<480 {continue}
 autoreleasepool {
 _ = PHImageManager.default().requestImage(for:a,targetSize:CGSize(width:720,height:720),contentMode:.aspectFit,options:opts){img,_ in
 #if os(iOS)
 guard let image=img else{return}
 let format=UIGraphicsImageRendererFormat();format.scale=1
 guard let cg=UIGraphicsImageRenderer(size:image.size,format:format).image(actions:{_ in image.draw(at:.zero)}).cgImage else{return}
 #else
 guard let image=img,let bytes=image.tiffRepresentation,let cg=upright(bytes) else{return}
 #endif
 // PhotoKit supplies rendered thumbnails. Only consult the original when aspect disagrees.
 var corrected=cg
 if (a.pixelWidth>a.pixelHeight) != (cg.width>cg.height) && a.pixelHeight != a.pixelWidth {
 var replacement:CGImage?
 PHImageManager.default().requestImageDataAndOrientation(for:a,options:opts){bytes,_,_,_ in
 if let raw=bytes {replacement=upright(raw)}
 }
 guard let full=replacement else{return}
 corrected=full
 }
 let req=VNCalculateImageAestheticsScoresRequest(),labels=VNClassifyImageRequest(),faces=VNDetectFaceLandmarksRequest()
 try? VNImageRequestHandler(cgImage:corrected).perform([req,labels,faces])
 guard let r=req.results?.first else{return}
 let (category,bonus)=subject(labels,faces)
 let portrait=["smile","person","together"].contains(category)
 if !portrait && pool.count>3 && r.overallScore < -0.4 {return}
 var px=[UInt8](repeating:0,count:128*128)
 px.withUnsafeMutableBytes { ptr in
 let c=CGContext(data:ptr.baseAddress,width:128,height:128,bitsPerComponent:8,bytesPerRow:128,space:CGColorSpaceCreateDeviceGray(),bitmapInfo:0)!
 c.interpolationQuality = .high
 c.draw(corrected,in:CGRect(x:0,y:0,width:128,height:128))
 }
 var edges=0,clipped=0
 for q in 128..<px.count {
 if px[q]<10 || px[q]>246 {clipped+=1}
 if abs(Int(px[q])-Int(px[q-128]))>18 {edges+=1}
 }
 guard edges>180,clipped<10500, let jpg=strippedJPEG(corrected) else{return}
 categories[i]=category
 list.append((i,r.overallScore+bonus-(r.isUtility && !portrait ? 0.32:0)+(a.isFavorite ? 0.32 : 0),px,jpg))
 }
 }
 }
 var picks=[(Int,Float,[UInt8],Data)]()
 var used=Set<String>()
 while !list.isEmpty {
 func value(_ x:(Int,Float,[UInt8],Data))->Float {
 let c=categories[x.0]!
 let people=["smile","person","together"]
 let firstPortrait=people.contains(c) && used.isDisjoint(with:people)
 return x.1 + (firstPortrait ? 0.44:0) + (c != "other" && !used.contains(c) ? 0.46 : 0)
 }
 let best=list.indices.max{value(list[$0])<value(list[$1])}!
 let item=list.remove(at:best)
 if picks.contains(where:{ other in
 if abs(data[other.0][0]-data[item.0][0])<12 {return true}
 var diff=0
 for x in stride(from:0,to:16384,by:7){diff+=abs(Int(other.2[x])-Int(item.2[x]))}
 return diff<52000
 }) {continue}
 let feature=VNGenerateImageFeaturePrintRequest()
 feature.revision=VNGenerateImageFeaturePrintRequestRevision2
 try? VNImageRequestHandler(data:item.3).perform([feature])
 if let obs=feature.results?.first as? VNFeaturePrintObservation {
 if recent.contains(where:{prev in
 var distance:Float=2
 try? obs.computeDistance(&distance,to:prev)
 return distance<0.68
 }) {continue}
 if isPrivateException(item.3) || !safePhoto(item.3){continue}
 recent.append(obs)
 }else{continue}
 picks.append(item);used.insert(categories[item.0]!)
 if picks.count==(pool.count<6 ? 2 : pool.count<20 ? 4 : 6) {break}
 }
 for (k,item) in picks.sorted(by:{$0.0<$1.0}).enumerated(){
 try item.3.write(to:folder.appendingPathComponent("\(j)-\(day)-\(k).jpg"),options:.atomic)
 }
 lines.append("\(j) \(day) \(subset.count-pool.count) \(count) \(list.count) \(picks.count)")
 try lines.joined(separator:"\n").write(to:log,atomically:true,encoding:.utf8)
 }
 }
return try render(year,data,folder,outputDirectory:outputDirectory,progress)
}
enum Failure:Error {case empty}
func subject(_ req:VNClassifyImageRequest,_ faces:VNDetectFaceLandmarksRequest)->(String,Float){
 let tags=Set((req.results ?? []).prefix(14).filter{$0.confidence>0.32}.map{$0.identifier})
 let people=(faces.results ?? []).filter{$0.boundingBox.width>0.045}
 for face in people {
 if let lips=face.landmarks?.outerLips?.normalizedPoints,lips.count>5 {
 let sorted=lips.sorted{$0.x<$1.x}
 let w=sorted.last!.x-sorted.first!.x
 let corners=(sorted.first!.y+sorted.last!.y)/2
 let mean=lips.reduce(CGFloat(0)){$0+$1.y}/CGFloat(lips.count)
 if corners-mean > 0.045*w {return ("smile",0.48)}
 }
 }
 if people.count>=2 {return ("together",0.50)}
 if !people.isEmpty {return ("person",0.3)}
 if !tags.isDisjoint(with:["food","soup","meal","dessert","fruit","cake","noodles","coffee","pizza","rice","bread","drink"]) {return ("food",0.23)}
 if !tags.isDisjoint(with:["tower","statue","bridge","castle","temple","fireworks","church","monument","architecture","waterfall","sunset_sunrise","skyscraper","arch"]) {return ("sight",0.28)}
 if !tags.isDisjoint(with:["sky","water","landscape","mountain","lake","ocean","beach","forest","hill","flower"]) {return ("view",0.21)}
 return ("other",0)
}
