import Vision
import Foundation
func render(_ year:Int,_ data:[[Double]],_ folder:URL,outputDirectory:URL=root,_ progress:(String)->Void)throws->URL{
 var groups=[[[Double]]]()
 for row in data {
 let r=groups.last?.first ?? row
 if groups.isEmpty || hypot(row[1]-r[1],0.8*(row[2]-r[2]))>0.75 {groups.append([])}
 groups[groups.count-1].append(row)
 }
 var rows=[[Any]](),album=[[[Any]]](),used=Set<String>()
 let files=try FileManager.default.contentsOfDirectory(at:folder,includingPropertiesForKeys:nil).sorted{$0.lastPathComponent<$1.lastPathComponent}
 let fmt=DateFormatter()
 fmt.locale=Locale(identifier:"en_US_POSIX")
 fmt.dateFormat="MMM dd"
 for (i,g) in groups.enumerated(){
 progress("整理画面与配文  ·  \(i+1) / \(groups.count)")
 let r=g[0],place=stopCity(g)
 fmt.timeZone=place.zone
 let keyFormat=DateFormatter()
 keyFormat.locale=fmt.locale;keyFormat.timeZone=place.zone;keyFormat.dateFormat="yyyyMMdd"
 let dates=Dictionary(grouping:g){keyFormat.string(from:Date(timeIntervalSince1970:$0[0]))}
 let day=fmt.string(from:Date(timeIntervalSince1970:r[0]))
 rows.append([day,(r[1]*10).rounded()/10,(r[2]*10).rounded()/10,g.count,place.name,place.cn,place.country])
 var pages=[String:[[String]]]()
 for f in files where f.lastPathComponent.hasPrefix("\(i)-") && f.pathExtension=="jpg" {
 try autoreleasepool {
 let key=String(f.lastPathComponent.split(separator:"-")[1])
 let q=VNClassifyImageRequest()
 try VNImageRequestHandler(url:f).perform([q])
 let tags=Set((q.results ?? []).prefix(9).filter{$0.confidence>0.53}.map{$0.identifier})
 pages[key,default:[]].append(["data:image/jpeg;base64,"+(try Data(contentsOf:f)).base64EncodedString(),tags.sorted().joined(separator:",")])
 }
 }
 var slides=[[Any]]()
 for key in pages.keys.sorted(){
 let m=Int(key.dropFirst(4).prefix(2))!
 let area=areaLabel(dates[key] ?? [],city:place)
 let photos=pages[key]!
 for n in stride(from:0,to:photos.count,by:3){
 let batch=Array(photos.dropFirst(n).prefix(3))
 let tags=Set(batch.flatMap{$0[1].split(separator:",").map(String.init)})
 let dayLabel=fmt.shortMonthSymbols[m-1]+" "+String(key.suffix(2))
 var zh="",en=""
 for (condition,phrases) in captions where condition.allSatisfy({tags.contains($0)}) {
 if let line=phrases.first(where:{!used.contains($0)}) {zh=line;en=translations[line] ?? "";used.insert(line);break}
 }
 if zh.isEmpty {
 let scenes=descriptors.filter{tags.contains($0.0)}.prefix(2)
 let cn=scenes.map{$0.1}.joined(separator:"与"),eng=scenes.map{$0.2}.joined(separator:" & ")
 zh=cn.isEmpty ? "\(m) 月 \(key.suffix(2)) 日 · \(place.cn)" : "\(place.cn) · \(cn)"
 en=eng.isEmpty ? "\(place.name) · \(dayLabel)" : "\(place.name) · \(eng)"
 }
 slides.append([dayLabel,batch.map{$0[0]},zh,en,companionPose(tags),area])
 }
 }
 album.append(slides.isEmpty ? [[day,[] as [String],"","","look",areaLabel(g,city:place)]]:slides)
 }
 func json(_ value:Any)throws->String {String(decoding:try JSONSerialization.data(withJSONObject:value,options:.withoutEscapingSlashes),as:UTF8.self).replacingOccurrences(of:"<",with:"\\u003c")}
 let template=try String(contentsOf:resources.appendingPathComponent("template.html"),encoding:.utf8)
 let html=try template.replacingOccurrences(of:"__YEAR__",with:String(year)).replacingOccurrences(of:"POINTS_DATA",with:json(rows)).replacingOccurrences(of:"PHOTO_DATA",with:json(album))
 try FileManager.default.createDirectory(at:outputDirectory,withIntermediateDirectories:true)
 let output=outputDirectory.appendingPathComponent("My Life on Earth \(year).html")
 try html.write(to:output,atomically:true,encoding:.utf8)
 return output
}
let captions:[([String],[String])]=[
 (["stuffed_animals"],["这位旅客自带一身绒毛。","毛茸茸的，免收行李费。"]),
 (["night_sky","bridge"],["天黑以后，桥只剩下一串灯。"]),
 (["night_sky","building"],["一格一格，窗户亮起来了。"]),
 (["tower"],["塔尖把天空戳了个小洞。","塔尖先碰到天。"]),
 (["cat"],["它看起来比我更熟悉这里。","这张由猫决定构图。"]),
 (["coffee"],["先喝一口，再看地图。"]),
 (["soup"],["趁热，先拍一张。","这一站，用勺子。"]),
 (["food"],["照片拍完，可以开动了。","这一页有点饿。","镜头也分到了一口。"]),
 (["bridge"],["从这一岸，到那一岸。"]),
 (["sunset_sunrise"],["今天的天空用了两层颜料。"]),
 (["water","cloudy"],["云在水面又走了一遍。"]),
 (["skyscraper"],["楼与楼之间，剩下一小块天。"]),
 (["hill"],["山把天际线折了几折。"]),
 (["crowd"],["这么多人，刚好在同一帧里。"]),
 (["toy"],["小小一只，占了整张照片。"]),
 (["water"],["这一页，水占了几行。"]),
 (["night_sky"],["天黑了，相机还醒着。","夜色洗出来是深蓝的。"]),
 (["cloudy"],["云先到了。","天上那一笔还没干。"]),
 (["blue_sky"],["蓝色多留了一点。","这一小块天，没舍得裁掉。"]),
 (["street"],["再往前走一个路口。"]),
 (["tree"],["树枝在画面上写了一行。"]),
 (["window"],["窗框，现成的取景器。"])]

let translations=["这位旅客自带一身绒毛。":"This passenger brought a fur coat.","毛茸茸的，免收行李费。":"Small enough for the carry-on.","天黑以后，桥只剩下一串灯。":"After dark, the bridge is a string of lights.","一格一格，窗户亮起来了。":"One window at a time, the lights come on.","塔尖把天空戳了个小洞。":"The tower poked a tiny hole in the sky.","塔尖先碰到天。":"The tip of the tower got there first.","它看起来比我更熟悉这里。":"Someone knows the neighborhood better than I do.","这张由猫决定构图。":"The cat chose the framing.","先喝一口，再看地图。":"Coffee first. Map later.","趁热，先拍一张。":"A quick photo while it’s hot.","这一站，用勺子。":"A stop best explored with a spoon.","照片拍完，可以开动了。":"Now we can eat.","这一页有点饿。":"This page makes me hungry.","镜头也分到了一口。":"A bite for the camera.","从这一岸，到那一岸。":"From one bank to the other.","今天的天空用了两层颜料。":"Two coats of paint on the sky.","云在水面又走了一遍。":"The clouds took a second walk on the water.","楼与楼之间，剩下一小块天。":"A sliver of sky between the buildings.","山把天际线折了几折。":"A few folds in the horizon.","这么多人，刚好在同一帧里。":"All these people in a single frame.","小小一只，占了整张照片。":"Small enough to hold, big enough to fill the frame.","这一页，水占了几行。":"A few lines of water on this page.","天黑了，相机还醒着。":"It’s dark. The camera’s still awake.","夜色洗出来是深蓝的。":"Night develops in deep blue.","云先到了。":"The clouds arrived first.","天上那一笔还没干。":"The sky’s still wet on the page.","蓝色多留了一点。":"A little extra blue.","这一小块天，没舍得裁掉。":"I kept that patch of sky in the frame.","再往前走一个路口。":"One more block.","树枝在画面上写了一行。":"A line drawn by the branches.","窗框，现成的取景器。":"A ready-made frame."]
let descriptors=[("stuffed_animals","毛绒玩具","Plush toys"),("cat","猫","Cats"),("food","餐桌","Food"),("soup","热汤","Soup"),("bridge","桥","Bridges"),("tower","高塔","Towers"),("people","人影","People"),("night_sky","夜色","Nightfall"),("hill","山坡","Hills"),("water","水面","Water"),("building","楼宇","Buildings"),("plant","草木","Greenery"),("tableware","杯盘","At the table"),("blue_sky","蓝天","Blue skies"),("cloudy","云层","Clouds"),("sky","天空","Sky")]
// One pose per page. Concrete subjects outrank broad background labels.
func companionPose(_ tags:Set<String>)->String {
 let scenes:[(String,Set<String>)]=[
 ("picnic",["food","dessert","cake","pizza","noodles","soup","meal","rice","bread","sandwich","fruit","plate","tableware","restaurant","coffee","drink","ice_cream"]),
 ("night",["night_sky","fireworks","moon","stars","night","sunset_sunrise"]),
 ("wave",["people","crowd","celebration","dog","cat","toy","stuffed_animals","animal"]),
 ("look",["mountain","hill","lake","water","ocean","sea","sky","forest","landscape","outdoor","building","tower","skyscraper","bridge","beach","waterfall","flower"])]
 return scenes.first{!$0.1.isDisjoint(with:tags)}?.0 ?? "wave"
}
